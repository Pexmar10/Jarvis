# Jarvis Projector - Quick Start Guide

## 🚀 Getting Started

### 1. Access the Projector Screen
Open your browser and navigate to:
```
http://localhost:8000/projector-screen
```

The screen will display:
- **Left side (75%)**: Visualization canvas with 2D models
- **Right side (25%)**: Teacher screen with messages and status
- **Top-left**: System status and projector info
- **Bottom-right**: Control panel

### 2. Turn On the Projector

**Via Telegram:**
```
"mach den projektor an"
```

**Via Web API:**
```bash
curl -X POST http://localhost:8000/api/projector/turn-on
```

**Via Browser Console:**
```javascript
fetch('/api/projector/turn-on', {method: 'POST'})
```

### 3. Quick Commands

#### Display Shapes
```
"zeige einen roten kreis"       → Red circle
"zeige einen blauen kreis"      → Blue circle
"zeige ein grünes rechteck"     → Green rectangle
"zeige ein gelbes dreieck"      → Yellow triangle
"zeige ein gitter"               → 5x5 grid
```

#### Teacher Messages
```
"sage: Willkommen zur Lektion"
"sag: Nächste Aufgabe"
```

#### Control
```
"löschen"                        → Clear visualization
"lehrer modus"                   → Switch to teacher mode
"mirror modus"                   → Mirror your screen
"helligkeit 80"                  → Set brightness
"status"                         → Show status
```

### 4. Teacher Screen Usage

The teacher screen (right panel) automatically shows:
- ✅ Status updates (green) - when projector turns on/off
- 🎓 Commands (yellow) - what you just executed
- 💬 Custom messages (blue) - anything you say
- 🔴 Errors (red) - any issues

**Scroll** through messages to see history
**Click buttons** in the top-right to:
- **Teacher** - Toggle teacher screen visibility
- **Clear** - Remove all visualizations
- **Fullscreen** - Enter fullscreen mode

## 📊 Create a Visualization Lesson

### Example Scenario:
```
Step 1: "Mach den Projektor an"
        → Projector powers on

Step 2: "Lehrer Modus"
        → Switch to teacher display mode

Step 3: "Zeige ein Gitter"
        → Display coordinate grid on wall

Step 4: "Sage: Markiere den Punkt (3,5)"
        → Message appears on teacher screen

Step 5: "Sage: Gut gemacht!"
        → Positive feedback
```

## 🔧 Advanced: Python API

```python
from projector_tool import ProjectorTool, VisualizationObject
from projector_visualizer import ProjectorVisualizer
import asyncio

async def demo():
    projector = ProjectorTool()
    
    # Turn on
    await projector.turn_on()
    
    # Create circle
    circle = ProjectorVisualizer.create_circle(
        x=50, y=50, radius=15, color="#FF0000"
    )
    await projector.add_visualization_object(circle)
    
    # Add teacher message
    from projector_tool import TeacherScreenMessage
    from datetime import datetime
    
    msg = TeacherScreenMessage(
        id="demo_1",
        text="Meine erste Visualisierung!",
        timestamp=datetime.now(),
        type="status"
    )
    await projector.add_teacher_message(msg)

asyncio.run(demo())
```

## 🎨 Color Names

Use these color names in voice commands:
- rot, grün, blau, gelb, cyan, magenta, weiß, schwarz, orange, violett

Example:
```
"zeige einen magenta kreis"     → Magenta circle
"zeige ein orange rechteck"      → Orange rectangle
```

## 📱 From Telegram Bot

Simply send a message:
```
@YourJarvisBot: mach den projektor an
@YourJarvisBot: zeige einen roten kreis
@YourJarvisBot: sage: Guten Morgen Schüler!
```

Bot will respond with status:
```
✅ Projektor wurde eingeschaltet
✅ Visualisierung erstellt: ...
✅ Nachricht angezeigt: ...
```

## 🖥️ Window Setup (macOS)

1. **Primary Display**: Running Jarvis web interface
2. **Projector Display**: Open `http://localhost:8000/projector-screen`

Or use Mission Control to span window across displays.

## 🐛 Debugging

Check status via API:
```bash
curl http://localhost:8000/api/projector/state
```

Response:
```json
{
  "is_powered": true,
  "is_connected": true,
  "mode": "teacher",
  "config": {
    "brightness": 100,
    "contrast": 50
  },
  "object_count": 3,
  "message_count": 5
}
```

View teacher messages:
```bash
curl http://localhost:8000/api/projector/teacher-messages
```

## ⚡ Performance Tips

- **Keep objects under 1000** for smooth rendering
- **Use grid sparingly** (many small objects)
- **Clear visualizations** between lessons
- **Adjust brightness** for ambient light

## 🔐 Security

- All projector commands require authentication (Telegram user ID)
- Commands are logged to: `/data/logs/audit_log.json`
- Teacher screen messages are temporary
- No external data transmission

## 📚 Full Documentation

See `backend/PROJECTOR_README.md` for complete documentation including:
- All voice commands
- Complete API reference
- Shape creation library
- Advanced features
- Troubleshooting guide

---

**Ready to project! Let's light up that wall! 🎬✨**
