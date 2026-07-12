"use client";

import { Node } from "reactflow";

const FIELD_DEFS: Record<string, { key: string; label: string; type: "text" | "select"; options?: string[] }[]> = {
  extract: [
    { key: "source", label: "Source name / URL", type: "text" },
    { key: "batchSize", label: "Batch size", type: "text" },
  ],
  transform: [
    { key: "expression", label: "Rule / expression", type: "text" },
    { key: "mode", label: "Mode", type: "select", options: ["strict", "lenient"] },
  ],
  load: [
    { key: "target", label: "Destination", type: "text" },
    { key: "writeMode", label: "Write mode", type: "select", options: ["append", "overwrite", "upsert"] },
  ],
};

export default function NodePanel({
  node,
  onChange,
}: {
  node: Node | null;
  onChange: (id: string, key: string, value: string) => void;
}) {
  if (!node) {
    return (
      <aside className="w-64 shrink-0 border-l border-line bg-panel p-4 text-xs text-gray-500 flex items-center justify-center text-center leading-relaxed">
        Select a node to edit its settings, or drag a new step in from the left.
      </aside>
    );
  }

  const fields = FIELD_DEFS[node.data.type] || [];

  return (
    <aside className="w-64 shrink-0 border-l border-line bg-panel p-4 overflow-y-auto">
      <h3 className="text-sm font-semibold mb-0.5">{node.data.name}</h3>
      <div className="text-[10px] font-mono text-gray-500 mb-4">{node.data.type} step · {node.id}</div>
      {fields.map((f) => (
        <div key={f.key} className="mb-3.5">
          <label className="block text-[11px] text-gray-400 font-semibold mb-1">{f.label}</label>
          {f.type === "select" ? (
            <select
              className="w-full bg-panel2 border border-line rounded-md px-2.5 py-1.5 text-xs"
              value={node.data.config?.[f.key] || f.options?.[0]}
              onChange={(e) => onChange(node.id, f.key, e.target.value)}
            >
              {f.options?.map((o) => (
                <option key={o}>{o}</option>
              ))}
            </select>
          ) : (
            <input
              className="w-full bg-panel2 border border-line rounded-md px-2.5 py-1.5 text-xs"
              value={node.data.config?.[f.key] || ""}
              onChange={(e) => onChange(node.id, f.key, e.target.value)}
            />
          )}
        </div>
      ))}
    </aside>
  );
}
