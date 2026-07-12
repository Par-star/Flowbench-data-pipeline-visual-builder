"use client";

import { useCallback, useRef, useState } from "react";
import ReactFlow, {
  Background,
  Connection,
  Edge,
  Node,
  addEdge,
  useEdgesState,
  useNodesState,
  ReactFlowProvider,
  ReactFlowInstance,
} from "reactflow";
import "reactflow/dist/style.css";

import Sidebar from "./Sidebar";
import NodePanel from "./NodePanel";
import PipelineNode from "./PipelineNode";
import {
  createWorkflow,
  executeWorkflow,
  RunLogEntry,
  updateWorkflow,
} from "../lib/api";

const nodeTypes = { pipeline: PipelineNode };

let idCounter = 1;
const nextId = () => `node_${idCounter++}`;

const initialNodes: Node[] = [
  { id: "node_1", type: "pipeline", position: { x: 40, y: 80 }, data: { type: "extract", name: "CSV File", config: { source: "orders.csv", batchSize: "2000" } } },
  { id: "node_2", type: "pipeline", position: { x: 320, y: 80 }, data: { type: "transform", name: "Filter Rows", config: { expression: "value > 0", mode: "lenient" } } },
  { id: "node_3", type: "pipeline", position: { x: 600, y: 80 }, data: { type: "load", name: "Database", config: { target: "warehouse.public.orders", writeMode: "append" } } },
];
const initialEdges: Edge[] = [
  { id: "e1", source: "node_1", target: "node_2" },
  { id: "e2", source: "node_2", target: "node_3" },
];
idCounter = 4;

function CanvasInner() {
  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [workflowId, setWorkflowId] = useState<string | null>(null);
  const [log, setLog] = useState<RunLogEntry[]>([]);
  const [logOpen, setLogOpen] = useState(false);
  const [running, setRunning] = useState(false);
  const wrapperRef = useRef<HTMLDivElement>(null);
  const [rfInstance, setRfInstance] = useState<ReactFlowInstance | null>(null);

  const onConnect = useCallback(
    (params: Connection) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  );

  const onDrop = useCallback(
    (event: React.DragEvent) => {
      event.preventDefault();
      const type = event.dataTransfer.getData("application/node-type");
      const name = event.dataTransfer.getData("application/node-name");
      if (!type || !rfInstance || !wrapperRef.current) return;
      const bounds = wrapperRef.current.getBoundingClientRect();
      const position = rfInstance.project({
        x: event.clientX - bounds.left,
        y: event.clientY - bounds.top,
      });
      const id = nextId();
      setNodes((nds) => nds.concat({ id, type: "pipeline", position, data: { type, name, config: {} } }));
    },
    [rfInstance, setNodes]
  );

  const onNodeConfigChange = (id: string, key: string, value: string) => {
    setNodes((nds) =>
      nds.map((n) => (n.id === id ? { ...n, data: { ...n.data, config: { ...n.data.config, [key]: value } } } : n))
    );
  };

  const selectedNode = nodes.find((n) => n.id === selectedId) || null;

  const buildPayload = () => ({
    name: "Untitled pipeline",
    description: "Built in Flowbench",
    nodes: nodes.map((n) => ({
      client_id: n.id,
      type: n.data.type,
      name: n.data.name,
      pos_x: Math.round(n.position.x),
      pos_y: Math.round(n.position.y),
      config: n.data.config || {},
    })),
    edges: edges.map((e) => ({ source_client_id: e.source, target_client_id: e.target })),
  });

  const handleRun = async () => {
    setRunning(true);
    setLogOpen(true);
    try {
      const payload = buildPayload();
      const wf = workflowId
        ? await updateWorkflow(workflowId, payload)
        : await createWorkflow(payload);
      if (!workflowId) setWorkflowId(wf.id);

      const result = await executeWorkflow(wf.id);
      setLog(result.log);

      // reflect row counts + running highlight back onto the nodes
      setNodes((nds) =>
        nds.map((n) => {
          const entry = result.log.find((l) => l.node_client_id === n.id);
          return entry ? { ...n, data: { ...n.data, rows: entry.rows, status: "done" } } : n;
        })
      );
    } catch (err) {
      setLog([{ node_client_id: "", node_name: "run", message: `Request failed: ${err}`, rows: null, level: "error" }]);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="flex h-screen w-screen bg-bg text-gray-100">
      <div className="flex flex-col flex-1 min-w-0">
        <div className="flex items-center justify-between px-4 py-2.5 border-b border-line bg-panel">
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded-md bg-gradient-to-br from-amber to-cyan flex items-center justify-center text-[11px] font-bold text-bg">
              FB
            </div>
            <span className="font-semibold text-sm">Flowbench</span>
            <span className="font-mono text-[10px] text-gray-500">/ data-pipeline-visual-builder</span>
          </div>
          <button
            onClick={handleRun}
            disabled={running}
            className="text-xs font-semibold px-3.5 py-1.5 rounded-md bg-gradient-to-br from-amber to-orange-500 text-bg disabled:opacity-40"
          >
            {running ? "Running…" : "▶ Run pipeline"}
          </button>
        </div>

        <div className="flex flex-1 min-h-0">
          <Sidebar />
          <div ref={wrapperRef} className="flex-1 relative" onDrop={onDrop} onDragOver={(e) => e.preventDefault()}>
            <ReactFlow
              nodes={nodes}
              edges={edges}
              onNodesChange={onNodesChange}
              onEdgesChange={onEdgesChange}
              onConnect={onConnect}
              onInit={setRfInstance}
              nodeTypes={nodeTypes}
              onNodeClick={(_, n) => setSelectedId(n.id)}
              onPaneClick={() => setSelectedId(null)}
              fitView
            >
              <Background color="#1a1f27" gap={22} />
            </ReactFlow>

            {logOpen && (
              <div className="absolute bottom-0 left-0 right-0 max-h-48 bg-panel border-t border-line">
                <div className="flex justify-between items-center px-3.5 py-2 border-b border-line/60">
                  <span className="font-mono text-[11px] uppercase text-gray-400 tracking-wide">Run log</span>
                  <button onClick={() => setLogOpen(false)} className="text-gray-500 hover:text-gray-200 text-xs">✕</button>
                </div>
                <div className="px-3.5 py-2 font-mono text-[11.5px] leading-relaxed max-h-36 overflow-y-auto">
                  {log.map((l, i) => (
                    <div
                      key={i}
                      className={
                        l.level === "ok" ? "text-cyan" : l.level === "error" ? "text-red-400" : l.level === "warn" ? "text-amber" : "text-gray-400"
                      }
                    >
                      {l.node_name}: {l.message}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
          <NodePanel node={selectedNode} onChange={onNodeConfigChange} />
        </div>
      </div>
    </div>
  );
}

export default function WorkflowCanvas() {
  return (
    <ReactFlowProvider>
      <CanvasInner />
    </ReactFlowProvider>
  );
}
