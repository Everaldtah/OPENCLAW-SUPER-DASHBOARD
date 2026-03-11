# Agent Control Dashboard - API Specification

## Base URL
```
http://localhost:8080
```

## WebSocket Endpoint
```
ws://localhost:8080/ws/{connection_id}
```

Query Parameters:
- `agent_id` (optional): Filter events for specific agent

---

## REST API Endpoints

### Health Check
```http
GET /health
```

Response:
```json
{
  "status": "healthy",
  "timestamp": "2026-03-07T19:30:00Z",
  "connected_agents": 5,
  "websocket_connections": 3
}
```

---

### Agent Management

#### List All Agents
```http
GET /api/agents
```

Response:
```json
{
  "agents": [
    {
      "id": "agent-001",
      "state": "working",
      "connected_at": "2026-03-07T19:00:00Z",
      "last_update": "2026-03-07T19:30:00Z",
      "current_task": "Processing user query",
      "log_count": 150,
      "alert_count": 2
    }
  ]
}
```

#### Get Agent Telemetry
```http
GET /api/agents/{agent_id}/telemetry
```

Response: [AgentTelemetry Model](#agenttelemetry-model)

#### Get Agent Logs
```http
GET /api/agents/{agent_id}/logs?limit=100
```

Query Parameters:
- `limit` (optional): Number of logs to return (default: 100, max: 500)

Response:
```json
{
  "logs": [
    {
      "timestamp": "2026-03-07T19:30:00Z",
      "level": "info",
      "source": "process",
      "message": "Task completed successfully"
    }
  ]
}
```

#### Get Agent Memory
```http
GET /api/agents/{agent_id}/memory?limit=50
```

Query Parameters:
- `limit` (optional): Number of memory entries (default: 50)

#### Get Agent Alerts
```http
GET /api/agents/{agent_id}/alerts?acknowledged=false
```

Query Parameters:
- `acknowledged` (optional): Filter by acknowledgment status

#### Acknowledge Alert
```http
POST /api/agents/{agent_id}/alerts/{alert_id}/acknowledge
```

Response:
```json
{
  "status": "acknowledged"
}
```

---

### Telemetry Ingestion

All telemetry endpoints accept POST requests with JSON payloads.

#### State Update
```http
POST /api/telemetry/state
```

Request Body:
```json
{
  "agent_id": "agent-001",
  "state": "thinking",
  "timestamp": "2026-03-07T19:30:00Z",
  "metadata": {
    "reason": "Analyzing query"
  }
}
```

#### Task Update
```http
POST /api/telemetry/task
```

Request Body:
```json
{
  "id": "task-001",
  "title": "Process user query",
  "description": "Analyzing and responding to user input",
  "status": "running",
  "priority": 5,
  "created_at": "2026-03-07T19:30:00Z",
  "started_at": "2026-03-07T19:30:01Z",
  "processes": [],
  "subtasks": []
}
```

#### Process Update
```http
POST /api/telemetry/process
```

Request Body:
```json
{
  "id": "proc-001",
  "name": "web_search",
  "status": "running",
  "start_time": "2026-03-07T19:30:00Z",
  "progress": 45,
  "output": "Found 10 results"
}
```

#### Log Entry
```http
POST /api/telemetry/log
```

Request Body:
```json
{
  "timestamp": "2026-03-07T19:30:00Z",
  "level": "info",
  "source": "tool",
  "message": "Executing web search",
  "metadata": {
    "query": "python async"
  }
}
```

#### Memory Entry
```http
POST /api/telemetry/memory
```

Request Body:
```json
{
  "id": "mem-001",
  "type": "working",
  "content": "User asked about Python async patterns",
  "timestamp": "2026-03-07T19:30:00Z",
  "importance": 0.8,
  "metadata": {}
}
```

#### Alert
```http
POST /api/telemetry/alert
```

Request Body:
```json
{
  "id": "alert-001",
  "severity": "high",
  "title": "Tool Timeout",
  "message": "web_search tool timed out after 30s",
  "timestamp": "2026-03-07T19:30:00Z",
  "source": "agent-001",
  "metadata": {}
}
```

#### Reasoning Pipeline
```http
POST /api/telemetry/reasoning
```

Request Body:
```json
{
  "task_id": "task-001",
  "stages": [
    {
      "name": "Task Received",
      "status": "completed",
      "start_time": "2026-03-07T19:30:00Z",
      "end_time": "2026-03-07T19:30:01Z"
    }
  ],
  "current_stage": 2
}
```

#### Tool Execution
```http
POST /api/telemetry/tool
```

Request Body:
```json
{
  "id": "tool-001",
  "tool_name": "web_search",
  "params": {
    "query": "python async"
  },
  "start_time": "2026-03-07T19:30:00Z",
  "status": "running"
}
```

---

## WebSocket Protocol

### Client to Server

#### Subscribe to Agent
```json
{
  "type": "subscribe",
  "agent_id": "agent-001"
}
```

#### Send Control Command
```json
{
  "type": "control_command",
  "command": {
    "command": "pause",
    "target": "agent-001",
    "params": {}
  }
}
```

### Server to Client

#### State Update
```json
{
  "type": "state_update",
  "agent_id": "agent-001",
  "data": {
    "agent_id": "agent-001",
    "state": "working",
    "timestamp": "2026-03-07T19:30:00Z",
    "metadata": {}
  }
}
```

#### Task Update
```json
{
  "type": "task_update",
  "agent_id": "agent-001",
  "data": {
    "id": "task-001",
    "title": "Process query",
    "status": "running"
  }
}
```

#### Process Update
```json
{
  "type": "process_update",
  "agent_id": "agent-001",
  "data": {
    "id": "proc-001",
    "name": "web_search",
    "status": "running",
    "progress": 50
  }
}
```

#### Log Entry
```json
{
  "type": "log",
  "agent_id": "agent-001",
  "data": {
    "timestamp": "2026-03-07T19:30:00Z",
    "level": "info",
    "source": "process",
    "message": "Task completed"
  }
}
```

#### Memory Update
```json
{
  "type": "memory_update",
  "agent_id": "agent-001",
  "data": {
    "id": "mem-001",
    "type": "working",
    "content": "Important context"
  }
}
```

#### Alert
```json
{
  "type": "alert",
  "agent_id": "agent-001",
  "data": {
    "id": "alert-001",
    "severity": "high",
    "title": "Tool Timeout",
    "message": "..."
  }
}
```

#### Resource Metrics
```json
{
  "type": "resource_metrics",
  "agent_id": "agent-001",
  "data": {
    "timestamp": "2026-03-07T19:30:00Z",
    "cpu_percent": 25.5,
    "memory_percent": 45.2
  }
}
```

#### Control Command (to Agent)
```json
{
  "type": "control_command",
  "command": {
    "command": "pause",
    "target": "agent-001",
    "params": {}
  }
}
```

---

## Data Models

### AgentState
```typescript
type AgentState = 
  | 'idle' 
  | 'thinking' 
  | 'working' 
  | 'tool_execution' 
  | 'error' 
  | 'waiting_input';
```

### ProcessStatus
```typescript
type ProcessStatus = 
  | 'pending' 
  | 'running' 
  | 'completed' 
  | 'failed' 
  | 'cancelled';
```

### LogLevel
```typescript
type LogLevel = 
  | 'debug' 
  | 'info' 
  | 'warning' 
  | 'error' 
  | 'critical';
```

### AlertSeverity
```typescript
type AlertSeverity = 
  | 'low' 
  | 'medium' 
  | 'high' 
  | 'critical';
```

### AgentTelemetry
```typescript
interface AgentTelemetry {
  agent_id: string;
  timestamp: string;
  state: AgentState;
  current_task?: TaskInfo;
  reasoning_pipeline?: ReasoningPipeline;
  active_processes: ProcessInfo[];
  recent_logs: LogEntry[];
  memory_entries: MemoryEntry[];
  tool_executions: ToolExecution[];
  resource_metrics?: ResourceMetrics;
  alerts: Alert[];
}
```

### ResourceMetrics
```typescript
interface ResourceMetrics {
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
```

---

## Error Responses

### 404 Not Found
```json
{
  "detail": "Agent not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "state"],
      "msg": "invalid value",
      "type": "value_error"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## Rate Limits

- Telemetry ingestion: 1000 requests/minute per agent
- WebSocket messages: 100 messages/second per connection
- REST API: 100 requests/minute per IP

---

## Authentication (Future)

```http
Authorization: Bearer {jwt_token}
```

Or via WebSocket query parameter:
```
ws://localhost:8080/ws/{connection_id}?token={jwt_token}
```
