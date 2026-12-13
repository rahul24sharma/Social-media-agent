"""`sma` command line: the steps Claude (or you) run to turn one long video into clips.

  sma fetch URL_OR_FILE            -> work/<id>.mp4
  sma transcribe VIDEO             -> VIDEO.transcript.json (+ prints outline)
  sma outline TRANSCRIPT           -> timestamped lines to choose clips from
  sma render VIDEO --clips clips.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .render import PRESETS, render_clip
from .transcript import Transcript, parse_ts


def transcript_path(video: Path) -> Path:
    return video.with_suffix(".transcript.json")


def cmd_fetch(a):
    from .download import fetch
    print(fetch(a.source, Path(a.workdir)))


def cmd_transcribe(a):
    from .transcribe import transcribe
    video = Path(a.video)
    out = transcript_path(video)
    if out.exists() and not a.force:
        t = Transcript.load(out)
    else:
        t = transcribe(video, model=a.model, language=a.language)
        t.save(out)
    print(f"# transcript: {out}", file=sys.stderr)
    print(t.to_outline())


def cmd_outline(a):
    print(Transcript.load(Path(a.transcript)).to_outline())


def cmd_render(a):
    video = Path(a.video)
    clips = json.loads(Path(a.clips).read_text())
    tpath = Path(a.transcript) if a.transcript else transcript_path(video)
    transcript = Transcript.load(tpath) if tpath.exists() else None
    if transcript is None and a.captions != "none":
        print(f"# no transcript at {tpath}; rendering without captions", file=sys.stderr)
    outdir = Path(a.outdir)
    for i, c in enumerate(clips, 1):
        name = c.get("name") or f"clip{i:02d}"
        for preset in c.get("presets", [a.preset]):
            out = outdir / f"{name}.{preset}.mp4"
            render_clip(
                video, parse_ts(c["start"]), parse_ts(c["end"]), out, preset=preset,
                transcript=transcript, caption_style=None if a.captions == "none" else a.captions,
                focus_x=float(c.get("focus_x", 0.5)),
            )
            print(out)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sma", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(required=True)

    p = sub.add_parser("fetch", help="download a video (yt-dlp) or pass through a local file")
    p.add_argument("source"); p.add_argument("--workdir", default="work"); p.set_defaults(fn=cmd_fetch)

    p = sub.add_parser("transcribe", help="whisper transcript with word timestamps")
    p.add_argument("video"); p.add_argument("--model", default="base")
    p.add_argument("--language"); p.add_argument("--force", action="store_true"); p.set_defaults(fn=cmd_transcribe)

    p = sub.add_parser("outline", help="print a saved transcript as timestamped lines")
    p.add_argument("transcript"); p.set_defaults(fn=cmd_outline)

    p = sub.add_parser("render", help="render clips listed in a JSON file")
    p.add_argument("video"); p.add_argument("--clips", required=True)
    p.add_argument("--transcript"); p.add_argument("--outdir", default="out")
    p.add_argument("--preset", default="tiktok", choices=sorted(PRESETS))
    p.add_argument("--captions", default="bold", choices=["bold", "clean", "none"]); p.set_defaults(fn=cmd_render)

    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
