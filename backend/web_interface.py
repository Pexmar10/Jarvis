"""
Web Interface for Jarvis
Local browser-based UI served by FastAPI
"""

import logging
import ssl
import time
import urllib.parse
import urllib.request
from datetime import datetime, time as datetime_time, timedelta
from pathlib import Path
import certifi
from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from calendar_tool import CalendarError, parse_date
from config import Config
from projector_tool import ProjectorTool, VisualizationObject, TeacherScreenMessage
from projector_visualizer import ProjectorVisualizer, parse_voice_command_to_visualization
from datetime import datetime

logger = logging.getLogger(__name__)


class SearchRequest(BaseModel):
    query: str


class UrlRequest(BaseModel):
    url: str


class CodexRequest(BaseModel):
    prompt: str


class CalendarAddRequest(BaseModel):
    title: str
    start: str
    end: str
    calendar: str = "Home"
    notes: str = ""


class FrontendEvent(BaseModel):
    event: str
    detail: str = ""


class JarvisWebServer:
    """Web server for Jarvis frontend."""

    def __init__(self, port: int = 8000):
        self.port = port
        self.app = FastAPI(title="Jarvis Web Interface")
        self.start_time = time.time()
        self.browser_tool = None
        self.chat_handler = None
        self.codex_handler = None
        self.calendar_tool = None
        self.projector_tool = ProjectorTool()
        self._setup_routes()

    def _setup_routes(self):
        """Setup FastAPI routes."""

        # Serve static files
        static_path = Path(__file__).parent / "static"
        self.app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

        # Root route
        @self.app.get("/")
        async def root():
            return FileResponse(
                str(static_path / "index.html"),
                headers={
                    "Cache-Control": "no-store, max-age=0",
                    "Pragma": "no-cache",
                },
            )

        # API Routes
        @self.app.post("/api/search")
        async def api_search(request: SearchRequest):
            """Compatibility endpoint: route old search calls to chat."""
            try:
                if not self.chat_handler:
                    return {
                        "status": "error",
                        "message": "Chat handler not available",
                    }

                result = await self.chat_handler(request.query)
                logger.info(f"Legacy search routed to chat: {request.query[:50]}")

                return {
                    "status": "opened",
                    "message": result,
                    "result": result,
                }
            except Exception as e:
                logger.error(f"Chat error from legacy search endpoint: {e}")
                return {"status": "error", "message": str(e)}

        @self.app.post("/api/chat")
        async def api_chat(request: CodexRequest):
            """Handle chat requests from the local web UI."""
            try:
                if not self.chat_handler:
                    return {
                        "status": "error",
                        "error": "Chat handler not available",
                    }

                result = await self.chat_handler(request.prompt)
                logger.info(f"Chat executed: {request.prompt[:50]}")

                return {"status": "success", "result": result}
            except Exception as e:
                logger.error(f"Chat error: {e}")
                return {"status": "error", "error": str(e)}

        @self.app.post("/api/browser/open-url")
        async def api_browser_open_url(request: UrlRequest):
            """Open a website in the default browser."""
            try:
                if not self.browser_tool:
                    return {
                        "status": "error",
                        "error": "Browser tool not available",
                    }

                url = request.url.strip()
                if not url:
                    return {"status": "error", "error": "URL is required"}

                result = self.browser_tool.open_url(url)
                logger.info("Browser opened URL from web UI: %s", url[:120])
                return {"status": "success", "result": result, "url": url}
            except Exception as e:
                logger.error(f"Browser open URL error: {e}")
                return {"status": "error", "error": str(e)}

        @self.app.post("/api/codex")
        async def api_codex(request: CodexRequest):
            """Handle Codex requests."""
            try:
                if not self.codex_handler:
                    return {
                        "status": "error",
                        "error": "Codex handler not available",
                    }

                result = await self.codex_handler(request.prompt)
                logger.info(f"Codex executed: {request.prompt[:50]}")

                return {"status": "success", "result": result}
            except Exception as e:
                logger.error(f"Codex error: {e}")
                return {"status": "error", "error": str(e)}

        @self.app.post("/api/frontend-event")
        async def api_frontend_event(request: FrontendEvent):
            """Log frontend events for local voice/debug diagnostics."""
            logger.info(
                "Frontend event: %s%s",
                request.event,
                f" | {request.detail[:200]}" if request.detail else "",
            )
            return {"status": "ok"}

        @self.app.get("/api/status")
        async def api_status():
            """Get system status."""
            uptime_seconds = int(time.time() - self.start_time)
            uptime_str = f"{uptime_seconds // 60}m {uptime_seconds % 60}s"

            return {
                "backend": "🟢 Running",
                "telegram": "🟢 Connected",
                "workspace": str(Config.JARVIS_WORKSPACE),
                "uptime": uptime_str,
            }

        @self.app.get("/api/calendar/today")
        async def api_calendar_today():
            """Get today's Apple Calendar events."""
            return await self._calendar_response("today")

        @self.app.get("/api/calendar/tomorrow")
        async def api_calendar_tomorrow():
            """Get tomorrow's Apple Calendar events."""
            return await self._calendar_response("tomorrow")

        @self.app.get("/api/calendar/week")
        async def api_calendar_week():
            """Get Apple Calendar events for the next 7 days."""
            return await self._calendar_response("week")

        @self.app.get("/api/calendar/events")
        async def api_calendar_events(
            start: str = Query(..., description="Start date/time in YYYY-MM-DD or ISO datetime format"),
            end: str = Query(..., description="End date/time in YYYY-MM-DD or ISO datetime format, exclusive"),
        ):
            """Get Apple Calendar events between two dates."""
            try:
                if not self.calendar_tool:
                    return {"status": "error", "error": "Calendar tool not available"}

                start_dt = self._parse_calendar_boundary(start, "start")
                end_dt = self._parse_calendar_boundary(end, "end")
                if end_dt <= start_dt:
                    return {"status": "error", "error": "Calendar end time must be after start time."}

                events = await self.calendar_tool.events_between(start_dt, end_dt)
                return {
                    "status": "success",
                    "range": {
                        "start": start_dt.isoformat(),
                        "end": end_dt.isoformat(),
                    },
                    "events": [event.to_dict() for event in events],
                }
            except CalendarError as e:
                logger.error(f"Calendar error: {e}")
                return {"status": "error", "error": str(e)}

        @self.app.post("/api/calendar/add-event")
        async def api_calendar_add_event(request: CalendarAddRequest):
            """Create a new Apple Calendar event."""
            try:
                if not self.calendar_tool:
                    return {"status": "error", "error": "Calendar tool not available"}

                start_dt = self._parse_calendar_boundary(request.start, "start")
                end_dt = self._parse_calendar_boundary(request.end, "end")
                result = await self.calendar_tool.add_event(
                    title=request.title,
                    start=start_dt,
                    end=end_dt,
                    calendar_name=request.calendar,
                    notes=request.notes,
                )
                logger.info(
                    "Calendar event created: %s | %s - %s | %s",
                    request.title[:80],
                    start_dt.isoformat(),
                    end_dt.isoformat(),
                    request.calendar,
                )
                return {"status": "success", "event": result.to_dict()}
            except CalendarError as e:
                logger.error(f"Calendar add error: {e}")
                return {"status": "error", "error": str(e)}

        # Projector Screen Route
        @self.app.get("/projector-screen")
        async def projector_screen():
            """Serve the projector screen display."""
            return FileResponse(
                str(static_path / "index.html"),
                headers={
                    "Cache-Control": "no-store, max-age=0",
                    "Pragma": "no-cache",
                },
            )

        # Projector API Routes
        @self.app.post("/api/projector/turn-on")
        async def projector_turn_on():
            """Turn on the projector."""
            result = await self.projector_tool.turn_on()
            return result

        @self.app.post("/api/projector/turn-off")
        async def projector_turn_off():
            """Turn off the projector."""
            result = await self.projector_tool.turn_off()
            return result

        @self.app.get("/api/projector/state")
        async def projector_state():
            """Get current projector state."""
            return self.projector_tool.get_state()

        @self.app.get("/api/projector/search-3d")
        async def projector_search_3d(
            query: str = Query(..., min_length=1, max_length=120),
        ):
            """Search public Sketchfab 3D models for projector embedding."""
            try:
                ssl_context = ssl.create_default_context(cafile=certifi.where())

                import json
                results = []
                seen_uids = set()
                used_queries = []

                for search_query in self._projector_3d_queries(query):
                    params = urllib.parse.urlencode({
                        "type": "models",
                        "q": search_query,
                        "sort_by": "-relevance",
                        "count": 12,
                    })
                    url = f"https://api.sketchfab.com/v3/search?{params}"
                    request = urllib.request.Request(
                        url,
                        headers={
                            "Accept": "application/json",
                            "User-Agent": "JarvisProjector/1.0",
                        },
                    )

                    with urllib.request.urlopen(request, timeout=8, context=ssl_context) as response:
                        data = response.read().decode("utf-8")

                    payload = json.loads(data)
                    used_queries.append(search_query)

                    for item in payload.get("results", []):
                        uid = item.get("uid")
                        if not uid or uid in seen_uids:
                            continue

                        thumbnails = item.get("thumbnails", {}).get("images", [])
                        thumbnail = ""
                        if thumbnails:
                            thumbnail = sorted(
                                thumbnails,
                                key=lambda image: image.get("width", 0),
                            )[-1].get("url", "")

                        seen_uids.add(uid)
                        results.append({
                            "uid": uid,
                            "name": item.get("name") or "3D model",
                            "author": (item.get("user") or {}).get("displayName", ""),
                            "thumbnail": thumbnail,
                            "embedUrl": item.get("embedUrl") or f"https://sketchfab.com/models/{uid}/embed",
                            "viewerUrl": item.get("viewerUrl") or f"https://sketchfab.com/3d-models/{uid}",
                        })

                    if results:
                        break

                logger.info(
                    "Projector 3D search: %s -> %s (%s results)",
                    query[:80],
                    " | ".join(used_queries)[:180],
                    len(results),
                )
                return {
                    "status": "success",
                    "query": query,
                    "searchQuery": " | ".join(used_queries),
                    "source": "Sketchfab",
                    "results": results,
                }
            except Exception as e:
                logger.error("Projector 3D search error: %s", e)
                return {"status": "error", "error": str(e), "results": []}

        @self.app.get("/api/projector/visualization")
        async def projector_visualization():
            """Get current visualization objects."""
            return self.projector_tool.get_visualization()

        @self.app.post("/api/projector/set-mode")
        async def projector_set_mode(mode: str):
            """Set projector mode (off, screen_mirror, teacher, presentation)."""
            result = await self.projector_tool.set_mode(mode)
            return result

        @self.app.post("/api/projector/add-object")
        async def projector_add_object(request: dict):
            """Add a visualization object."""
            try:
                obj = VisualizationObject(**request)
                result = await self.projector_tool.add_visualization_object(obj)
                return result
            except Exception as e:
                logger.error(f"Error adding visualization object: {e}")
                return {"status": "error", "message": str(e)}

        @self.app.post("/api/projector/clear-visualization")
        async def projector_clear_visualization():
            """Clear all visualization objects."""
            result = await self.projector_tool.clear_visualization()
            return result

        @self.app.get("/api/projector/teacher-messages")
        async def projector_teacher_messages():
            """Get teacher screen messages."""
            return self.projector_tool.get_teacher_messages()

        @self.app.post("/api/projector/set-brightness")
        async def projector_set_brightness(level: int):
            """Set projector brightness (0-100)."""
            result = await self.projector_tool.set_brightness(level)
            return result

        @self.app.post("/api/projector/set-contrast")
        async def projector_set_contrast(level: int):
            """Set projector contrast (0-100)."""
            result = await self.projector_tool.set_contrast(level)
            return result

        @self.app.post("/api/projector/update-object-position")
        async def projector_update_object_position(request: dict):
            """Update the position of a visualization object."""
            try:
                obj_id = request.get("id")
                x = request.get("x")
                y = request.get("y")

                if not obj_id or x is None or y is None:
                    return {
                        "status": "error",
                        "message": "Missing required fields: id, x, y"
                    }

                # Find and update the object
                if obj_id in self.projector_tool.visualization_objects:
                    obj = self.projector_tool.visualization_objects[obj_id]
                    obj.x = max(0, min(100, x))  # Constrain to 0-100
                    obj.y = max(0, min(100, y))  # Constrain to 0-100
                    self.projector_tool._notify_visualization_changed()

                    logger.info(f"Updated object position: {obj_id} to ({x}, {y})")
                    return {
                        "status": "success",
                        "message": f"Object moved",
                        "object": obj.to_dict()
                    }
                else:
                    return {
                        "status": "error",
                        "message": f"Object not found: {obj_id}"
                    }
            except Exception as e:
                logger.error(f"Error updating object position: {e}")
                return {
                    "status": "error",
                    "message": str(e)
                }

        @self.app.post("/api/projector/add-teacher-message")
        async def projector_add_teacher_message(request: dict):
            """Add a message to the teacher screen via web interface."""
            try:
                text = request.get("text", "").strip()
                msg_type = request.get("type", "text")

                if not text:
                    return {
                        "status": "error",
                        "message": "Message text is required"
                    }

                message = TeacherScreenMessage(
                    id=f"web_{datetime.now().timestamp()}",
                    text=text,
                    timestamp=datetime.now(),
                    type=msg_type,
                    priority=3
                )

                result = await self.projector_tool.add_teacher_message(message)
                logger.info(f"Teacher message added via web: {text[:50]}")
                return result

            except Exception as e:
                logger.error(f"Error adding teacher message: {e}")
                return {
                    "status": "error",
                    "message": str(e)
                }

    def set_browser_tool(self, browser_tool):
        """Set the browser tool instance."""
        self.browser_tool = browser_tool

    def set_projector_tool(self, projector_tool):
        """Set the projector tool instance."""
        self.projector_tool = projector_tool

    def _projector_3d_queries(self, query: str) -> list[str]:
        """Build several Sketchfab searches, from exact to translated fallbacks."""
        normalized = query.lower()
        searches = [query.strip()]
        compact = normalized.replace(" ", "")
        if "a380" in compact:
            searches.extend(["A380", "Airbus A380", "A380 airliner", "airbus a380 aircraft"])

        translations = {
            "flugzeug": "airplane aircraft plane",
            "auto": "car vehicle",
            "wagen": "car vehicle",
            "schiff": "ship boat",
            "boot": "boat ship",
            "haus": "house building",
            "gebaeude": "building architecture",
            "gebäude": "building architecture",
            "baum": "tree plant",
            "fisch": "fish",
        }
        for term, translated in translations.items():
            if term in normalized:
                searches.append(f"{query} {translated}")
                searches.append(translated)

        searches.append(f"{query} 3d model")

        unique_searches = []
        seen = set()
        for search in searches:
            cleaned = " ".join(search.split())
            key = cleaned.lower()
            if cleaned and key not in seen:
                seen.add(key)
                unique_searches.append(cleaned)
        return unique_searches[:6]

    def set_chat_handler(self, handler):
        """Set the async chat handler."""
        self.chat_handler = handler

    def set_codex_handler(self, handler):
        """Set the async codex handler."""
        self.codex_handler = handler

    def set_calendar_tool(self, calendar_tool):
        """Set the calendar tool instance."""
        self.calendar_tool = calendar_tool

    def get_app(self):
        """Get the FastAPI app."""
        return self.app

    def get_url(self) -> str:
        """Get the server URL."""
        return f"http://localhost:{self.port}"

    def _parse_calendar_boundary(self, value: str, field_name: str) -> datetime:
        cleaned = value.strip()
        try:
            if "T" in cleaned:
                return datetime.fromisoformat(cleaned)
            return datetime.combine(parse_date(cleaned, field_name), datetime_time.min)
        except ValueError as exc:
            raise CalendarError(f"{field_name} must use YYYY-MM-DD or ISO datetime format.") from exc

    async def _calendar_response(self, period: str):
        try:
            if not self.calendar_tool:
                return {"status": "error", "error": "Calendar tool not available"}

            if period == "today":
                events = await self.calendar_tool.events_for_today()
                start = datetime.combine(datetime.now().date(), datetime_time.min)
                end = start + timedelta(days=1)
            elif period == "tomorrow":
                start = datetime.combine(
                    datetime.now().date(),
                    datetime_time.min,
                ) + timedelta(days=1)
                end = start + timedelta(days=1)
                events = await self.calendar_tool.events_for_tomorrow()
            elif period == "week":
                start = datetime.combine(datetime.now().date(), datetime_time.min)
                end = start + timedelta(days=7)
                events = await self.calendar_tool.events_for_week()
            else:
                return {"status": "error", "error": f"Unknown calendar period: {period}"}

            return {
                "status": "success",
                "range": {
                    "start": start.isoformat(),
                    "end": end.isoformat(),
                },
                "events": [event.to_dict() for event in events],
            }
        except CalendarError as e:
            logger.error(f"Calendar error: {e}")
            return {"status": "error", "error": str(e)}
