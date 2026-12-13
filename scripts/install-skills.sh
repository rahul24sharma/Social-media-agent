#!/usr/bin/env bash
# Fetch the third-party Claude skills pinned in skills.lock into .vendor/
# and link each skill folder into .claude/skills/ so Claude Code loads them.
# Nothing third-party is committed to this repo; re-run any time (idempotent).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENDOR="$ROOT/.vendor"
SKILLS="$ROOT/.claude/skills"
mkdir -p "$VENDOR" "$SKILLS"

while read -r repo commit paths; do
  [[ -z "${repo:-}" || "$repo" == \#* ]] && continue
  dir="$VENDOR/${repo//\//__}"
  if [[ ! -d "$dir/.git" ]]; then
    git init -q "$dir"
    git -C "$dir" remote add origin "https://github.com/$repo"
  fi
  if [[ "$(git -C "$dir" rev-parse -q --verify HEAD 2>/dev/null)" != "$commit" ]]; then
    echo "fetching $repo@${commit:0:7}"
    GIT_LFS_SKIP_SMUDGE=1 git -C "$dir" fetch -q --depth 1 origin "$commit"
    GIT_LFS_SKIP_SMUDGE=1 git -C "$dir" -c advice.detachedHead=false checkout -q --force FETCH_HEAD
  fi
  [[ "$paths" == "-" ]] && continue
  owner="${repo%%/*}"; owner="$(tr 'A-Z' 'a-z' <<<"$owner")"
  for pattern in $paths; do
    for src in "$dir"/$pattern; do
      [[ -f "$src/SKILL.md" ]] || continue
      if [[ "$pattern" == "." ]]; then name="${repo##*/}"; else name="$(basename "$src")"; fi
      link="$SKILLS/$owner--$(tr 'A-Z' 'a-z' <<<"$name")"
      ln -sfn "$src" "$link"
    done
  done
done < "$ROOT/skills.lock"

echo "linked skills:"; find "$SKILLS" -maxdepth 1 -type l -printf '  %f\n' | sort
