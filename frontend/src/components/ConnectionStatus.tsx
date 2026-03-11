'use client';

import { useAgentStore } from '@/store/agentStore';
import { Wifi, WifiOff } from 'lucide-react';

export function ConnectionStatus() {
  const { connected, connecting } = useAgentStore();

  return (
    <div className="flex items-center gap-2">
      {connecting ? (
        <>
          <div className="w-2 h-2 bg-yellow-400 rounded-full animate-pulse" />
          <span className="text-xs text-yellow-400">Connecting...</span>
        </>
      ) : connected ? (
        <>
          <Wifi size={14} className="text-green-400" />
          <span className="text-xs text-green-400">Connected</span>
        </>
      ) : (
        <>
          <WifiOff size={14} className="text-red-400" />
          <span className="text-xs text-red-400">Disconnected</span>
        </>
      )}
    </div>
  );
}
