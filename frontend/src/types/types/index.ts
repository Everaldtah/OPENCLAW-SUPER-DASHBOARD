export type AgentState = 
  | 'idle' 
  | 'thinking' 
  | 'working' 
  | 'tool_execution' 
  | 'error' 
  | 'waiting_input';

export type ProcessStatus = 
  | 'pending' 
  | 'running' 
  | 'completed' 
  | 'failed' 
  | 'cancelled';

export type LogLevel = 
  | 'debug' 
  | 'info' 
  | 'warning' 
  | 'error' 
  | 'critical';

export type AlertSeverity = 
  | 'low' 
  | 'medium' 
  | 'high' 
  | 'critical';

export interface ProcessInfo {
  id: string;
  name: string;
  parent_id?: string;
  status: ProcessStatus;
  start_time: string;
  end_time?: string;
  progress: number;
  output?: string;
  error?: string;
  metadata?: Record<string, any>;
}

export interface TaskInfo {
  id: string;
  title: string;
  description?: string;
  status: ProcessStatus;
  priority: number;
  created_at: string;
  started_at?: string;
  completed_at?: string;
  processes: ProcessInfo[];
  subtasks: TaskInfo[];
}

export interface ReasoningStage {
  name: string;
  status: ProcessStatus;
  start_time?: string;
  end_time?: string;
  details?: string;
}

export interface LogEntry {
  timestamp: string;
  level: LogLevel;
  source: string;
  message: string;
  metadata?: Record<string, any>;
}

export interface MemoryEntry {
  id: string;
  type: 'short_term' | 'working' | 'retrieved';
  content: string;
  timestamp: string;
  importance: number;
  metadata?: Record<string, any>;
}

export interface Alert {
  id: string;
  severity: AlertSeverity;
  title: string;
  message: string;
  timestamp: string;
  acknowledged: boolean;
  source: string;
}

export interface ResourceMetrics {
  timestamp: string;
  cpu_percent: number;
  cpu_cores: number[];
  memory_percent: number;
  memory_used_mb: number;
  memory_total_mb: number;
  vram_percent?: number;
  vram_used_mb?: number;
  vram_total_mb?: number;
  network_sent_mb: number;
  network_recv_mb: number;
  disk_read_mb: number;
  disk_write_mb: number;
}

export interface ToolExecution {
  id: string;
  tool_name: string;
  params: Record<string, any>;
  start_time: string;
  end_time?: string;
  status: ProcessStatus;
  result?: string;
  error?: string;
}

export interface AgentTelemetry {
  agent_id: string;
  timestamp: string;
  state: AgentState;
  current_task?: TaskInfo;
  reasoning_pipeline?: {
    task_id: string;
    stages: ReasoningStage[];
    current_stage: number;
  };
  active_processes: ProcessInfo[];
  recent_logs: LogEntry[];
  memory_entries: MemoryEntry[];
  tool_executions: ToolExecution[];
  resource_metrics?: ResourceMetrics;
  alerts: Alert[];
}
