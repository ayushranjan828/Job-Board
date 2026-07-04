from datetime import date
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from .data import _next_code, store
from .models import Job, JobCreate, JobStatus, JobType

app = FastAPI(
    title="Job Board API",
    description="A small job board API — list, filter, create, and view postings.",
    version="1.0.0",
)

# Wide-open CORS since the frontend is static and may be served from a
# different origin during local development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/jobs", response_model=list[Job])
def list_jobs(
    search: Optional[str] = Query(None, description="Match against title or company"),
    location: Optional[str] = Query(None, description="Match against location"),
    job_type: Optional[JobType] = Query(None),
    remote_only: bool = Query(False),
    status: Optional[JobStatus] = Query(None),
) -> list[Job]:
    jobs = store.list()

    if search:
        needle = search.lower()
        jobs = [
            j
            for j in jobs
            if needle in j.title.lower() or needle in j.company.lower()
        ]
    if location:
        needle = location.lower()
        jobs = [j for j in jobs if needle in j.location.lower()]
    if job_type:
        jobs = [j for j in jobs if j.job_type == job_type]
    if remote_only:
        jobs = [j for j in jobs if j.remote]
    if status:
        jobs = [j for j in jobs if j.status == status]

    return jobs


@app.get("/api/jobs/{job_id}", response_model=Job)
def get_job(job_id: int) -> Job:
    job = store.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.post("/api/jobs", response_model=Job, status_code=201)
def create_job(payload: JobCreate) -> Job:
    job_id = store.next_id()
    job = Job(
        id=job_id,
        code=_next_code(job_id),
        posted_date=date.today(),
        status=JobStatus.open,
        **payload.model_dump(),
    )
    return store.add(job)
