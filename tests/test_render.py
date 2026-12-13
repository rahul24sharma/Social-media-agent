import shutil
import subprocess

import pytest

from social_agent.cli import main
from social_agent.render import probe, render_clip
from social_agent.transcript import Segment, Transcript, Word

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")


@pytest.fixture
def landscape(tmp_path):
    src = tmp_path / "src.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30:duration=6",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=6", "-shortest",
                    "-c:v", "libx264", "-c:a", "aac", str(src)], check=True)
    return src


def video_stream(path):
    info = probe(path)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    return v, float(info["format"]["duration"])


def test_vertical_clip_with_captions(landscape, tmp_path):
    t = Transcript(str(landscape), "en", [Segment(1, 3, "hello world", [Word("hello", 1.2, 1.6), Word("world", 1.7, 2.2)])])
    out = render_clip(landscape, 1.0, 4.0, tmp_path / "c.mp4", "tiktok", transcript=t, focus_x=0.2)
    v, dur = video_stream(out)
    assert (v["width"], v["height"]) == (1080, 1920)
    assert abs(dur - 3.0) < 0.2


def test_rejects_bad_ranges(landscape, tmp_path):
    with pytest.raises(ValueError):
        render_clip(landscape, 3, 2, tmp_path / "x.mp4")
    with pytest.raises(ValueError):
        render_clip(landscape, 0, 200, tmp_path / "x.mp4", "reels")


def test_cli_render_multiple_presets(landscape, tmp_path):
    clips = tmp_path / "clips.json"
    clips.write_text('[{"name": "hook", "start": "0:01", "end": "0:03", "presets": ["shorts", "square"]}]')
    main([ "render", str(landscape), "--clips", str(clips), "--outdir", str(tmp_path / "out")])
    v, _ = video_stream(tmp_path / "out" / "hook.square.mp4")
    assert (v["width"], v["height"]) == (1080, 1080)
    assert (tmp_path / "out" / "hook.shorts.mp4").exists()
