# System Architecture & Data Flow

## 🏗️ Overall Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     USER INTERACTION LAYER                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │ Telegram Bot │  │  Web Browser │  │  Projector Display   │  │
│  │  (Messages)  │  │  (HTTP REST) │  │  (projector-screen)  │  │
│  └──────┬───────┘  └──────┬───────┘  └──────────┬───────────┘  │
│         │                 │                     │               │
│         └─────────────────┼─────────────────────┘               │
│                           │                                      │
├───────────────────────────┼──────────────────────────────────────┤
│                    JARVIS CORE LAYER                             │
├───────────────────────────┼──────────────────────────────────────┤
│                           ▼                                      │
│                ┌──────────────────────┐                         │
│                │   JarvisCore Class   │                         │
│                │  - Message Handler   │                         │
│                │  - Authenticator     │                         │
│                │  - Audit Logger      │                         │
│                └──────────────────────┘                         │
│                           │                                      │
├───────────────────────────┼──────────────────────────────────────┤
│              COMMAND PROCESSING & ROUTING LAYER                 │
├───────────────────────────┼──────────────────────────────────────┤
│                           ▼                                      │
│          ┌────────────────────────────────────┐                │
│          │ ProjectorCommandHandler            │                │
│          │ - Parse German voice commands      │                │
│          │ - Route to appropriate handler     │                │
│          │ - Extract parameters (color, etc) │                │
│          └────────────┬───────────────────────┘                │
│                       │                                         │
├───────────────────────┼─────────────────────────────────────────┤
│          PROJECTOR MANAGEMENT & STATE LAYER                     │
├───────────────────────┼─────────────────────────────────────────┤
│                       ▼                                         │
│          ┌────────────────────────────────┐                    │
│          │    ProjectorTool               │                    │
│          │  - State Management            │                    │
│          │  - Power control               │                    │
│          │  - Mode switching              │                    │
│          │  - Visualization objects       │                    │
│          │  - Teacher messages            │                    │
│          │  - Settings (brightness, etc)  │                    │
│          └────────┬───────────────────────┘                    │
│                   │                                             │
├───────────────────┼─────────────────────────────────────────────┤
│        VISUALIZATION & DIAGRAM CREATION LAYER                   │
├───────────────────┼─────────────────────────────────────────────┤
│                   ▼                                             │
│      ┌─────────────────────────────┐                          │
│      │  ProjectorVisualizer        │                          │
│      │  - create_circle()          │                          │
│      │  - create_rectangle()       │                          │
│      │  - create_triangle()        │                          │
│      │  - create_grid()            │                          │
│      │  - create_diagram()         │                          │
│      │  - create_arrow()           │                          │
│      │  - parse_voice_commands()   │                          │
│      └─────────────────────────────┘                          │
│                   │                                             │
├───────────────────┼─────────────────────────────────────────────┤
│              WEB SERVER & API LAYER (FastAPI)                   │
├───────────────────┼─────────────────────────────────────────────┤
│                   ▼                                             │
│      ┌──────────────────────────────────┐                     │
│      │  JarvisWebServer                 │                     │
│      │  - /api/projector/turn-on        │                     │
│      │  - /api/projector/turn-off       │                     │
│      │  - /api/projector/state          │                     │
│      │  - /api/projector/visualization  │                     │
│      │  - /api/projector/add-object     │                     │
│      │  - /api/projector/set-mode       │                     │
│      │  - /api/projector/teacher-msgs   │                     │
│      │  - /projector-screen (HTML)      │                     │
│      └──────────────────────────────────┘                     │
│                   │                                             │
├───────────────────┼─────────────────────────────────────────────┤
│            PRESENTATION & RENDERING LAYER                       │
├───────────────────┼─────────────────────────────────────────────┤
│                   ▼                                             │
│      ┌──────────────────────────────────────┐                │
│      │  projector-screen.html               │                │
│      │  - SVG Canvas Rendering              │                │
│      │  - Real-time visualization update    │                │
│      │  - Teacher screen panel              │                │
│      │  - Status indicators                 │                │
│      │  - Control buttons                   │                │
│      └──────────────────────────────────────┘                │
│                   │                                             │
│                   └──────────────────────┐                     │
│                                          ▼                     │
│                    ┌──────────────────────────────┐            │
│                    │  Browser Display             │            │
│                    │  (Projector Connected)       │            │
│                    └──────────────────────────────┘            │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## 📊 Data Flow Diagrams

