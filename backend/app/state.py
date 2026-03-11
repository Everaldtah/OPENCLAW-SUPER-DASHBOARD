from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from collections import deque
import asyncio
from .models import (
    AgentState, AgentStateUpdate, TaskInfo, ProcessInfo, LogEntry,
    MemoryEntry, Alert, ResourceMetrics, ReasoningPipeline, ToolExecution,
    AgentTelemetry
)

class AgentStateManager:
    """Manages the state of all connected agents"""
    
    def __init__(self, max_log_history: int = 1000, max_memory_entries: int = 100):
        self.agents: Dict[str, Dict[str, Any]] = {}
        self.max_log_history = max_log_history
        self.max_memory_entries = max_memory_entries
        
    def register_agent(self, agent_id: str, metadata: dict = None):
        """Register a new agent"""
        self.agents[agent_id] = {
            "id": agent_id,
            "state": AgentState.IDLE,
            "state_history": deque(maxlen=100),
            "current_task": None,
            "tasks": deque(maxlen=50),
            "processes": {},
            "logs": deque(maxlen=self.max_log_history),
            "memory": deque(maxlen=self.max_memory_entries),
            "alerts": deque(maxlen=100),
            "reasoning_pipeline": None,
            "tool_executions": deque(maxlen=50),
            "resource_metrics": deque(maxlen=300),  # 5 minutes at 1 sample/sec
            "metadata": metadata or {},
            "connected_at": datetime.utcnow(),
            "last_update": datetime.utcnow()
        }
        
    def unregister_agent(self, agent_id: str):
        """Unregister an agent"""
        if agent_id in self.agents:
            del self.agents[agent_id]
    
    def update_agent_state(self, agent_id: str, state: AgentState, metadata: dict = None):
        """Update agent state"""
        if agent_id not in self.agents:
            self.register_agent(agent_id)
        
        agent = self.agents[agent_id]
        old_state = agent["state"]
        agent["state"] = state
        agent["last_update"] = datetime.utcnow()
        
        # Record state change in history
        agent["state_history"].append({
            "from": old_state,
            "to": state,
            "timestamp": datetime.utcnow(),
            "metadata": metadata or {}
        })
        
        # Log state change
        self.add_log(agent_id, "info", "state", f"State changed: {old_state} -> {state}", 
                     metadata={"old_state": old_state, "new_state": state})
    
    def set_current_task(self, agent_id: str, task: TaskInfo):
        """Set the current task for an agent"""
        if agent_id in self.agents:
            agent = self.agents[agent_id]
            agent["current_task"] = task
            agent["tasks"].append(task)
            agent["last_update"] = datetime.utcnow()
    
    def add_process(self, agent_id: str, process: ProcessInfo):
        """Add or update a process"""
        if agent_id in self.agents:
            agent = self.agents[agent_id]["processes"][process.id] = process
    
    def update_process(self, agent_id: str, process_id: str, **updates):
        """Update process fields"""
        if agent_id in self.agents:
            processes = self.agents[agent_id]["processes"]
            if process_id in processes:
                process = processes[process_id]
                for key, value in updates.items():
                    if hasattr(process, key):
                        setattr(process, key, value)
    
    def add_log(self, agent_id: str, level: str, source: str, message: str, metadata: dict = None):
        """Add a log entry"""
        if agent_id not in self.agents:
            self.register_agent(agent_id)
        
        log_entry = LogEntry(
            timestamp=datetime.utcnow(),
            level=level,
            source=source,
            message=message,
            metadata=metadata or {}
        )
        self.agents[agent_id]["logs"].append(log_entry)
    
    def add_memory_entry(self, agent_id: str, entry: MemoryEntry):
        """Add a memory entry"""
        if agent_id in self.agents:
            self.agents[agent_id]["memory"].append(entry)
    
    def add_alert(self, agent_id: str, alert: Alert):
        """Add an alert"""
        if agent_id not in self.agents:
            self.register_agent(agent_id)
        self.agents[agent_id]["alerts"].append(alert)
    
    def update_reasoning_pipeline(self, agent_id: str, pipeline: ReasoningPipeline):
        """Update reasoning pipeline"""
        if agent_id in self.agents:
            self.agents[agent_id]["reasoning_pipeline"] = pipeline
    
    def add_tool_execution(self, agent_id: str, execution: ToolExecution):
        """Add tool execution record"""
        if agent_id in self.agents:
            self.agents[agent_id]["tool_executions"].append(execution)
    
    def add_resource_metrics(self, agent_id: str, metrics: ResourceMetrics):
        """Add resource metrics"""
        if agent_id not in self.agents:
            self.register_agent(agent_id)
        self.agents[agent_id]["resource_metrics"].append(metrics)
    
    def get_agent_telemetry(self, agent_id: str) -> Optional[AgentTelemetry]:
        """Get complete telemetry for an agent"""
        if agent_id not in self.agents:
            return None
        
        agent = self.agents[agent_id]
        
        return AgentTelemetry(
            agent_id=agent_id,
            timestamp=datetime.utcnow(),
            state=agent["state"],
            current_task=agent["current_task"],
            reasoning_pipeline=agent["reasoning_pipeline"],
            active_processes=list(agent["processes"].values()),
            recent_logs=list(agent["logs"])[-50:],  # Last 50 logs
            memory_entries=list(agent["memory"])[-20:],  # Last 20 memory entries
            tool_executions=list(agent["tool_executions"])[-10:],
            resource_metrics=agent["resource_metrics"][-1] if agent["resource_metrics"] else None,
            alerts=list(agent["alerts"])[-10:]
        )
    
    def get_all_agents(self) -> List[Dict[str, Any]]:
        """Get list of all agents with basic info"""
        return [
            {
                "id": agent_id,
                "state": agent["state"],
                "connected_at": agent["connected_at"],
                "last_update": agent["last_update"],
                "current_task": agent["current_task"].title if agent["current_task"] else None,
                "log_count": len(agent["logs"]),
                "alert_count": len([a for a in agent["alerts"] if not a.acknowledged])
            }
            for agent_id, agent in self.agents.items()
        ]
    
    def get_agent_ids(self) -> List[str]:
        """Get list of all agent IDs"""
        return list(self.agents.keys())

# Global state manager instance
state_manager = AgentStateManager()
