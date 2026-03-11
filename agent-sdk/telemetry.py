"""
Agent Telemetry Module (ATM)
Real-time telemetry exporter for OpenClaw agent "Kael"

This module hooks into the OpenClaw session runtime and exports
all internal events to the Agent Control Dashboard via WebSocket.
"""

import asyncio
import json
import time
import threading
from datetime import datetime
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, asdict
from enum import Enum
import websockets
from websockets.client import WebSocketClientProtocol


class AgentState(Enum):
    """Agent operational states"""
    IDLE = "idle"
    THINKING = "thinking"
    REASONING = "reasoning"
    TOOL_EXECUTING = "tool_executing"
    MEMORY_ACCESS = "memory_access"
    WAITING = "waiting"
    ERROR = "error"


@dataclass
class TelemetryEvent:
    """Base telemetry event"""
    timestamp: float
    event_type: str
    state: str
    data: Dict[str, Any]
    session_id: str
    
    def to_dict(self) -> Dict:
        return {
            "timestamp": self.timestamp,
            "event_type": self.event_type,
            "state": self.state,
            "data": self.data,
            "session_id": self.session_id,
            "datetime": datetime.fromtimestamp(self.timestamp).isoformat()
        }


@dataclass
class ToolCallEvent:
    """Tool execution event"""
    tool_name: str
    tool_args: Dict[str, Any]
    start_time: float
    end_time: Optional[float] = None
    status: str = "pending"  # pending, running, completed, error
    result: Optional[Any] = None
    error: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            "tool_name": self.tool_name,
            "tool_args": self.tool_args,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration": (self.end_time or time.time()) - self.start_time,
            "status": self.status,
            "result": str(self.result)[:500] if self.result else None,  # Truncate
            "error": self.error
        }


@dataclass
class MemoryAccessEvent:
    """Memory operation event"""
    operation: str  # read, write, delete
    file_path: str
    content_preview: Optional[str] = None
    timestamp: float = 0
    
    def __post_init__(self):
        if self.timestamp == 0:
            self.timestamp = time.time()
    
    def to_dict(self) -> Dict:
        return {
            "operation": self.operation,
            "file_path": self.file_path,
            "content_preview": self.content_preview[:200] if self.content_preview else None,
            "timestamp": self.timestamp
        }


@dataclass
class ReasoningPhase:
    """Current reasoning state"""
    phase: str  # task_received, planning, analyzing, executing, verifying, completing
    description: str
    start_time: float
    reasoning_depth: str = "medium"  # low, medium, high
    tokens_used: int = 0
    
    def to_dict(self) -> Dict:
        return {
            "phase": self.phase,
            "description": self.description,
            "start_time": self.start_time,
            "duration": time.time() - self.start_time,
            "reasoning_depth": self.reasoning_depth,
            "tokens_used": self.tokens_used
        }


@dataclass
class TaskNode:
    """Task tree node"""
    id: str
    name: str
    parent_id: Optional[str] = None
    status: str = "pending"  # pending, running, completed, error
    start_time: float = 0
    end_time: Optional[float] = None
    children: List['TaskNode'] = None
    
    def __post_init__(self):
        if self.start_time == 0:
            self.start_time = time.time()
        if self.children is None:
            self.children = []
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "parent_id": self.parent_id,
            "status": self.status,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration": (self.end_time or time.time()) - self.start_time,
            "children": [c.to_dict() for c in self.children]
        }


@dataclass
class SystemResources:
    """Current system resource usage"""
    timestamp: float
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    memory_total_mb: float
    vram_used_mb: Optional[float] = None
    vram_total_mb: Optional[float] = None
    
    def to_dict(self) -> Dict:
        return {
            "timestamp": self.timestamp,
            "cpu_percent": self.cpu_percent,
            "memory_percent": self.memory_percent,
            "memory_used_mb": self.memory_used_mb,
            "memory_total_mb": self.memory_total_mb,
            "vram_used_mb": self.vram_used_mb,
            "vram_total_mb": self.vram_total_mb
        }


