#!/usr/bin/env bash
# Copies every skill in skills/ into ~/.claude/skills and installs their dependencies.
# Usage: bash restore.sh            (skills + dependencies)
#        bash restore.sh --no-deps  (copy the skills only)
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="$HOME/.claude/skills"
mkdir -p "$DEST"
for d in "$HERE"/skills/*/; do
  n="$(basename "$d")"
  rm -rf "$DEST/$n.new" && cp -a "$d" "$DEST/$n.new"
  # keep a saved ghost-editor .env (API keys) across re-installs
  [ -f "$DEST/$n/.env" ] && cp -a "$DEST/$n/.env" "$DEST/$n.new/.env"
  rm -rf "$DEST/$n" && mv "$DEST/$n.new" "$DEST/$n"
  echo "installed $n"
done
# Remotion skills: no licence for redistribution, so they are fetched from Remotion's own repo
TMP="$(mktemp -d)"
if git clone -q --depth 1 https://github.com/remotion-dev/skills "$TMP/remotion"; then
  for d in "$TMP"/remotion/skills/*/; do n="$(basename "$d")"; rm -rf "$DEST/$n"; cp -a "$d" "$DEST/$n"; echo "installed $n"; done
else
  echo "could not download the Remotion skills from github.com/remotion-dev/skills"
fi
rm -rf "$TMP"
[ "${1:-}" = "--no-deps" ] && exit 0

echo "--- dependencies"
command -v apt-get >/dev/null && { apt-get install -y -q libegl1 >/dev/null 2>&1 || (apt-get update -q >/dev/null 2>&1 && apt-get install -y -q libegl1 >/dev/null 2>&1); }
python3 -m pip install -q openai-whisper opencv-python google-genai 'skia-python>=87.6' numpy pillow scipy
# ghost-editor sound effects and music beds (downloaded from mixkit.co, not stored in git)
python3 "$DEST/ghost-editor/scripts/library_restore.py" --music-only
python3 "$DEST/ghost-editor/scripts/library_restore.py" --sfx-only
# reanimate script packages (needs bun)
if command -v bun >/dev/null; then (cd "$DEST/reanimate/scripts" && bun install --silent); else echo "bun not found: reanimate needs it (https://bun.sh)"; fi

echo "--- checks"
bash "$DEST/ghost-editor/scripts/doctor.sh" 2>&1 | tail -1
python3 "$DEST/cinematic-film/scripts/check_setup.py" 2>&1 | tail -1
echo "Gemini key for ghost-editor: put GEMINI_API_KEY=... in $DEST/ghost-editor/.env (it is never committed)."
