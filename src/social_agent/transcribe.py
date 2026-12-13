"""Speech to text with word timestamps, via openai-whisper."""
from __future__ import annotations

from pathlib import Path

from .transcript import Segment, Transcript, Word


def transcribe(video: Path, model: str = "base", language: str | None = None) -> Transcript:
    try:
        import whisper
    except ImportError as e:  # pragma: no cover
        raise SystemExit("openai-whisper is not installed: pip install -e '.[transcribe]'") from e

    result = whisper.load_model(model).transcribe(
        str(video), word_timestamps=True, language=language, verbose=False
    )
    segments = [
        Segment(
            start=float(s["start"]),
            end=float(s["end"]),
            text=s["text"],
            words=[Word(w["word"].strip(), float(w["start"]), float(w["end"])) for w in s.get("words", [])],
        )
        for s in result["segments"]
    ]
    return Transcript(str(video), result.get("language", language or ""), segments)
