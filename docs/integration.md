# Agent Control Dashboard - Integration Guide

## Quick Start

### 1. Start the Dashboard Server

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8080
```

### 2. Start the Dashboard UI

```bash
cd frontend
npm install
npm run dev
```

### 3. Integrate Your Agent

```python
from acd_client import ACDClient

# Initialize client
client = ACDClient(
    ws_url="ws://localhost:8080/ws",
    agent_id="my-agent-001",
    auto_connect=True
)

# Your agent code here
async def my_agent():
    await client.send_state("working")
    # ... do work ...
    await client.send_state("idle")
```

---

## Python SDK Integration

### Basic Usage

```python
import asyncio
from acd_client import ACDClient

async def main():
    # Create client
    client = ACDClient(
        ws_url="ws://localhost:8080/ws",
        http_url="http://localhost:8080",
        agent_id="my-agent"
    )
    
    # Connect
    await client.connect()
    
    # Send state update
    await client.send_state("thinking", {"context": "planning"})
    
    # Send log
    await client.send_log("info", "main", "Starting task")
    
    # Add memory entry
    await client.send_memory_entry(
        "working",
        "User wants to know about Python async",
        importance=0.8
    )
    
    # Execute with telemetry tracking
    async with client.task_context("Process Query", "Analyzing user input"):
        # Your code here
        result = await process_query()
    
    # Disconnect
    await client.disconnect()

asyncio.run(main())
```

### Decorator-Based Instrumentation

```python
from acd_client import ACDClient, telemetry

client = ACDClient(auto_connect=True)

@client.telemetry
async def fetch_data(url: str):
    """This function is automatically tracked"""
    response = await http.get(url)
    return response.json()

@client.telemetry
async def process_data(data: dict):
    """This function is also tracked"""
    return analyze(data)

async def main():
    async with client.task_context("Data Pipeline", "Fetch and process"):
        data = await fetch_data("https://api.example.com/data")
        result = await process_data(data)
```

### Tool Call Logging

```python
async def use_tool(tool_name: str, params: dict):
    log_start, log_end = client.log_tool_call(tool_name, params)
    
    # Log start
    await log_start()
    
    try:
        # Execute tool
        result = await execute_tool(tool_name, params)
        
        # Log success
        await log_end(result=result)
        return result
        
    except Exception as e:
        # Log failure
        await log_end(error=str(e))
        raise
```

### Thinking Context

```python
async def reasoning_phase():
    async with client.thinking_context("Planning approach"):
        # This block shows "THINKING" state in dashboard
        plan = await create_plan()
        return plan
```

---

## OpenClaw Agent Integration

### Step 1: Install SDK

```bash
# Copy SDK to your agent project
cp -r agent-sdk/my_agent/acd_client.py

# Or install as package
pip install -e agent-sdk/
```

### Step 2: Modify Agent Entry Point

```python
# my_agent/__main__.py

from acd_client import ACDClient

# Global client instance
acd_client = ACDClient(
    ws_url="ws://localhost:8080/ws",
    agent_id="openclaw-main",
    auto_connect=True
)

async def main():
    # Initialize your agent
    agent = OpenClawAgent()
    
    # Connect to dashboard
    await acd_client.connect()
    
    # Main loop
    while True:
        message = await receive_message()
        
        # Track message processing
        async with acd_client.task_context(
            f"Process: {message.type}",
            message.content[:100]
        ):
            response = await agent.process(message)
            await send_response(response)

if __name__ == "__main__":
    asyncio.run(main())
```

### Step 3: Instrument Tool Calls

```python
# my_agent/tools.py

from acd_client import ACDClient

acd = ACDClient.get_default()

async def exec_tool(command: str):
    log_start, log_end = acd.log_tool_call("exec", {"command": command})
    await log_start()
    
    try:
        result = await run_shell(command)
        await log_end(result=result)
        return result
    except Exception as e:
        await log_end(error=str(e))
        raise

