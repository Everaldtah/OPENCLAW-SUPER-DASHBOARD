'use client';

import { useState } from 'react';
import { useAgentStore } from '@/store/agentStore';
import {
  Play,
  Pause,
  Square,
  RotateCcw,
  Settings,
  Shield,
  Activity
} from 'lucide-react';

export function ControlPanel() {
  const { sendCommand, selectedAgent, agentState } = useAgentStore();
  const [reasoningDepth, setReasoningDepth] = useState(5);
  const [toolPermissions, setToolPermissions] = useState({
    file: true,
    network: true,
    system: false,
    exec: false
  });

  const isDisabled = !selectedAgent;

  return (
    <div className="glass-panel p-4">
      <div className="flex items-center gap-2 mb-4">
        <Settings className="text-cyan-400" size={18} />
        <h3 className="text-sm font-bold text-cyan-400 uppercase tracking-wider">Control</h3>
      </div>

      {/* Control Buttons */}
      <div className="grid grid-cols-2 gap-2 mb-4">
        <ControlButton
          icon={<Pause size={16} />}
          label="Pause"
          onClick={() => sendCommand('pause')}
          disabled={isDisabled || agentState === 'waiting_input'}
          color="yellow"
        />
        <ControlButton
          icon={<Play size={16} />}
          label="Resume"
          onClick={() => sendCommand('resume')}
          disabled={isDisabled || agentState !== 'waiting_input'}
          color="green"
        />
        <ControlButton
          icon={<Square size={16} />}
          label="Kill Task"
          onClick={() => sendCommand('kill')}
          disabled={isDisabled}
          color="red"
        />
        <ControlButton
          icon={<RotateCcw size={16} />}
          label="Restart"
          onClick={() => sendCommand('restart')}
          disabled={isDisabled}
          color="cyan"
        />
      </div>

      {/* Reasoning Depth Slider */}
      <div className="mb-4">
        <div className="flex items-center gap-2 mb-2">
          <Activity size={14} className="text-gray-400" />
          <span className="text-xs text-gray-400">Reasoning Depth</span>
        </div>
        <input
          type="range"
          min="1"
          max="10"
          value={reasoningDepth}
          onChange={(e) => {
            const val = parseInt(e.target.value);
            setReasoningDepth(val);
            sendCommand('adjust_depth', { depth: val });
          }}
          disabled={isDisabled}
          className="w-full h-1 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-cyan-400"
        />
        <div className="flex justify-between text-xs text-gray-500 mt-1">
          <span>Fast</span>
          <span className="text-cyan-400">{reasoningDepth}</span>
          <span>Deep</span>
        </div>
      </div>

      {/* Tool Permissions */}
      <div>
        <div className="flex items-center gap-2 mb-2">
          <Shield size={14} className="text-gray-400" />
          <span className="text-xs text-gray-400">Tool Permissions</span>
        </div>

        <div className="space-y-1">
          {Object.entries(toolPermissions).map(([tool, enabled]) => (
            <label
              key={tool}
              className="flex items-center justify-between p-2 bg-gray-900/50 rounded cursor-pointer hover:bg-gray-800/50"
            >
              <span className="text-xs text-gray-300 capitalize">{tool}</span>
              <input
                type="checkbox"
                checked={enabled}
                onChange={(e) => {
                  const newPerms = { ...toolPermissions, [tool]: e.target.checked };
                  setToolPermissions(newPerms);
                  sendCommand('adjust_permissions', newPerms);
                }}
                disabled={isDisabled}
                className="w-4 h-4 rounded border-gray-600 text-cyan-400 focus:ring-cyan-400"
              />
            </label>
          ))}
        </div>
      </div>
    </div>
  );
}

function ControlButton({
  icon,
  label,
  onClick,
  disabled,
  color
}: {
  icon: React.ReactNode;
  label: string;
  onClick: () => void;
  disabled: boolean;
  color: 'green' | 'yellow' | 'red' | 'cyan';
}) {
  const colorClasses = {
    green: 'bg-green-500/20 text-green-400 hover:bg-green-500/30 border-green-500/30',
    yellow: 'bg-yellow-500/20 text-yellow-400 hover:bg-yellow-500/30 border-yellow-500/30',
    red: 'bg-red-500/20 text-red-400 hover:bg-red-500/30 border-red-500/30',
    cyan: 'bg-cyan-500/20 text-cyan-400 hover:bg-cyan-500/30 border-cyan-500/30'
  };

  return (
    <button
      onClick={onClick}
      disabled={disabled}
      className={`
        flex items-center justify-center gap-2 px-3 py-2 rounded
        border transition-all duration-200
        ${colorClasses[color]}
        ${disabled ? 'opacity-50 cursor-not-allowed' : 'hover:scale-105'}
      `}
    >
      {icon}
      <span className="text-xs font-medium">{label}</span>
    </button>
  );
}