### 1. Voice Command Flow
```
User Message (Telegram)
         │
         ▼
    JarvisCore.handle_message()
         │
         ├─ Is it authorized? → YES
         │
         ├─ Is it a projector command? → YES
         │
         ▼
ProjectorCommandHandler.handle_command()
         │
         ├─ Parse command text
         ├─ Extract parameters (color, percentage, etc)
         │
         ▼
ProjectorTool.[action]()
    (turn_on, set_mode, add_visualization_object, etc)
         │
         ├─ Update internal state
         ├─ Notify all listeners
         │
         ▼
Web API updated
         │
         ▼
Browser fetches new state
         │
         ▼
Visualization renders
         │
         ▼
Projector Display Updated
```

### 2. Visualization Creation Flow
```
Voice Command: "Zeige einen roten Kreis"
         │
         ▼
ProjectorCommandHandler.parse_command()
         │
         └─ Extract: shape="kreis", color="rot"
         │
         ▼
ProjectorVisualizer.parse_voice_command_to_visualization()
         │
         └─ Generate VisualizationObject(type="circle", color="#FF0000")
         │
         ▼
ProjectorTool.add_visualization_object()
         │
         ├─ Store in self.visualization_objects dict
         ├─ Notify visualization callbacks
         │
         ▼
Web API endpoint /api/projector/visualization
         │
         ▼
Browser polls and gets objects
         │
         ▼
JavaScript renders SVG elements
         │
         ▼
Projector Display shows circle
```

### 3. Teacher Screen Message Flow
```
Voice Command: "Sage: Guten Morgen"
         │
         ▼
ProjectorCommandHandler extracts message
         │
         ▼
Creates TeacherScreenMessage object
    - id: unique ID
    - text: "Guten Morgen"
    - timestamp: now
    - type: "text"
    - priority: 2
         │
         ▼
ProjectorTool.add_teacher_message()
         │
         ├─ Append to teacher_messages list
         ├─ Keep last 50 messages
         ├─ Notify message callbacks
         │
         ▼
Web API endpoint /api/projector/teacher-messages
         │
         ▼
Browser fetches updated messages
         │
         ▼
JavaScript renders message list
         │
         ▼
Teacher panel updates on projector display
```

## 🔄 Real-time Update Mechanism

```
Browser Polling Loop (every 500ms - 1000ms):

1. fetch('/api/projector/state')
   └─ Gets: {is_powered, is_connected, mode, brightness, contrast, etc}

2. fetch('/api/projector/visualization')
   └─ Gets: {objects: [{type, x, y, width, height, color, etc}]}

3. fetch('/api/projector/teacher-messages')
   └─ Gets: [{id, text, timestamp, type, priority}]

4. Update DOM with new data
   ├─ Update status indicators
   ├─ Re-render SVG canvas
   ├─ Re-render message list

5. Wait 500-1000ms and repeat
```

## 🔐 State Management

```
┌─────────────────────────────────────┐
│     ProjectorTool State              │
├─────────────────────────────────────┤
│                                      │
│  Atomic State:                       │
│  ├─ is_powered: bool                 │
│  ├─ is_connected: bool               │
│  ├─ mode: ProjectorMode enum         │
│  │                                    │
│  Collections:                        │
│  ├─ config: ProjectorConfig          │
│  │  ├─ brightness: 0-100             │
│  │  ├─ contrast: 0-100               │
│  │  ├─ auto_focus: bool              │
│  │  └─ mirror_screen: bool           │
│  │                                    │
│  ├─ visualization_objects: Dict      │
│  │  └─ {id: VisualizationObject}     │
│  │                                    │
│  ├─ teacher_messages: List           │
│  │  └─ [TeacherScreenMessage, ...]   │
│  │                                    │
│  ├─ _state_changed_callbacks: List   │
│  ├─ _visualization_callbacks: List   │
│  └─ _teacher_message_callbacks: List │
│                                      │
│  Thread Safety:                      │
│  └─ self._lock: RLock()              │
│                                      │
└─────────────────────────────────────┘
```

