from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Literal
from datetime import datetime
from enum import Enum

class AgentState(str, Enum):
    IDLE = "idle"
    THINKING = "thinking"
    WORKING = "working"
    TOOL_EXECUTION = "tool_execution"
    ERROR = "error"
    WAITING_INPUT = "waiting_input"

class ProcessStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class LogLevel(str, Enum):
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class AlertSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

# Agent State Model
class AgentStateUpdate(BaseModel):
    agent_id: str
    state: AgentState
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)

# Process/Subtask Model
class ProcessInfo(BaseModel):
    id: str
    name: str
    parent_id: Optional[str] = None
    status: ProcessStatus
    start_time: datetime
    end_time: Optional[datetime] = None
    progress: float = Field(ge=0, le=100, default=0)
    output: Optional[str] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

# Task Model
class TaskInfo(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    status: ProcessStatus
    priority: int = Field(ge=1, le=10, default=5)
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    processes: List[ProcessInfo] = Field(default_factory=list)
    subtasks: List['TaskInfo'] = Field(default_factory=list)

# Reasoning Pipeline Stage
class ReasoningStage(BaseModel):
    name: str
    status: ProcessStatus
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    details: Optional[str] = None

class ReasoningPipeline(BaseModel):
    task_id: str
    stages: List[ReasoningStage]
    current_stage: int = 0

# Log Entry
class LogEntry(BaseModel):
    timestamp: datetime
    level: LogLevel
    source: str
    message: str
    metadata: Dict[str, Any] = Field(default_factory=dict)

# Resource Metrics
class ResourceMetrics(BaseModel):
    timestamp: datetime
    cpu_percent: float
    cpu_cores: List[float]
    memory_percent: float
    memory_used_mb: float
    memory_total_mb: float
    vram_percent: Optional[float] = None
    vram_used_mb: Optional[float] = None
    vram_total_mb: Optional[float] = None
    network_sent_mb: float
    network_recv_mb: float
    disk_read_mb: float
    disk_write_mb: float

# Memory Entry
class MemoryEntry(BaseModel):
    id: str
    type: Literal["short_term", "working", "retrieved"]
    content: str
    timestamp: datetime
    importance: float = Field(ge=0, le=1, default=0.5)
    metadata: Dict[str, Any] = Field(default_factory=dict)

# Alert
class Alert(BaseModel):
    id: str
    severity: AlertSeverity
    title: str
    message: str
    timestamp: datetime
    acknowledged: bool = False
    source: str
    metadata: Dict[str, Any] = Field(default_factory=dict)

# Control Command
class ControlCommand(BaseModel):
    command: Literal["pause", "resume", "kill", "restart", "adjust_depth", "adjust_permissions"]
    target: str
    params: Dict[str, Any] = Field(default_factory=dict)

# Tool Execution
class ToolExecution(BaseModel):
    id: str
    tool_name: str
    params: Dict[str, Any]
    start_time: datetime
    end_time: Optional[datetime] = None
    status: ProcessStatus
    result: Optional[str] = None
    error: Optional[str] = None

# Complete Agent Telemetry
class AgentTelemetry(BaseModel):
    agent_id: str
    timestamp: datetime
    state: AgentState
    current_task: Optional[TaskInfo] = None
    reasoning_pipeline: Optional[ReasoningPipeline] = None
    active_processes: List[ProcessInfo] = Field(default_factory=list)
    recent_logs: List[LogEntry] = Field(default_factory=list)
    memory_entries: List[MemoryEntry] = Field(default_factory=list)
    tool_executions: List[ToolExecution] = Field(default_factory=list)
    resource_metrics: Optional[ResourceMetrics] = None
    alerts: List[Alert] = Field(default_factory=list)
