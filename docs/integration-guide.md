# Integration Guide - Monitoring Kael

This guide explains how to integrate the Agent Control Dashboard with the OpenClaw agent "Kael" to enable real-time monitoring.

## Quick Start

### Step 1: Start the Dashboard Backend

```bash
cd /path/to/agent-control-dashboard/backend

# Install dependencies
pip install fastapi uvicorn websockets

# Start the server
python main.py
```

The server will start on `ws://localhost:8765`.

### Step 2: Load Telemetry Module in Kael's Session

The telemetry module needs to be loaded into Kael's OpenClaw session. Add this to the session initialization:

```python
import asyncio
import sys
sys.path.insert(0, '/path/to/agent-control-dashboard/agent-sdk')

from telemetry import init_telemetry, get_telemetry

# Initialize telemetry
telemetry = init_telemetry(
    session_id="telegram:5836707779:main",  # Use actual session ID
    dashboard_url="ws://localhost:8765",
    agent_name="Kael"
)

# Connect to dashboard
await telemetry.connect()
```

### Step 3: Start the Frontend Dashboard

```bash
cd /path/to/agent-control-dashboard/frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Open browser to `http://localhost:5173`

---

## Hooking into OpenClaw Runtime

### Method 1: Monkey-Patching (Quick Integration)

Add this code to Kael's initialization to automatically instrument all tool calls:

```python
from agent_sdk.telemetry import get_telemetry
import openclaw.tools as tools

# Store original functions
_original_read = tools.read
_original_write = tools.write
_original_exec = tools.exec

# Create instrumented versions
async def instrumented_read(file_path, **kwargs):
    telem = get_telemetry()
    call_id = None
    
    if telem:
        call_id = telem.on_tool_call_start("read", {"file_path": file_path, **kwargs})
    
    try:
        result = await _original_read(file_path, **kwargs)
        if telem and call_id:
            telem.on_tool_call_end(call_id, result=result)
        return result
    except Exception as e:
        if telem and call_id:
            telem.on_tool_call_end(call_id, error=str(e))
        raise

# Replace original functions
tools.read = instrumented_read
# ... repeat for other tools
```

### Method 2: Event-Based Integration (Recommended)

If OpenClaw exposes events, subscribe to them:

```python
from agent_sdk.telemetry import get_telemetry

# Subscribe to OpenClaw events
openclaw.on('message', lambda msg: get_telemetry().on_message_received(msg))
openclaw.on('tool_start', lambda data: get_telemetry().on_tool_call_start(**data))
openclaw.on('tool_end', lambda data: get_telemetry().on_tool_call_end(**data))
openclaw.on('memory_read', lambda path, content: get_telemetry().on_memory_access('read', path, content))
openclaw.on('memory_write', lambda path, content: get_telemetry().on_memory_access('write', path, content))
```

### Method 3: Using Decorators

For new code, use the decorator:

```python
from agent_sdk.telemetry import instrument_tool

@instrument_tool("custom_analysis")
async def custom_analysis(data):
    # Your analysis code
    return result
```

---

## Session-Specific Configuration

Create a configuration file for Kael's session:

```python
# /root/.openclaw/workspace/telemetry_config.py

TELEMETRY_CONFIG = {
    "enabled": True,
    "dashboard_url": "ws://localhost:8765",
    "agent_name": "Kael",
    "session_id": None,  # Auto-detect from environment
    
    # What to monitor
    "monitor_tools": True,
    "monitor_memory": True,
    "monitor_reasoning": True,
    "monitor_resources": True,
    
    # Rate limiting
    "max_events_per_second": 100,
    "state_snapshot_interval": 1.0,  # seconds
    
    # Privacy
    "mask_sensitive_data": True,
    "max_log_length": 1000,
    "max_file_preview_length": 200,
}
```

---

## Testing the Integration

### Test 1: Verify Connection

1. Start backend: `python backend/main.py`
2. Start frontend: `npm run dev`
3. Initialize telemetry in Kael's session
4. Check dashboard shows "Kael" as connected

### Test 2: Verify Tool Monitoring

1. Send a message to Kael that requires a tool call
2. Watch dashboard show tool execution
3. Verify state changes: `thinking` → `tool_executing` → `idle`

### Test 3: Verify Memory Monitoring

1. Ask Kael to read a file
2. Check dashboard shows memory access event
3. Verify file path and preview are displayed

### Test 4: Test Control Commands

1. Click "Pause" in dashboard
2. Send message to Kael
3. Verify Kael enters `waiting` state
4. Click "Resume"
5. Verify Kael continues processing

---

## Troubleshooting

### Issue: Agent not appearing in dashboard

**Check:**
- Backend is running: `curl http://localhost:8765/`
- Telemetry module loaded in session
- WebSocket URL is correct
- No firewall blocking port 8765

### Issue: Events not showing

**Check:**
- `telemetry.connect()` was called
- Session ID is correct
- Events are being fired (add debug logging)

### Issue: High latency

**Solutions:**
- Reduce event frequency in config
- Increase state snapshot interval
- Use local WebSocket (not remote)

---

## Advanced: Custom Events

Send custom events from Kael:

```python
from agent_sdk.telemetry import get_telemetry

async def on_custom_event(data):
    telem = get_telemetry()
    if telem:
        await telem._broadcast_event("custom_event", {
            "event_name": "thought_process",
            "data": data
        })
```

---

## Security Considerations

1. **Local Only**: By default, dashboard only accepts local connections
2. **Authentication**: Add JWT tokens for production use
3. **Encryption**: Use wss:// for remote monitoring
4. **Sensitive Data**: Enable `mask_sensitive_data` in config

---

## Docker Deployment

```dockerfile
# Dockerfile
teleport FROM python:3.11-slim

WORKDIR /app

COPY backend/requirements.txt .
RUN pip install -r requirements.txt

COPY backend/ .

EXPOSE 8765

CMD ["python", "main.py"]
```

```bash
# Build and run
docker build -t acd-backend .
docker run -p 8765:8765 acd-backend
```
