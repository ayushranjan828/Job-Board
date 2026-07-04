from datetime import date
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field, HttpUrl


class JobType(str, Enum):
    full_time = "Full-time"
    part_time = "Part-time"
    contract = "Contract"
    internship = "Internship"


class JobStatus(str, Enum):
    open = "OPEN"
    closing_soon = "CLOSING SOON"
    filled = "FILLED"


class JobBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=120)
    company: str = Field(..., min_length=2, max_length=120)
    location: str = Field(..., min_length=2, max_length=120)
    remote: bool = False
    job_type: JobType
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    tags: List[str] = Field(default_factory=list)
    description: str = Field(..., min_length=10)
    apply_url: Optional[str] = None


class JobCreate(JobBase):
    pass


class Job(JobBase):
    id: int
    code: str
    posted_date: date
    status: JobStatus = JobStatus.open

    class Config:
        use_enum_values = True
