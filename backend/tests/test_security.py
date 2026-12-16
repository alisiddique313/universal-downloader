from __future__ import annotations

import socket

import pytest

from utils.security import (
    SSRFValidationError,
    sanitize_filename,
    validate_public_url,
)


def _public_dns(*args, **kwargs):
    return [
        (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 0))
    ]


def _private_dns(*args, **kwargs):
    return [
        (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.168.1.10", 0))
    ]


def test_accepts_http_url_with_public_dns(monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", _public_dns)

    assert validate_public_url("https://example.com/watch?v=123") == (
        "https://example.com/watch?v=123"
    )


@pytest.mark.parametrize(
    "url",
    [
        "file:///etc/passwd",
        "ftp://example.com/video",
        "http://localhost/video",
        "http://127.0.0.1/video",
        "http://192.168.1.1/video",
        "http:///missing-host",
        "https://example.com/" + "a" * 2050,
    ],
)
def test_rejects_unsafe_or_invalid_urls(url):
    with pytest.raises(SSRFValidationError):
        validate_public_url(url)


def test_rejects_hostname_resolving_to_private_address(monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", _private_dns)

    with pytest.raises(SSRFValidationError, match="private or internal"):
        validate_public_url("https://public-looking.example/video")


def test_rejects_hostname_that_cannot_resolve(monkeypatch):
    def fail_dns(*args, **kwargs):
        raise socket.gaierror("not found")

    monkeypatch.setattr(socket, "getaddrinfo", fail_dns)

    with pytest.raises(SSRFValidationError, match="Could not resolve"):
        validate_public_url("https://missing.example/video")


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("../../secret.txt", "_secret.txt"),
        ("video:final?.mp4", "video_final_.mp4"),
        ("", "download"),
        ("   ", "download"),
    ],
)
def test_sanitizes_download_filenames(source, expected):
    assert sanitize_filename(source) == expected
