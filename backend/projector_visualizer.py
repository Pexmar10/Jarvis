"""
Projector Visualizer - Helper methods for creating 2D models and visualizations.
"""

import logging
from uuid import uuid4
from typing import List, Dict, Any
from projector_tool import VisualizationObject

logger = logging.getLogger(__name__)


class ProjectorVisualizer:
    """Helper class for creating 2D visualizations for the projector."""
    
    @staticmethod
    def create_circle(
        x: float,
        y: float,
        radius: float,
        color: str = "#FFFFFF",
        opacity: float = 1.0,
        properties: Dict[str, Any] = None
    ) -> VisualizationObject:
        """Create a circle visualization object."""
        if properties is None:
            properties = {}
        
        properties.setdefault("radius", radius)
        
        return VisualizationObject(
            id=str(uuid4()),
            type="circle",
            x=x,
            y=y,
            width=radius * 2,
            height=radius * 2,
            color=color,
            opacity=opacity,
            rotation=0,
            properties=properties
        )
    
    @staticmethod
    def create_rectangle(
        x: float,
        y: float,
        width: float,
        height: float,
        color: str = "#FFFFFF",
        opacity: float = 1.0,
        rotation: float = 0,
        properties: Dict[str, Any] = None
    ) -> VisualizationObject:
        """Create a rectangle visualization object."""
        if properties is None:
            properties = {}
        
        return VisualizationObject(
            id=str(uuid4()),
            type="rectangle",
            x=x,
            y=y,
            width=width,
            height=height,
            color=color,
            opacity=opacity,
            rotation=rotation,
            properties=properties
        )
    
    @staticmethod
    def create_triangle(
        x: float,
        y: float,
        size: float,
        color: str = "#FFFFFF",
        opacity: float = 1.0,
        rotation: float = 0,
        properties: Dict[str, Any] = None
    ) -> VisualizationObject:
        """Create a triangle visualization object."""
        if properties is None:
            properties = {}
        
        properties.setdefault("size", size)
        
        return VisualizationObject(
            id=str(uuid4()),
            type="triangle",
            x=x,
            y=y,
            width=size,
            height=size,
            color=color,
            opacity=opacity,
            rotation=rotation,
            properties=properties
        )
    
    @staticmethod
    def create_text(
        x: float,
        y: float,
        text: str,
        color: str = "#FFFFFF",
        font_size: int = 24,
        opacity: float = 1.0,
        properties: Dict[str, Any] = None
    ) -> VisualizationObject:
        """Create a text visualization object."""
        if properties is None:
            properties = {}
        
        properties.setdefault("text", text)
        properties.setdefault("font_size", font_size)
        properties.setdefault("font_family", "Arial")
        
        # Estimate width based on text length
        estimated_width = len(text) * (font_size * 0.6 / 100)
        
        return VisualizationObject(
            id=str(uuid4()),
            type="text",
            x=x,
            y=y,
            width=estimated_width,
            height=font_size / 100,  # Convert to percentage
            color=color,
            opacity=opacity,
            rotation=0,
            properties=properties
        )
    
    @staticmethod
    def create_grid(
        start_x: float,
        start_y: float,
        cells_x: int,
        cells_y: int,
        cell_width: float,
        cell_height: float,
        color: str = "#FFFFFF",
        opacity: float = 0.5,
        properties: Dict[str, Any] = None
    ) -> List[VisualizationObject]:
        """Create a grid of cells."""
        if properties is None:
            properties = {}
        
        objects = []
        
        for y in range(cells_y):
            for x in range(cells_x):
                cell_x = start_x + (x * cell_width)
                cell_y = start_y + (y * cell_height)
                
                cell = VisualizationObject(
                    id=f"grid_cell_{x}_{y}_{uuid4()}",
                    type="rectangle",
                    x=cell_x,
                    y=cell_y,
                    width=cell_width,
                    height=cell_height,
                    color=color,
                    opacity=opacity,
                    rotation=0,
                    properties={**properties, "grid_x": x, "grid_y": y}
                )
                objects.append(cell)
        
        return objects
    
    @staticmethod
    def create_arrow(
        from_x: float,
        from_y: float,
        to_x: float,
        to_y: float,
        color: str = "#FFFFFF",
        opacity: float = 1.0,
        properties: Dict[str, Any] = None
    ) -> VisualizationObject:
        """Create an arrow pointing from one location to another."""
        if properties is None:
            properties = {}
        
        # Calculate arrow angle
        import math
        dx = to_x - from_x
        dy = to_y - from_y
        angle = math.degrees(math.atan2(dy, dx))
        
        # Calculate arrow length
        length = math.sqrt(dx**2 + dy**2)
        
        properties.setdefault("from", (from_x, from_y))
        properties.setdefault("to", (to_x, to_y))
        
        return VisualizationObject(
            id=str(uuid4()),
            type="arrow",
            x=from_x,
            y=from_y,
            width=length,
            height=2,
            color=color,
            opacity=opacity,
            rotation=angle,
            properties=properties
        )
    
    @staticmethod
    def create_math_equation(
        x: float,
        y: float,
        equation: str,
        color: str = "#FFFFFF",
        font_size: int = 32,
        opacity: float = 1.0
    ) -> VisualizationObject:
        """Create a mathematical equation visualization."""
        return ProjectorVisualizer.create_text(
            x=x,
            y=y,
            text=f"∑ {equation}",
            color=color,
            font_size=font_size,
            opacity=opacity,
            properties={"type": "equation"}
        )
    
    @staticmethod
    def create_diagram(
        x: float,
        y: float,
        diagram_type: str,
        data: Dict[str, Any],
        color: str = "#FFFFFF",
        opacity: float = 1.0
    ) -> List[VisualizationObject]:
        """
        Create a complex diagram from data.
        Supported types: "flow_chart", "mind_map", "venn", "bar_chart"
        """
        objects = []
        
        if diagram_type == "mind_map":
            # Simple mind map visualization
            center_obj = ProjectorVisualizer.create_circle(
                x=x, y=y, radius=5, color=color, opacity=opacity
            )
            objects.append(center_obj)
            
            # Add branches
            branches = data.get("branches", [])
            num_branches = len(branches)
            
            for i, branch in enumerate(branches):
                angle = (360 / num_branches) * i
                import math
                rad = math.radians(angle)
                
                branch_x = x + (25 * math.cos(rad))
                branch_y = y + (25 * math.sin(rad))
                
                # Add branch line
                arrow = ProjectorVisualizer.create_arrow(
                    x, y, branch_x, branch_y, color=color, opacity=opacity
                )
                objects.append(arrow)
                
                # Add branch node
                branch_obj = ProjectorVisualizer.create_circle(
                    x=branch_x, y=branch_y, radius=3, color=color, opacity=opacity
                )
                objects.append(branch_obj)
                
                # Add label
                if isinstance(branch, str):
                    label = ProjectorVisualizer.create_text(
                        x=branch_x, y=branch_y + 5, text=branch,
                        color=color, font_size=16, opacity=opacity
                    )
                    objects.append(label)
        
        elif diagram_type == "venn":
            # Venn diagram (2-3 circles)
            circles = data.get("circles", [])
            colors = data.get("colors", ["#FF0000", "#00FF00", "#0000FF"])
            
            for i, circle in enumerate(circles):
                venn_circle = ProjectorVisualizer.create_circle(
                    x=circle.get("x", x),
                    y=circle.get("y", y),
                    radius=circle.get("radius", 10),
                    color=colors[i % len(colors)],
                    opacity=0.3
                )
                objects.append(venn_circle)
        
        return objects


