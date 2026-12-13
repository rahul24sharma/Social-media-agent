---
name: social-video
description: Turn a long video (YouTube/any yt-dlp URL or a local file) into captioned vertical clips for TikTok, Instagram Reels and YouTube Shorts. Use when the user asks to make clips, shorts, reels or social posts from a video, or to caption, reframe or cut a video for social media.
---

# Social video: long video → captioned clips

This repo's `sma` CLI does the mechanical work; you do the editorial work (choosing moments, titles, captions copy).

## Steps

1. **Fetch.** `sma fetch "<url or path>"` prints the local mp4 path (saved under `work/`).
   Only download videos the user owns or has the right to reuse; say so if that is unclear.
2. **Transcribe.** `sma transcribe <video> --model base` writes `<video>.transcript.json` and prints a
   timestamped outline. Use `--model small` or `medium` for accuracy, `tiny` for speed. Reruns reuse the saved transcript.
3. **Choose clips.** Read the outline and pick 3–5 moments that stand alone:
   - opens with a hook in the first 2 seconds (a claim, question, number or surprise), no "so, um" warm-up;
   - one idea, complete payoff, ends on a sentence boundary;
   - 20–60 s is the sweet spot (Reels/Shorts max 180 s, TikTok 600 s).
   Start a little before the first word (~0.2 s) and end ~0.3 s after the last.
   Show the user the candidates (time range, hook line, why it works) and let them choose before rendering.
4. **Write `clips.json`:**
   ```json
   [{"name": "pricing-hook", "start": "4:12.3", "end": "4:51.0", "presets": ["tiktok"], "focus_x": 0.5}]
   ```
   `focus_x` (0 = left edge, 1 = right edge) sets where the vertical crop sits. Extract a frame with
   `ffmpeg -ss <t> -i <video> -frames:v 1 frame.jpg` and look at it to place the speaker.
   Presets: `tiktok`, `reels`, `shorts` (1080×1920), `square`, `landscape`.
5. **Render.** `sma render <video> --clips clips.json --captions bold` (styles: `bold`, `clean`, `none`).
   Outputs go to `out/<name>.<preset>.mp4`, normalised to -14 LUFS.
6. **Check.** Pull a frame from each output and look at it (captions readable, speaker in frame), then
   give the user the files plus a suggested caption, 3–5 hashtags and the hook line for each clip.

## Going further

If the user wants more than cut + caption, use the installed third-party skills (run
`scripts/install-skills.sh` first if `.claude/skills/` only contains this skill):
- `agricidaniel--claude-shorts`: Remotion-rendered animated caption styles.
- `kurbaitaev--ghost-editor`: automated long-form edits (silence/filler removal).
- `*ffmpeg*` skills: any other ffmpeg task (speed, overlays, GIFs, compression).
- `iart-ai--*`, `barty-bart--*`, `mattypark--*`, `heygen-com--hyperframes*`: motion graphics, lower thirds, explainers, b-roll.
- `cloudai-x--threejs-*`, `impertio-studio--threejs-*`: 3D scenes and title cards.
These skills may need their own dependencies (Node, Remotion, GPU); check their SKILL.md before use.
