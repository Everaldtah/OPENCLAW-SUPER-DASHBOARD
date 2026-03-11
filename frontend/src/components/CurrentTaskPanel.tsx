'use client';

import { useAgentStore } from '@/store/agentStore';
import { ProcessInfo, TaskInfo } from '@/types';
import { CheckCircle, Circle, Clock, XCircle, Loader2 } from 'lucide-react';

export function CurrentTaskPanel() {
  const { currentTask, processes } = useAgentStore();

  return (
    <div className="glass-panel p-4">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-sm font-bold text-cyan-400 uppercase tracking-wider">Current Task</h3>
        {currentTask && (
          <StatusBadge status={currentTask.status} />
        )}
      </div>

      {currentTask ? (
        <div className="space-y-3">
          <div>
            <h4 className="text-lg font-semibold text-white">{currentTask.title}</h4>
            {currentTask.description && (
              <p className="text-sm text-gray-400 mt-1">{currentTask.description}</p>
            )}
          </div>

          {/* Progress bar */}
          <div className="w-full bg-gray-800 rounded-full h-2">
            <div
              className="bg-gradient-to-r from-cyan-500 to-blue-500 h-2 rounded-full transition-all duration-500"
              style={{
                width: `${calculateProgress(currentTask, processes)}%`
              }}
            />
          </div>

          {/* Active processes */}
          <div className="space-y-1">
            {processes
              .filter((p) => p.status === 'running')
              .slice(-3)
              .map((process) => (
                <ProcessRow key={process.id} process={process} />
              ))}
          </div>
        </div>
      ) : (
        <div className="text-gray-500 text-center py-8">
          No active task
        </div>
      )}
    </div>
  );
}

function calculateProgress(task: TaskInfo, processes: ProcessInfo[]): number {
  if (task.status === 'completed') return 100;
  if (task.status === 'pending') return 0;
  
  const taskProcesses = processes.filter((p) =>
    task.processes.some((tp) => tp.id === p.id)
  );
  
  if (taskProcesses.length === 0) return 0;
  
  const avgProgress = taskProcesses.reduce((sum, p) => sum + p.progress, 0) / taskProcesses.length;
  return Math.round(avgProgress);
}

function ProcessRow({ process }: { process: ProcessInfo }) {
  return (
    <div className="flex items-center gap-2 text-sm">
      <Loader2 size={14} className="text-cyan-400 animate-spin" />
      <span className="text-gray-300">{process.name}</span>
      <span className="text-gray-500 ml-auto">{process.progress}%</span>
    </div>
  );
}

function StatusBadge({ status }: { status: string }) {
  const config = {
    pending: { icon: <Clock size={14} />, color: 'text-yellow-400', bg: 'bg-yellow-400/10' },
    running: { icon: <Loader2 size={14} className="animate-spin" />, color: 'text-cyan-400', bg: 'bg-cyan-400/10' },
    completed: { icon: <CheckCircle size={14} />, color: 'text-green-400', bg: 'bg-green-400/10' },
    failed: { icon: <XCircle size={14} />, color: 'text-red-400', bg: 'bg-red-400/10' },
  }[status] || { icon: <Circle size={14} />, color: 'text-gray-400', bg: 'bg-gray-400/10' };

  return (
    <span className={`flex items-center gap-1 px-2 py-1 rounded text-xs ${config.color} ${config.bg}`}>
      {config.icon}
      {status.toUpperCase()}
    </span>
  );
}
