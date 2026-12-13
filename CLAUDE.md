# Social media agent

Turns long videos into short, captioned clips for TikTok, Reels and Shorts. Claude picks the moments;
the `sma` CLI (src/social_agent) does fetch → transcribe → render.

- Main workflow: `.claude/skills/social-video/SKILL.md`.
- Setup: `pip install -e '.[transcribe,dev]'` (needs ffmpeg on PATH), then `scripts/install-skills.sh`
  to pull the pinned third-party skills from `skills.lock` into `.vendor/` and link them into `.claude/skills/`.
- Third-party code is never committed: it stays in `.vendor/` (gitignored). To add or bump a skill repo, edit `skills.lock`.
- Tests: `pytest` (render tests need ffmpeg; whisper is not needed for tests).
- Media files (`work/`, `out/`, *.mp4) are gitignored; don't commit them.
- Plugins: `.claude/settings.json` enables 7 plugins (superpowers, ui-ux-pro-max, claude-mem, context7, marketing-skills, claude-seo, taskmaster) and registers the wshobson/agents marketplace; see README.
