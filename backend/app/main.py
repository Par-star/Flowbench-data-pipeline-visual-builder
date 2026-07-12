from datetime import datetime

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import models, schemas, crud
from .database import engine, get_db, Base
from .engine.executor import run_workflow, GraphCycleError

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Data Pipeline Visual Builder API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten to your frontend origin in production
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/workflows", response_model=list[schemas.WorkflowSummary])
def list_workflows(db: Session = Depends(get_db)):
    return crud.list_workflows(db)


@app.post("/api/workflows", response_model=schemas.WorkflowOut)
def create_workflow(payload: schemas.WorkflowIn, db: Session = Depends(get_db)):
    return crud.create_workflow(db, payload)


@app.get("/api/workflows/{workflow_id}", response_model=schemas.WorkflowOut)
def get_workflow(workflow_id: str, db: Session = Depends(get_db)):
    wf = crud.get_workflow(db, workflow_id)
    if not wf:
        raise HTTPException(404, "Workflow not found")
    return wf


@app.put("/api/workflows/{workflow_id}", response_model=schemas.WorkflowOut)
def update_workflow(workflow_id: str, payload: schemas.WorkflowIn, db: Session = Depends(get_db)):
    wf = crud.get_workflow(db, workflow_id)
    if not wf:
        raise HTTPException(404, "Workflow not found")
    return crud.update_workflow(db, wf, payload)


@app.delete("/api/workflows/{workflow_id}")
def delete_workflow(workflow_id: str, db: Session = Depends(get_db)):
    wf = crud.get_workflow(db, workflow_id)
    if not wf:
        raise HTTPException(404, "Workflow not found")
    crud.delete_workflow(db, wf)
    return {"deleted": True}


@app.post("/api/workflows/{workflow_id}/execute", response_model=schemas.RunOut)
def execute_workflow(workflow_id: str, db: Session = Depends(get_db)):
    wf = crud.get_workflow(db, workflow_id)
    if not wf:
        raise HTTPException(404, "Workflow not found")

    nodes = [{"client_id": n.client_id, "type": n.type, "name": n.name, "config": n.config} for n in wf.nodes]
    edges = [{"source_client_id": e.source_client_id, "target_client_id": e.target_client_id} for e in wf.edges]

    run = models.WorkflowRun(workflow_id=wf.id, status="running")
    db.add(run)
    db.commit()
    db.refresh(run)

    try:
        log = run_workflow(nodes, edges)
        run.status = "success"
    except GraphCycleError as exc:
        log = [{"node_client_id": "", "node_name": "graph", "message": str(exc), "rows": None, "level": "error"}]
        run.status = "failed"
    except Exception as exc:  # node runner raised
        log = [{"node_client_id": "", "node_name": "run", "message": str(exc), "rows": None, "level": "error"}]
        run.status = "failed"

    run.log = log
    run.finished_at = datetime.utcnow()
    db.commit()
    db.refresh(run)
    return run
