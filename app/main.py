from __future__ import annotations

from pathlib import Path

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.database import Database
from app.models.schemas import JobCreate, JobDetail, JobSummary
from app.orchestrator.engine import MultiAgentEngine
from app.orchestrator.workflows import list_workflows

settings.ensure_data_dir()
db = Database(settings.database_path)
engine = MultiAgentEngine(db)

app = FastAPI(title=settings.app_name, version="1.0.0")
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(static_dir / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "app": settings.app_name}


@app.get("/api/agents")
def agents() -> list[dict[str, str]]:
    return engine.agent_descriptions()


@app.get("/api/workflows")
def workflows() -> list[dict]:
    return list_workflows()


@app.post("/api/jobs", response_model=JobSummary)
def create_job(payload: JobCreate, background_tasks: BackgroundTasks) -> dict:
    job_id = engine.create_job(payload.goal, payload.context, payload.dry_run)
    background_tasks.add_task(engine.run, job_id)
    job = db.get_job(job_id)
    assert job is not None
    return job


@app.get("/api/jobs", response_model=list[JobSummary])
def list_jobs(limit: int = 30) -> list[dict]:
    return db.list_jobs(limit=limit)


@app.get("/api/jobs/{job_id}", response_model=JobDetail)
def get_job(job_id: str) -> dict:
    job = db.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="job not found")
    job["logs"] = db.get_logs(job_id)
    return job


@app.post("/api/jobs/{job_id}/rerun", response_model=JobDetail)
def rerun_job(job_id: str, background_tasks: BackgroundTasks) -> dict:
    job = db.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="job not found")
    db.update_job(job_id, status="queued", result={})
    db.append_log(job_id, "System", "任务已重新进入队列")
    background_tasks.add_task(engine.run, job_id)
    job = db.get_job(job_id)
    assert job is not None
    job["logs"] = db.get_logs(job_id)
    return job
