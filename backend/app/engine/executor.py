"""
Executes a workflow graph in topological order.

Each node type has a runner function. Runners receive the upstream
in-memory pandas DataFrames (keyed by the producing node's client_id)
and must return a single output DataFrame. This keeps the engine
pluggable: add a new node "name" to EXTRACT_RUNNERS / TRANSFORM_RUNNERS /
LOAD_RUNNERS and it becomes available on the canvas without touching
the scheduler below.
"""
from collections import defaultdict, deque
from typing import Any

import pandas as pd

from .nodes import EXTRACT_RUNNERS, TRANSFORM_RUNNERS, LOAD_RUNNERS


class GraphCycleError(Exception):
    pass


def topological_order(nodes: list[dict], edges: list[dict]) -> list[str]:
    """Kahn's algorithm over client_ids. Raises GraphCycleError on a cycle."""
    node_ids = [n["client_id"] for n in nodes]
    in_degree = {nid: 0 for nid in node_ids}
    adjacency: dict[str, list[str]] = defaultdict(list)

    for e in edges:
        adjacency[e["source_client_id"]].append(e["target_client_id"])
        in_degree[e["target_client_id"]] = in_degree.get(e["target_client_id"], 0) + 1

    queue = deque([nid for nid in node_ids if in_degree[nid] == 0])
    order = []
    while queue:
        nid = queue.popleft()
        order.append(nid)
        for nxt in adjacency[nid]:
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                queue.append(nxt)

    if len(order) != len(node_ids):
        raise GraphCycleError("Workflow graph contains a cycle or an unreachable node")
    return order


def run_workflow(nodes: list[dict], edges: list[dict]) -> list[dict[str, Any]]:
    """
    Runs the full graph and returns a list of log entries:
    [{node_client_id, node_name, message, rows, level}, ...]
    """
    order = topological_order(nodes, edges)
    by_id = {n["client_id"]: n for n in nodes}

    incoming: dict[str, list[str]] = defaultdict(list)
    for e in edges:
        incoming[e["target_client_id"]].append(e["source_client_id"])

    outputs: dict[str, pd.DataFrame] = {}
    log: list[dict[str, Any]] = []

    for client_id in order:
        node = by_id[client_id]
        ntype = node["type"]
        name = node["name"]
        cfg = node.get("config", {})
        upstream = [outputs[p] for p in incoming[client_id] if p in outputs]

        try:
            if ntype == "extract":
                runner = EXTRACT_RUNNERS.get(name, EXTRACT_RUNNERS["default"])
                df = runner(cfg)
            elif ntype == "transform":
                runner = TRANSFORM_RUNNERS.get(name, TRANSFORM_RUNNERS["default"])
                df = runner(upstream, cfg)
            elif ntype == "load":
                runner = LOAD_RUNNERS.get(name, LOAD_RUNNERS["default"])
                df = runner(upstream, cfg)
            else:
                raise ValueError(f"Unknown node type: {ntype}")

            outputs[client_id] = df
            log.append({
                "node_client_id": client_id,
                "node_name": name,
                "message": f"{ntype} step produced {len(df)} rows",
                "rows": int(len(df)),
                "level": "ok" if ntype == "load" else "info",
            })
        except Exception as exc:  # surfaced to the run log, run continues to be marked failed
            log.append({
                "node_client_id": client_id,
                "node_name": name,
                "message": f"failed: {exc}",
                "rows": None,
                "level": "error",
            })
            raise

    return log
