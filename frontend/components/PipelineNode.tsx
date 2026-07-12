"use client";

import { Handle, Position, NodeProps } from "reactflow";

const dotColor: Record<string, string> = {
  extract: "bg-cyan",
  transform: "bg-amber",
  load: "bg-violet",
};

export default function PipelineNode({ data, selected }: NodeProps) {
  return (
    <div
      className={`w-48 rounded-xl bg-panel border ${
        selected ? "border-amber shadow-[0_0_0_1px_#F0A93A]" : "border-line"
      } ${data.status === "running" ? "border-cyan shadow-[0_0_0_1px_#3FD5C8]" : ""} shadow-lg text-xs`}
    >
      {data.type !== "extract" && (
        <Handle type="target" position={Position.Left} className="!w-2.5 !h-2.5 !bg-panel2 !border-2 !border-gray-500" />
      )}
      <div className="flex items-center gap-2 px-2.5 py-2 border-b border-line/60">
        <span className={`w-1.5 h-1.5 rounded-full ${dotColor[data.type]}`} />
        <span className="font-semibold truncate">{data.name}</span>
      </div>
      <div className="px-2.5 py-2 text-gray-400">
        <div className="text-[9px] uppercase font-mono text-gray-600">{data.type}</div>
        {data.rows != null && (
          <div className="flex justify-between mt-1.5 font-mono text-[10px] text-gray-500">
            <span>rows</span>
            <span className="text-cyan font-semibold">{data.rows.toLocaleString()}</span>
          </div>
        )}
      </div>
      {data.type !== "load" && (
        <Handle type="source" position={Position.Right} className="!w-2.5 !h-2.5 !bg-panel2 !border-2 !border-gray-500" />
      )}
    </div>
  );
}
