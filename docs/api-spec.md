# Agent Control Dashboard (ACD) - Technical Documentation

## WebSocket Protocol Specification

### Connection Endpoints

#### Agent Connection
```
WebSocket: ws://localhost:8765/ws/agent
```

**Handshake:**
1. Agent connects
2. Sends identification message within 10 seconds
3. Server accepts or rejects

**Identification Message:**
```json
{
  "type": "agent_connect",
  "agent_name": "Kael",
  "session_id": "telegram:5836707779:main",
  "timestamp": 1709912345.123
}
```

#### Dashboard Client Connection
```
WebSocket: ws://localhost:8765/ws/dashboard
```

**No handshake required** - client can immediately send commands.

---

## Message Types

### Agent → Server Messages

#### 1. State Snapshot (Full Update)
```json
{
  "type": "state_snapshot",
  "timestamp": 1709912345.123,
  "session_id": "telegram:5836707779:main",
  "state": "thinking",
  "current_task": "Analyzing user request...",
  "current_reasoning": {
    "phase": "analyzing",
    "description": "Breaking down complex query",
    "start_time": 1709912340.0,
    "duration": 5.123,
    "reasoning_depth": "high",
    "tokens_used": 450
  },
  "active_tool_calls": [
    {
      "tool_name": "read",
      "tool_args": {"file_path": "/root/.openclaw/workspace/README.md"},
      "start_time": 1709912343.0,
      "duration": 2.123,
      "status": "running"
    }
  ],
  "recent_memory_access": [...],
  "task_tree": {...},
  "resources": {
    "timestamp": 1709912345.123,
    "cpu_percent": 15.2,
    "memory_percent": 42.1,
    "memory_used_mb": 3400.5,
    "memory_total_mb": 8000.0
  },
  "logs": ["[10:59:01.123] State change: idle → thinking", ...],
  "alerts": []
}
```

#### 2. Event Messages (Incremental Updates)

**State Change:**
```json
{
  "timestamp": 1709912345.123,
  "event_type": "state_change",
  "state": "thinking",
  "data": {
    "from": "idle",
    "to": "thinking"
  },
  "session_id": "telegram:5836707779:main"
}
```

**Tool Start:**
```json
{
  "timestamp": 1709912345.123,
  "event_type": "tool_start",
  "state": "tool_executing",
  "data": {
    "call_id": "read_1709912345.123",
    "tool_name": "read",
    "tool_args": {"file_path": "/path/to/file.md"}
  },
  "session_id": "telegram:5836707779:main"
}
```

**Tool End:**
```json
{
  "timestamp": 1709912346.456,
  "event_type": "tool_end",
  "state": "tool_executing",
  "data": {
    "call_id": "read_1709912345.123",
    "status": "completed",
    "duration": 1.333,
    "result_preview": "File content preview...",
    "error": null
  },
  "session_id": "telegram:5836707779:main"
}
```

**Memory Access:**
```json
{
  "timestamp": 1709912345.123,
  "event_type": "memory_access",
  "state": "memory_access",
  "data": {
    "operation": "read",
    "file_path": "/root/.openclaw/workspace/README.md",
    "preview": "# Agent Control Dashboard..."
  },
  "session_id": "telegram:5836707779:main"
}
```

**Reasoning Start:**
```json
{
  "timestamp": 1709912345.123,
  "event_type": "reasoning_start",
  "state": "reasoning",
  "data": {
    "phase": "planning",
    "description": "Planning approach to problem"
  },
  "session_id": "telegram:5836707779:main"
}
```

**Error:**
```json
{
  "timestamp": 1709912345.123,
  "event_type": "error",
  "state": "error",
  "data": {
    "error": "Tool execution failed: File not found",
    "context": "read operation"
  },
  "session_id": "telegram:5836707779:main"
}
```

---

### Dashboard → Server Messages

**Subscribe to Agent:**
```json
{
  "command": "subscribe",
  "args": {
    "session_id": "telegram:5836707779:main"
  }
}
```

**Unsubscribe:**
```json
{
  "command": "unsubscribe",
  "args": {
    "session_id": "telegram:5836707779:main"
  }
}
```

