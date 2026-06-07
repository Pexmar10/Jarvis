"""
Projector Integration Examples
Demonstrating various use cases for the Jarvis Projector System.
"""

import asyncio
from datetime import datetime
from projector_tool import ProjectorTool, TeacherScreenMessage
from projector_visualizer import ProjectorVisualizer

# Initialize projector
projector = ProjectorTool()


async def example_1_classroom_lesson():
    """
    Example 1: Interactive classroom lesson with coordinate system
    """
    print("📚 Example 1: Interactive Classroom Lesson")
    
    # Turn on projector
    result = await projector.turn_on()
    print(f"  ✓ Projector turned on: {result.get('status')}")
    
    # Set to teacher mode
    await projector.set_mode("teacher")
    
    # Create a coordinate grid
    grid = ProjectorVisualizer.create_grid(
        start_x=15,
        start_y=15,
        cells_x=10,
        cells_y=10,
        cell_width=7,
        cell_height=7,
        color="#00FF00",
        opacity=0.4
    )
    
    for cell in grid:
        await projector.add_visualization_object(cell)
    
    print(f"  ✓ Created {len(grid)} grid cells")
    
    # Add lesson header
    title_msg = TeacherScreenMessage(
        id="lesson_title",
        text="📐 Mathematik: Koordinatensystem",
        timestamp=datetime.now(),
        type="status",
        priority=10
    )
    await projector.add_teacher_message(title_msg)
    
    # Add task
    task_msg = TeacherScreenMessage(
        id="task_1",
        text="🎯 Aufgabe: Markiert den Punkt P(5,5)",
        timestamp=datetime.now(),
        type="command",
        priority=5
    )
    await projector.add_teacher_message(task_msg)


async def example_2_data_visualization():
    """
    Example 2: Creating data visualizations and diagrams
    """
    print("\n📊 Example 2: Data Visualization")
    
    # Create a mind map
    mind_map = ProjectorVisualizer.create_diagram(
        x=50,
        y=50,
        diagram_type="mind_map",
        data={
            "branches": [
                "Python",
                "JavaScript",
                "Go",
                "Rust",
                "C++"
            ]
        },
        color="#00FFFF",
        opacity=0.8
    )
    
    for obj in mind_map:
        await projector.add_visualization_object(obj)
    
    print(f"  ✓ Created mind map with {len(mind_map)} elements")
    
    # Add visualization message
    vis_msg = TeacherScreenMessage(
        id="visualization",
        text="📊 Programmiersprachen - Mind Map",
        timestamp=datetime.now(),
        type="status",
        priority=8
    )
    await projector.add_teacher_message(vis_msg)


async def example_3_presentation_mode():
    """
    Example 3: Presentation mode with screen mirroring
    """
    print("\n🎬 Example 3: Presentation Mode")
    
    # Set to screen mirror mode
    await projector.set_mode("screen_mirror")
    
    # Adjust settings for presentation
    await projector.set_brightness(85)
    await projector.set_contrast(65)
    
    print("  ✓ Switched to presentation mode")
    print("  ✓ Brightness: 85%")
    print("  ✓ Contrast: 65%")


async def example_4_interactive_shapes():
    """
    Example 4: Creating various interactive shapes
    """
    print("\n🎨 Example 4: Interactive Shapes")
    
    # Clear previous visualizations
    await projector.clear_visualization()
    
    # Create various shapes
    shapes = [
        ProjectorVisualizer.create_circle(10, 20, 8, "#FF0000", 0.8),
        ProjectorVisualizer.create_rectangle(40, 20, 15, 12, "#00FF00", 0.8),
        ProjectorVisualizer.create_triangle(70, 20, 15, "#0000FF", 0.8),
        ProjectorVisualizer.create_text(50, 70, "Formen", "#FFFF00", 32),
    ]
    
    for shape in shapes:
        await projector.add_visualization_object(shape)
    
    print(f"  ✓ Created {len(shapes)} shapes")
    
    # Add shapes message
    shapes_msg = TeacherScreenMessage(
        id="shapes",
        text="🎨 Verschiedene geometrische Formen",
        timestamp=datetime.now(),
        type="status",
        priority=7
    )
    await projector.add_teacher_message(shapes_msg)


async def example_5_teacher_communication():
    """
    Example 5: Teacher-student communication via teacher screen
    """
    print("\n💬 Example 5: Teacher Communication")
    
    messages = [
        ("Guten Morgen Schüler!", "status"),
        ("Heute lernen wir über Geometrie", "text"),
        ("Aufgabe 1: Zeichnet einen Kreis", "command"),
        ("Schöne Arbeit! 👏", "text"),
        ("Pause in 5 Minuten", "status"),
    ]
    
    for i, (text, msg_type) in enumerate(messages):
        msg = TeacherScreenMessage(
            id=f"teacher_msg_{i}",
            text=text,
            timestamp=datetime.now(),
            type=msg_type,
            priority=5 - i
        )
        await projector.add_teacher_message(msg)
        print(f"  ✓ Message: {text}")
    
    print(f"  ✓ Total messages: {len(projector.get_teacher_messages())}")


async def example_6_venn_diagram():
    """
    Example 6: Creating Venn diagrams for set theory
    """
    print("\n📐 Example 6: Venn Diagram")
    
    # Create a Venn diagram with 3 circles
    venn = ProjectorVisualizer.create_diagram(
        x=50,
        y=50,
        diagram_type="venn",
        data={
            "circles": [
                {"x": 35, "y": 45, "radius": 15},
                {"x": 50, "y": 45, "radius": 15},
                {"x": 42.5, "y": 60, "radius": 15},
            ]
        },
        color="#FFFFFF",
        opacity=0.6
    )
    
    # Clear and add venn diagram
    await projector.clear_visualization()
    for obj in venn:
        await projector.add_visualization_object(obj)
    
    print(f"  ✓ Created Venn diagram with {len(venn)} circles")


async def example_7_system_status():
    """
    Example 7: Checking and displaying system status
    """
    print("\n⚙️ Example 7: System Status")
    
    state = projector.get_state()
    
    print(f"  • Power: {'ON' if state.get('is_powered') else 'OFF'}")
    print(f"  • Connected: {state.get('is_connected')}")
    print(f"  • Mode: {state.get('mode')}")
    print(f"  • Brightness: {state.get('config', {}).get('brightness')}%")
    print(f"  • Contrast: {state.get('config', {}).get('contrast')}%")
    print(f"  • Objects: {state.get('object_count')}")
    print(f"  • Messages: {state.get('message_count')}")


async def main():
    """Run all examples"""
    print("=" * 60)
    print("Jarvis Projector System - Integration Examples")
    print("=" * 60)
    
    try:
        # Run examples
        await example_1_classroom_lesson()
        await asyncio.sleep(1)
        
        await example_2_data_visualization()
        await asyncio.sleep(1)
        
        await example_3_presentation_mode()
        await asyncio.sleep(1)
        
        await example_4_interactive_shapes()
        await asyncio.sleep(1)
        
        await example_5_teacher_communication()
        await asyncio.sleep(1)
        
        await example_6_venn_diagram()
        await asyncio.sleep(1)
        
        await example_7_system_status()
        
        # Turn off
        await projector.turn_off()
        print("\n✓ Projector turned off")
        
        print("\n" + "=" * 60)
        print("All examples completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
