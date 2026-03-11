'use client';

import { useAgentStore } from '@/store/agentStore';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  AreaChart,
  Area
} from 'recharts';
import { Cpu, HardDrive, Network, MemoryStick } from 'lucide-react';

export function ResourceMonitor() {
  const { resourceMetrics } = useAgentStore();

  // Format data for charts
  const data = resourceMetrics.map((m) => ({
    time: new Date(m.timestamp).toLocaleTimeString(),
    cpu: m.cpu_percent.toFixed(1),
    memory: m.memory_percent.toFixed(1),
    network: ((m.network_sent_mb + m.network_recv_mb) / 1024).toFixed(2),
  }));

  const latest = resourceMetrics[resourceMetrics.length - 1];

  return (
    <div className="glass-panel p-4">
      <div className="flex items-center gap-2 mb-4">
        <Cpu className="text-cyan-400" size={18} />
        <h3 className="text-sm font-bold text-cyan-400 uppercase tracking-wider">Resources</h3>
      </div>

      {/* Stats Grid */}
      {latest && (
        <div className="grid grid-cols-2 gap-2 mb-4">
          <StatCard
            icon={<Cpu size={16} />}
            label="CPU"
            value={`${latest.cpu_percent.toFixed(1)}%`}
            color="text-cyan-400"
          />
          <StatCard
            icon={<MemoryStick size={16} />}
            label="RAM"
            value={`${latest.memory_percent.toFixed(1)}%`}
            color="text-green-400"
          />
          <StatCard
            icon={<HardDrive size={16} />}
            label="Disk I/O"
            value={`${(latest.disk_read_mb + latest.disk_write_mb).toFixed(0)} MB/s`}
            color="text-yellow-400"
          />
          <StatCard
            icon={<Network size={16} />}
            label="Network"
            value={`${((latest.network_recv_mb + latest.network_sent_mb) / 1024).toFixed(1)} GB`}
            color="text-purple-400"
          />
        </div>
      )}

      {/* Charts */}
      <div className="h-32 mb-2">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data}>
            <defs>
              <linearGradient id="cpuGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#00f0ff" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#00f0ff" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#2a2a3a" />
            <XAxis dataKey="time" hide />
            <YAxis domain={[0, 100]} hide />
            <Tooltip
              contentStyle={{
                backgroundColor: '#12121a',
                border: '1px solid #2a2a3a',
                borderRadius: '4px',
              }}
              labelStyle={{ color: '#a0a0b0' }}
            />
            <Area
              type="monotone"
              dataKey="cpu"
              stroke="#00f0ff"
              fillOpacity={1}
              fill="url(#cpuGradient)"
              strokeWidth={2}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>

      <div className="h-24">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#2a2a3a" />
            <XAxis dataKey="time" hide />
            <YAxis domain={[0, 100]} hide />
            <Tooltip
              contentStyle={{
                backgroundColor: '#12121a',
                border: '1px solid #2a2a3a',
              }}
            />
            <Line
              type="monotone"
              dataKey="memory"
              stroke="#00ff88"
              strokeWidth={2}
              dot={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

function StatCard({
  icon,
  label,
  value,
  color
}: {
  icon: React.ReactNode;
  label: string;
  value: string;
  color: string;
}) {
  return (
    <div className="bg-gray-900/50 rounded p-2">
      <div className={`flex items-center gap-1 ${color} mb-1`}>
        {icon}
        <span className="text-xs text-gray-400">{label}</span>
      </div>
      <div className={`text-lg font-bold ${color}`}>{value}</div>
    </div>
  );
}
