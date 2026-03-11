import { create } from 'zustand';
import { AgentState, LogEntry, ResourceMetrics, MemoryEntry, Alert, TaskInfo, ProcessInfo } from '@/types';

interface Agent {
  id: string;
  state: AgentState;
  connectedAt: string;
  lastUpdate: string;
  currentTask?: string;
  logCount: number;
  alertCount: number;
}

interface AgentStore {
  // Connection
  ws: WebSocket | null;
  connected: boolean;
  connecting: boolean;
  
  // Agents
  agents: Agent[];
  selectedAgent: string | null;
  
  // Agent State
  agentState: AgentState;
  currentTask: TaskInfo | null;
  processes: ProcessInfo[];
  logs: LogEntry[];
  memory: MemoryEntry[];
  alerts: Alert[];
  resourceMetrics: ResourceMetrics[];
  
  // Actions
  connect: () => void;
  disconnect: () => void;
  selectAgent: (agentId: string) => void;
  sendCommand: (command: string, params?: object) => void;
  
  // Updates
  setAgents: (agents: Agent[]) => void;
  updateAgentState: (state: AgentState) => void;
  updateTask: (task: TaskInfo) => void;
  addProcess: (process: ProcessInfo) => void;
  addLog: (log: LogEntry) => void;
  addMemory: (entry: MemoryEntry) => void;
  addAlert: (alert: Alert) => void;
  updateResourceMetrics: (metrics: ResourceMetrics) => void;
}

export const useAgentStore = create<AgentStore>((set, get) => ({
  // Initial state
  ws: null,
  connected: false,
  connecting: false,
  agents: [],
  selectedAgent: null,
  agentState: 'idle',
  currentTask: null,
  processes: [],
  logs: [],
  memory: [],
  alerts: [],
  resourceMetrics: [],

  connect: () => {
    const { ws, connecting } = get();
    if (ws || connecting) return;

    set({ connecting: true });

    const connectionId = `dashboard-${Date.now()}`;
    const websocket = new WebSocket(`ws://localhost:8080/ws/${connectionId}`);

    websocket.onopen = () => {
      console.log('[ACD] Connected to agent control dashboard');
      set({ ws: websocket, connected: true, connecting: false });
    };

    websocket.onclose = () => {
      console.log('[ACD] Disconnected from dashboard');
      set({ ws: null, connected: false });
      // Auto-reconnect after 3 seconds
      setTimeout(() => get().connect(), 3000);
    };

    websocket.onerror = (error) => {
      console.error('[ACD] WebSocket error:', error);
    };

    websocket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      handleMessage(data, set, get);
    };

    set({ ws: websocket });
  },

  disconnect: () => {
    const { ws } = get();
    if (ws) {
      ws.close();
      set({ ws: null, connected: false });
    }
  },

  selectAgent: (agentId: string) => {
    const { ws } = get();
    set({ selectedAgent: agentId });
    
    // Subscribe to specific agent
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({
        type: 'subscribe',
        agent_id: agentId
      }));
    }
  },

  sendCommand: (command: string, params = {}) => {
    const { ws, selectedAgent } = get();
    if (!ws || ws.readyState !== WebSocket.OPEN || !selectedAgent) return;

    ws.send(JSON.stringify({
      type: 'control_command',
      command: {
        command,
        target: selectedAgent,
        params
      }
    }));
  },

  setAgents: (agents) => set({ agents }),
  updateAgentState: (state) => set({ agentState: state }),
  updateTask: (task) => set({ currentTask: task }),
  addProcess: (process) => set((state) => ({
    processes: [...state.processes, process].slice(-50)
  })),
  addLog: (log) => set((state) => ({
    logs: [...state.logs, log].slice(-500)
  })),
  addMemory: (entry) => set((state) => ({
    memory: [...state.memory, entry].slice(-100)
  })),
  addAlert: (alert) => set((state) => ({
    alerts: [...state.alerts, alert].slice(-50)
  })),
  updateResourceMetrics: (metrics) => set((state) => ({
    resourceMetrics: [...state.resourceMetrics, metrics].slice(-300)
  })),
}));

function handleMessage(data: any, set: any, get: any) {
  switch (data.type) {
    case 'connection_established':
      // Fetch initial agent list
      fetch('http://localhost:8080/api/agents')
        .then(res => res.json())
        .then(data => set({ agents: data.agents }));
      break;

    case 'state_update':
      set({ agentState: data.data.state });
      break;

    case 'task_update':
      set({ currentTask: data.data });
      break;

    case 'process_update':
      get().addProcess(data.data);
      break;

    case 'log':
      get().addLog(data.data);
      break;

    case 'memory_update':
      get().addMemory(data.data);
      break;

    case 'alert':
      get().addAlert(data.data);
      break;

    case 'resource_metrics':
      get().updateResourceMetrics(data.data);
      break;

    default:
      console.log('[ACD] Unknown message type:', data.type);
  }
}
