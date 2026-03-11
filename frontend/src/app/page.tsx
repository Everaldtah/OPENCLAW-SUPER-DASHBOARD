'use client';

import { useEffect } from 'react';
import { AgentAvatar } from '@/components/AgentAvatar';
import { CurrentTaskPanel } from '@/components/CurrentTaskPanel';
import { ReasoningPipeline } from '@/components/ReasoningPipeline';
import { TaskGraph } from '@/components/TaskGraph';
import { LiveLogs } from '@/components/LiveLogs';
import { ResourceMonitor } from '@/components/ResourceMonitor';
import { MemoryViewer } from '@/components/MemoryViewer';
import { SystemAlerts } from '@/components/SystemAlerts';
import { ControlPanel } from '@/components/ControlPanel';
import { ConnectionStatus } from '@/components/ConnectionStatus';
import { useAgentStore } from '@/store/agentStore';

export default function Dashboard() {
  const { connect, disconnect, selectedAgent } = useAgentStore();

  useEffect(() => {
    connect();
    return () => disconnect();
  }, [connect, disconnect]);

  return (
    <main className="min-h-screen p-4">
      {/* Header */}
      <header className="mb-6 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <h1 className="text-2xl font-bold tracking-wider">
            <span className="text-cyan-400 glow-text-cyan">AGENT</span>
            <span className="text-white">::</span>
            <span className="text-gray-400">CONTROL</span>
          </h1>
          <ConnectionStatus />
        </div>
        <div className="flex items-center gap-4">
          <AgentSelector />
          <div className="text-xs text-gray-500">
            v1.0.0 | OpenCloud Runtime
          </div>
        </div>
      </header>

      {/* Main Grid */}
      <div className="grid grid-cols-12 gap-4">
        {/* Left Column - Agent & Controls */}
        <div className="col-span-3 space-y-4">
          <AgentAvatar />
          <ControlPanel />
          <SystemAlerts />
        </div>

        {/* Center Column - Task & Pipeline */}
        <div className="col-span-6 space-y-4">
          <CurrentTaskPanel />
          <ReasoningPipeline />
          <TaskGraph />
        </div>

        {/* Right Column - Logs & Resources */}
        <div className="col-span-3 space-y-4">
          <ResourceMonitor />
          <MemoryViewer />
          <LiveLogs />
        </div>
      </div>
    </main>
  );
}

function AgentSelector() {
  const { agents, selectedAgent, selectAgent } = useAgentStore();

  return (
    <select
      value={selectedAgent || ''}
      onChange={(e) => selectAgent(e.target.value)}
      className="bg-gray-900 border border-gray-700 rounded px-3 py-1 text-sm text-cyan-400 focus:outline-none focus:border-cyan-400"
    >
      <option value="">Select Agent</option>
      {agents.map((agent) => (
        <option key={agent.id} value={agent.id}>
          {agent.id} ({agent.state})
        </option>
      ))}
    </select>
  );
}
