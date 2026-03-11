'use client';

import { useRef, useEffect } from 'react';
import { useAgentStore } from '@/store/agentStore';
import { LogEntry, LogLevel } from '@/types';
import { Terminal } from 'lucide-react';

const levelColors: Record<LogLevel, string> = {
  debug: 'text-gray-500',
  info: 'text-cyan-400',
  warning: 'text-yellow-400',
  error: 'text-red-400',
  critical: 'text-red-500 font-bold bg-red-500/10'
};

const levelIcons: Record<LogLevel, string> = {
  debug: '○',
  info: 'ℹ',
  warning: '⚠',
  error: '✗',
  critical: '⚡'
};

export function LiveLogs() {
  const { logs } = useAgentStore();
  const scrollRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [logs]);

  return (
    <div className="glass-panel p-4">
      <div className="flex items-center gap-2 mb-3">
        <Terminal className="text-cyan-400" size={18} />
        <h3 className="text-sm font-bold text-cyan-400 uppercase tracking-wider">Live Logs</h3>
        <span className="text-xs text-gray-500 ml-auto">{logs.length} entries</span>
      </div>

      <div
        ref={scrollRef}
        className="h-64 overflow-y-auto font-mono text-xs space-y-1"
        style={{ scrollBehavior: 'smooth' }}
      >
        {logs.length === 0 ? (
          <div className="text-gray-600 text-center py-8">
            No logs yet...
          </div>
        ) : (
          logs.slice(-100).map((log, index) => (
            <LogLine key={index} log={log} />
          ))
        )}
        <div className="terminal-cursor text-cyan-400" />
      </div>
    </div>
  );
}

function LogLine({ log }: { log: LogEntry }) {
  const color = levelColors[log.level];
  const icon = levelIcons[log.level];
  const time = new Date(log.timestamp).toLocaleTimeString();

  return (
    <div className={`flex gap-2 py-0.5 hover:bg-white/5 ${color}`}>
      <span className="text-gray-600 select-none">{time}</span>
      <span className="select-none">{icon}</span>
      <span className="text-gray-500">[{log.source}]</span>
      <span className="flex-1 truncate">{log.message}</span>
    </div>
  );
}
