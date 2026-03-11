'use client';

import { useAgentStore } from '@/store/agentStore';
import { AlertTriangle, X, Check } from 'lucide-react';
import { useState } from 'react';
import { AlertSeverity } from '@/types';

const severityConfig: Record<AlertSeverity, { color: string; bg: string; icon: any }> = {
  low: { color: 'text-blue-400', bg: 'bg-blue-400/10', icon: AlertTriangle },
  medium: { color: 'text-yellow-400', bg: 'bg-yellow-400/10', icon: AlertTriangle },
  high: { color: 'text-orange-400', bg: 'bg-orange-400/10', icon: AlertTriangle },
  critical: { color: 'text-red-400', bg: 'bg-red-400/10', icon: AlertTriangle },
};

export function SystemAlerts() {
  const { alerts, selectedAgent } = useAgentStore();
  const [showAcknowledged, setShowAcknowledged] = useState(false);

  const filteredAlerts = alerts.filter((a) =>
    showAcknowledged ? true : !a.acknowledged
  );

  const unacknowledgedCount = alerts.filter((a) => !a.acknowledged).length;

  return (
    <div className="glass-panel p-4">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <AlertTriangle className="text-red-400" size={18} />
          <h3 className="text-sm font-bold text-red-400 uppercase tracking-wider">Alerts</h3>
          {unacknowledgedCount > 0 && (
            <span className="bg-red-500 text-white text-xs px-2 py-0.5 rounded-full">
              {unacknowledgedCount}
            </span>
          )}
        </div>

        <label className="flex items-center gap-1 text-xs text-gray-400 cursor-pointer">
          <input
            type="checkbox"
            checked={showAcknowledged}
            onChange={(e) => setShowAcknowledged(e.target.checked)}
            className="rounded border-gray-600"
          />
          Show ack'd
        </label>
      </div>

      <div className="h-40 overflow-y-auto space-y-2">
        {filteredAlerts.length === 0 ? (
          <div className="text-gray-500 text-center py-8">No alerts</div>
        ) : (
          filteredAlerts.slice(-10).reverse().map((alert) => (
            <AlertCard key={alert.id} alert={alert} />
          ))
        )}
      </div>
    </div>
  );
}

function AlertCard({ alert }: { alert: any }) {
  const config = severityConfig[alert.severity as AlertSeverity];
  const Icon = config.icon;
  const { sendCommand } = useAgentStore();

  const handleAcknowledge = () => {
    sendCommand('acknowledge_alert', { alert_id: alert.id });
  };

  return (
    <div className={`${config.bg} rounded p-2 ${alert.acknowledged ? 'opacity-50' : ''}`}>
      <div className="flex items-start gap-2">
        <Icon size={14} className={config.color} />
        <div className="flex-1 min-w-0">
          <div className={`text-xs font-semibold ${config.color}`}>
            {alert.title}
          </div>
          <div className="text-[10px] text-gray-400 truncate">
            {alert.message}
          </div>
          <div className="flex items-center justify-between mt-1">
            <span className="text-[10px] text-gray-500">
              {new Date(alert.timestamp).toLocaleTimeString()}
            </span>
            
            {!alert.acknowledged && (
              <button
                onClick={handleAcknowledge}
                className="text-[10px] text-gray-400 hover:text-green-400 flex items-center gap-0.5"
              >
                <Check size={10} /> Ack
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
