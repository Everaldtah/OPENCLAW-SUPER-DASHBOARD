"""
ACD Client SDK for OpenCloud Agents

This module provides easy integration with the Agent Control Dashboard
for OpenCloud agents. Use the decorators and client to automatically
stream telemetry data.

Example:
    from acd_client import ACDClient, telemetry, log_tool_call
    
    client = ACDClient("ws://localhost:8080/ws", agent_id="my-agent")
    
    @client.telemetry
    async def my_task():
        # Your agent logic here
        pass
"""

import asyncio
import json
import uuid
import functools
from typing import Optional, Dict, Any, Callable
from datetime import datetime
from contextlib import asynccontextmanager
import websockets
import requests

from .telemetry import AgentTelemetry

class ACDClient:
    """Client for connecting agents to the Agent Control Dashboard"""
    
    def __init__(
        self,
        ws_url: str = "ws://localhost:8080/ws",
        http_url: str = "http://localhost:8080",
        agent_id: Optional[str] = None,
        auto_connect: bool = False
    ):
        self.ws_url = ws_url
        self.http_url = http_url
        self.agent_id = agent_id or f"agent-{uuid.uuid4().hex[:8]}"
        self.ws = None
        self.connected = False
        self._message_queue = asyncio.Queue()
        self._tasks = []
        
        if auto_connect:
            asyncio.create_task(self.connect())
    
    async def connect(self):
        """Establish WebSocket connection to ACD server"""
        try:
            connection_id = f"{self.agent_id}-{uuid.uuid4().hex[:8]}"
            self.ws = await websockets.connect(
                f"{self.ws_url}/{connection_id}?agent_id={self.agent_id}"
            )
            self.connected = True
            
            # Start message handler
            self._tasks.append(asyncio.create_task(self._message_handler()))
            self._tasks.append(asyncio.create_task(self._heartbeat()))
            
            print(f"[ACD] Connected to dashboard as {self.agent_id}")
            
        except Exception as e:
            print(f"[ACD] Connection failed: {e}")
            self.connected = False
    
    async def disconnect(self):
        """Disconnect from ACD server"""
        self.connected = False
        
        for task in self._tasks:
            task.cancel()
        
        if self.ws:
            await self.ws.close()
        
        print(f"[ACD] Disconnected from dashboard")
    
    async def _message_handler(self):
        """Handle incoming messages from dashboard"""
        try:
            async for message in self.ws:
                data = json.loads(message)
                
                # Handle control commands
                if data.get("type") == "control_command":
                    await self._handle_control_command(data["command"])
                    
        except websockets.exceptions.ConnectionClosed:
            print("[ACD] Connection closed")
            self.connected = False
    
    async def _handle_control_command(self, command: dict):
        """Handle control commands from dashboard"""
        cmd = command.get("command")
        target = command.get("target")
        params = command.get("params", {})
        
        print(f"[ACD] Received command: {cmd} for {target}")
        
        # Commands are handled by the agent's main loop
        # This just logs the command receipt
        await self.send_log("info", "control", f"Command received: {cmd}")
    
    async def _heartbeat(self):
        """Send periodic heartbeats"""
        while self.connected:
            try:
                await self.send_state("idle")
                await asyncio.sleep(30)
            except Exception as e:
                print(f"[ACD] Heartbeat error: {e}")
                break
    
    async def send(self, data: dict):
        """Send data to dashboard"""
        if self.connected and self.ws:
            try:
                await self.ws.send(json.dumps(data))
            except Exception as e:
                print(f"[ACD] Send error: {e}")
    
    # Telemetry methods
    
    async def send_state(self, state: str, metadata: dict = None):
        """Send state update"""
        await self.send({
            "type": "state_update",
            "agent_id": self.agent_id,
            "data": {
                "agent_id": self.agent_id,
                "state": state,
                "timestamp": datetime.utcnow().isoformat(),
                "metadata": metadata or {}
            }
        })
    
    async def send_log(self, level: str, source: str, message: str, metadata: dict = None):
        """Send log entry"""
        await self.send({
            "type": "log",
            "agent_id": self.agent_id,
            "data": {
                "timestamp": datetime.utcnow().isoformat(),
                "level": level,
                "source": source,
                "message": message,
                "metadata": metadata or {}
            }
        })
    
    async def send_task_update(self, task: dict):
        """Send task update"""
        await self.send({
            "type": "task_update",
            "agent_id": self.agent_id,
            "data": task
        })
    
    async def send_process_update(self, process: dict):
        """Send process update"""
        await self.send({
            "type": "process_update",
            "agent_id": self.agent_id,
            "data": process
        })
    
    async def send_memory_entry(self, entry_type: str, content: str, importance: float = 0.5):
        """Send memory entry"""
        await self.send({
            "type": "memory_update",
            "agent_id": self.agent_id,
            "data": {
                "id": str(uuid.uuid4()),
                "type": entry_type,
                "content": content,
                "timestamp": datetime.utcnow().isoformat(),
                "importance": importance
            }
        })
    
    async def send_alert(self, severity: str, title: str, message: str):
        """Send alert"""
        await self.send({
            "type": "alert",
            "agent_id": self.agent_id,
            "data": {
                "id": str(uuid.uuid4()),
                "severity": severity,
                "title": title,
                "message": message,
                "timestamp": datetime.utcnow().isoformat(),
                "source": self.agent_id
            }
        })
    
    # Decorators
    
    def telemetry(self, func: Callable) -> Callable:
        """Decorator to wrap a function with telemetry tracking"""
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            process_id = str(uuid.uuid4())
            process_name = func.__name__
            
            # Send process start
            await self.send_process_update({
                "id": process_id,
                "name": process_name,
                "status": "running",
                "start_time": datetime.utcnow().isoformat(),
                "progress": 0
            })
            
            await self.send_state("working", {"process": process_name})
            
            try:
                result = await func(*args, **kwargs)
                
                # Send process completion
                await self.send_process_update({
                    "id": process_id,
                    "name": process_name,
                    "status": "completed",
                    "end_time": datetime.utcnow().isoformat(),
                    "progress": 100,
                    "output": str(result)[:200]  # Truncate output
                })
                
                await self.send_log("info", "process", f"Completed: {process_name}")
                
                return result
                
            except Exception as e:
                # Send process failure
                await self.send_process_update({
                    "id": process_id,
                    "name": process_name,
                    "status": "failed",
                    "end_time": datetime.utcnow().isoformat(),
                    "error": str(e)
                })
                
                await self.send_log("error", "process", f"Failed: {process_name} - {str(e)}")
                await self.send_alert("high", "Process Failed", f"{process_name}: {str(e)}")
                
                raise
        
        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            # For sync functions, we need to handle differently
            return func(*args, **kwargs)
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper
    
    def log_tool_call(self, tool_name: str, params: dict = None):
        """Log a tool call"""
        execution_id = str(uuid.uuid4())
        
        async def log_start():
            await self.send({
                "type": "tool_execution",
                "agent_id": self.agent_id,
                "data": {
                    "id": execution_id,
                    "tool_name": tool_name,
                    "params": params or {},
                    "start_time": datetime.utcnow().isoformat(),
                    "status": "running"
                }
            })
            await self.send_state("tool_execution")
        
        async def log_end(result: Any = None, error: str = None):
            await self.send({
                "type": "tool_execution",
                "agent_id": self.agent_id,
                "data": {
                    "id": execution_id,
                    "tool_name": tool_name,
                    "end_time": datetime.utcnow().isoformat(),
                    "status": "completed" if not error else "failed",
                    "result": str(result)[:500] if result else None,
                    "error": error
                }
            })
        
        return log_start, log_end
    
    @asynccontextmanager
    async def thinking_context(self, context_name: str):
        """Context manager for thinking/reasoning phases"""
        await self.send_state("thinking", {"context": context_name})
        await self.send_log("info", "reasoning", f"Starting: {context_name}")
        
        try:
            yield self
        finally:
            await self.send_log("info", "reasoning", f"Completed: {context_name}")
    
    @asynccontextmanager
    async def task_context(self, task_title: str, task_description: str = None):
        """Context manager for task execution"""
        task_id = str(uuid.uuid4())
        
        task_data = {
            "id": task_id,
            "title": task_title,
            "description": task_description,
            "status": "running",
            "created_at": datetime.utcnow().isoformat(),
            "started_at": datetime.utcnow().isoformat()
        }
        
        await self.send_task_update(task_data)
        await self.send_state("working", {"task": task_title})
        
        try:
            yield self
            
            # Mark task as completed
            task_data["status"] = "completed"
            task_data["completed_at"] = datetime.utcnow().isoformat()
            await self.send_task_update(task_data)
            
        except Exception as e:
            # Mark task as failed
            task_data["status"] = "failed"
            task_data["completed_at"] = datetime.utcnow().isoformat()
            await self.send_task_update(task_data)
            await self.send_alert("high", "Task Failed", f"{task_title}: {str(e)}")
            raise

# Convenience decorators for standalone use
_default_client: Optional[ACDClient] = None

def init_client(ws_url: str = "ws://localhost:8080/ws", agent_id: Optional[str] = None):
    """Initialize the default client"""
    global _default_client
    _default_client = ACDClient(ws_url, agent_id=agent_id)
    return _default_client

def telemetry(func: Callable) -> Callable:
    """Decorator that uses the default client"""
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        if _default_client is None:
            raise RuntimeError("ACD client not initialized. Call init_client() first.")
        return await _default_client.telemetry(func)(*args, **kwargs)
    return wrapper
