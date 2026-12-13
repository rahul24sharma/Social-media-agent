"""Build burned-in captions (ASS) from word timestamps: short, punchy, vertical-friendly."""
from __future__ import annotations

from dataclasses import dataclass

from .transcript import Word

STYLES = {
    # name: (font size at 1920px height, primary colour, highlight colour) in ASS &HBBGGRR
    "bold": (96, "&H00FFFFFF", "&H0000E5FF"),
    "clean": (72, "&H00FFFFFF", "&H00FFFFFF"),
}


@dataclass
class Cue:
    start: float
    end: float
    words: list[str]


def group_words(words: list[Word], max_words: int = 3, max_gap: float = 0.6) -> list[Cue]:
    """Chunk words into short cues; break on pauses and sentence ends."""
    cues: list[Cue] = []
    cur: list[Word] = []
    for w in words:
        if cur and (len(cur) >= max_words or w.start - cur[-1].end > max_gap
                    or cur[-1].text.endswith((".", "?", "!"))):
            cues.append(Cue(cur[0].start, cur[-1].end, [x.text for x in cur]))
            cur = []
        cur.append(w)
    if cur:
        cues.append(Cue(cur[0].start, cur[-1].end, [x.text for x in cur]))
    # Hold each cue until the next begins, so captions do not flicker off between words.
    for a, b in zip(cues, cues[1:]):
        if 0 < b.start - a.end < 0.5:
            a.end = b.start
    return cues


def _ts(t: float) -> str:
    t = max(t, 0.0)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "(").replace("}", ")").replace("\n", " ")


def build_ass(words: list[Word], offset: float, width: int, height: int,
              style: str = "bold", max_words: int = 3) -> str:
    """ASS subtitle file for words, with times shifted by -offset (the clip start)."""
    size, primary, _ = STYLES[style]
    size = round(size * height / 1920)
    margin_v = round(height * 0.22)
    header = (
        "[Script Info]\nScriptType: v4.00+\n"
        f"PlayResX: {width}\nPlayResY: {height}\nWrapStyle: 0\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
        "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Cap,DejaVu Sans,{size},{primary},{primary},&H00000000,&H80000000,"
        f"-1,0,0,0,100,100,0,0,1,{max(2, size // 14)},2,2,60,60,{margin_v},1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    lines = []
    for cue in group_words(words, max_words=max_words):
        text = _escape(" ".join(cue.words))
        if style == "bold":
            text = text.upper()
        pop = r"{\fscx85\fscy85\t(0,80,\fscx100\fscy100)}" if style == "bold" else ""
        lines.append(f"Dialogue: 0,{_ts(cue.start - offset)},{_ts(cue.end - offset)},Cap,,0,0,0,,{pop}{text}")
    return header + "\n".join(lines) + "\n"
