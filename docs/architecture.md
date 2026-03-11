# Agent Control Dashboard - Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        AGENT CONTROL DASHBOARD                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐      WebSocket       ┌──────────────────┐     │
│  │   Frontend   │◄────────────────────►│     Backend      │     │
│  │  (Next.js)   │     JSON Events      │    (FastAPI)     │     │
│  └──────────────┘                      └──────────────────┘     │
│                                               │                  │
│                                               ▼                  │
│                                        ┌──────────────────┐     │
│                                        │  State Manager   │     │
│                                        │   (In-Memory)    │     │
│                                        └──────────────────┘     │
│                                               ▲                  │
│                                               │                  │
│  ┌───────────────────────────────────────────┴──────────┐      │
│  │              TELEMETRY INGESTION API                  │      │
│  │  POST /api/telemetry/state                            │      │
│  │  POST /api/telemetry/task                             │      │
│  │  POST /api/telemetry/log                              │      │
│  │  POST /api/telemetry/memory                           │      │
│  │  POST /api/telemetry/alert                            │      │
│  └──────────────────────────────────────────────────────┘      │
│                              ▲                                   │
│                              │                                   │
│  ┌───────────────────────────┴──────────────────────────┐      │
│  │              OPENCLOUD AGENT SDK                      │      │
│  │  • ACDClient                                          │      │
│  │  • @telemetry decorator                               │      │
│  │  • Automatic instrumentation                          │      │
│  └──────────────────────────────────────────────────────┘      │
│                              ▲                                   │
│                              │                                   │
│                     ┌────────┴────────┐                        │
│                     │   YOUR AGENT    │                        │
│                     │   (Python)      │                        │
│                     └─────────────────┘                        │
└─────────────────────────────────────────────────────────────────┘
```

## Component Architecture

### Backend Components

#### 1. WebSocket Manager (`websocket.py`)
- Manages persistent connections
- Handles subscription routing
- Broadcasts events to subscribers
- Connection lifecycle management

#### 2. State Manager (`state.py`)
- In-memory agent state storage
- Historical data retention
- State transitions tracking
- Process tree management

#### 3. Telemetry API (`main.py`)
- REST endpoints for agent data ingestion
- WebSocket endpoint for real-time updates
- Metrics collection background task
- Control command handling

### Frontend Components

#### 1. Dashboard Layout (`page.tsx`)
- 12-column grid system
- Responsive panel arrangement
- Agent selector
- Connection status

#### 2. Agent Avatar (`AgentAvatar.tsx`)
- Animated state visualization
- Framer Motion animations
- State-dependent iconography
- Glow and pulse effects

#### 3. Real-time Charts (`ResourceMonitor.tsx`)
- Recharts integration
- Live metric streaming
- CPU, RAM, Disk, Network graphs
- Gradient fills

#### 4. Terminal Logs (`LiveLogs.tsx`)
- Monospace font rendering
- Color-coded log levels
- Auto-scrolling
- Timestamps

## Data Flow

### 1. Agent Telemetry Flow

```
Agent Action
    │
    ▼
@telemetry decorator
    │
    ▼
ACDClient.send_*()
    │
    ▼
WebSocket / HTTP POST
    │
    ▼
Backend Telemetry Endpoint
    │
    ▼
State Manager Update
    │
    ▼
WebSocket Broadcast
    │
    ▼
Dashboard Re-render
```

### 2. Control Command Flow

```
User Click
    │
    ▼
ControlPanel Component
    │
    ▼
useAgentStore.sendCommand()
    │
    ▼
WebSocket Message
    │
    ▼
Backend Command Handler
    │
    ▼
Broadcast to Agent
    │
    ▼
Agent Action
```

## State Management

### Frontend (Zustand)
```typescript
interface AgentStore {
  // Connection
  ws: WebSocket | null;
  connected: boolean;
  
  // Agents
  agents: Agent[];
  selectedAgent: string | null;
  
  // State
  agentState: AgentState;
  currentTask: TaskInfo | null;
  processes: ProcessInfo[];
  logs: LogEntry[];
  memory: MemoryEntry[];
  alerts: Alert[];
  resourceMetrics: ResourceMetrics[];
}
```

### Backend (In-Memory)
```python
self.agents: Dict[str, Dict] = {
    agent_id: {
        "state": AgentState,
        "state_history": deque,
        "current_task": TaskInfo,
        "tasks": deque,
        "processes": dict,
        "logs": deque,
        "memory": deque,
        "alerts": deque,
        "resource_metrics": deque,
    }
}
```

## WebSocket Protocol

### Connection
```javascript
// Client connects
ws://localhost:8080/ws/{connection_id}?agent_id={agent_id}

// Server responds
{
  "type": "connection_established",
  "connection_id": "conn-123",
  "timestamp": "2026-03-07T19:30:00Z"
}
```

### Subscription
```javascript
// Subscribe to specific agent
{
  "type": "subscribe",
  "agent_id": "agent-456"
}
```

### Events
```javascript
// State update
{
  "type": "state_update",
  "agent_id": "agent-456",
  "data": { ... }
}

// Log entry
{
  "type": "log",
  "agent_id": "agent-456",
  "data": { ... }
}

// Resource metrics
{
  "type": "resource_metrics",
  "agent_id": "agent-456",
  "data": { ... }
}
```

## Security Considerations

1. **Authentication**: JWT tokens for API access
2. **Authorization**: Agent-level permissions
3. **Input Validation**: Pydantic models for all data
4. **Rate Limiting**: Prevent telemetry flooding
5. **CORS**: Restricted origins in production

## Scalability

### Current (Single Instance)
- In-memory state
- Single WebSocket server
- Suitable for single-agent monitoring

### Future (Distributed)
- Redis for state storage
- Horizontal backend scaling
- Load balancer for WebSockets
- Time-series DB for metrics

## Performance

### Target Metrics
- Latency: < 50ms (WebSocket round-trip)
- Throughput: 1000 events/sec per agent
- Memory: < 100MB per 1000 agents
- CPU: < 5% baseline

### Optimizations
- Batched updates
- Throttled re-renders
- Virtualized lists
- Compressed payloads
