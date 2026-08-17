"""
yt-dlp based media provider.

This provider handles the vast majority of publicly supported platforms
(YouTube, TikTok, Instagram, Facebook, X/Twitter, Vimeo, Reddit, Dailymotion,
SoundCloud, Twitch, Pinterest, and hundreds more — see yt-dlp's supported
sites list). It never bypasses authentication, DRM, paywalls, or private
content — it only works with content yt-dlp itself can publicly extract.
"""
from __future__ import annotations

import os
from typing import Any, Callable, Optional

import yt_dlp

from providers.base import MediaFormat, MediaInfo, MediaProvider

# Platforms we label nicely on the frontend; anything else falls back to the
# extractor's own display name reported by yt-dlp.
_PLATFORM_LABELS = {
    "youtube": "YouTube",
    "tiktok": "TikTok",
    "instagram": "Instagram",
    "facebook": "Facebook",
    "twitter": "X / Twitter",
    "vimeo": "Vimeo",
    "reddit": "Reddit",
    "dailymotion": "Dailymotion",
    "soundcloud": "SoundCloud",
    "twitch": "Twitch",
    "pinterest": "Pinterest",
}


def _friendly_platform(extractor_key: str) -> str:
    key = (extractor_key or "").lower()
    for needle, label in _PLATFORM_LABELS.items():
        if needle in key:
            return label
    return extractor_key or "Unknown"


class YtDlpProvider(MediaProvider):
    name = "ytdlp"

    def __init__(self, cookies_file: Optional[str] = None):
        # Intentionally does NOT support authentication/cookies for bypassing
        # access controls. `cookies_file` is left as None by default and is
        # only here as an extension point for a user's own exported cookies
        # for content they already have legitimate access to.
        self.cookies_file = cookies_file

    def supports(self, url: str) -> bool:
        # yt-dlp supports an enormous number of sites; rather than
        # maintaining an allow-list we simply attempt extraction and let
        # errors surface as "unsupported" in the calling service.
        return True

    def _base_opts(self) -> dict[str, Any]:
        opts: dict[str, Any] = {
            "quiet": True,
            "no_warnings": True,
            "noplaylist": True,
            "nocheckcertificate": False,
            "geo_bypass": False,
            "socket_timeout": 15,
        }
        if self.cookies_file and os.path.exists(self.cookies_file):
            opts["cookiefile"] = self.cookies_file
        return opts

    def extract_info(self, url: str) -> MediaInfo:
        opts = self._base_opts()
        opts["skip_download"] = True

        with yt_dlp.YoutubeDL(opts) as ydl:
            raw = ydl.extract_info(url, download=False)

        if raw is None:
            raise ValueError("Could not extract media information from this URL.")

        # If a playlist slipped through, use the first entry.
        if raw.get("_type") == "playlist":
            entries = raw.get("entries") or []
            if not entries:
                raise ValueError("This playlist has no downloadable entries.")
            raw = entries[0]

        platform = _friendly_platform(raw.get("extractor_key") or raw.get("extractor") or "")

        formats: list[MediaFormat] = []
        seen_video_labels: set[str] = set()

        for f in raw.get("formats") or []:
            vcodec = f.get("vcodec")
            acodec = f.get("acodec")
            ext = f.get("ext") or "mp4"
            height = f.get("height")
            fps = f.get("fps")
            filesize = f.get("filesize") or f.get("filesize_approx")

            has_video = vcodec not in (None, "none")
            has_audio = acodec not in (None, "none")

            if has_video:
                if not height:
                    continue
                label = f"{height}p"
                dedupe_key = f"{label}-{ext}-{fps}"
                if dedupe_key in seen_video_labels:
                    continue
                seen_video_labels.add(dedupe_key)
                formats.append(
                    MediaFormat(
                        format_id=f.get("format_id", ""),
                        label=label,
                        ext=ext,
                        type="video",
                        resolution=f"{f.get('width') or '?'}x{height}",
                        fps=fps,
                        filesize_approx=filesize,
                        acodec=acodec,
                        vcodec=vcodec,
                    )
                )
            elif has_audio and not has_video:
                abr = f.get("abr")
                formats.append(
                    MediaFormat(
                        format_id=f.get("format_id", ""),
                        label=f"{ext.upper()}" + (f" — {int(abr)}kbps" if abr else ""),
                        ext=ext,
                        type="audio",
                        filesize_approx=filesize,
                        acodec=acodec,
                        abr=abr,
                    )
                )

        # Sort video formats by resolution descending
        formats.sort(
            key=lambda fmt: (
                fmt.type != "video",
                -(int(fmt.label.replace("p", "")) if fmt.type == "video" and fmt.label.replace("p", "").isdigit() else 0),
                -(fmt.abr or 0),
            )
        )

        return MediaInfo(
            platform=platform,
            title=raw.get("title") or "Untitled",
            thumbnail=raw.get("thumbnail"),
            duration=raw.get("duration"),
            uploader=raw.get("uploader") or raw.get("channel"),
            formats=formats,
            raw=raw,
        )

    def download(
        self,
        url: str,
        output_path: str,
        media_type: str,
        format_selector: str,
        quality: Optional[str] = None,
        progress_hook: Optional[Callable[[dict], None]] = None,
    ) -> str:
        opts = self._base_opts()
        opts["outtmpl"] = os.path.join(output_path, "%(title).150B.%(ext)s")
        opts["restrictfilenames"] = True

        def _hook(d: dict) -> None:
            if progress_hook:
                progress_hook(d)

        opts["progress_hooks"] = [_hook]

        if media_type == "audio":
            target_bitrate = quality or "192"
            opts["format"] = "bestaudio/best"
            opts["postprocessors"] = [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": target_bitrate,
                }
            ]
        else:
            # format_selector is a resolution label like "1080p" or "best"
            if format_selector in (None, "", "best", "Best Quality"):
                opts["format"] = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
            else:
                height = "".join(ch for ch in format_selector if ch.isdigit())
                if height:
                    opts["format"] = (
                        f"bestvideo[height<={height}][ext=mp4]+bestaudio[ext=m4a]"
                        f"/best[height<={height}][ext=mp4]/best[height<={height}]"
                    )
                else:
                    opts["format"] = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
            opts["merge_output_format"] = "mp4"

        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            final_path = ydl.prepare_filename(info)

            if media_type == "audio":
                # after postprocessing the extension changes to mp3
                base, _ = os.path.splitext(final_path)
                mp3_path = base + ".mp3"
                if os.path.exists(mp3_path):
                    return mp3_path
            elif opts.get("merge_output_format"):
                base, _ = os.path.splitext(final_path)
                merged_path = base + ".mp4"
                if os.path.exists(merged_path):
                    return merged_path

            if os.path.exists(final_path):
                return final_path

            raise FileNotFoundError("Downloaded file could not be located after processing.")
