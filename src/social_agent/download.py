"""Fetch a source video with yt-dlp (or accept a local file)."""
from __future__ import annotations

from pathlib import Path


def fetch(source: str, workdir: Path) -> Path:
    p = Path(source)
    if p.exists():
        return p.resolve()
    import yt_dlp

    workdir.mkdir(parents=True, exist_ok=True)
    opts = {
        "outtmpl": str(workdir / "%(id)s.%(ext)s"),
        "format": "bv*[height<=1080]+ba/b[height<=1080]/b",
        "merge_output_format": "mp4",
        "quiet": True,
        "noprogress": True,
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(source, download=True)
        return Path(ydl.prepare_filename(info)).with_suffix(".mp4").resolve()
