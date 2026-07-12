"use client";

const PALETTE: { group: string; items: { type: string; name: string }[] }[] = [
  {
    group: "Extract",
    items: [
      { type: "extract", name: "CSV File" },
      { type: "extract", name: "REST API" },
      { type: "extract", name: "Database" },
    ],
  },
  {
    group: "Transform",
    items: [
      { type: "transform", name: "Filter Rows" },
      { type: "transform", name: "Map Fields" },
      { type: "transform", name: "Aggregate" },
      { type: "transform", name: "Join" },
    ],
  },
  {
    group: "Load",
    items: [
      { type: "load", name: "Database" },
      { type: "load", name: "File Export" },
      { type: "load", name: "Webhook" },
    ],
  },
];

const dotColor: Record<string, string> = {
  extract: "bg-cyan",
  transform: "bg-amber",
  load: "bg-violet",
};

export default function Sidebar() {
  const onDragStart = (e: React.DragEvent, type: string, name: string) => {
    e.dataTransfer.setData("application/node-type", type);
    e.dataTransfer.setData("application/node-name", name);
    e.dataTransfer.effectAllowed = "move";
  };

  return (
    <aside className="w-56 shrink-0 border-r border-line bg-panel p-3 overflow-y-auto">
      {PALETTE.map((group) => (
        <div key={group.group} className="mb-4">
          <div className="text-[10px] tracking-widest uppercase text-gray-500 font-mono mb-2 px-1">
            {group.group}
          </div>
          {group.items.map((item) => (
            <div
              key={item.name}
              draggable
              onDragStart={(e) => onDragStart(e, item.type, item.name)}
              className="flex items-center gap-2 px-2.5 py-2 mb-1.5 rounded-lg bg-panel2 border border-line/60 text-xs cursor-grab hover:border-gray-500 transition"
            >
              <span className={`w-2 h-2 rounded-full ${dotColor[item.type]}`} />
              {item.name}
            </div>
          ))}
        </div>
      ))}
      <div className="mt-4 p-2.5 rounded-lg bg-panel2 border border-dashed border-line text-[11px] text-gray-400 leading-relaxed">
        Drag a step onto the canvas, connect nodes by dragging from the
        right handle to the left handle of another node, then click{" "}
        <b className="text-gray-200">Run pipeline</b>.
      </div>
    </aside>
  );
}
