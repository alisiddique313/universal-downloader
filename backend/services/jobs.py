"""
In-memory job tracking for download tasks.

For a single-instance deployment this in-memory store is sufficient; for a
multi-instance production deployment, swap this out for Redis without
changing the public interface (`JobStore`).
"""
from __future__ import annotations

import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Job:
    job_id: str
    status: str = "queued"  # queued | processing | completed | failed | expired
    progress: int = 0
    speed: Optional[str] = None
    eta: Optional[str] = None
    error: Optional[str] = None
    file_path: Optional[str] = None
    filename: Optional[str] = None
    filesize: Optional[int] = None
    created_at: float = field(default_factory=time.time)
    completed_at: Optional[float] = None


class JobStore:
    def __init__(self):
        self._jobs: dict[str, Job] = {}
        self._lock = threading.Lock()

    def create(self) -> Job:
        job = Job(job_id=str(uuid.uuid4()))
        with self._lock:
            self._jobs[job.job_id] = job
        return job

    def get(self, job_id: str) -> Optional[Job]:
        with self._lock:
            return self._jobs.get(job_id)

    def update(self, job_id: str, **kwargs) -> Optional[Job]:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                return None
            for key, value in kwargs.items():
                setattr(job, key, value)
            return job

    def delete(self, job_id: str) -> None:
        with self._lock:
            self._jobs.pop(job_id, None)

    def all_jobs(self) -> list[Job]:
        with self._lock:
            return list(self._jobs.values())

    def count_active(self) -> int:
        with self._lock:
            return sum(1 for j in self._jobs.values() if j.status in ("queued", "processing"))


job_store = JobStore()
