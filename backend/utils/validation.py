"""
Pydantic request/response models and lightweight validation helpers.
"""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator


class InfoRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=2048)

    @field_validator("url")
    @classmethod
    def not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("URL cannot be empty.")
        return v


class FormatInfo(BaseModel):
    format_id: str
    label: str
    ext: str
    resolution: Optional[str] = None
    fps: Optional[float] = None
    filesize_approx: Optional[int] = None  # bytes
    acodec: Optional[str] = None
    vcodec: Optional[str] = None
    abr: Optional[float] = None  # audio bitrate kbps
    type: Literal["video", "audio"] = "video"


class InfoResponse(BaseModel):
    success: bool = True
    platform: str
    title: str
    thumbnail: Optional[str] = None
    duration: Optional[int] = None
    uploader: Optional[str] = None
    formats: list[FormatInfo] = []


class DownloadRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=2048)
    type: Literal["video", "audio"]
    format: str = Field(..., min_length=1, max_length=64)
    quality: Optional[str] = None

    @field_validator("url")
    @classmethod
    def not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("URL cannot be empty.")
        return v


class DownloadResponse(BaseModel):
    success: bool = True
    job_id: str


class JobStatusResponse(BaseModel):
    job_id: str
    status: Literal["queued", "processing", "completed", "failed", "expired"]
    progress: int = 0
    speed: Optional[str] = None
    eta: Optional[str] = None
    error: Optional[str] = None
    download_url: Optional[str] = None
    filename: Optional[str] = None
    filesize: Optional[int] = None


class ApiError(BaseModel):
    success: bool = False
    error: str
