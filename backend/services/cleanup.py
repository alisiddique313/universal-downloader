"""
Background cleanup task: periodically removes expired job directories and
marks stale jobs as expired.
"""
from __future__ import annotations

import asyncio
import logging
import os
import shutil
import time

from config import settings
from services.jobs import job_store

logger = logging.getLogger("downloader.cleanup")

_CHECK_INTERVAL_SECONDS = 60


async def cleanup_loop() -> None:
    """Runs forever as a background asyncio task, checking every interval
    for jobs whose expiration window has passed."""
    expiration_seconds = settings.JOB_EXPIRATION_MINUTES * 60

    while True:
        try:
            _run_cleanup_pass(expiration_seconds)
        except Exception:
            logger.exception("Cleanup pass failed")
        await asyncio.sleep(_CHECK_INTERVAL_SECONDS)


def _run_cleanup_pass(expiration_seconds: int) -> None:
    now = time.time()

    for job in job_store.all_jobs():
        reference_time = job.completed_at or job.created_at
        if now - reference_time <= expiration_seconds:
            continue

        job_dir = os.path.join(settings.TEMP_DIR, job.job_id)
        if os.path.isdir(job_dir):
            shutil.rmtree(job_dir, ignore_errors=True)
            logger.info("Expired and removed job directory for %s", job.job_id)

        if job.status in ("completed", "failed"):
            job_store.update(job.job_id, status="expired", file_path=None)
        elif job.status in ("queued", "processing"):
            # Job has been stuck too long — treat as failed/expired.
            job_store.update(job.job_id, status="expired", error="Job expired.", file_path=None)

    # Also sweep orphaned temp directories that have no matching job (e.g.
    # after a server restart cleared the in-memory job store).
    known_ids = {job.job_id for job in job_store.all_jobs()}
    if not os.path.isdir(settings.TEMP_DIR):
        return

    for entry in os.listdir(settings.TEMP_DIR):
        full_path = os.path.join(settings.TEMP_DIR, entry)
        if not os.path.isdir(full_path):
            continue
        if entry in known_ids:
            continue
        try:
            mtime = os.path.getmtime(full_path)
        except OSError:
            continue
        if now - mtime > expiration_seconds:
            shutil.rmtree(full_path, ignore_errors=True)
            logger.info("Removed orphaned temp directory %s", entry)
