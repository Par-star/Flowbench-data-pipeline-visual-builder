import axios from "axios";

export const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api",
});

export interface NodeConfig {
  client_id: string;
  type: "extract" | "transform" | "load";
  name: string;
  pos_x: number;
  pos_y: number;
  config: Record<string, string | number>;
}

export interface EdgeConfig {
  source_client_id: string;
  target_client_id: string;
}

export interface WorkflowPayload {
  name: string;
  description?: string;
  nodes: NodeConfig[];
  edges: EdgeConfig[];
}

export interface RunLogEntry {
  node_client_id: string;
  node_name: string;
  message: string;
  rows: number | null;
  level: "info" | "ok" | "warn" | "error";
}

export interface RunResult {
  id: string;
  status: "success" | "failed" | "running";
  log: RunLogEntry[];
}

export const listWorkflows = () => api.get("/workflows").then((r) => r.data);
export const getWorkflow = (id: string) => api.get(`/workflows/${id}`).then((r) => r.data);
export const createWorkflow = (payload: WorkflowPayload) =>
  api.post("/workflows", payload).then((r) => r.data);
export const updateWorkflow = (id: string, payload: WorkflowPayload) =>
  api.put(`/workflows/${id}`, payload).then((r) => r.data);
export const deleteWorkflow = (id: string) => api.delete(`/workflows/${id}`);
export const executeWorkflow = (id: string): Promise<RunResult> =>
  api.post(`/workflows/${id}/execute`).then((r) => r.data);
