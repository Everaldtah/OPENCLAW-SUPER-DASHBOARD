from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager
import asyncio
import json
from datetime import datetime
from typing import Optional
import psutil
import structlog

from .models import (
    AgentState, AgentStateUpdate, TaskInfo, ProcessInfo, LogEntry,
    MemoryEntry, Alert, ResourceMetrics, ReasoningPipeline, ToolExecution,
    ControlCommand
)
from .websocket import ws_manager
from .state import state_manager

logger = structlog.get_logger()

# Startup and shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Agent Control Dashboard server")
    asyncio.create_task(metrics_collector())
    yield
    # Shutdown
    logger.info("Shutting down Agent Control Dashboard server")

app = FastAPI(
    title="Agent Control Dashboard",
    description="Real-time monitoring and control for OpenCloud agents",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Background task to collect system metrics
async def metrics_collector():
    """Periodically collect resource metrics for all agents"""
    while True:
        try:
            for agent_id in state_manager.get_agent_ids():
                # Get system metrics
                cpu_percent = psutil.cpu_percent(interval=0.1)
                cpu_cores = psutil.cpu_percent(interval=0.1, percpu=True)
                memory = psutil.virtual_memory()
                disk_io = psutil.disk_io_counters()
                net_io = psutil.net_io_counters()
                
                # Try to get GPU metrics if available
                vram_percent = None
                vram_used = None
                vram_total = None
                
                metrics = ResourceMetrics(
                    timestamp=datetime.utcnow(),
                    cpu_percent=cpu_percent,
                    cpu_cores=cpu_cores,
                    memory_percent=memory.percent,
                    memory_used_mb=memory.used / 1024 / 1024,
                    memory_total_mb=memory.total / 1024 / 1024,
                    vram_percent=vram_percent,
                    vram_used_mb=vram_used,
                    vram_total_mb=vram_total,
                    network_sent_mb=net_io.bytes_sent / 1024 / 1024,
                    network_recv_mb=net_io.bytes_recv / 1024 / 1024,
                    disk_read_mb=disk_io.read_bytes / 1024 / 1024,
                    disk_write_mb=disk_io.write_bytes / 1024 / 1024
                )
                
                state_manager.add_resource_metrics(agent_id, metrics)
                
                # Broadcast metrics update
                await ws_manager.broadcast_to_agent(agent_id, {
                    "type": "resource_metrics",
                    "agent_id": agent_id,
                    "data": metrics.model_dump(mode='json')
                })
            
            await asyncio.sleep(1)  # Collect every second
        except Exception as e:
            logger.error(f"Error in metrics collector: {e}")
            await asyncio.sleep(5)

# WebSocket endpoint for real-time updates
@app.websocket("/ws/{connection_id}")
async def websocket_endpoint(websocket: WebSocket, connection_id: str, agent_id: Optional[str] = "*"):
    """WebSocket connection for real-time dashboard updates"""
    await ws_manager.connect(websocket, connection_id, agent_id)
    
    try:
        while True:
            # Receive messages from client (commands)
            data = await websocket.receive_json()
            
            # Handle control commands
            if data.get("type") == "control_command":
                command = ControlCommand(**data.get("command", {}))
                await handle_control_command(agent_id, command)
            
            # Handle subscription changes
            elif data.get("type") == "subscribe":
                new_agent_id = data.get("agent_id", "*")
                # Update subscription
                ws_manager.disconnect(connection_id)
                await ws_manager.connect(websocket, connection_id, new_agent_id)
            
    except WebSocketDisconnect:
        ws_manager.disconnect(connection_id)

async def handle_control_command(agent_id: str, command: ControlCommand):
    """Process control commands from dashboard"""
    logger.info(f"Received control command: {command.command} for {command.target}")
    
    # Broadcast command to agent
    await ws_manager.broadcast_to_agent(agent_id, {
        "type": "control_command",
        "command": command.model_dump()
    })
    
    # Log the command
    state_manager.add_log(
        agent_id,
        "info",
        "control",
        f"Control command received: {command.command}",
        {"command": command.command, "target": command.target, "params": command.params}
    )

# REST API endpoints

@app.get("/api/agents")
async def list_agents():
    """List all connected agents"""
    return {"agents": state_manager.get_all_agents()}

@app.get("/api/agents/{agent_id}/telemetry")
async def get_agent_telemetry(agent_id: str):
    """Get complete telemetry for an agent"""
    telemetry = state_manager.get_agent_telemetry(agent_id)
    if not telemetry:
        raise HTTPException(status_code=404, detail="Agent not found")
    return telemetry.model_dump()

@app.get("/api/agents/{agent_id}/logs")
async def get_agent_logs(agent_id: str, limit: int = 100):
    """Get agent logs"""
    if agent_id not in state_manager.agents:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    logs = list(state_manager.agents[agent_id]["logs"])[-limit:]
    return {"logs": [log.model_dump() for log in logs]}

@app.get("/api/agents/{agent_id}/memory")
async def get_agent_memory(agent_id: str, limit: int = 50):
    """Get agent memory entries"""
    if agent_id not in state_manager.agents:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    memory = list(state_manager.agents[agent_id]["memory"])[-limit:]
    return {"memory": [entry.model_dump() for entry in memory]}

@app.get("/api/agents/{agent_id}/alerts")
async def get_agent_alerts(agent_id: str, acknowledged: Optional[bool] = None):
    """Get agent alerts"""
    if agent_id not in state_manager.agents:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    alerts = list(state_manager.agents[agent_id]["alerts"])
    if acknowledged is not None:
        alerts = [a for a in alerts if a.acknowledged == acknowledged]
    
    return {"alerts": [alert.model_dump() for alert in alerts]}

@app.post("/api/agents/{agent_id}/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(agent_id: str, alert_id: str):
    """Acknowledge an alert"""
    if agent_id not in state_manager.agents:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    alerts = state_manager.agents[agent_id]["alerts"]
    for alert in alerts:
        if alert.id == alert_id:
            alert.acknowledged = True
            return {"status": "acknowledged"}
    
    raise HTTPException(status_code=404, detail="Alert not found")

# Telemetry ingestion endpoints

@app.post("/api/telemetry/state")
async def ingest_state_update(update: AgentStateUpdate):
    """Ingest agent state update"""
    state_manager.update_agent_state(
        update.agent_id,
        update.state,
        update.metadata
    )
    
    # Broadcast to subscribers
    await ws_manager.broadcast_to_agent(update.agent_id, {
        "type": "state_update",
        "agent_id": update.agent_id,
        "data": update.model_dump(mode='json')
    })
    
    return {"status": "received"}

@app.post("/api/telemetry/task")
async def ingest_task_update(agent_id: str, task: TaskInfo):
    """Ingest task update"""
    state_manager.set_current_task(agent_id, task)
    
    await ws_manager.broadcast_to_agent(agent_id, {
        "type": "task_update",
        "agent_id": agent_id,
        "data": task.model_dump(mode='json')
    })
    
    return {"status": "received"}

@app.post("/api/telemetry/process")
async def ingest_process_update(agent_id: str, process: ProcessInfo):
    """Ingest process update"""
    state_manager.add_process(agent_id, process)
    
    await ws_manager.broadcast_to_agent(agent_id, {
        "type": "process_update",
        "agent_id": agent_id,
        "data": process.model_dump(mode='json')
    })
    
    return {"status": "received"}

@app.post("/api/telemetry/log")
async def ingest_log(agent_id: str, log: LogEntry):
    """Ingest log entry"""
    state_manager.add_log(
        agent_id,
        log.level,
        log.source,
        log.message,
        log.metadata
    )
    
    await ws_manager.broadcast_to_agent(agent_id, {
        "type": "log",
        "agent_id": agent_id,
        "data": log.model_dump(mode='json')
    })
    
    return {"status": "received"}

@app.post("/api/telemetry/memory")
async def ingest_memory(agent_id: str, entry: MemoryEntry):
    """Ingest memory entry"""
    state_manager.add_memory_entry(agent_id, entry)
    
    await ws_manager.broadcast_to_agent(agent_id, {
        "type": "memory_update",
        "agent_id": agent_id,
        "data": entry.model_dump(mode='json')
    })
    
    return {"status": "received"}

@app.post("/api/telemetry/alert")
async def ingest_alert(agent_id: str, alert: Alert):
    """Ingest alert"""
    state_manager.add_alert(agent_id, alert)
    
    await ws_manager.broadcast_to_agent(agent_id, {
        "type": "alert",
        "agent_id": agent_id,
        "data": alert.model_dump(mode='json')
    })
    
    return {"status": "received"}

@app.post("/api/telemetry/reasoning")
async def ingest_reasoning(agent_id: str, pipeline: ReasoningPipeline):
    """Ingest reasoning pipeline update"""
    state_manager.update_reasoning_pipeline(agent_id, pipeline)
    
    await ws_manager.broadcast_to_agent(agent_id, {
        "type": "reasoning_update",
        "agent_id": agent_id,
        "data": pipeline.model_dump(mode='json')
    })
    
    return {"status": "received"}

@app.post("/api/telemetry/tool")
async def ingest_tool_execution(agent_id: str, execution: ToolExecution):
    """Ingest tool execution"""
    state_manager.add_tool_execution(agent_id, execution)
    
    await ws_manager.broadcast_to_agent(agent_id, {
        "type": "tool_execution",
        "agent_id": agent_id,
        "data": execution.model_dump(mode='json')
    })
    
    return {"status": "received"}

# Health check
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "connected_agents": len(state_manager.get_agent_ids()),
        "websocket_connections": len(ws_manager.active_connections)
    }
