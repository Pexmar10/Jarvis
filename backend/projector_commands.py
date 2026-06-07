"""
Projector Voice Command Handler
Handles German voice commands for projector control.
"""

import logging
from typing import Optional, Dict, Any
from datetime import datetime
from projector_tool import ProjectorTool, TeacherScreenMessage
from projector_visualizer import (
    ProjectorVisualizer,
    parse_voice_command_to_visualization,
)

logger = logging.getLogger(__name__)


class ProjectorCommandHandler:
    """Handler for projector-related voice commands."""

    def __init__(self, projector_tool: ProjectorTool):
        """Initialize the command handler."""
        self.projector = projector_tool

    async def handle_command(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Handle a voice command for the projector.
        Returns None if command is not a projector command,
        otherwise returns the result.
        """
        text_lower = text.lower().strip()

        # Turn on projector
        if any(
            cmd in text_lower
            for cmd in [
                "mach den projektor an",
                "projektor an",
                "projector on",
                "turn on projector",
                "starte projektor",
                "projector starten",
            ]
        ):
            return await self.projector.turn_on()

        # Turn off projector
        elif any(
            cmd in text_lower
            for cmd in [
                "mach den projektor aus",
                "projektor aus",
                "projector off",
                "turn off projector",
                "stoppe projektor",
                "projector stoppen",
            ]
        ):
            return await self.projector.turn_off()

        # Switch to teacher mode
        elif any(
            cmd in text_lower
            for cmd in [
                "lehrer modus",
                "teacher mode",
                "lehrerscreen",
                "teacher screen",
                "lehrer an",
            ]
        ):
            result = await self.projector.set_mode("teacher")
            if result.get("status") == "success":
                msg = TeacherScreenMessage(
                    id="cmd_teacher_mode",
                    text="🎓 Lehrer Modus aktiviert",
                    timestamp=datetime.now(),
                    type="status",
                    priority=5,
                )
                await self.projector.add_teacher_message(msg)
            return result

        # Switch to mirror mode
        elif any(
            cmd in text_lower
            for cmd in [
                "mirror modus",
                "bildschirm spiegeln",
                "screen mirror",
                "mirror mode",
                "spiegeln",
            ]
        ):
            return await self.projector.set_mode("screen_mirror")

        # Clear visualization
        elif any(
            cmd in text_lower
            for cmd in [
                "löschen",
                "clear",
                "clear all",
                "everything löschen",
                "alles löschen",
            ]
        ):
            return await self.projector.clear_visualization()

        # Generate visualization from description
        elif any(
            keyword in text_lower
            for keyword in ["zeige", "show", "anzeigen", "visualisiere"]
        ):
            # Extract the description and create visualization
            objects = parse_voice_command_to_visualization(text)
            if objects:
                for obj in objects:
                    await self.projector.add_visualization_object(obj)

                # Log to teacher screen
                msg = TeacherScreenMessage(
                    id="cmd_visualization",
                    text=f"📊 Visualisierung: {text}",
                    timestamp=datetime.now(),
                    type="command",
                    priority=3,
                )
                await self.projector.add_teacher_message(msg)

                return {
                    "status": "success",
                    "message": f"Visualisierung erstellt: {text}",
                    "objects_created": len(objects),
                }

        # Brightness adjustment
        elif "helligkeit" in text_lower or "brightness" in text_lower:
            # Extract brightness level
            brightness = self._extract_percentage(text)
            if brightness is not None:
                return await self.projector.set_brightness(brightness)

        # Contrast adjustment
        elif "kontrast" in text_lower or "contrast" in text_lower:
            # Extract contrast level
            contrast = self._extract_percentage(text)
            if contrast is not None:
                return await self.projector.set_contrast(contrast)

        # Status check
        elif any(
            cmd in text_lower for cmd in ["status", "state", "wie geht es", "info"]
        ):
            state = self.projector.get_state()
            mode = state.get("mode", "unknown")
            power = "An" if state.get("is_powered") else "Aus"
            objects = state.get("object_count", 0)

            message_text = (
                f"📡 Projektor Status:\n"
                f"Power: {power}\n"
                f"Mode: {mode}\n"
                f"Objects: {objects}"
            )

            msg = TeacherScreenMessage(
                id="cmd_status",
                text=message_text,
                timestamp=datetime.now(),
                type="status",
                priority=8,
            )
            await self.projector.add_teacher_message(msg)

            return {
                "status": "success",
                "message": message_text,
                "state": state,
            }

        # Add text to teacher screen
        elif any(keyword in text_lower for keyword in ["sage", "sag", "say", "tell"]):
            # Extract the message
            for keyword in ["sage", "sag", "say", "tell"]:
                if keyword in text_lower:
                    message_text = text.split(keyword, 1)[-1].strip()
                    if message_text:
                        msg = TeacherScreenMessage(
                            id=f"cmd_say_{datetime.now().timestamp()}",
                            text=message_text,
                            timestamp=datetime.now(),
                            type="text",
                            priority=2,
                        )
                        await self.projector.add_teacher_message(msg)

                        return {
                            "status": "success",
                            "message": f"Nachricht angezeigt: {message_text}",
                        }

        # Not a projector command
        return None

    def _extract_percentage(self, text: str) -> Optional[int]:
        """Extract a percentage value from text."""
        import re

        # Look for patterns like "50%", "fifty percent", "50 prozent"
        patterns = [
            r"(\d+)\s*%",
            r"(\d+)\s*(?:percent|prozent)",
            r"(?:null|zero|0)",
            r"(?:hundert|hundred|100)",
        ]

        text_lower = text.lower()

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                if "null" in pattern or "zero" in pattern or "0" in pattern:
                    return 0
                elif "hundert" in pattern or "hundred" in pattern or "100" in pattern:
                    return 100
                else:
                    return int(match.group(1))

        # Try word numbers
        word_numbers = {
            "null": 0,
            "eins": 1,
            "zwei": 2,
            "drei": 3,
            "vier": 4,
            "fünf": 5,
            "sechs": 6,
            "sieben": 7,
            "acht": 8,
            "neun": 9,
            "zehn": 10,
            "zwanzig": 20,
            "dreißig": 30,
            "vierzig": 40,
            "fünfzig": 50,
            "sechzig": 60,
            "siebzig": 70,
            "achtzig": 80,
            "neunzig": 90,
            "hundert": 100,
        }

        for word, value in word_numbers.items():
            if word in text_lower:
                return value

        return None

    async def is_projector_command(self, text: str) -> bool:
        """Check if text is a projector command."""
        projector_keywords = [
            "projektor",
            "projector",
            "lehrer",
            "teacher",
            "zeige",
            "show",
            "anzeigen",
            "helligkeit",
            "brightness",
            "kontrast",
            "contrast",
            "visualisiere",
            "display",
            "screen",
            "bildschirm",
        ]

        text_lower = text.lower()
        return any(keyword in text_lower for keyword in projector_keywords)