@dataclass
class AgentSnapshot:
    """Complete agent state snapshot"""
    timestamp: float
    session_id: str
    state: str
    current_task: Optional[str] = None
    current_reasoning: Optional[ReasoningPhase] = None
    active_tool_calls: List[ToolCallEvent] = None
    recent_memory_access: List[MemoryAccessEvent] = None
    task_tree: Optional[TaskNode] = None
    resources: Optional[SystemResources] = None
    logs: List[str] = None
    alerts: List[Dict] = None
    
    def __post_init__(self):
        if self.active_tool_calls is None:
            self.active_tool_calls = []
        if self.recent_memory_access is None:
            self.recent_memory_access = []
        if self.logs is None:
            self.logs = []
        if self.alerts is None:
            self.alerts = []
    
    def to_dict(self) -> Dict:
        return {
            "timestamp": self.timestamp,
            "session_id": self.session_id,
            "state": self.state,
            "current_task": self.current_task,
            "current_reasoning": self.current_reasoning.to_dict() if self.current_reasoning else None,
            "active_tool_calls": [t.to_dict() for t in self.active_tool_calls],
            "recent_memory_access": [m.to_dict() for m in self.recent_memory_access[-10:]],  # Last 10
            "task_tree": self.task_tree.to_dict() if self.task_tree else None,
            "resources": self.resources.to_dict() if self.resources else None,
            "logs": self.logs[-50:],  # Last 50 logs
            "alerts": self.alerts
        }


