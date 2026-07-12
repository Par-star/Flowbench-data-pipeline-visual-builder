import uuid
from datetime import datetime

from sqlalchemy import (
    Column, String, DateTime, ForeignKey, JSON, Text, Integer, Enum
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID

from .database import Base


def gen_uuid():
    return str(uuid.uuid4())


class Workflow(Base):
    __tablename__ = "workflows"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    name = Column(String(120), nullable=False)
    description = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    nodes = relationship("WorkflowNode", back_populates="workflow", cascade="all, delete-orphan")
    edges = relationship("WorkflowEdge", back_populates="workflow", cascade="all, delete-orphan")
    runs = relationship("WorkflowRun", back_populates="workflow", cascade="all, delete-orphan")


class WorkflowNode(Base):
    __tablename__ = "workflow_nodes"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    workflow_id = Column(UUID(as_uuid=False), ForeignKey("workflows.id"), nullable=False)
    client_id = Column(String(64), nullable=False)  # id used on the canvas (e.g. "node_3")
    type = Column(Enum("extract", "transform", "load", name="node_type"), nullable=False)
    name = Column(String(120), nullable=False)
    pos_x = Column(Integer, default=0)
    pos_y = Column(Integer, default=0)
    config = Column(JSON, default=dict)

    workflow = relationship("Workflow", back_populates="nodes")


class WorkflowEdge(Base):
    __tablename__ = "workflow_edges"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    workflow_id = Column(UUID(as_uuid=False), ForeignKey("workflows.id"), nullable=False)
    source_client_id = Column(String(64), nullable=False)
    target_client_id = Column(String(64), nullable=False)

    workflow = relationship("Workflow", back_populates="edges")


class WorkflowRun(Base):
    __tablename__ = "workflow_runs"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    workflow_id = Column(UUID(as_uuid=False), ForeignKey("workflows.id"), nullable=False)
    status = Column(Enum("success", "failed", "running", name="run_status"), default="running")
    started_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)
    log = Column(JSON, default=list)  # list of {node_id, message, rows, level}

    workflow = relationship("Workflow", back_populates="runs")
