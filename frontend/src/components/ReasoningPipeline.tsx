'use client';

import { useAgentStore } from '@/store/agentStore';
import { CheckCircle, Circle, Loader2 } from 'lucide-react';

const stages = [
  { name: 'Task Received', description: 'Input received and validated' },
  { name: 'Planning', description: 'Decomposing task into subtasks' },
  { name: 'Reasoning', description: 'Analyzing and deciding approach' },
  { name: 'Tool Selection', description: 'Choosing appropriate tools' },
  { name: 'Execution', description: 'Running tools and processes' },
  { name: 'Verification', description: 'Validating results' },
  { name: 'Memory Update', description: 'Storing learnings' },
  { name: 'Completion', description: 'Task finished' },
];

export function ReasoningPipeline() {
  const { agentState } = useAgentStore();
  const currentStage = getStageFromState(agentState);

  return (
    <div className="glass-panel p-4">
      <h3 className="text-sm font-bold text-cyan-400 uppercase tracking-wider mb-4">
        Reasoning Pipeline
      </h3>

      <div className="relative">
        {/* Vertical line */}
        <div className="absolute left-4 top-0 bottom-0 w-0.5 bg-gray-800" />

        <div className="space-y-1">
          {stages.map((stage, index) => {
            const isCompleted = index < currentStage;
            const isActive = index === currentStage;
            const isPending = index > currentStage;

            return (
              <div
                key={stage.name}
                className={`
                  relative flex items-center gap-3 p-2 rounded transition-all
                  ${isActive ? 'bg-cyan-500/10 border-l-2 border-cyan-400' : ''}
                  ${isCompleted ? 'opacity-50' : ''}
                `}
              >
                {/* Status Icon */}
                <div className={`
                  relative z-10 w-8 h-8 rounded-full flex items-center justify-center
                  ${isCompleted ? 'bg-green-500 text-white' : ''}
                  ${isActive ? 'bg-cyan-500 text-white animate-pulse' : ''}
                  ${isPending ? 'bg-gray-800 text-gray-500' : ''}
                `}>
                  {isCompleted && <CheckCircle size={16} />}
                  {isActive && <Loader2 size={16} className="animate-spin" />}
                  {isPending && <Circle size={16} />}
                </div>

                {/* Stage Info */}
                <div className="flex-1">
                  <div className={`
                    text-sm font-medium
                    ${isActive ? 'text-cyan-400' : 'text-gray-300'}
                    ${isCompleted ? 'text-gray-500 line-through' : ''}
                  `}>
                    {stage.name}
                  </div>
                  <div className="text-xs text-gray-500">
                    {stage.description}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

function getStageFromState(state: string): number {
  const mapping: Record<string, number> = {
    'idle': -1,
    'thinking': 2,
    'working': 4,
    'tool_execution': 4,
    'waiting_input': 6,
    'error': 4,
  };
  return mapping[state] ?? 0;
}
