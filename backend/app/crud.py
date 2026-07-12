from sqlalchemy.orm import Session

from . import models, schemas


def list_workflows(db: Session) -> list[models.Workflow]:
    return db.query(models.Workflow).order_by(models.Workflow.updated_at.desc()).all()


def get_workflow(db: Session, workflow_id: str) -> models.Workflow | None:
    return db.query(models.Workflow).filter(models.Workflow.id == workflow_id).first()


def create_workflow(db: Session, payload: schemas.WorkflowIn) -> models.Workflow:
    wf = models.Workflow(name=payload.name, description=payload.description or "")
    db.add(wf)
    db.flush()
    _sync_nodes_edges(db, wf, payload)
    db.commit()
    db.refresh(wf)
    return wf


def update_workflow(db: Session, wf: models.Workflow, payload: schemas.WorkflowIn) -> models.Workflow:
    wf.name = payload.name
    wf.description = payload.description or ""
    db.query(models.WorkflowNode).filter(models.WorkflowNode.workflow_id == wf.id).delete()
    db.query(models.WorkflowEdge).filter(models.WorkflowEdge.workflow_id == wf.id).delete()
    db.flush()
    _sync_nodes_edges(db, wf, payload)
    db.commit()
    db.refresh(wf)
    return wf


def _sync_nodes_edges(db: Session, wf: models.Workflow, payload: schemas.WorkflowIn) -> None:
    for n in payload.nodes:
        db.add(models.WorkflowNode(
            workflow_id=wf.id, client_id=n.client_id, type=n.type,
            name=n.name, pos_x=n.pos_x, pos_y=n.pos_y, config=n.config,
        ))
    for e in payload.edges:
        db.add(models.WorkflowEdge(
            workflow_id=wf.id, source_client_id=e.source_client_id,
            target_client_id=e.target_client_id,
        ))


def delete_workflow(db: Session, wf: models.Workflow) -> None:
    db.delete(wf)
    db.commit()
