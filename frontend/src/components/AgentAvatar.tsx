'use client';

import { motion } from 'framer-motion';
import { useAgentStore } from '@/store/agentStore';
import { AgentState } from '@/types';
import { 
  Activity, 
  Brain, 
  Cpu, 
  Wrench, 
  AlertTriangle, 
  Pause 
} from 'lucide-react';

const stateConfig: Record<AgentState, {
  icon: React.ReactNode;
  label: string;
  color: string;
  animation: string;
}> = {
  idle: {
    icon: <Activity size={48} />,
    label: 'IDLE',
    color: 'text-gray-500',
    animation: 'animate-pulse'
  },
  thinking: {
    icon: <Brain size={48} />,
    label: 'THINKING',
    color: 'text-cyan-400',
    animation: 'animate-spin-slow'
  },
  working: {
    icon: <Cpu size={48} />,
    label: 'WORKING',
    color: 'text-green-400',
    animation: 'animate-pulse-fast'
  },
  tool_execution: {
    icon: <Wrench size={48} />,
    label: 'TOOL EXEC',
    color: 'text-yellow-400',
    animation: 'animate-bounce'
  },
  error: {
    icon: <AlertTriangle size={48} />,
    label: 'ERROR',
    color: 'text-red-500',
    animation: 'animate-pulse-red'
  },
  waiting_input: {
    icon: <Pause size={48} />,
    label: 'WAITING',
    color: 'text-purple-400',
    animation: 'animate-pulse'
  }
};

export function AgentAvatar() {
  const { agentState, selectedAgent } = useAgentStore();
  const config = stateConfig[agentState] || stateConfig.idle;

  return (
    <div className="glass-panel p-6 glow-cyan">
      <div className="flex flex-col items-center">
        {/* Avatar Container */}
        <motion.div
          className={`relative w-32 h-32 rounded-full flex items-center justify-center border-2 border-cyan-500/30 bg-gradient-to-br from-cyan-500/10 to-blue-600/10 ${config.animation}`}
          animate={{
            boxShadow: [
              '0 0 20px rgba(0, 240, 255, 0.2)',
              '0 0 40px rgba(0, 240, 255, 0.4)',
              '0 0 20px rgba(0, 240, 255, 0.2)',
            ]
          }}
          transition={{ duration: 2, repeat: Infinity }}
        >
          {/* Inner ring */}
          <motion.div
            className="absolute inset-2 rounded-full border border-cyan-400/20"
            animate={{ rotate: 360 }}
            transition={{ duration: 20, repeat: Infinity, ease: "linear" }}
          >
            {[...Array(8)].map((_, i) => (
              <div
                key={i}
                className="absolute w-1 h-1 bg-cyan-400 rounded-full"
                style={{
                  top: '50%',
                  left: '50%',
                  transform: `rotate(${i * 45}deg) translateX(48px)`
                }}
              />
            ))}
          </motion.div>

          {/* Icon */}
          <div className={`${config.color} filter drop-shadow-[0_0_10px_rgba(0,240,255,0.5)]`}>
            {config.icon}
          </div>

          {/* Orbital particles for thinking state */}
          {agentState === 'thinking' && (
            <>
              {[...Array(3)].map((_, i) => (
                <motion.div
                  key={i}
                  className="absolute w-2 h-2 bg-cyan-400 rounded-full"
                  animate={{
                    rotate: 360,
                  }}
                  transition={{
                    duration: 3,
                    repeat: Infinity,
                    ease: "linear",
                    delay: i * 0.3
                  }}
                  style={{
                    top: '50%',
                    left: '50%',
                    transformOrigin: `${60 + i * 10}px center`,
                  }}
                />
              ))}
            </>
          )}
        </motion.div>

        {/* State Label */}
        <div className="mt-4 text-center">
          <motion.div
            className={`text-lg font-bold ${config.color} tracking-wider`}
            key={agentState}
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
          >
            {config.label}
          </motion.div>
          <div className="text-xs text-gray-500 mt-1">
            {selectedAgent || 'No agent selected'}
          </div>
        </div>

        {/* State History Dots */}
        <div className="flex gap-1 mt-4">
          {(['idle', 'thinking', 'working', 'tool_execution', 'error', 'waiting_input'] as AgentState[]).map((state) => (
            <div
              key={state}
              className={`w-2 h-2 rounded-full transition-all ${
                state === agentState 
                  ? 'bg-cyan-400 scale-125' 
                  : 'bg-gray-700'
              }`}
              title={state}
            />
          ))}
        </div>
      </div>
    </div>
  );
}
