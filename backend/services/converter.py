"""
Thin wrapper around FFmpeg for cases where yt-dlp's built-in postprocessors
aren't sufficient (e.g. sanity-checking output files). All actual FFmpeg
command construction for standard conversions is handled internally by
yt-dlp's postprocessors (see providers/ytdlp_provider.py) — this module
never accepts user-supplied FFmpeg arguments, only fixed, validated
operations.
"""
from __future__ import annotations

import shutil
import subprocess


class FFmpegError(Exception):
    pass


def ensure_ffmpeg_available() -> None:
    if shutil.which("ffmpeg") is None:
        raise FFmpegError("FFmpeg is not installed or not on PATH.")


def probe_duration_seconds(file_path: str) -> float | None:
    """Uses ffprobe to sanity-check a produced media file. Returns None on failure."""
    if shutil.which("ffprobe") is None:
        return None
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                file_path,
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if result.returncode != 0:
            return None
        return float(result.stdout.strip())
    except (subprocess.TimeoutExpired, ValueError):
        return None
