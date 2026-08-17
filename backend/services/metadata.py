"""
Metadata extraction service — wraps provider extraction with validation
and consistent error handling.
"""
from __future__ import annotations

import logging

from providers.base import MediaInfo
from providers.ytdlp_provider import YtDlpProvider
from utils.security import SSRFValidationError, validate_public_url

logger = logging.getLogger("downloader.metadata")

_provider = YtDlpProvider()


class MediaNotFoundError(Exception):
    pass


class UnsupportedUrlError(Exception):
    pass


def fetch_media_info(url: str) -> MediaInfo:
    try:
        safe_url = validate_public_url(url)
    except SSRFValidationError as e:
        raise UnsupportedUrlError(str(e)) from e

    try:
        info = _provider.extract_info(safe_url)
    except Exception as e:  # yt-dlp raises many different exception types
        logger.warning("extract_info failed for url=%s: %s", safe_url, e)
        message = str(e).lower()
        if "private" in message:
            raise MediaNotFoundError("This media is private and cannot be accessed.") from e
        if "unsupported url" in message or "no extractor" in message:
            raise UnsupportedUrlError("This platform or URL is not supported.") from e
        if "geo" in message and "restrict" in message:
            raise MediaNotFoundError("This media is geo-restricted and cannot be accessed.") from e
        if "removed" in message or "not available" in message or "unavailable" in message:
            raise MediaNotFoundError("This media is unavailable or has been removed.") from e
        raise MediaNotFoundError(
            "Unable to process this media. It may be private, unavailable, "
            "unsupported, or temporarily inaccessible."
        ) from e

    if not info.formats:
        raise MediaNotFoundError("No downloadable formats were found for this media.")

    return info
