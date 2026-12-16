from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException, Request
from starlette.concurrency import run_in_threadpool

from services.metadata import MediaNotFoundError, UnsupportedUrlError, fetch_media_info
from utils.security import info_rate_limiter
from utils.validation import FormatInfo, InfoRequest, InfoResponse

logger = logging.getLogger("downloader.api.info")

router = APIRouter()


@router.post("/api/info", response_model=InfoResponse)
async def get_info(payload: InfoRequest, request: Request) -> InfoResponse:
    client_key = request.client.host if request.client else "unknown"
    if not info_rate_limiter.allow(client_key):
        raise HTTPException(status_code=429, detail="Too many requests. Please slow down.")

    try:
        # yt-dlp extraction is blocking I/O; keep it off the ASGI event loop.
        info = await run_in_threadpool(fetch_media_info, payload.url)
    except UnsupportedUrlError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except MediaNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception:
        logger.exception("Unexpected error in /api/info")
        raise HTTPException(
            status_code=500,
            detail="Unable to process this media. It may be private, unavailable, "
            "unsupported, or temporarily inaccessible.",
        )

    formats = [
        FormatInfo(
            format_id=f.format_id,
            label=f.label,
            ext=f.ext,
            resolution=f.resolution,
            fps=f.fps,
            filesize_approx=f.filesize_approx,
            acodec=f.acodec,
            vcodec=f.vcodec,
            abr=f.abr,
            type=f.type,
        )
        for f in info.formats
    ]

    return InfoResponse(
        platform=info.platform,
        title=info.title,
        thumbnail=info.thumbnail,
        duration=info.duration,
        uploader=info.uploader,
        formats=formats,
    )
