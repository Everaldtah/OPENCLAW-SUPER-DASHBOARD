'use client';

import { useAgentStore } from '@/store/agentStore';
import { Brain, Database, BookOpen } from 'lucide-react';
import { useState } from 'react';

const typeIcons = {
  short_term: Brain,
  working: Database,
  retrieved: BookOpen,
};

const typeLabels = {
  short_term: 'Short Term',
  working: 'Working',
  retrieved: 'Retrieved',
};

export function MemoryViewer() {
  const { memory } = useAgentStore();
  const [selectedType, setSelectedType] = useState<string | null>(null);

  const filteredMemory = selectedType
    ? memory.filter((m) => m.type === selectedType)
    : memory;

  return (
    <div className="glass-panel p-4">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <Brain className="text-cyan-400" size={18} />
          <h3 className="text-sm font-bold text-cyan-400 uppercase tracking-wider">Memory</h3>
        </div>
        <span className="text-xs text-gray-500">{memory.length} entries</span>
      </div>

      {/* Type Filter */}
      <div className="flex gap-1 mb-3">
        {(['short_term', 'working', 'retrieved'] as const).map((type) => {
          const Icon = typeIcons[type];
          const count = memory.filter((m) => m.type === type).length;
          
          return (
            <button
              key={type}
              onClick={() => setSelectedType(selectedType === type ? null : type)}
              className={`
                flex items-center gap-1 px-2 py-1 rounded text-xs transition-all
                ${selectedType === type 
                  ? 'bg-cyan-500/20 text-cyan-400 border border-cyan-500/30' 
                  : 'bg-gray-800/50 text-gray-400 hover:bg-gray-700/50'}
              `}
            >
              <Icon size={12} />
              <span>{typeLabels[type]} ({count})</span>
            </button>
          );
        })}
      </div>

      {/* Memory Entries */}
      <div className="h-48 overflow-y-auto space-y-2">
        {filteredMemory.length === 0 ? (
          <div className="text-gray-500 text-center py-8">No memory entries</div>
        ) : (
          filteredMemory.slice(-20).reverse().map((entry) => (
            <MemoryCard key={entry.id} entry={entry} />
          ))
        )}
      </div>
    </div>
  );
}

function MemoryCard({ entry }: { entry: any }) {
  const Icon = typeIcons[entry.type as keyof typeof typeIcons] || Brain;

  return (
    <div className="bg-gray-900/50 rounded p-3 hover:bg-gray-800/50 transition-all">
      <div className="flex items-start gap-2">
        <Icon size={14} className="text-cyan-400 mt-0.5" />
        <div className="flex-1 min-w-0">
          <p className="text-xs text-gray-300 truncate">{entry.content}</p>
          <div className="flex items-center gap-2 mt-1">
            <span className="text-[10px] text-gray-500">
              {new Date(entry.timestamp).toLocaleTimeString()}
            </span>
            <div className="flex-1 bg-gray-800 rounded-full h-1">
              <div
                className="bg-cyan-400 h-1 rounded-full"
                style={{ width: `${entry.importance * 100}%` }}
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
