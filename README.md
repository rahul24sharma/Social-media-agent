# Social media agent

Long video in, captioned vertical clips out, with Claude Code choosing the best moments.

```
URL / file ──yt-dlp──▶ video ──whisper──▶ transcript ──Claude picks clips──▶ clips.json ──ffmpeg──▶ 9:16 captioned mp4s
```

## Setup

```bash
pip install -e '.[transcribe,dev]'   # needs ffmpeg on PATH
scripts/install-skills.sh            # optional: third-party Claude skills (see below)
```

## Use with Claude Code

Open the repo in Claude Code and ask, for example: *"Make 3 TikToks from https://youtu.be/…"*.
The `social-video` skill walks Claude through fetching, transcribing, proposing clips for your approval and rendering them.

## Use by hand

```bash
sma fetch "https://youtu.be/VIDEO"                 # -> work/VIDEO.mp4
sma transcribe work/VIDEO.mp4 --model small        # -> work/VIDEO.transcript.json + outline
cat > clips.json <<'JSON'
[{"name": "hook", "start": "1:02.4", "end": "1:38.0", "presets": ["tiktok", "square"], "focus_x": 0.45}]
JSON
sma render work/VIDEO.mp4 --clips clips.json --captions bold   # -> out/hook.tiktok.mp4, out/hook.square.mp4
```

Each clip is cropped to the target aspect around `focus_x`, scaled to 1080 px wide, given word-timed
burned-in captions and loudness-normalised to -14 LUFS.

## Third-party skills

`scripts/install-skills.sh` fetches these at the commits pinned in `skills.lock` and links their skills into
`.claude/skills/`. They are not redistributed here; each keeps its own license (MIT unless noted).

| Repo | What it adds |
|---|---|
| [yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) | downloading (pip dependency) |
| [openai/whisper](https://github.com/openai/whisper) | transcription (pip dependency) |
| [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill), [ychoi-kr/claude-ffmpeg-skill](https://github.com/ychoi-kr/claude-ffmpeg-skill) | ffmpeg know-how |
| [kurbaitaev/ghost-editor](https://github.com/kurbaitaev/ghost-editor) | automated editing |
| [AgriciDaniel/claude-shorts](https://github.com/AgriciDaniel/claude-shorts) | Remotion animated captions |
| [cloudai-x/threejs-skills](https://github.com/cloudai-x/threejs-skills), [Impertio-Studio/three.js-claude-skill-package](https://github.com/Impertio-Studio/three.js-claude-skill-package) | Three.js 3D |
| [iart-ai/motion-skills](https://github.com/iart-ai/motion-skills), [Barty-Bart/motion-graphics](https://github.com/Barty-Bart/motion-graphics), [mattypark/motion-graphics-skill](https://github.com/mattypark/motion-graphics-skill) (no license file) | motion graphics |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) (Apache-2.0) | HTML-to-video frames |
| [LPengYang/MotionClone](https://github.com/LPengYang/MotionClone) | reference only (research code, GPU) |
| [zhuyansen/awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills) | reference list |