class AgentTelemetry:
    """
    Main telemetry exporter for OpenClaw agent.
    Hooks into session runtime and streams events to dashboard.
    """
    
    def __init__(
        self,
        session_id: str,
        dashboard_url: str = "ws://localhost:8765",
        agent_name: str = "Kael"
    ):
        self.session_id = session_id
        self.dashboard_url = dashboard_url
        self.agent_name = agent_name
        
        # State
        self.current_state = AgentState.IDLE
        self.current_task: Optional[str] = None
        self.current_reasoning: Optional[ReasoningPhase] = None
        self.task_tree_root: Optional[TaskNode] = None
        self.active_tasks: Dict[str, TaskNode] = {}
        self.active_tool_calls: Dict[str, ToolCallEvent] = {}
        self.recent_memory_access: List[MemoryAccessEvent] = []
        self.log_buffer: List[str] = []
        self.alerts: List[Dict] = []
        
        # Control flags
        self.paused = False
        self.reasoning_depth = "medium"
        self.disabled_tools: set = set()
        
        # WebSocket
        self.websocket: Optional[WebSocketClientProtocol] = None
        self.connected = False
        self._stop_event = threading.Event()
        self._ws_thread: Optional[threading.Thread] = None
        
        # Hooks
        self._original_tool_exec = None
        self._original_file_read = None
        self._original_file_write = None
        
    async def connect(self):
        """Connect to dashboard WebSocket server"""
        try:
            self.websocket = await websockets.connect(self.dashboard_url)
            self.connected = True
            
            # Send identification
            await self.websocket.send(json.dumps({
                "type": "agent_connect",
                "agent_name": self.agent_name,
                "session_id": self.session_id,
                "timestamp": time.time()
            }))
            
            # Start control listener
            asyncio.create_task(self._listen_for_commands())
            
            self._log(f"Connected to dashboard at {self.dashboard_url}")
            
        except Exception as e:
            self._log(f"Failed to connect to dashboard: {e}")
            self.connected = False
    
    async def _listen_for_commands(self):
        """Listen for control commands from dashboard"""
        while self.connected and not self._stop_event.is_set():
            try:
                message = await self.websocket.recv()
                data = json.loads(message)
                
                if data.get("type") == "command":
                    await self._handle_command(data.get("command"), data.get("args", {}))
                    
            except websockets.exceptions.ConnectionClosed:
                self.connected = False
                break
            except Exception as e:
                self._log(f"Error receiving command: {e}")
    
    async def _handle_command(self, command: str, args: Dict):
        """Handle control commands from operator"""
        self._log(f"Received command: {command}")
        
        if command == "PAUSE":
            self.paused = True
            self._set_state(AgentState.WAITING)
            self._alert("AGENT_PAUSED", "Agent paused by operator", "info")
            
        elif command == "RESUME":
            self.paused = False
            self._set_state(AgentState.IDLE)
            self._alert("AGENT_RESUMED", "Agent resumed by operator", "info")
            
        elif command == "CANCEL":
            self._alert("TASK_CANCELLED", "Current task cancelled by operator", "warning")
            # Signal to abort current operation
            
        elif command == "ADJUST_DEPTH":
            self.reasoning_depth = args.get("depth", "medium")
            self._alert("DEPTH_CHANGED", f"Reasoning depth set to {self.reasoning_depth}", "info")
            
        elif command == "TOGGLE_TOOL":
            tool = args.get("tool")
            if tool in self.disabled_tools:
                self.disabled_tools.remove(tool)
                self._alert("TOOL_ENABLED", f"Tool {tool} enabled", "info")
            else:
                self.disabled_tools.add(tool)
                self._alert("TOOL_DISABLED", f"Tool {tool} disabled", "warning")
                
        elif command == "CLEAR_MEMORY":
            self.recent_memory_access.clear()
            self._alert("MEMORY_CLEARED", "Working memory cleared", "info")
            
        elif command == "EMERGENCY_STOP":
            self._alert("EMERGENCY_STOP", "Emergency stop triggered!", "error")
            self._stop_event.set()
            
        # Broadcast state update
        await self._broadcast_state()
    
    def _set_state(self, state: AgentState):
        """Update agent state"""
        old_state = self.current_state
        self.current_state = state
        
        if old_state != state:
            self._log(f"State change: {old_state.value} → {state.value}")
            asyncio.create_task(self._broadcast_event("state_change", {
                "from": old_state.value,
                "to": state.value
            }))
    
    def _log(self, message: str):
        """Add to log buffer"""
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        log_entry = f"[{timestamp}] {message}"
        self.log_buffer.append(log_entry)
        
        # Keep only last 1000 logs
        if len(self.log_buffer) > 1000:
            self.log_buffer = self.log_buffer[-1000:]
    
    def _alert(self, alert_type: str, message: str, severity: str = "info"):
        """Add system alert"""
        alert = {
            "type": alert_type,
            "message": message,
            "severity": severity,
            "timestamp": time.time()
        }
        self.alerts.append(alert)
        
        # Keep only last 100 alerts
        if len(self.alerts) > 100:
            self.alerts = self.alerts[-100:]
        
        self._log(f"ALERT [{severity.upper()}]: {message}")
    
    async def _broadcast_event(self, event_type: str, data: Dict):
        """Send event to dashboard"""
        if not self.connected or not self.websocket:
            return
        
        try:
            event = TelemetryEvent(
                timestamp=time.time(),
                event_type=event_type,
                state=self.current_state.value,
                data=data,
                session_id=self.session_id
            )
            
            await self.websocket.send(json.dumps(event.to_dict()))
            
        except Exception as e:
            self._log(f"Failed to broadcast event: {e}")
    
    async def _broadcast_state(self):
        """Send complete state snapshot"""
        if not self.connected or not self.websocket:
            return
        
        try:
            # Get resource info
            resources = self._get_resources()
            
            snapshot = AgentSnapshot(
                timestamp=time.time(),
                session_id=self.session_id,
                state=self.current_state.value,
                current_task=self.current_task,
                current_reasoning=self.current_reasoning,
                active_tool_calls=list(self.active_tool_calls.values()),
                recent_memory_access=self.recent_memory_access,
                task_tree=self.task_tree_root,
                resources=resources,
                logs=self.log_buffer,
                alerts=self.alerts
            )
            
            await self.websocket.send(json.dumps({
                "type": "state_snapshot",
                "data": snapshot.to_dict()
            }))
            
        except Exception as e:
            self._log(f"Failed to broadcast state: {e}")
    
    def _get_resources(self) -> SystemResources:
        """Get current system resources"""
        try:
            import psutil
            
            cpu = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            
            return SystemResources(
                timestamp=time.time(),
                cpu_percent=cpu,
                memory_percent=memory.percent,
                memory_used_mb=memory.used / 1024 / 1024,
                memory_total_mb=memory.total / 1024 / 1024
            )
        except ImportError:
            return SystemResources(
                timestamp=time.time(),
                cpu_percent=0,
                memory_percent=0,
                memory_used_mb=0,
                memory_total_mb=0
            )
    
    # === Hook Methods ===
    
    def on_message_received(self, message: str):
        """Hook: Called when user message received"""
        self._set_state(AgentState.THINKING)
        self.current_task = message[:100] + "..." if len(message) > 100 else message
        
        # Create task tree root
        self.task_tree_root = TaskNode(
            id="root",
            name="Process User Message",
            status="running"
        )
        self.active_tasks["root"] = self.task_tree_root
        
        asyncio.create_task(self._broadcast_event("message_received", {
            "message_preview": message[:200],
            "length": len(message)
        }))
    
    def on_reasoning_start(self, phase: str, description: str):
        """Hook: Called when reasoning phase starts"""
        self._set_state(AgentState.REASONING)
        
        self.current_reasoning = ReasoningPhase(
            phase=phase,
            description=description,
            start_time=time.time(),
            reasoning_depth=self.reasoning_depth
        )
        
        # Add to task tree
        if self.task_tree_root:
            node = TaskNode(
                id=f"reasoning_{phase}_{time.time()}",
                name=description,
                parent_id="root",
                status="running"
            )
            self.task_tree_root.children.append(node)
            self.active_tasks[node.id] = node
        
        asyncio.create_task(self._broadcast_event("reasoning_start", {
            "phase": phase,
            "description": description
        }))
    
    def on_reasoning_end(self):
        """Hook: Called when reasoning phase ends"""
        if self.current_reasoning:
            self.current_reasoning = None
        
        self._set_state(AgentState.IDLE)
        
        asyncio.create_task(self._broadcast_event("reasoning_end", {}))
    
    def on_tool_call_start(self, tool_name: str, tool_args: Dict) -> Optional[str]:
        """Hook: Called when tool execution starts. Returns call_id if allowed, None if blocked."""
        # Check if tool is disabled
        if tool_name in self.disabled_tools:
            self._alert("TOOL_BLOCKED", f"Tool '{tool_name}' is disabled", "warning")
            return None
        
        # Check if paused
        if self.paused:
            self._alert("TOOL_PAUSED", f"Tool '{tool_name}' blocked - agent paused", "warning")
            return None
        
        self._set_state(AgentState.TOOL_EXECUTING)
        
        call_id = f"{tool_name}_{time.time()}"
        
        tool_call = ToolCallEvent(
            tool_name=tool_name,
            tool_args=tool_args,
            start_time=time.time(),
            status="running"
        )
        
        self.active_tool_calls[call_id] = tool_call
        
        # Add to task tree
        if self.task_tree_root:
            node = TaskNode(
                id=call_id,
                name=f"Tool: {tool_name}",
                parent_id="root",
                status="running"
            )
            self.task_tree_root.children.append(node)
            self.active_tasks[call_id] = node
        
        asyncio.create_task(self._broadcast_event("tool_start", {
            "call_id": call_id,
            "tool_name": tool_name,
            "tool_args": tool_args
        }))
        
        return call_id
    
    def on_tool_call_end(self, call_id: str, result: Any = None, error: str = None):
        """Hook: Called when tool execution ends"""
        if call_id not in self.active_tool_calls:
            return
        
        tool_call = self.active_tool_calls[call_id]
        tool_call.end_time = time.time()
        tool_call.result = result
        tool_call.error = error
        tool_call.status = "error" if error else "completed"
        
        # Update task tree
        if call_id in self.active_tasks:
            self.active_tasks[call_id].status = tool_call.status
            self.active_tasks[call_id].end_time = time.time()
        
        asyncio.create_task(self._broadcast_event("tool_end", {
            "call_id": call_id,
            "status": tool_call.status,
            "duration": tool_call.end_time - tool_call.start_time,
            "result_preview": str(result)[:200] if result else None,
            "error": error
        }))
        
        # Remove from active calls after a delay
        asyncio.create_task(self._delayed_remove_tool(call_id))
    
    async def _delayed_remove_tool(self, call_id: str, delay: float = 5.0):
        """Remove tool call from active list after delay"""
        await asyncio.sleep(delay)
        if call_id in self.active_tool_calls:
            del self.active_tool_calls[call_id]
    
    def on_memory_access(self, operation: str, file_path: str, content: str = None):
        """Hook: Called when memory is accessed"""
        self._set_state(AgentState.MEMORY_ACCESS)
        
        # Create preview
        preview = None
        if content and operation in ["write", "read"]:
            preview = content[:200] + "..." if len(content) > 200 else content
        
        event = MemoryAccessEvent(
            operation=operation,
            file_path=file_path,
            content_preview=preview
        )
        
        self.recent_memory_access.append(event)
        
        # Keep only last 100
        if len(self.recent_memory_access) > 100:
            self.recent_memory_access = self.recent_memory_access[-100:]
        
        asyncio.create_task(self._broadcast_event("memory_access", {
            "operation": operation,
            "file_path": file_path,
            "preview": preview
        }))
    
    def on_response_generation(self, response: str):
        """Hook: Called when response is being generated"""
        asyncio.create_task(self._broadcast_event("response_generation", {
            "response_preview": response[:200],
            "response_length": len(response)
        }))
    
    def on_error(self, error: str, context: str = None):
        """Hook: Called when error occurs"""
        self._set_state(AgentState.ERROR)
        self._alert("AGENT_ERROR", error, "error")
        
        asyncio.create_task(self._broadcast_event("error", {
            "error": error,
            "context": context
        }))
    
    async def shutdown(self):
        """Shutdown telemetry"""
        self._stop_event.set()
        
        if self.websocket:
            await self.websocket.close()
        
        self._log("Telemetry shutdown complete")


