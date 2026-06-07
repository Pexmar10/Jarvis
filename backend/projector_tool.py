"""
Projector Tool for Jarvis
Manages projector connection, 2D model visualization, and teacher screen display.
"""

import logging
import threading
import json
from typing import Optional, Dict, List, Any, Callable
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from enum import Enum

logger = logging.getLogger(__name__)


class ProjectorMode(Enum):
    """Projector operating modes."""
    OFF = "off"
    SCREEN_MIRROR = "screen_mirror"
    TEACHER = "teacher"
    PRESENTATION = "presentation"


@dataclass
class ProjectorConfig:
    """Projector configuration."""
    enabled: bool = True
    brightness: int = 100  # 0-100
    contrast: int = 50  # 0-100
    auto_focus: bool = True
    mirror_screen: bool = True
    teacher_mode_active: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class VisualizationObject:
    """2D object for visualization."""
    id: str
    type: str  # "circle", "rectangle", "triangle", "text", "image", "custom"
    x: float  # position x (0-100 in percentage)
    y: float  # position y (0-100 in percentage)
    width: float  # 0-100
    height: float  # 0-100
    color: str  # hex color
    opacity: float  # 0-1
    rotation: float  # degrees
    properties: Dict[str, Any]  # type-specific properties
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class TeacherScreenMessage:
    """Message to display on teacher screen."""
    id: str
    text: str
    timestamp: datetime
    duration_seconds: Optional[int] = None  # None = permanent until cleared
    type: str = "text"  # "text", "command", "status"
    priority: int = 0  # Higher = more important
    color: str = "#FFFFFF"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data["timestamp"] = self.timestamp.isoformat()
        return data


