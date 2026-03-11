'use client';

import { useAgentStore } from '@/store/agentStore';
import { ChevronRight, ChevronDown, Folder, FileText } from 'lucide-react';
import { useState } from 'react';

export function TaskGraph() {
  const { currentTask } = useAgentStore();

  if (!currentTask) {
    return (
      <div className="glass-panel p-4">
        <h3 className="text-sm font-bold text-cyan-400 uppercase tracking-wider mb-3">
          Task Graph
        </h3>
        <div className="text-gray-500 text-center py-4">No active task</div>
      </div>
    );
  }

  return (
    <div className="glass-panel p-4">
      <h3 className="text-sm font-bold text-cyan-400 uppercase tracking-wider mb-3">
        Task Graph
      </h3>

      <div className="font-mono text-sm">
        <TreeNode
          node={{
            name: currentTask.title,
            type: 'root',
            status: currentTask.status,
            children: currentTask.subtasks?.map((t) => ({
              name: t.title,
              type: 'task',
              status: t.status,
              children: t.processes?.map((p) => ({
                name: p.name,
                type: 'process',
                status: p.status,
              })),
            })),
          }}
          depth={0}
          isLast={true}
        />
      </div>
    </div>
  );
}

interface TreeNodeProps {
  node: {
    name: string;
    type: 'root' | 'task' | 'process';
    status: string;
    children?: any[];
  };
  depth: number;
  isLast: boolean;
}

function TreeNode({ node, depth, isLast }: TreeNodeProps) {
  const [expanded, setExpanded] = useState(true);
  const hasChildren = node.children && node.children.length > 0;

  const indent = depth * 20;

  const statusColors: Record<string, string> = {
    pending: 'text-yellow-400',
    running: 'text-cyan-400',
    completed: 'text-green-400',
    failed: 'text-red-400',
  };

  return (
    <div>
      <div
        className="flex items-center gap-1 py-1 hover:bg-white/5 rounded cursor-pointer"
        style={{ paddingLeft: `${indent}px` }}
        onClick={() => hasChildren && setExpanded(!expanded)}
      >
        {hasChildren ? (
          expanded ? <ChevronDown size={14} /> : <ChevronRight size={14} />
        ) : (
          <span className="w-3.5" />
        )}

        {node.type === 'root' && <Folder size={14} className="text-cyan-400" />}
        {node.type === 'task' && <Folder size={14} className="text-blue-400" />}
        {node.type === 'process' && <FileText size={14} className="text-gray-400" />}

        <span className={`ml-1 ${statusColors[node.status] || 'text-gray-300'}`}>
          {node.name}
        </span>

        <span className="text-xs text-gray-600 ml-2">
          [{node.status}]
        </span>
      </div>

      {expanded && hasChildren && (
        <div>
          {node.children?.map((child, index) => (
            <TreeNode
              key={index}
              node={child}
              depth={depth + 1}
              isLast={index === (node.children?.length || 0) - 1}
            />
          ))}
        </div>
      )}
    </div>
  );
}