# Global telemetry instance
_telemetry_instance: Optional[AgentTelemetry] = None


def init_telemetry(
    session_id: str,
    dashboard_url: str = "ws://localhost:8765",
    agent_name: str = "Kael"
) -> AgentTelemetry:
    """Initialize and return global telemetry instance"""
    global _telemetry_instance
    _telemetry_instance = AgentTelemetry(session_id, dashboard_url, agent_name)
    return _telemetry_instance


def get_telemetry() -> Optional[AgentTelemetry]:
    """Get global telemetry instance"""
    return _telemetry_instance


# Decorator for instrumenting functions

def instrument_tool(tool_name: str):
    """Decorator to instrument tool execution"""
    def decorator(func):
        async def async_wrapper(*args, **kwargs):
            telem = get_telemetry()
            call_id = None
            
            if telem:
                call_id = telem.on_tool_call_start(tool_name, {
                    "args": str(args),
                    "kwargs": str(kwargs)
                })
            
            try:
                result = await func(*args, **kwargs)
                
                if telem and call_id:
                    telem.on_tool_call_end(call_id, result=result)
                
                return result
                
            except Exception as e:
                if telem and call_id:
                    telem.on_tool_call_end(call_id, error=str(e))
                raise
        
        def sync_wrapper(*args, **kwargs):
            telem = get_telemetry()
            call_id = None
            
            if telem:
                call_id = telem.on_tool_call_start(tool_name, {
                    "args": str(args),
                    "kwargs": str(kwargs)
                })
            
            try:
                result = func(*args, **kwargs)
                
                if telem and call_id:
                    telem.on_tool_call_end(call_id, result=result)
                
                return result
                
            except Exception as e:
                if telem and call_id:
                    telem.on_tool_call_end(call_id, error=str(e))
                raise
        
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper
    
    return decorator
