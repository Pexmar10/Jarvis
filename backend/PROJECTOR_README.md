# Jarvis Projector System 🎬

## Overview

The Jarvis Projector System enables you to:
- **Control a projector** via voice commands and text messages
- **Display 2D models and visualizations** on your wall/table
- **Show a teacher screen** with your commands and system messages
- **Create interactive presentations** and diagrams

## Hardware Setup

1. Connect your projector to your computer's HDMI/DisplayPort
2. Configure the projector as an extended display in your system settings
3. The projector screen will be accessible at: `http://localhost:8000/projector-screen`

### Optional: Dedicated Projector Display
- Open the projector screen URL on the display connected to your projector
- It will display full-screen with visualization canvas and teacher panel

## Usage

### Voice Commands

#### Turn On/Off
```
"Mach den Projektor an"          → Turns on projector
"Mach den Projektor aus"         → Turns off projector
"Projektor an"                   → Shortcut to turn on
"Projektor aus"                  → Shortcut to turn off
```

#### Modes
```
"Lehrer Modus"                   → Activate teacher screen mode
"Mirror Modus"                   → Mirror your screen
"Bildschirm spiegeln"            → Mirror mode (German)
```

#### Visualizations
```
"Zeige einen roten Kreis"        → Display a red circle
"Zeige einen blauen Kreis"       → Display a blue circle
"Zeige ein grünes Rechteck"      → Display a green rectangle
"Zeige ein Dreieck"              → Display a triangle
"Zeige ein Gitter"               → Display a 5x5 grid
```

#### Control
```
"Löschen"                        → Clear all visualizations
"Helligkeit 50"                  → Set brightness to 50%
"Kontrast 75"                    → Set contrast to 75%
"Status"                         → Show projector status
```

#### Teacher Messages
```
"Sage: Willkommen zur Lektion"  → Display message on teacher screen
"Sag Aufgabe 1"                 → Add task to teacher screen
```

### Web Interface

#### Projector Screen Display
Navigate to: `http://localhost:8000/projector-screen`

**Features:**
- Live visualization canvas (left 75% of screen)
- Real-time 2D model rendering
- Teacher screen panel (right 25% of screen)
- Status information display
- Control buttons: Clear, Toggle Teacher Screen, Fullscreen

#### Projector Control Panel
Built-in controls for:
- Clearing visualizations
- Toggling teacher screen visibility
- Entering fullscreen mode
- Status indicators

### Telegram Bot

Send commands directly to your Telegram bot:

```
/projector_on          → Turn on projector
/projector_off         → Turn off projector
/projector_status      → Get current status
```

Or just send text messages:
```
"mach den projektor an"
"zeige einen roten kreis"
"lehrer modus"
```

## API Endpoints

### Projector Control
```
POST   /api/projector/turn-on              → Power on
POST   /api/projector/turn-off             → Power off
POST   /api/projector/set-mode             → Set mode (teacher/screen_mirror/presentation)
POST   /api/projector/set-brightness       → Set brightness 0-100
POST   /api/projector/set-contrast         → Set contrast 0-100
```

### Visualization
```
GET    /api/projector/visualization        → Get current objects
POST   /api/projector/add-object           → Add visualization object
POST   /api/projector/clear-visualization  → Clear all objects
```

### Teacher Screen
```
GET    /api/projector/teacher-messages     → Get messages
```

### Status
```
GET    /api/projector/state                → Get full projector state
GET    /projector-screen                   → Display projector screen
```

## Creating Visualizations Programmatically

### Using Python (Backend)

```python
from projector_tool import ProjectorTool, VisualizationObject
from projector_visualizer import ProjectorVisualizer
import asyncio

projector = ProjectorTool()

# Create a red circle
circle = ProjectorVisualizer.create_circle(
    x=50, y=50, radius=10, color="#FF0000", opacity=1.0
)
await projector.add_visualization_object(circle)

# Create a grid
grid = ProjectorVisualizer.create_grid(
    start_x=10, start_y=10, cells_x=5, cells_y=5,
    cell_width=15, cell_height=15, color="#00FF00", opacity=0.5
)
for obj in grid:
    await projector.add_visualization_object(obj)

# Create a mind map
mind_map = ProjectorVisualizer.create_diagram(
    x=50, y=50,
    diagram_type="mind_map",
    data={"branches": ["Concept 1", "Concept 2", "Concept 3"]},
    color="#0000FF"
)
for obj in mind_map:
    await projector.add_visualization_object(obj)
```

### Using Web API

```javascript
// Add a red rectangle
fetch('/api/projector/add-object', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        id: 'rect_1',
        type: 'rectangle',
        x: 30, y: 30,
        width: 40, height: 20,
        color: '#FF0000',
        opacity: 1.0,
        rotation: 0,
        properties: {}
    })
});

// Clear visualization
fetch('/api/projector/clear-visualization', {
    method: 'POST'
});

// Get current state
fetch('/api/projector/state')
    .then(r => r.json())
    .then(state => console.log(state));
```

## Supported Shapes

