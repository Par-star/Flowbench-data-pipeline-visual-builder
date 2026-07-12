# Flowbench — Data Pipeline Visual Builder

A drag-and-drop workflow builder for automating ETL and data processing
tasks. Frontend is Next.js + React Flow; backend is FastAPI + PostgreSQL
with a small pandas-based execution engine.

## What's included

```
project/
  frontend/                 Next.js 14 + React Flow canvas
    app/                    App router pages, layout, global styles
    components/
      Sidebar.tsx            draggable node palette (Extract/Transform/Load)
      WorkflowCanvas.tsx      the React Flow canvas: drag-drop, connect, run
      PipelineNode.tsx        custom node renderer
      NodePanel.tsx           right-hand config editor for the selected node
    lib/api.ts               typed API client
  backend/
    app/
      main.py                 FastAPI routes (CRUD + execute)
      models.py                SQLAlchemy tables: workflows, nodes, edges, runs
      schemas.py                Pydantic request/response models
      crud.py                    DB helper functions
      engine/
        executor.py             topological sort + graph runner
        nodes.py                 the actual step implementations (pandas)
    requirements.txt
    Dockerfile
  docker-compose.yml        Postgres + backend + frontend, one command
```

## How the workflow works

1. **Design** — drag a step from the left palette (Extract / Transform /
   Load) onto the canvas. Drag from a node's right-hand dot to another
   node's left-hand dot to connect them. Click a node to edit its
   settings (source, filter expression, destination, etc.) in the right
   panel.
2. **Save** — clicking **Run pipeline** first saves the current canvas
   as a `Workflow` (nodes + edges + per-node config) via `POST/PUT
   /api/workflows`.
3. **Execute** — the backend topologically sorts the graph
   (`engine/executor.py`), then walks it in order. Each node type maps
   to a runner in `engine/nodes.py`:
   - **Extract** runners read a CSV/URL, hit a REST API, or query a
     database into a pandas DataFrame. If no real source is configured
     yet, a demo dataset is generated so the pipeline is runnable
     immediately.
   - **Transform** runners filter, rename/map fields, aggregate, or
     join upstream DataFrames.
   - **Load** runners write the final DataFrame to a database table, a
     CSV file, or POST it to a webhook.
4. **Observe** — the API returns a run log (one entry per node, with
   row counts and status). The canvas replays this against each node
   (row-count badge, green/red state) and the log drawer at the bottom
   shows the full trace.

Because every runner is just a function registered in a small dict
(`EXTRACT_RUNNERS`, `TRANSFORM_RUNNERS`, `LOAD_RUNNERS`), adding a new
step type is a matter of writing one function and adding it to the
palette — the scheduler and API don't change.

## Running it locally

### Option A — Docker Compose (recommended)

```bash
docker compose up --build
```

- Frontend: http://localhost:3000
- Backend docs (Swagger): http://localhost:8000/docs
- Postgres: localhost:5432 (user/pass/db: `pipeline` / `pipeline` / `pipeline_builder`)

### Option B — run each service manually

**Backend**

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# start a local Postgres, or point DATABASE_URL at any Postgres instance
cp .env.example .env
uvicorn app.main:app --reload
```

**Frontend**

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Then open http://localhost:3000.

## API reference (once the backend is running, see /docs for the full
interactive spec)

| Method | Path                              | Purpose                          |
|--------|------------------------------------|-----------------------------------|
| GET    | `/api/workflows`                   | list saved workflows             |
| POST   | `/api/workflows`                   | create a workflow                |
| GET    | `/api/workflows/{id}`              | fetch one workflow (nodes+edges) |
| PUT    | `/api/workflows/{id}`              | replace a workflow's graph       |
| DELETE | `/api/workflows/{id}`              | delete a workflow                |
| POST   | `/api/workflows/{id}/execute`      | run it, returns a log            |

## Extending it

- **New step type**: add a runner function in `backend/app/engine/nodes.py`,
  register it in the relevant `*_RUNNERS` dict, and add a palette entry
  in `frontend/components/Sidebar.tsx` with matching fields in
  `NodePanel.tsx`.
- **Scheduling / triggers**: the `WorkflowRun` table already tracks
  status and timestamps — a cron trigger or Celery worker could call
  `run_workflow()` on a schedule without touching the API surface.
- **Auth**: routes are unauthenticated in this scaffold; put them
  behind your usual FastAPI dependency (JWT, session, etc.) before
  deploying.