def parse_voice_command_to_visualization(command: str) -> List[VisualizationObject]:
    """
    Parse a voice command and generate visualization objects.
    Example: "zeige einen roten kreis" -> creates a red circle
    """
    objects = []
    command_lower = command.lower()
    
    # Simple pattern matching for common shapes
    if "kreis" in command_lower or "circle" in command_lower:
        color = extract_color(command)
        obj = ProjectorVisualizer.create_circle(
            x=50, y=50, radius=10, color=color, opacity=1.0
        )
        objects.append(obj)
    
    elif "rechteck" in command_lower or "quadrat" in command_lower:
        color = extract_color(command)
        obj = ProjectorVisualizer.create_rectangle(
            x=40, y=40, width=20, height=20, color=color, opacity=1.0
        )
        objects.append(obj)
    
    elif "dreieck" in command_lower or "triangle" in command_lower:
        color = extract_color(command)
        obj = ProjectorVisualizer.create_triangle(
            x=50, y=50, size=15, color=color, opacity=1.0
        )
        objects.append(obj)
    
    elif "text" in command_lower or "schreib" in command_lower:
        # Extract text to display
        text = command.replace("schreib", "").replace("text", "").strip()
        obj = ProjectorVisualizer.create_text(
            x=50, y=50, text=text if text else "Jarvis", font_size=32, opacity=1.0
        )
        objects.append(obj)
    
    elif "grid" in command_lower or "gitter" in command_lower:
        # Create a 5x5 grid
        grid_objects = ProjectorVisualizer.create_grid(
            start_x=10, start_y=10, cells_x=5, cells_y=5,
            cell_width=15, cell_height=15, color="#00FF00", opacity=0.5
        )
        objects.extend(grid_objects)
    
    return objects


def extract_color(text: str) -> str:
    """Extract color from text command."""
    color_map = {
        "rot": "#FF0000",
        "grün": "#00FF00",
        "blau": "#0000FF",
        "gelb": "#FFFF00",
        "cyan": "#00FFFF",
        "magenta": "#FF00FF",
        "weiß": "#FFFFFF",
        "schwarz": "#000000",
        "orange": "#FFA500",
        "violett": "#800080",
    }
    
    text_lower = text.lower()
    for color_name, color_hex in color_map.items():
        if color_name in text_lower:
            return color_hex
    
    return "#FFFFFF"  # Default to white
