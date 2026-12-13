"""Transcript model shared by every step. Stored on disk as JSON."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class Word:
    text: str
    start: float
    end: float


@dataclass
class Segment:
    start: float
    end: float
    text: str
    words: list[Word] = field(default_factory=list)


@dataclass
class Transcript:
    source: str
    language: str
    segments: list[Segment]

    def words(self) -> list[Word]:
        return [w for s in self.segments for w in s.words]

    def words_between(self, start: float, end: float) -> list[Word]:
        return [w for w in self.words() if w.end > start and w.start < end]

    def save(self, path: Path) -> None:
        path.write_text(json.dumps(asdict(self), indent=1, ensure_ascii=False))

    @classmethod
    def load(cls, path: Path) -> "Transcript":
        d = json.loads(Path(path).read_text())
        segs = [
            Segment(s["start"], s["end"], s["text"], [Word(**w) for w in s.get("words", [])])
            for s in d["segments"]
        ]
        return cls(d["source"], d.get("language", ""), segs)

    def to_outline(self) -> str:
        """Timestamped lines, one per segment: the view Claude reads to pick clips."""
        return "\n".join(f"[{fmt_ts(s.start)} - {fmt_ts(s.end)}] {s.text.strip()}" for s in self.segments)


def fmt_ts(t: float) -> str:
    m, s = divmod(t, 60)
    h, m = divmod(int(m), 60)
    return f"{h:d}:{m:02d}:{s:05.2f}" if h else f"{m:02d}:{s:05.2f}"


def parse_ts(value: str | float) -> float:
    """Accept seconds ('83.5') or clock time ('1:23.5', '0:01:23')."""
    if isinstance(value, (int, float)):
        return float(value)
    total = 0.0
    for part in value.strip().split(":"):
        total = total * 60 + float(part)
    return total