### Basic Shapes
- **Circle**: `create_circle(x, y, radius, color, opacity)`
- **Rectangle**: `create_rectangle(x, y, width, height, color, opacity, rotation)`
- **Triangle**: `create_triangle(x, y, size, color, opacity, rotation)`
- **Text**: `create_text(x, y, text, color, font_size, opacity)`
- **Arrow**: `create_arrow(from_x, from_y, to_x, to_y, color, opacity)`

### Complex Diagrams
- **Grid**: `create_grid(start_x, start_y, cells_x, cells_y, cell_width, cell_height)`
- **Mind Map**: `create_diagram(..., diagram_type="mind_map", data={...})`
- **Venn Diagram**: `create_diagram(..., diagram_type="venn", data={...})`
- **Mathematical Equations**: `create_math_equation(x, y, equation, color, font_size)`

## Teacher Screen Features

The teacher screen automatically displays:
- **Status messages**: Projector state changes
- **Command log**: What was just executed
- **Custom messages**: Anything you want to display
- **Timestamps**: When each action occurred
- **Priority system**: Important messages stay visible longer

### Message Types
- `status` - System status updates (green)
- `text` - Custom text messages (blue)
- `command` - Executed commands (yellow)
- `error` - Errors or warnings (red)

## Color Reference

Supported colors by name:
- `rot` → #FF0000 (Red)
- `grün` → #00FF00 (Green)
- `blau` → #0000FF (Blue)
- `gelb` → #FFFF00 (Yellow)
- `cyan` → #00FFFF (Cyan)
- `magenta` → #FF00FF (Magenta)
- `weiß` → #FFFFFF (White)
- `schwarz` → #000000 (Black)
- `orange` → #FFA500 (Orange)
- `violett` → #800080 (Violet)

## Configuration

Edit `backend/config.py` to customize:

```python
# Projector settings
PROJECTOR_AUTO_ON = True           # Auto-power projector on first command
PROJECTOR_DEFAULT_BRIGHTNESS = 100 # Default brightness 0-100
PROJECTOR_DEFAULT_CONTRAST = 50    # Default contrast 0-100
PROJECTOR_TIMEOUT_SECONDS = 300    # Auto-shutdown timeout
```

## File Structure

```
backend/
├── projector_tool.py              # Core projector management
├── projector_visualizer.py        # Visualization helper library
├── projector_commands.py           # Voice command parser
├── static/
│   └── projector-screen.html       # Display interface
└── web_interface.py               # API endpoints (updated)
```

## Troubleshooting

### Projector Not Connecting
- Check your projector is powered on and connected
- Verify it's accessible on your network (if network-enabled)
- Check projector logs in `/data/logs/`

### Visualizations Not Showing
- Ensure projector is in `screen_mirror` or `teacher` mode
- Check browser console for JavaScript errors
- Verify `/api/projector/state` returns `is_powered: true`

### Teacher Screen Not Updating
- Refresh the browser page
- Check that `/api/projector/teacher-messages` endpoint is accessible
- Verify projector tool is initialized

### Commands Not Recognized
- Make sure spelling matches exactly (case-insensitive)
- Check logs for what text was received: `/data/logs/`
- Test with web API first to isolate issue

## Examples

### Example 1: Interactive Math Lesson
```
"Mach den Projektor an"           # Turn on
"Lehrer Modus"                     # Switch to teacher mode
"Zeige ein Gitter"                 # Show grid for coordinate system
"Sage: Aufgabe 1 - Finde den Punkt (3,5)"  # Display task
```

### Example 2: Presentation Mode
```
"Mach den Projektor an"
"Mirror Modus"                     # Mirror your screen
"Helligkeit 80"                    # Dim for presentation
"Kontrast 75"                      # Improve contrast
```

### Example 3: Data Visualization
```
# Create a mind map visualization
curl -X POST http://localhost:8000/api/projector/turn-on
curl -X POST http://localhost:8000/api/projector/set-mode -d '{"mode":"teacher"}'
```

## Advanced Features

### Custom Visualization Handler
Add your own visualization logic:

```python
# Add to projector_visualizer.py
@staticmethod
def create_custom_diagram(x, y, data):
    # Your custom visualization logic
    pass
```

### Integration with Other Tools
The projector tool integrates with:
- **Calendar**: Display events on projector
- **Home Automation**: Control projector with home scenes
- **Browser**: Open web content on projector display
- **Custom Scripts**: Any tool can add to visualization

## Performance Notes

- Keep visualization objects under 1000 for smooth rendering
- Teacher screen supports up to 50 messages in view
- Projector updates render at ~60 FPS on modern systems
- Network latency may affect responsiveness

## Safety & Privacy

- Projector commands require authentication (Telegram user ID)
- All commands are logged to `/data/logs/audit_log.json`
- Teacher screen messages are stored temporarily
- No data is sent to external services

## Support

For issues or feature requests:
1. Check logs: `/data/logs/`
2. Review this documentation
3. Test with the web API directly
4. Enable debug logging in config.py

---

**Happy projecting! 🎬✨**