async def web_search(query: str):
    log_start, log_end = acd.log_tool_call("web_search", {"query": query})
    await log_start()
    
    try:
        results = await search_web(query)
        await log_end(result=f"Found {len(results)} results")
        return results
    except Exception as e:
        await log_end(error=str(e))
        raise
```

### Step 4: Track Reasoning

```python
# my_agent/reasoning.py

async def plan_task(goal: str):
    async with acd.thinking_context("Task Planning"):
        # Update reasoning pipeline stage
        await acd.send({
            "type": "reasoning_update",
            "agent_id": acd.agent_id,
            "data": {
                "task_id": current_task_id,
                "stages": [
                    {"name": "Task Received", "status": "completed"},
                    {"name": "Planning", "status": "running"},
                ],
                "current_stage": 1
            }
        })
        
        plan = await generate_plan(goal)
        return plan
```

---

## Advanced Configuration

### Custom Telemetry Handler

```python
class CustomACDClient(ACDClient):
    async def on_control_command(self, command: dict):
        """Handle custom control commands"""
        if command["command"] == "custom_action":
            await self.execute_custom_action(command["params"])
```

### Batch Telemetry

```python
# For high-frequency events, batch them
batch = []

async def flush_batch():
    if batch:
        await client.send({
            "type": "batch_telemetry",
            "events": batch
        })
        batch.clear()

# Flush every second
asyncio.create_task(flush_batch_every(1.0))
```

### Error Handling

```python
async def robust_telemetry():
    try:
        await client.connect()
    except ConnectionError:
        # Fall back to HTTP-only mode
        client.use_http_fallback = True
    
    try:
        # Your code
        pass
    except Exception as e:
        await client.send_alert(
            "critical",
            "Agent Error",
            str(e)
        )
        raise
```

---

## Docker Deployment

### Dashboard Server

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app/ ./app/

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
```

```yaml
# docker-compose.yml
version: '3.8'

services:
  dashboard:
    build: ./backend
    ports:
      - "8080:8080"
    
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://localhost:8080
```

---

## Troubleshooting

### Connection Issues

```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Test connection
client = ACDClient()
try:
    await client.connect()
    print("✓ Connected")
except Exception as e:
    print(f"✗ Connection failed: {e}")
```

### Missing Telemetry

```python
# Ensure state updates are sent
await client.send_state("working")  # Don't forget await!

# Check connection before sending
if client.connected:
    await client.send_log(...)
```

### High Latency

```python
# Use local dashboard
client = ACDClient("ws://localhost:8080/ws")

# Batch high-frequency updates
# Reduce update frequency
# Use HTTP for non-critical telemetry
```

---

## Security Best Practices

### 1. Authentication

```python
# Use token-based auth
client = ACDClient(
    ws_url="wss://dashboard.example.com/ws",
    headers={"Authorization": f"Bearer {token}"}
)
```

### 2. Sanitize Data

```python
# Don't send sensitive data
await client.send_memory_entry(
    "working",
    sanitize(content),  # Remove PII
    importance=0.5
)
```

### 3. Rate Limiting

```python
from asyncio import Semaphore

# Limit concurrent telemetry sends
semaphore = Semaphore(10)

async def throttled_send(data):
    async with semaphore:
        await client.send(data)
```

---

## Performance Tips

1. **Batch Updates**: Group multiple telemetry events
2. **Throttle High-Frequency Data**: Resource metrics every 1s, not every ms
3. **Compress Large Payloads**: For memory entries with large content
4. **Use HTTP for Non-Critical**: WebSocket only for real-time needs
5. **Filter Logs**: Don't send debug logs in production

---

## Example: Complete Integration

See `examples/` directory for:
- `basic_agent.py` - Simple agent with telemetry
- `openclaw_integration.py` - Full OpenClaw integration
- `custom_dashboard.py` - Custom UI components