**Control Commands:**
```json
// Pause agent
{
  "command": "PAUSE",
  "args": {
    "session_id": "telegram:5836707779:main"
  }
}

// Resume agent
{
  "command": "RESUME",
  "args": {
    "session_id": "telegram:5836707779:main"
  }
}

// Cancel current task
{
  "command": "CANCEL",
  "args": {
    "session_id": "telegram:5836707779:main"
  }
}

// Adjust reasoning depth
{
  "command": "ADJUST_DEPTH",
  "args": {
    "session_id": "telegram:5836707779:main",
    "depth": "high"  // low, medium, high
  }
}

// Toggle tool
{
  "command": "TOGGLE_TOOL",
  "args": {
    "session_id": "telegram:5836707779:main",
    "tool": "exec"
  }
}

// Clear memory
{
  "command": "CLEAR_MEMORY",
  "args": {
    "session_id": "telegram:5836707779:main"
  }
}

// Emergency stop
{
  "command": "EMERGENCY_STOP",
  "args": {
    "session_id": "telegram:5836707779:main"
  }
}
```

---

### Server → Dashboard Messages

**Agent List:**
```json
{
  "type": "agent_list",
  "data": [
    {
      "session_id": "telegram:5836707779:main",
      "agent_name": "Kael",
      "connected_at": 1709912300.0,
      "connected_since": 45.123,
      "last_ping": 1709912345.0,
      "state": "thinking"
    }
  ]
}
```

**Agent Update (Forwarded from agent):**
```json
{
  "type": "agent_update",
  "session_id": "telegram:5836707779:main",
  "agent_name": "Kael",
  "message": {
    "type": "state_snapshot",
    "data": {...}
  }
}
```

**Agent Connected/Disconnected:**
```json
{
  "type": "agent_connected",
  "data": {
    "session_id": "telegram:5836707779:main",
    "agent_name": "Kael",
    ...
  }
}

{
  "type": "agent_disconnected",
  "data": {
    "session_id": "telegram:5836707779:main"
  }
}
```

---

## Agent States

| State | Description | Visual Indicator |
|-------|-------------|------------------|
| `idle` | Waiting for user input | Calm blue pulse |
| `thinking` | Processing request | Animated neural network |
| `reasoning` | Deep analysis mode | Orbiting data nodes |
| `tool_executing` | Running tools | Tool icons activating |
| `memory_access` | Reading/writing files | Memory crystal glowing |
| `waiting` | Awaiting external response | Paused amber glow |
| `error` | Something went wrong | Red alert state |

---

## REST API Endpoints

### GET /api/agents
List all connected agents.

**Response:**
```json
{
  "agents": [
    {
      "session_id": "telegram:5836707779:main",
      "agent_name": "Kael",
      "connected_at": 1709912300.0,
      "connected_since": 45.123,
      "last_ping": 1709912345.0,
      "state": "thinking"
    }
  ]
}
```

### GET /api/agents/{session_id}/state
Get current state of specific agent.

**Response:**
```json
{
  "timestamp": 1709912345.123,
  "session_id": "telegram:5836707779:main",
  "state": "thinking",
  "current_task": "Analyzing user request...",
  ...
}
```

### GET /api/agents/{session_id}/history?limit=100
Get event history for an agent.

**Response:**
```json
{
  "history": [
    {
      "timestamp": 1709912345.123,
      "session_id": "telegram:5836707779:main",
      "type": "state_change",
      "data": {...}
    }
  ]
}
```

---

## Error Codes

| Code | Meaning |
|------|---------|
| 4001 | Expected agent_connect message |
| 4002 | Identification timeout |
| 4003 | Missing session_id |
| 1000 | Normal closure |
| 1006 | Abnormal closure |

---

## Integration with OpenClaw

To integrate telemetry into the agent:

```python
from agent_sdk.telemetry import init_telemetry, get_telemetry, instrument_tool

# Initialize at session start
telemetry = init_telemetry(
    session_id="telegram:5836707779:main",
    dashboard_url="ws://localhost:8765",
    agent_name="Kael"
)

# Connect to dashboard
await telemetry.connect()

# Hook into session events
telemetry.on_message_received(user_message)
telemetry.on_reasoning_start("planning", "Planning approach...")
telemetry.on_tool_call_start("read", {"file_path": "..."})
telemetry.on_memory_access("read", "/path/to/file", content)

# Use decorator for automatic instrumentation
@instrument_tool("web_search")
async def web_search(query):
    # Tool implementation
    pass
```
