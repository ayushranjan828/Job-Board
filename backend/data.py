from datetime import date, timedelta
from itertools import count
from typing import Dict

from .models import Job, JobStatus, JobType

_id_counter = count(1)


def _next_code(job_id: int) -> str:
    """Generate a departure-board style code, e.g. JB-104."""
    return f"JB-{100 + job_id}"


def _seed() -> Dict[int, Job]:
    raw = [
        dict(
            title="Senior Backend Engineer",
            company="Northwind Labs",
            location="Bengaluru, IN",
            remote=True,
            job_type=JobType.full_time,
            salary_min=2500000,
            salary_max=3800000,
            tags=["Python", "FastAPI", "PostgreSQL"],
            description="Own our core API platform, design service boundaries, "
            "and mentor two engineers. You'll work closely with product on "
            "the roadmap for our billing and jobs-matching systems.",
            apply_url="https://example.com/careers/backend-engineer",
            days_ago=1,
            status=JobStatus.open,
        ),
        dict(
            title="Frontend Engineer, Design Systems",
            company="Northwind Labs",
            location="Bengaluru, IN",
            remote=True,
            job_type=JobType.full_time,
            salary_min=2000000,
            salary_max=3000000,
            tags=["React", "TypeScript", "Tailwind"],
            description="Build and maintain the component library used across "
            "five product teams. You care about accessibility and pixel-level "
            "polish.",
            apply_url="https://example.com/careers/frontend-engineer",
            days_ago=2,
            status=JobStatus.open,
        ),
        dict(
            title="DevOps / Platform Engineer",
            company="Ferrovia Systems",
            location="Remote",
            remote=True,
            job_type=JobType.full_time,
            salary_min=2800000,
            salary_max=4200000,
            tags=["AWS", "Terraform", "Kubernetes"],
            description="Run and evolve our CI/CD pipelines, observability "
            "stack, and infrastructure-as-code across three environments.",
            apply_url="https://example.com/careers/devops-engineer",
            days_ago=3,
            status=JobStatus.closing_soon,
        ),
        dict(
            title="Product Designer",
            company="Ferrovia Systems",
            location="Pune, IN",
            remote=False,
            job_type=JobType.full_time,
            salary_min=1800000,
            salary_max=2600000,
            tags=["Figma", "User Research", "Prototyping"],
            description="Lead end-to-end design for our hiring workflow "
            "products, from discovery to shipped UI.",
            apply_url="https://example.com/careers/product-designer",
            days_ago=4,
            status=JobStatus.open,
        ),
        dict(
            title="Data Analyst Intern",
            company="Meridian Analytics",
            location="Hyderabad, IN",
            remote=False,
            job_type=JobType.internship,
            salary_min=25000,
            salary_max=35000,
            tags=["SQL", "Python", "Dashboards"],
            description="Six-month internship supporting the analytics team "
            "with reporting, dashboards, and ad-hoc data requests.",
            apply_url="https://example.com/careers/data-analyst-intern",
            days_ago=5,
            status=JobStatus.open,
        ),
        dict(
            title="Contract QA Engineer",
            company="Meridian Analytics",
            location="Remote",
            remote=True,
            job_type=JobType.contract,
            salary_min=None,
            salary_max=None,
            tags=["Playwright", "Test Automation"],
            description="3-month contract to build an end-to-end automated "
            "test suite for our customer-facing web app.",
            apply_url="https://example.com/careers/qa-engineer",
            days_ago=6,
            status=JobStatus.closing_soon,
        ),
        dict(
            title="Engineering Manager, Platform",
            company="Northwind Labs",
            location="Bengaluru, IN",
            remote=False,
            job_type=JobType.full_time,
            salary_min=4500000,
            salary_max=6200000,
            tags=["Leadership", "Backend", "Hiring"],
            description="Lead a team of six engineers building the "
            "infrastructure that powers our marketplace matching engine.",
            apply_url="https://example.com/careers/engineering-manager",
            days_ago=8,
            status=JobStatus.open,
        ),
        dict(
            title="Part-time Technical Writer",
            company="Solace Health",
            location="Remote",
            remote=True,
            job_type=JobType.part_time,
            salary_min=40000,
            salary_max=60000,
            tags=["Documentation", "API Docs"],
            description="Own our developer documentation and changelog, "
            "roughly 20 hours a week.",
            apply_url="https://example.com/careers/technical-writer",
            days_ago=9,
            status=JobStatus.open,
        ),
        dict(
            title="Machine Learning Engineer",
            company="Solace Health",
            location="Bengaluru, IN",
            remote=True,
            job_type=JobType.full_time,
            salary_min=3200000,
            salary_max=4600000,
            tags=["PyTorch", "NLP", "MLOps"],
            description="Build and ship models for clinical note "
            "summarization, working closely with our applied research team.",
            apply_url="https://example.com/careers/ml-engineer",
            days_ago=11,
            status=JobStatus.open,
        ),
        dict(
            title="Customer Success Associate",
            company="Ferrovia Systems",
            location="Chennai, IN",
            remote=False,
            job_type=JobType.full_time,
            salary_min=800000,
            salary_max=1200000,
            tags=["SaaS", "Onboarding", "Support"],
            description="Be the first point of contact for new customers, "
            "guiding them through onboarding and renewal conversations.",
            apply_url="https://example.com/careers/customer-success",
            days_ago=13,
            status=JobStatus.filled,
        ),
    ]

    jobs: Dict[int, Job] = {}
    for entry in raw:
        job_id = next(_id_counter)
        days_ago = entry.pop("days_ago")
        job = Job(
            id=job_id,
            code=_next_code(job_id),
            posted_date=date.today() - timedelta(days=days_ago),
            **entry,
        )
        jobs[job_id] = job
    return jobs


class JobStore:
    """Simple in-memory store.

    NOTE: on serverless platforms (Vercel) each invocation may get a fresh
    process, so writes made via POST /api/jobs are not guaranteed to persist
    between requests. Swap this out for a real database (Postgres, etc.) for
    production use.
    """

    def __init__(self) -> None:
        self._jobs = _seed()

    def list(self) -> list[Job]:
        return sorted(self._jobs.values(), key=lambda j: j.posted_date, reverse=True)

    def get(self, job_id: int) -> Job | None:
        return self._jobs.get(job_id)

    def add(self, job: Job) -> Job:
        self._jobs[job.id] = job
        return job

    def next_id(self) -> int:
        return next(_id_counter)


store = JobStore()
