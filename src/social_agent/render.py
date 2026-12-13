"""Cut, reframe, caption and loudness-normalise one clip with ffmpeg."""
from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .captions import build_ass
from .transcript import Transcript


@dataclass(frozen=True)
class Preset:
    width: int
    height: int
    max_seconds: float


PRESETS = {
    "tiktok": Preset(1080, 1920, 600),
    "reels": Preset(1080, 1920, 180),
    "shorts": Preset(1080, 1920, 180),
    "square": Preset(1080, 1080, 600),
    "landscape": Preset(1920, 1080, 3600),
}


def ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if not exe:
        raise SystemExit("ffmpeg not found on PATH")
    return exe


def probe(video: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(video)],
        check=True, capture_output=True, text=True,
    ).stdout
    return json.loads(out)


def has_audio(video: Path) -> bool:
    return any(s.get("codec_type") == "audio" for s in probe(video)["streams"])


def _filter_path(p: Path) -> str:
    # Escape for use inside an ffmpeg filter argument.
    return str(p).replace("\\", "/").replace(":", r"\:").replace("'", r"\'")


def render_clip(
    video: Path,
    start: float,
    end: float,
    out: Path,
    preset: str = "tiktok",
    transcript: Transcript | None = None,
    caption_style: str | None = "bold",
    focus_x: float = 0.5,
) -> Path:
    """Render [start, end) of video to out. focus_x (0..1) picks the horizontal crop centre."""
    if end <= start:
        raise ValueError(f"end ({end}) must be after start ({start})")
    p = PRESETS[preset]
    if end - start > p.max_seconds:
        raise ValueError(f"{preset} clips are at most {p.max_seconds:.0f}s; got {end - start:.1f}s")
    focus_x = min(max(focus_x, 0.0), 1.0)
    out.parent.mkdir(parents=True, exist_ok=True)

    ar = p.width / p.height
    # Crop to the target aspect (keeping as much as possible), then scale and pad to exact size.
    vf = [
        f"crop='min(iw,ih*{ar:.6f})':'min(ih,iw/{ar:.6f})':"
        f"'(iw-min(iw,ih*{ar:.6f}))*{focus_x:.3f}':'(ih-min(ih,iw/{ar:.6f}))/2'",
        f"scale={p.width}:{p.height}:force_original_aspect_ratio=decrease",
        f"pad={p.width}:{p.height}:(ow-iw)/2:(oh-ih)/2",
        "setsar=1",
    ]

    with tempfile.TemporaryDirectory() as tmp:
        if transcript is not None and caption_style:
            words = transcript.words_between(start, end)
            if words:
                ass = Path(tmp) / "captions.ass"
                ass.write_text(build_ass(words, start, p.width, p.height, caption_style))
                vf.append(f"subtitles='{_filter_path(ass)}'")
        cmd = [
            ffmpeg(), "-hide_banner", "-loglevel", "error", "-y",
            "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", str(video),
            "-vf", ",".join(vf),
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
            "-r", "30", "-movflags", "+faststart",
        ]
        if has_audio(video):
            cmd += ["-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
        else:
            cmd += ["-an"]
        subprocess.run(cmd + [str(out)], check=True)
    return out
