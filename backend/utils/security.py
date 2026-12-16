"""
Security utilities: SSRF protection, filename sanitization, rate limiting.
"""
from __future__ import annotations

import ipaddress
import re
import socket
import time
from collections import defaultdict
from urllib.parse import urlparse

# ---------------------------------------------------------------------------
# SSRF protection
# ---------------------------------------------------------------------------

_BLOCKED_HOSTNAMES = {
    "localhost",
    "localhost.localdomain",
    "ip6-localhost",
    "ip6-loopback",
    "0.0.0.0",
    "metadata.google.internal",  # cloud metadata endpoints
}

_ALLOWED_SCHEMES = {"http", "https"}


def _is_private_or_reserved(ip_str: str) -> bool:
    """Return True if the given IP address is private, loopback, link-local,
    reserved, multicast, or otherwise internal."""
    try:
        ip = ipaddress.ip_address(ip_str)
    except ValueError:
        return True  # if we can't parse it, treat it as unsafe

    return (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_reserved
        or ip.is_multicast
        or ip.is_unspecified
        # Cloud metadata service range (169.254.169.254 already covered by link_local,
        # but keep an explicit check for clarity / defense in depth)
        or str(ip) == "169.254.169.254"
    )


class SSRFValidationError(Exception):
    """Raised when a URL fails SSRF / network safety validation."""


def validate_public_url(url: str) -> str:
    """
    Validates that a URL:
      - has an allowed scheme (http/https)
      - has a resolvable hostname
      - does not resolve to a private/internal/loopback/reserved IP address

    Returns the normalized URL on success, raises SSRFValidationError otherwise.
    """
    if not url or not isinstance(url, str):
        raise SSRFValidationError("URL is required.")

    url = url.strip()

    if len(url) > 2048:
        raise SSRFValidationError("URL is too long.")

    try:
        parsed = urlparse(url)
    except Exception:
        raise SSRFValidationError("Could not parse URL.")

    if parsed.scheme not in _ALLOWED_SCHEMES:
        raise SSRFValidationError("Only http/https URLs are supported.")

    hostname = parsed.hostname
    if not hostname:
        raise SSRFValidationError("URL is missing a hostname.")

    hostname_lower = hostname.lower()
    if hostname_lower in _BLOCKED_HOSTNAMES:
        raise SSRFValidationError("This URL points to a blocked host.")

    # Block raw IP literals that are private/reserved
    try:
        literal_ip = ipaddress.ip_address(hostname_lower)
        if _is_private_or_reserved(str(literal_ip)):
            raise SSRFValidationError("This URL points to a private or internal address.")
    except ValueError:
        pass  # not a literal IP, fall through to DNS resolution

    # Resolve DNS and check every returned address (protects against DNS
    # rebinding to a private/internal address).
    try:
        addr_infos = socket.getaddrinfo(hostname, None)
    except socket.gaierror:
        raise SSRFValidationError("Could not resolve host.")

    if not addr_infos:
        raise SSRFValidationError("Could not resolve host.")

    for family, _, _, _, sockaddr in addr_infos:
        ip_str = sockaddr[0]
        if _is_private_or_reserved(ip_str):
            raise SSRFValidationError("This URL resolves to a private or internal address.")

    return url


# ---------------------------------------------------------------------------
# Filename sanitization
# ---------------------------------------------------------------------------

_UNSAFE_FILENAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def sanitize_filename(name: str, max_length: int = 150) -> str:
    """Strips dangerous characters and path traversal sequences from a filename."""
    if not name:
        return "download"

    name = name.replace("..", "")
    name = _UNSAFE_FILENAME_CHARS.sub("_", name)
    name = re.sub(r"_+", "_", name)
    name = name.strip(" .")

    if not name:
        name = "download"

    if len(name) > max_length:
        name = name[:max_length]

    return name


# ---------------------------------------------------------------------------
# Simple in-memory rate limiter (per client key, sliding window)
# ---------------------------------------------------------------------------

class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: int):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, list[float]] = defaultdict(list)

    def allow(self, key: str) -> bool:
        now = time.time()
        window_start = now - self.window_seconds
        hits = self._hits[key]

        # drop expired hits
        while hits and hits[0] < window_start:
            hits.pop(0)

        if len(hits) >= self.max_requests:
            return False

        hits.append(now)
        return True


# Rate limiters used across the API
info_rate_limiter = RateLimiter(max_requests=20, window_seconds=60)
download_rate_limiter = RateLimiter(max_requests=10, window_seconds=60)
