# Agent Control Dashboard (ACD) - Personal Edition

A real-time monitoring dashboard specifically designed for the OpenClaw agent "Kael".

## Purpose

This dashboard provides complete observability into the OpenClaw agent's internal state, allowing the user (Everald) to:
- Monitor Kael's thought process in real-time
- See what tools I'm using
- Track my memory access patterns
- View my decision pipeline
- Control my behavior (pause, adjust depth, etc.)

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    OpenClaw Agent (Kael)                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Session    │  │   Memory     │  │   Tools      │      │
│  │   Runtime    │  │   System     │  │   Engine     │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
│         │                 │                 │               │
│  ┌──────▼─────────────────▼─────────────────▼──────┐       │
│  │         Agent Telemetry Module (ATM)            │       │
│  │  - Hooks into session events                    │       │
│  │  - Captures tool calls                          │       │
│  │  - Tracks reasoning states                      │       │
│  │  - Exports via WebSocket                        │       │
│  └──────┬──────────────────────────────────────────┘       │
└─────────┼───────────────────────────────────────────────────┘
          │ WebSocket
          ▼
┌─────────────────────────────────────────────────────────────┐
│              Agent Control Dashboard (ACD)                  │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│  │  Avatar  │ │  State   │ │  Tasks   │ │  Memory  │       │
│  │  Panel   │ │  Panel   │ │  Graph   │ │  Panel   │       │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘       │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│  │  Logs    │ │ Resources│ │  Alerts  │ │ Controls │       │
│  │  Stream  │ │  Monitor │ │  Panel   │ │  Panel   │       │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘       │
└─────────────────────────────────────────────────────────────┘
```

## Components

### 1. Agent Telemetry Module (ATM)
- Injected into OpenClaw session runtime
- Captures all events: tool calls, memory reads, reasoning steps
- Maintains connection to dashboard via WebSocket
- Respects control signals from dashboard

### 2. Dashboard Backend (FastAPI)
- WebSocket server for real-time streaming
- REST API for historical data
- Serves frontend assets

### 3. Dashboard Frontend (React)
- Real-time visualization
- Cyberpunk aesthetic matching Kael's personality
- Control interface for operator commands

## States to Monitor

| State | Description | Visual |
|-------|-------------|--------|
| IDLE | Waiting for user input | Calm blue pulse |
| THINKING | Processing request | Animated neural network |
| REASONING | Deep analysis mode | Orbiting data nodes |
| TOOL_EXEC | Running tools | Tool icons activating |
| MEMORY_ACCESS | Reading/writing files | Memory crystal glowing |
| WAITING | Awaiting external response | Paused amber glow |
| ERROR | Something went wrong | Red alert state |

## Real-time Events Streamed

- Session start/end
- Tool call start/complete/error
- Memory file reads/writes
- Reasoning phase changes
- Token usage updates
- Sub-agent spawn/kill
- Error conditions
- User messages received
- Response generation

## Control Signals

The dashboard can send commands to Kael:
- PAUSE - Stop processing current task
- RESUME - Continue processing
- CANCEL - Abort current operation
- ADJUST_DEPTH - Change reasoning depth (low/medium/high)
- TOGGLE_TOOL - Enable/disable specific tools
- CLEAR_MEMORY - Reset working context
- EMERGENCY_STOP - Immediate halt

## File Structure

```
agent-control-dashboard/
├── backend/               # FastAPI WebSocket server
│   ├── main.py
│   ├── websocket.py
│   └── models.py
├── frontend/              # React dashboard
│   ├── src/
│   │   ├── components/    # UI components
│   │   ├── hooks/         # Custom React hooks
│   │   ├── context/       # State management
│   │   └── styles/        # Cyberpunk theme
│   └── public/
├── agent-sdk/             # Telemetry hooks for Kael
│   ├── telemetry.py       # Core telemetry module
│   ├── hooks.py           # OpenClaw integration
│   └── websocket_client.py
└── docs/                  # Documentation
    ├── architecture.md
    ├── api-spec.md
    └── integration-guide.md
```

## Integration with OpenClaw

The telemetry module will be loaded at session start and hook into:
- Tool execution pipeline
- Session message handlers
- File operations
- Sub-agent management
- Reasoning toggles

## Getting Started

1. Install the agent SDK into Kael's workspace
2. Start the backend server
3. Launch the dashboard
4. Observe real-time telemetry

## Security Note

This dashboard operates with full visibility into the agent's internal state. It should only be accessible to the authorized operator (Everald).