class ProjectorTool:
    """Main Projector Tool Handler."""
    
    def __init__(self):
        """Initialize projector tool."""
        self.config = ProjectorConfig()
        self.mode = ProjectorMode.OFF
        self.is_connected = False
        self.is_powered = False
        
        # Visualization state
        self.visualization_objects: Dict[str, VisualizationObject] = {}
        self.teacher_messages: List[TeacherScreenMessage] = []
        
        # Callbacks for web interface
        self._state_changed_callbacks: List[Callable] = []
        self._visualization_changed_callbacks: List[Callable] = []
        self._teacher_message_callbacks: List[Callable] = []
        
        # Threading for state management
        self._lock = threading.RLock()
        
        logger.info("Projector Tool initialized")
    
    def register_state_changed_callback(self, callback: Callable):
        """Register callback for state changes."""
        with self._lock:
            self._state_changed_callbacks.append(callback)
    
    def register_visualization_changed_callback(self, callback: Callable):
        """Register callback for visualization changes."""
        with self._lock:
            self._visualization_changed_callbacks.append(callback)
    
    def register_teacher_message_callback(self, callback: Callable):
        """Register callback for teacher messages."""
        with self._lock:
            self._teacher_message_callbacks.append(callback)
    
    def _notify_state_changed(self):
        """Notify all state change listeners."""
        for callback in self._state_changed_callbacks:
            try:
                callback(self.get_state())
            except Exception as e:
                logger.error(f"Error in state changed callback: {e}")
    
    def _notify_visualization_changed(self):
        """Notify all visualization change listeners."""
        for callback in self._visualization_changed_callbacks:
            try:
                callback(self.get_visualization())
            except Exception as e:
                logger.error(f"Error in visualization changed callback: {e}")
    
    def _notify_teacher_message(self, message: TeacherScreenMessage):
        """Notify all teacher message listeners."""
        for callback in self._teacher_message_callbacks:
            try:
                callback(message.to_dict())
            except Exception as e:
                logger.error(f"Error in teacher message callback: {e}")
    
    async def turn_on(self) -> Dict[str, Any]:
        """Turn on projector."""
        with self._lock:
            try:
                # In production, this would communicate with actual projector hardware
                # For now, simulate the connection
                logger.info("Turning on projector...")
                self.is_powered = True
                self.is_connected = True
                self.mode = ProjectorMode.SCREEN_MIRROR
                self.config.mirror_screen = True
                
                self._notify_state_changed()
                
                message = TeacherScreenMessage(
                    id="startup",
                    text="📡 Projektor aktiviert",
                    timestamp=datetime.now(),
                    type="status",
                    priority=10
                )
                await self.add_teacher_message(message)
                
                return {
                    "status": "success",
                    "message": "Projektor wurde eingeschaltet",
                    "state": self.get_state()
                }
            except Exception as e:
                logger.error(f"Error turning on projector: {e}")
                return {
                    "status": "error",
                    "message": f"Fehler beim Einschalten: {str(e)}"
                }
    
    async def turn_off(self) -> Dict[str, Any]:
        """Turn off projector."""
        with self._lock:
            try:
                logger.info("Turning off projector...")
                self.is_powered = False
                self.mode = ProjectorMode.OFF
                self.visualization_objects.clear()
                self.teacher_messages.clear()
                
                self._notify_state_changed()
                
                return {
                    "status": "success",
                    "message": "Projektor wurde ausgeschaltet"
                }
            except Exception as e:
                logger.error(f"Error turning off projector: {e}")
                return {
                    "status": "error",
                    "message": f"Fehler beim Ausschalten: {str(e)}"
                }
    
    async def set_mode(self, mode: str) -> Dict[str, Any]:
        """Set projector mode."""
        with self._lock:
            try:
                if mode not in [m.value for m in ProjectorMode]:
                    return {
                        "status": "error",
                        "message": f"Ungültiger Modus: {mode}"
                    }
                
                self.mode = ProjectorMode(mode)
                
                if mode == ProjectorMode.TEACHER.value:
                    self.config.teacher_mode_active = True
                elif mode == ProjectorMode.SCREEN_MIRROR.value:
                    self.config.teacher_mode_active = False
                
                self._notify_state_changed()
                
                logger.info(f"Projector mode set to: {mode}")
                return {
                    "status": "success",
                    "message": f"Modus geändert zu: {mode}",
                    "state": self.get_state()
                }
            except Exception as e:
                logger.error(f"Error setting mode: {e}")
                return {
                    "status": "error",
                    "message": f"Fehler: {str(e)}"
                }
    
    async def add_visualization_object(self, obj: VisualizationObject) -> Dict[str, Any]:
        """Add a 2D visualization object."""
        with self._lock:
            try:
                self.visualization_objects[obj.id] = obj
                self._notify_visualization_changed()
                
                logger.info(f"Added visualization object: {obj.id}")
                return {
                    "status": "success",
                    "object_id": obj.id,
                    "visualization": self.get_visualization()
                }
            except Exception as e:
                logger.error(f"Error adding visualization object: {e}")
                return {
                    "status": "error",
                    "message": f"Fehler: {str(e)}"
                }
    
    async def remove_visualization_object(self, obj_id: str) -> Dict[str, Any]:
        """Remove a visualization object."""
        with self._lock:
            try:
                if obj_id in self.visualization_objects:
                    del self.visualization_objects[obj_id]
                    self._notify_visualization_changed()
                    
                    logger.info(f"Removed visualization object: {obj_id}")
                    return {
                        "status": "success",
                        "visualization": self.get_visualization()
                    }
                else:
                    return {
                        "status": "error",
                        "message": f"Objekt nicht gefunden: {obj_id}"
                    }
            except Exception as e:
                logger.error(f"Error removing visualization object: {e}")
                return {
                    "status": "error",
                    "message": f"Fehler: {str(e)}"
                }
    
    async def clear_visualization(self) -> Dict[str, Any]:
        """Clear all visualization objects."""
        with self._lock:
            try:
                self.visualization_objects.clear()
                self._notify_visualization_changed()
                
                logger.info("Visualization cleared")
                return {
                    "status": "success",
                    "message": "Visualisierung gelöscht"
                }
            except Exception as e:
                logger.error(f"Error clearing visualization: {e}")
                return {
                    "status": "error",
                    "message": f"Fehler: {str(e)}"
                }
    
    async def add_teacher_message(self, message: TeacherScreenMessage) -> Dict[str, Any]:
        """Add a message to the teacher screen."""
        with self._lock:
            try:
                self.teacher_messages.append(message)
                # Keep last 50 messages
                if len(self.teacher_messages) > 50:
                    self.teacher_messages = self.teacher_messages[-50:]
                
                self._notify_teacher_message(message)
                
                logger.info(f"Added teacher message: {message.text[:50]}")
                return {
                    "status": "success",
                    "message_id": message.id,
                    "messages": self.get_teacher_messages()
                }
            except Exception as e:
                logger.error(f"Error adding teacher message: {e}")
                return {
                    "status": "error",
                    "message": f"Fehler: {str(e)}"
                }
    
    async def set_brightness(self, level: int) -> Dict[str, Any]:
        """Set projector brightness."""
        with self._lock:
            try:
                if not 0 <= level <= 100:
                    return {
                        "status": "error",
                        "message": "Helligkeit muss zwischen 0 und 100 liegen"
                    }
                
                self.config.brightness = level
                self._notify_state_changed()
                
                logger.info(f"Brightness set to: {level}%")
                return {
                    "status": "success",
                    "brightness": level
                }
            except Exception as e:
                logger.error(f"Error setting brightness: {e}")
                return {
                    "status": "error",
                    "message": f"Fehler: {str(e)}"
                }
    
    async def set_contrast(self, level: int) -> Dict[str, Any]:
        """Set projector contrast."""
        with self._lock:
            try:
                if not 0 <= level <= 100:
                    return {
                        "status": "error",
                        "message": "Kontrast muss zwischen 0 und 100 liegen"
                    }
                
                self.config.contrast = level
                self._notify_state_changed()
                
                logger.info(f"Contrast set to: {level}%")
                return {
                    "status": "success",
                    "contrast": level
                }
            except Exception as e:
                logger.error(f"Error setting contrast: {e}")
                return {
                    "status": "error",
                    "message": f"Fehler: {str(e)}"
                }
    
    def get_state(self) -> Dict[str, Any]:
        """Get current projector state."""
        with self._lock:
            return {
                "is_powered": self.is_powered,
                "is_connected": self.is_connected,
                "mode": self.mode.value,
                "config": self.config.to_dict(),
                "object_count": len(self.visualization_objects),
                "message_count": len(self.teacher_messages)
            }
    
    def get_visualization(self) -> Dict[str, Any]:
        """Get current visualization state."""
        with self._lock:
            return {
                "objects": [obj.to_dict() for obj in self.visualization_objects.values()],
                "object_count": len(self.visualization_objects)
            }
    
    def get_teacher_messages(self) -> List[Dict[str, Any]]:
        """Get teacher screen messages."""
        with self._lock:
            return [msg.to_dict() for msg in self.teacher_messages]
