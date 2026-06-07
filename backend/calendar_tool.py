"""
Apple Calendar access through macOS osascript/JXA plus read-only cache queries.
"""

import asyncio
import json
import logging
import sqlite3
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

WEEKDAY_CODES = {
    "MO": 0,
    "TU": 1,
    "WE": 2,
    "TH": 3,
    "FR": 4,
    "SA": 5,
    "SU": 6,
}


class CalendarError(Exception):
    """Raised when Apple Calendar cannot be queried."""


@dataclass(frozen=True)
class CalendarEvent:
    title: str
    calendar: str
    start: str
    end: str
    all_day: bool
    location: str | None = None
    notes: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "calendar": self.calendar,
            "start": self.start,
            "end": self.end,
            "all_day": self.all_day,
            "location": self.location,
            "notes": self.notes,
        }


@dataclass(frozen=True)
class CalendarCreateResult:
    title: str
    calendar: str
    start: str
    end: str

    def to_dict(self) -> dict[str, str]:
        return {
            "title": self.title,
            "calendar": self.calendar,
            "start": self.start,
            "end": self.end,
        }


class AppleCalendarTool:
    """Wrapper around Apple Calendar.app."""

    def __init__(self, timeout_seconds: int = 30):
        self.timeout_seconds = timeout_seconds
        self.cache_db_path = Path.home() / "Library" / "Calendars" / "Calendar Cache"

    async def add_event(
        self,
        title: str,
        start: datetime,
        end: datetime,
        calendar_name: str = "Home",
        notes: str | None = None,
    ) -> CalendarCreateResult:
        if not title.strip():
            raise CalendarError("Calendar event title is required.")
        if end <= start:
            raise CalendarError("Calendar end time must be after start time.")

        script = _calendar_add_jxa_script()
        command = [
            "osascript",
            "-l",
            "JavaScript",
            "-e",
            script,
            title.strip(),
            start.isoformat(),
            end.isoformat(),
            calendar_name.strip() or "Home",
            notes or "",
        ]

        try:
            process = await asyncio.create_subprocess_exec(
                *command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=self.timeout_seconds,
            )
        except FileNotFoundError as exc:
            raise CalendarError("osascript is not available on this system.") from exc
        except asyncio.TimeoutError as exc:
            process.kill()
            raise CalendarError("Apple Calendar event creation timed out.") from exc

        out = stdout.decode("utf-8", errors="replace").strip()
        err = stderr.decode("utf-8", errors="replace").strip()
        if process.returncode != 0:
            message = err or f"osascript failed with exit code {process.returncode}"
            raise CalendarError(_format_calendar_process_error(message))

        try:
            payload = json.loads(out or "{}")
        except json.JSONDecodeError as exc:
            logger.debug("Invalid Calendar add JSON output: %s", out)
            raise CalendarError("Apple Calendar returned invalid JSON after creating event.") from exc

        return CalendarCreateResult(
            title=str(payload.get("title") or title.strip()),
            calendar=str(payload.get("calendar") or calendar_name.strip() or "Home"),
            start=str(payload.get("start") or start.isoformat()),
            end=str(payload.get("end") or end.isoformat()),
        )

    async def events_between(self, start: datetime, end: datetime) -> list[CalendarEvent]:
        if end <= start:
            raise CalendarError("Calendar end time must be after start time.")

        try:
            return await asyncio.to_thread(self._events_between_cache, start, end)
        except CalendarError as exc:
            logger.warning("Apple Calendar Cache query failed; falling back to JXA: %s", exc)

        script = _calendar_jxa_script()
        command = [
            "osascript",
            "-l",
            "JavaScript",
            "-e",
            script,
            start.isoformat(),
            end.isoformat(),
        ]

        try:
            process = await asyncio.create_subprocess_exec(
                *command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=self.timeout_seconds,
            )
        except FileNotFoundError as exc:
            raise CalendarError("osascript is not available on this system.") from exc
        except asyncio.TimeoutError:
            process.kill()
            logger.warning("Apple Calendar JXA query timed out; falling back to Calendar Cache.")
            return await asyncio.to_thread(self._events_between_cache, start, end)

        out = stdout.decode("utf-8", errors="replace").strip()
        err = stderr.decode("utf-8", errors="replace").strip()

        if process.returncode != 0:
            message = err or f"osascript failed with exit code {process.returncode}"
            raise CalendarError(_format_calendar_process_error(message))

        try:
            payload = json.loads(out or "[]")
        except json.JSONDecodeError as exc:
            logger.debug("Invalid Calendar JSON output: %s", out)
            raise CalendarError("Apple Calendar returned invalid JSON.") from exc

        return [
            CalendarEvent(
                title=str(item.get("title") or "Untitled"),
                calendar=str(item.get("calendar") or "Unknown"),
                start=str(item.get("start") or ""),
                end=str(item.get("end") or ""),
                all_day=bool(item.get("all_day")),
                location=item.get("location") or None,
                notes=item.get("notes") or None,
            )
            for item in payload
        ]

    def _events_between_cache(self, start: datetime, end: datetime) -> list[CalendarEvent]:
        """Read events from the local Apple Calendar cache when Automation is slow."""
        if not self.cache_db_path.exists():
            raise CalendarError("Apple Calendar query timed out and Calendar Cache was not found.")

        local_tz = datetime.now().astimezone().tzinfo
        apple_epoch = datetime(2001, 1, 1, tzinfo=timezone.utc)

        def to_apple_seconds(value: datetime) -> float:
            local_value = value if value.tzinfo else value.replace(tzinfo=local_tz)
            return (local_value.astimezone(timezone.utc) - apple_epoch).total_seconds()

        start_seconds = to_apple_seconds(start)
        end_seconds = to_apple_seconds(end)

        query = """
            SELECT
                item.ZTITLE,
                COALESCE(node.ZTITLE, 'Unknown') AS calendar_name,
                item.ZSTARTDATE,
                item.ZENDDATE,
                COALESCE(item.ZISALLDAY, 0) AS is_all_day,
                item.ZNOTES,
                item.ZRECURRENCERULE
            FROM ZCALENDARITEM item
            LEFT JOIN ZNODE node ON node.Z_PK = item.ZCALENDAR
            WHERE item.ZSTARTDATE IS NOT NULL
              AND item.ZENDDATE IS NOT NULL
              AND (
                (item.ZSTARTDATE < ? AND item.ZENDDATE > ?)
                OR item.ZRECURRENCERULE IS NOT NULL
              )
              AND COALESCE(item.ZTITLE, '') != ''
              AND LOWER(COALESCE(node.ZTITLE, '')) NOT IN ('birthdays', 'siri suggestions')
            ORDER BY item.ZSTARTDATE ASC
        """

        connection = None
        try:
            connection = sqlite3.connect(f"file:{self.cache_db_path}?mode=ro", uri=True)
            rows = connection.execute(query, (end_seconds, start_seconds)).fetchall()
        except sqlite3.Error as exc:
            raise CalendarError(f"Apple Calendar Cache query failed: {exc}") from exc
        finally:
            if connection is not None:
                connection.close()

        def from_apple_seconds(value: float | int | None) -> str:
            if value is None:
                return ""
            local_value = (apple_epoch + timedelta(seconds=float(value))).astimezone(local_tz)
            return local_value.replace(tzinfo=None).isoformat()

        events: list[CalendarEvent] = []
        for title, calendar_name, start_value, end_value, is_all_day, notes, recurrence_rule in rows:
            title_text = str(title or "Untitled")
            calendar_text = str(calendar_name or "Unknown")
            event_start = datetime.fromisoformat(from_apple_seconds(start_value))
            event_end = datetime.fromisoformat(from_apple_seconds(end_value))
            if recurrence_rule:
                events.extend(
                    self._expand_cache_recurrence(
                        title=title_text,
                        calendar=calendar_text,
                        start=event_start,
                        end=event_end,
                        all_day=bool(is_all_day),
                        notes=notes or None,
                        rule=str(recurrence_rule),
                        range_start=start,
                        range_end=end,
                    )
                )
                continue

            if event_start < end and event_end > start:
                events.append(
                    CalendarEvent(
                        title=title_text,
                        calendar=calendar_text,
                        start=event_start.isoformat(),
                        end=event_end.isoformat(),
                        all_day=bool(is_all_day),
                        notes=notes or None,
                    )
                )

        events.sort(key=lambda event: event.start)
        return events

    def _expand_cache_recurrence(
        self,
        title: str,
        calendar: str,
        start: datetime,
        end: datetime,
        all_day: bool,
        notes: str | None,
        rule: str,
        range_start: datetime,
        range_end: datetime,
    ) -> list[CalendarEvent]:
        parts = {}
        for item in rule.split(";"):
            if "=" in item:
                key, value = item.split("=", 1)
                parts[key.upper()] = value

        frequency = parts.get("FREQ", "").upper()
        if frequency != "WEEKLY":
            return []

        interval = max(1, int(parts.get("INTERVAL", "1") or "1"))
        until = self._parse_rrule_until(parts.get("UNTIL"))
        if until and until < range_start:
            return []

        duration = end - start
        weekdays = [
            WEEKDAY_CODES[code]
            for code in parts.get("BYDAY", "").split(",")
            if code in WEEKDAY_CODES
        ] or [start.weekday()]

        first_week_start = start - timedelta(days=start.weekday())
        search_week_start = range_start - timedelta(days=range_start.weekday())
        weeks_between = max(0, (search_week_start.date() - first_week_start.date()).days // 7)
        first_interval_week = first_week_start + timedelta(weeks=(weeks_between // interval) * interval)

        events: list[CalendarEvent] = []
        week_start = first_interval_week
        while week_start < range_end + timedelta(days=7):
            week_index = (week_start.date() - first_week_start.date()).days // 7
            if week_index >= 0 and week_index % interval == 0:
                for weekday in weekdays:
                    occurrence_start = (
                        week_start
                        + timedelta(days=weekday)
                    ).replace(hour=start.hour, minute=start.minute, second=start.second, microsecond=0)
                    occurrence_end = occurrence_start + duration
                    if occurrence_start < start:
                        continue
                    if until and occurrence_start > until:
                        continue
                    if occurrence_start < range_end and occurrence_end > range_start:
                        events.append(
                            CalendarEvent(
                                title=title,
                                calendar=calendar,
                                start=occurrence_start.isoformat(),
                                end=occurrence_end.isoformat(),
                                all_day=all_day,
                                notes=notes,
                            )
                        )
            week_start += timedelta(weeks=interval)

        return events

    def _parse_rrule_until(self, value: str | None) -> datetime | None:
        if not value:
            return None
        cleaned = value.rstrip("Z")
        try:
            if "T" in cleaned:
                return datetime.strptime(cleaned, "%Y%m%dT%H%M%S")
            return datetime.strptime(cleaned, "%Y%m%d")
        except ValueError:
            return None

    async def events_for_day(self, day: date) -> list[CalendarEvent]:
        start = datetime.combine(day, time.min)
        end = start + timedelta(days=1)
        return await self.events_between(start, end)

    async def events_for_today(self) -> list[CalendarEvent]:
        return await self.events_for_day(date.today())

    async def events_for_tomorrow(self) -> list[CalendarEvent]:
        return await self.events_for_day(date.today() + timedelta(days=1))

    async def events_for_week(self) -> list[CalendarEvent]:
        start = datetime.combine(date.today(), time.min)
        end = start + timedelta(days=7)
        return await self.events_between(start, end)


def parse_date(value: str, field_name: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise CalendarError(f"{field_name} must use YYYY-MM-DD format.") from exc


def _format_calendar_process_error(message: str) -> str:
    """Convert common macOS permission errors into actionable guidance."""
    normalized = message.lower()
    permission_markers = (
        "-1743",
        "not authorized",
        "not allowed",
        "not permitted",
        "operation not permitted",
        "not authorised",
    )

    if any(marker in normalized for marker in permission_markers):
        return (
            "macOS sta bloccando l'accesso ad Apple Calendar.\n\n"
            "Apri System Settings > Privacy & Security e controlla:\n"
            "- Automation: abilita Terminal/Python per controllare Calendar.\n"
            "- Calendars: abilita Terminal/Python se presente.\n\n"
            "Poi riavvia Jarvis con: ./jarvis restart\n\n"
            f"Dettaglio macOS: {message}"
        )

    return message


def _calendar_jxa_script() -> str:
    return r"""
function run(argv) {
  const start = new Date(argv[0]);
  const end = new Date(argv[1]);
  const app = Application("Calendar");
  const output = [];

  function valueOrNull(getter) {
    try {
      const value = getter();
      if (value === undefined || value === null) {
        return null;
      }
      return String(value);
    } catch (error) {
      return null;
    }
  }

  function dateIso(value) {
    if (!value) {
      return null;
    }
    return new Date(value).toISOString();
  }

  const calendars = app.calendars();
  calendars.forEach(function(calendar) {
    const calendarName = valueOrNull(function() { return calendar.name(); }) || "Unknown";
    const normalizedCalendarName = calendarName.toLowerCase();
    if (["birthdays", "birthdays calendar", "siri suggestions"].indexOf(normalizedCalendarName) !== -1) {
      return;
    }
    let events = [];

    try {
      events = calendar.events.whose({
        startDate: {_lessThan: end},
        endDate: {_greaterThan: start}
      })();
    } catch (error) {
      events = calendar.events().filter(function(event) {
        const eventStart = new Date(event.startDate());
        const eventEnd = new Date(event.endDate());
        return eventStart < end && eventEnd > start;
      });
    }

    events.forEach(function(event) {
      output.push({
        title: valueOrNull(function() { return event.summary(); }) || "Untitled",
        calendar: calendarName,
        start: dateIso(valueOrNull(function() { return event.startDate(); })),
        end: dateIso(valueOrNull(function() { return event.endDate(); })),
        all_day: Boolean(valueOrNull(function() { return event.alldayEvent(); }) === "true"),
        location: valueOrNull(function() { return event.location(); }),
        notes: valueOrNull(function() { return event.description(); })
      });
    });
  });

  output.sort(function(a, b) {
    return String(a.start).localeCompare(String(b.start));
  });

  return JSON.stringify(output);
}
"""


def _calendar_add_jxa_script() -> str:
    return r"""
function run(argv) {
  const title = argv[0];
  const start = new Date(argv[1]);
  const end = new Date(argv[2]);
  const requestedCalendar = String(argv[3] || "Home").toLowerCase();
  const notes = argv[4] || "";
  const app = Application("Calendar");

  function calendarName(calendar) {
    try {
      return String(calendar.name());
    } catch (error) {
      return "";
    }
  }

  const calendars = app.calendars();
  let target = null;

  calendars.forEach(function(calendar) {
    if (target) {
      return;
    }
    if (calendarName(calendar).toLowerCase() === requestedCalendar) {
      target = calendar;
    }
  });

  if (!target) {
    calendars.forEach(function(calendar) {
      if (target) {
        return;
      }
      if (calendarName(calendar).toLowerCase() === "home") {
        target = calendar;
      }
    });
  }

  if (!target && calendars.length > 0) {
    target = calendars[0];
  }

  if (!target) {
    throw new Error("No Apple Calendar calendar is available.");
  }

  const calendarTitle = calendarName(target) || requestedCalendar || "Unknown";
  const event = app.Event({
    summary: title,
    startDate: start,
    endDate: end,
    description: notes
  });
  target.events.push(event);

  return JSON.stringify({
    title: title,
    calendar: calendarTitle,
    start: start.toISOString(),
    end: end.toISOString()
  });
}
"""
