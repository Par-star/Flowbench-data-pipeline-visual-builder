from typing import Any, Optional
from pydantic import BaseModel


class NodeIn(BaseModel):
    client_id: str
    type: str  # extract | transform | load
    name: str
    pos_x: int = 0
    pos_y: int = 0
    config: dict[str, Any] = {}


class EdgeIn(BaseModel):
    source_client_id: str
    target_client_id: str


class WorkflowIn(BaseModel):
    name: str
    description: Optional[str] = ""
    nodes: list[NodeIn] = []
    edges: list[EdgeIn] = []


class NodeOut(NodeIn):
    id: str

    class Config:
        from_attributes = True


class EdgeOut(EdgeIn):
    id: str

    class Config:
        from_attributes = True


class WorkflowOut(BaseModel):
    id: str
    name: str
    description: str
    nodes: list[NodeOut]
    edges: list[EdgeOut]

    class Config:
        from_attributes = True


class WorkflowSummary(BaseModel):
    id: str
    name: str
    description: str

    class Config:
        from_attributes = True


class RunLogEntry(BaseModel):
    node_client_id: str
    node_name: str
    message: str
    rows: Optional[int] = None
    level: str = "info"  # info | ok | warn | error


class RunOut(BaseModel):
    id: str
    status: str
    log: list[RunLogEntry]
