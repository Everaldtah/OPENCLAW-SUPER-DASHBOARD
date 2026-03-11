# Agent Control Dashboard (ACD)

Real-time monitoring dashboard for OpenClaw AI agent "Kael".

## 🎯 Purpose

This dashboard provides complete transparency into Kael's internal state:
- **Current Activity**: What I'm working on right now
- **Thought Process**: See my reasoning in real-time
- **Tool Usage**: Monitor every tool I call
- **Memory Access**: Track file reads/writes
- **Resource Usage**: CPU, RAM, VRAM monitoring
- **Control Panel**: Pause, resume, or adjust my behavior

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Kael (OpenClaw Agent)                    │
│                      ↓ Telemetry Module                     │
└─────────────────────────┬───────────────────────────────────┘
                          │ WebSocket
┌─────────────────────────▼───────────────────────────────────┐
│              Agent Control Dashboard Server                 │
│                      ↓ WebSocket                            │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                 Dashboard Web Interface                     │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│  │  Avatar  │ │  State   │ │  Tasks   │ │  Memory  │       │
│  │  Panel   │ │  Panel   │ │  Graph   │ │  Panel   │       │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘       │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### 1. Start Backend

```bash
cd backend
pip install -r requirements.txt
python main.py
```

Server starts on `ws://localhost:8765`

### 2. Integrate with Kael

Add to OpenClaw session:
```python
from agent_sdk.telemetry import init_telemetry

telemetry = init_telemetry(
    session_id="your-session-id",
    dashboard_url="ws://localhost:8765",
    agent_name="Kael"
)
await telemetry.connect()
```

### 3. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`

## 📊 Features

### Real-Time Monitoring
- ✅ Live state visualization
- ✅ Tool execution tracking
- ✅ Memory access logging
- ✅ Resource monitoring
- ✅ Alert system

### Control Panel
- ⏸️ Pause/Resume agent
- 🛑 Cancel operations
- 🧠 Adjust reasoning depth
- 🛠️ Toggle tools
- 🚨 Emergency stop

### Visual States

| State | Description | Visual |
|-------|-------------|--------|
| IDLE | Waiting for input | Calm blue pulse |
| THINKING | Processing | Animated neural network |
| REASONING | Deep analysis | Orbiting nodes |
| TOOL_EXEC | Running tools | Tool icons active |
| ERROR | Something wrong | Red alert |

## 📁 Project Structure

```
agent-control-dashboard/
├── backend/              # FastAPI WebSocket server
│   ├── main.py
│   └── requirements.txt
├── frontend/             # React dashboard
│   ├── src/
│   ├── package.json
│   └── index.html
├── agent-sdk/            # Telemetry module
│   └── telemetry.py
└── docs/                 # Documentation
    ├── api-spec.md
    └── integration-guide.md
```

## 📖 Documentation

- [API Specification](docs/api-spec.md) - WebSocket protocol & REST API
- [Integration Guide](docs/integration-guide.md) - How to integrate with Kael

## ⚡ WebSocket Protocol

### Agent → Dashboard
```json
{
  "type": "state_snapshot",
  "state": "thinking",
  "current_task": "Analyzing request...",
  "active_tool_calls": [...],
  "resources": {"cpu_percent": 15.2, ...}
}
```

### Dashboard → Agent
```json
{
  "command": "PAUSE",
  "args": {"session_id": "..."}
}
```

## 🔒 Security

- Local-only by default
- WebSocket authentication ready
- Sensitive data masking
- No data persistence (memory-only)

## 🛠️ Development

### Backend
```bash
cd backend
python main.py --reload
```

### Frontend
```bash
cd frontend
npm run dev
```

## 📝 License

MIT License - See [LICENSE](LICENSE)

---

**Built for monitoring Kael 🜲**
