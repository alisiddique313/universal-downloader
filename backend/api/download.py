from __future__ import annotations

import logging
import os

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse

from services.downloader import DownloaderService
from services.jobs import job_store
from utils.security import download_rate_limiter
from utils.validation import DownloadRequest, DownloadResponse, JobStatusResponse

logger = logging.getLogger("downloader.api.download")

router = APIRouter()


@router.post("/api/download", response_model=DownloadResponse)
async def create_download(payload: DownloadRequest, request: Request) -> DownloadResponse:
    client_key = request.client.host if request.client else "unknown"
    if not download_rate_limiter.allow(client_key):
        raise HTTPException(status_code=429, detail="Too many requests. Please slow down.")

    try:
        job = DownloaderService.start_job(
            url=payload.url,
            media_type=payload.type,
            fmt=payload.format,
            quality=payload.quality,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception:
        logger.exception("Unexpected error starting download job")
        raise HTTPException(status_code=500, detail="Unable to start download.")

    return DownloadResponse(job_id=job.job_id)


@router.get("/api/download/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str) -> JobStatusResponse:
    job = job_store.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found.")

    download_url = f"/api/files/{job_id}" if job.status == "completed" else None

    return JobStatusResponse(
        job_id=job.job_id,
        status=job.status,
        progress=job.progress,
        speed=job.speed,
        eta=job.eta,
        error=job.error,
        download_url=download_url,
        filename=job.filename,
        filesize=job.filesize,
    )


@router.get("/api/files/{job_id}")
async def get_file(job_id: str):
    job = job_store.get(job_id)
    if job is None or job.status != "completed" or not job.file_path:
        raise HTTPException(status_code=404, detail="File not available.")

    if not os.path.exists(job.file_path):
        raise HTTPException(status_code=404, detail="File not available.")

    return FileResponse(
        path=job.file_path,
        filename=job.filename or os.path.basename(job.file_path),
        media_type="application/octet-stream",
    )


@router.delete("/api/download/{job_id}")
async def cancel_download(job_id: str):
    ok = DownloaderService.cancel_job(job_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Job not found.")
    return {"success": True}
