"""
Abstract base class for media extraction providers.

New providers (e.g. a platform-specific API-based provider) can be added
later by subclassing `MediaProvider` and registering them in
`services/downloader.py` — the frontend and API layer never need to change.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable, Optional


@dataclass
class MediaFormat:
    format_id: str
    label: str
    ext: str
    type: str  # "video" | "audio"
    resolution: Optional[str] = None
    fps: Optional[float] = None
    filesize_approx: Optional[int] = None
    acodec: Optional[str] = None
    vcodec: Optional[str] = None
    abr: Optional[float] = None


@dataclass
class MediaInfo:
    platform: str
    title: str
    thumbnail: Optional[str]
    duration: Optional[int]
    uploader: Optional[str]
    formats: list[MediaFormat] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict)


class MediaProvider(ABC):
    """Interface every downloader provider must implement."""

    name: str = "base"

    @abstractmethod
    def supports(self, url: str) -> bool:
        """Return True if this provider can handle the given URL."""
        raise NotImplementedError

    @abstractmethod
    def extract_info(self, url: str) -> MediaInfo:
        """Fetch metadata and available formats without downloading media."""
        raise NotImplementedError

    @abstractmethod
    def download(
        self,
        url: str,
        output_path: str,
        media_type: str,
        format_selector: str,
        quality: Optional[str] = None,
        progress_hook: Optional[Callable[[dict], None]] = None,
    ) -> str:
        """
        Download and (if needed) convert media, returning the final file path.
        `progress_hook` is called periodically with a dict describing progress.
        """
        raise NotImplementedError
