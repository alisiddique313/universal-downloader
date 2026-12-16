"""
DownloaderService — orchestrates a background download job:
  URL validation -> provider selection -> download -> progress reporting -> completion
"""
from __future__ import annotations

import logging
import os
import shutil
import threading
import time
from typing import Optional

from config import settings
from providers.ytdlp_provider import YtDlpProvider
from services.jobs import Job, job_store
from utils.security import SSRFValidationError, sanitize_filename, validate_public_url

logger = logging.getLogger("downloader.service")

_provider = YtDlpProvider()

_MAX_BYTES = settings.MAX_DOWNLOAD_SIZE_MB * 1024 * 1024
_start_lock = threading.Lock()


class DownloaderService:
    """Public entry point used by the API layer to start and manage jobs."""

    @staticmethod
    def start_job(url: str, media_type: str, fmt: str, quality: Optional[str]) -> Job:
        # Keep the capacity check and job reservation atomic so simultaneous
        # requests cannot exceed MAX_CONCURRENT_JOBS.
        with _start_lock:
            if job_store.count_active() >= settings.MAX_CONCURRENT_JOBS:
                raise RuntimeError(
                    "The server is currently at maximum capacity. Please try again shortly."
                )

            try:
                safe_url = validate_public_url(url)
            except SSRFValidationError as e:
                raise ValueError(str(e)) from e

            job = job_store.create()
            thread = threading.Thread(
                target=DownloaderService._run_job,
                args=(job.job_id, safe_url, media_type, fmt, quality),
                daemon=True,
            )
            try:
                thread.start()
            except RuntimeError:
                job_store.delete(job.job_id)
                raise
            return job

    @staticmethod
    def _run_job(job_id: str, url: str, media_type: str, fmt: str, quality: Optional[str]) -> None:
        job_store.update(job_id, status="processing", progress=0)

        job_dir = os.path.join(settings.TEMP_DIR, job_id)
        os.makedirs(job_dir, exist_ok=True)

        start_time = time.time()
        deadline = start_time + settings.MAX_JOB_PROCESSING_SECONDS

        def progress_hook(d: dict) -> None:
            if time.time() > deadline:
                raise TimeoutError("Processing exceeded the maximum allowed time.")

            status = d.get("status")
            if status == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate")
                downloaded = d.get("downloaded_bytes") or 0

                if total and total > _MAX_BYTES:
                    raise ValueError(
                        f"File is too large. Maximum allowed download size is "
                        f"{settings.MAX_DOWNLOAD_SIZE_MB} MB."
                    )

                pct = int(downloaded / total * 100) if total else 0
                speed = d.get("speed")
                eta = d.get("eta")
                job_store.update(
                    job_id,
                    progress=min(pct, 99),
                    speed=f"{speed / 1024 / 1024:.1f} MB/s" if speed else None,
                    eta=f"00:{int(eta):02d}" if eta is not None else None,
                )
            elif status == "finished":
                job_store.update(job_id, progress=99)

        try:
            final_path = _provider.download(
                url=url,
                output_path=job_dir,
                media_type=media_type,
                format_selector=fmt,
                quality=quality,
                progress_hook=progress_hook,
            )

            filesize = os.path.getsize(final_path)
            if filesize > _MAX_BYTES:
                os.remove(final_path)
                raise ValueError(
                    f"File is too large. Maximum allowed download size is "
                    f"{settings.MAX_DOWNLOAD_SIZE_MB} MB."
                )

            safe_name = sanitize_filename(os.path.basename(final_path))

            job_store.update(
                job_id,
                status="completed",
                progress=100,
                file_path=final_path,
                filename=safe_name,
                filesize=filesize,
                completed_at=time.time(),
            )
        except TimeoutError as e:
            logger.warning("Job %s timed out: %s", job_id, e)
            job_store.update(job_id, status="failed", error="Processing timed out. Please try again.")
            shutil.rmtree(job_dir, ignore_errors=True)
        except ValueError as e:
            logger.info("Job %s rejected: %s", job_id, e)
            job_store.update(job_id, status="failed", error=str(e))
            shutil.rmtree(job_dir, ignore_errors=True)
        except Exception as e:
            logger.exception("Job %s failed", job_id)
            job_store.update(
                job_id,
                status="failed",
                error=(
                    "Unable to download this media. The media may be private, "
                    "unavailable, unsupported, or temporarily inaccessible."
                ),
            )
            shutil.rmtree(job_dir, ignore_errors=True)

    @staticmethod
    def cancel_job(job_id: str) -> bool:
        job = job_store.get(job_id)
        if job is None:
            return False
        job_dir = os.path.join(settings.TEMP_DIR, job_id)
        shutil.rmtree(job_dir, ignore_errors=True)
        job_store.delete(job_id)
        return True