## 🎨 Object Model

```
VisualizationObject:
├─ id: str (UUID)
├─ type: str (circle, rectangle, triangle, text, arrow, custom)
├─ x: float (0-100, percentage)
├─ y: float (0-100, percentage)
├─ width: float (0-100, percentage)
├─ height: float (0-100, percentage)
├─ color: str (hex color)
├─ opacity: float (0-1)
├─ rotation: float (degrees)
└─ properties: Dict[str, Any]
    ├─ For text: {text, font_size, font_family}
    ├─ For circles: {radius}
    └─ Custom per type...

TeacherScreenMessage:
├─ id: str (unique)
├─ text: str (message content)
├─ timestamp: datetime
├─ duration_seconds: int | None (None = permanent)
├─ type: str (status, text, command, error)
├─ priority: int (higher = more important)
└─ color: str (hex color override)
```

## 🌊 Message Priority System

```
Priority Levels:

10 ──────────┬─────── CRITICAL
  (Startup)  │
             │
 8 ──────────┼─────── STATUS IMPORTANT
  (Status)   │
             │
 5 ──────────┼─────── NORMAL
  (Commands) │
             │
 2 ──────────┼─────── LOW
  (Messages) │
             │
 0 ──────────┴─────── INFO
  (Debug)

Higher priority messages:
- Stay visible longer
- Scroll to top
- Get highlighted
```

## 🔌 API Endpoint Hierarchy

```
/api/projector/
├─ Power Control
│  ├─ POST /turn-on
│  └─ POST /turn-off
├─ Mode Control
│  └─ POST /set-mode?mode={mode}
├─ Visualization
│  ├─ GET /visualization
│  ├─ POST /add-object
│  └─ POST /clear-visualization
├─ Settings
│  ├─ POST /set-brightness?level={0-100}
│  └─ POST /set-contrast?level={0-100}
├─ Status
│  └─ GET /state
└─ Teacher Screen
   └─ GET /teacher-messages

Additional:
└─ GET /projector-screen (HTML display)
```

## 🔄 Callback System

```
ProjectorTool manages 3 callback lists:

1. State Changed Callbacks
   Triggered: When power, mode, brightness, contrast change
   Notifies: All registered listeners
   Data: Complete state dict

2. Visualization Changed Callbacks
   Triggered: When objects added/removed/cleared
   Notifies: All registered listeners
   Data: Visualization objects dict

3. Teacher Message Callbacks
   Triggered: When new message added
   Notifies: All registered listeners
   Data: Individual TeacherScreenMessage

Web server registers callbacks on startup:
- Allows real-time updates
- Can integrate with WebSockets (future)
- Thread-safe notification system
```

## 📈 Performance Characteristics

```
Operation                    Time Complexity   Space Complexity
─────────────────────────────────────────────────────────────
Add visualization object     O(1)              O(1)
Remove visualization object  O(1)              O(1)
Clear all objects            O(n)              O(1)
Render visualization         O(n)              O(n)
Add teacher message          O(1)              O(1)
Get teacher messages         O(1)              O(m)
Update projector state       O(1)              O(1)

Where n = number of visualization objects
      m = number of teacher messages

Real-world:
- Max objects: 1000+ (smooth rendering)
- Max messages: 50 (stored in memory)
- Update latency: <100ms
- Browser update rate: ~60 FPS
```

---

This architecture supports:
✅ Real-time updates  
✅ Multi-threaded access  
✅ Scalable visualization  
✅ Future WebSocket integration  
✅ Easy feature extensions  
✅ Clean separation of concerns  
