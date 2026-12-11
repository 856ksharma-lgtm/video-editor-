#!/usr/bin/env bash
# Installs every skill in this repo into ~/.claude/skills, plus the ones fetched from their own repos,
# and installs their dependencies.
#   bash restore.sh                 skills + dependencies
#   bash restore.sh --no-deps       skills only
#   bash restore.sh --openmontage   also clone and set up the OpenMontage project in ~/openmontage
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="$HOME/.claude/skills"
NODEPS=0; OPENMONTAGE=0
for arg in "$@"; do
  case "$arg" in
    --no-deps) NODEPS=1 ;;
    --openmontage) OPENMONTAGE=1 ;;
    *) echo "unknown option: $arg"; exit 2 ;;
  esac
done
mkdir -p "$DEST"

# 1. skills stored in this repo
for d in "$HERE"/skills/*/; do
  n="$(basename "$d")"
  rm -rf "$DEST/$n.new" && cp -a "$d" "$DEST/$n.new"
  # keep a saved .env (API keys) across re-installs
  [ -f "$DEST/$n/.env" ] && cp -a "$DEST/$n/.env" "$DEST/$n.new/.env"
  rm -rf "$DEST/$n" && mv "$DEST/$n.new" "$DEST/$n"
  echo "installed $n"
done

# 2. animation skills: the skills need their kit next to them, so the folder is kept whole
#    in ~/.claude/claude-animation-skills and each skill is linked into ~/.claude/skills
ANIM="$HOME/.claude/claude-animation-skills"
mkdir -p "$ANIM"
cp -a "$HERE"/bundles/claude-animation-skills/. "$ANIM"/
for d in "$ANIM"/skills/*/; do
  n="$(basename "$d")"
  if [ -e "$DEST/$n" ] && [ ! -L "$DEST/$n" ]; then echo "skip $n: $DEST/$n exists and is not a link"; continue; fi
  ln -sfn "${d%/}" "$DEST/$n"; echo "linked $n"
done

# 3. Remotion skills: no licence for redistribution, so they are fetched from Remotion's own repo
TMP="$(mktemp -d)"
if git clone -q --depth 1 https://github.com/remotion-dev/skills "$TMP/remotion"; then
  for d in "$TMP"/remotion/skills/*/; do n="$(basename "$d")"; rm -rf "$DEST/$n"; cp -a "$d" "$DEST/$n"; echo "installed $n"; done
else
  echo "could not download the Remotion skills from github.com/remotion-dev/skills"
fi
rm -rf "$TMP"

# 3b. Research skills from ComposioHQ/awesome-claude-skills (Apache-2.0 for the repo, but no licence file to keep
#     beside the copies), fetched from their own repo: research for scripts, competitors' ads, and leads
TMP="$(mktemp -d)"
if git clone -q --depth 1 https://github.com/ComposioHQ/awesome-claude-skills "$TMP/awesome"; then
  for n in content-research-writer competitive-ads-extractor lead-research-assistant; do
    if [ -f "$TMP/awesome/$n/SKILL.md" ]; then rm -rf "$DEST/$n"; cp -a "$TMP/awesome/$n" "$DEST/$n"; echo "installed $n"; else echo "could not find $n in awesome-claude-skills"; fi
  done
else
  echo "could not download the research skills from github.com/ComposioHQ/awesome-claude-skills"
fi
rm -rf "$TMP"

# 4. Lemo-Opuscar: its instructions are CC BY-NC, so the skill is fetched from its own repo;
#    on first use it downloads its style library into ~/lemo-opuscar
TMP="$(mktemp -d)"
if git clone -q --depth 1 https://github.com/lemomo-ai/lemo-opuscar "$TMP/lemo"; then
  rm -rf "$DEST/lemo-opuscar"; cp -a "$TMP/lemo/plugin/skills/lemo-opuscar" "$DEST/lemo-opuscar"
  # point it at ffmpeg 7 in ~/.local/opt/ffmpeg7 (installed below), leaving the system ffmpeg for other skills
  S="$DEST/lemo-opuscar"
  perl -0pi -e 's|(set -e\n)|$1# ffmpeg 7 installed beside the system ffmpeg 6.1 (Ubuntu 24.04) is used first\n[ -x "\$HOME/.local/opt/ffmpeg7/ffmpeg" ] \&\& PATH="\$HOME/.local/opt/ffmpeg7:\$PATH" \&\& export PATH\n|' "$S/scripts/setup.sh"
  perl -0pi -e 's|(1\. \*\*Get the library\.\*\*)|**ffmpeg 7 on this machine:** if `~/.local/opt/ffmpeg7/ffmpeg` exists, start every shell command that runs library tools, `build.sh` or `mux.sh` with `export PATH="\$HOME/.local/opt/ffmpeg7:\$PATH" &&` (the system ffmpeg is 6.x, which the library rejects; other skills keep using the system one).\n\n$1|' "$S/SKILL.md"
  echo "installed lemo-opuscar"
else
  echo "could not download lemo-opuscar from github.com/lemomo-ai/lemo-opuscar"
fi
rm -rf "$TMP"

# 5. Claude Code plugins: designer-skills (skills + slash commands such as /start-here), installed with the claude CLI
if command -v claude >/dev/null; then
  claude plugin marketplace add Owl-Listener/designer-skills >/dev/null 2>&1 || claude plugin marketplace update designer-skills >/dev/null 2>&1
  # the 9 plugins in designer-skills itself, then 24 from the same author's other repos listed in its catalogue
  for p in design-research design-systems ux-strategy ui-design interaction-design prototyping-testing design-ops designer-toolkit visual-critique \
           program-planning stakeholder-comms delivery-execution cross-functional-alignment measurement-ops process-design \
           people-management team-building design-strategy org-influence operating-cadence leadership-craft \
           model-interaction-design ai-alignment-reasoning system-behavior-shaping evaluation design-agent-orchestration prompt-architecture \
           cognitive-accessibility inclusive-interaction accessible-content inclusive-personas adaptive-interfaces accessibility-decisions; do
    claude plugin install "$p@designer-skills" --scope user >/dev/null 2>&1 && echo "installed plugin $p" || echo "could not install plugin $p"
  done
  # HyperFrames (HeyGen): 9 skills for making videos from HTML
  claude plugin marketplace add heygen-com/hyperframes >/dev/null 2>&1 || claude plugin marketplace update hyperframes >/dev/null 2>&1
  claude plugin install hyperframes@hyperframes --scope user >/dev/null 2>&1 && echo "installed plugin hyperframes" || echo "could not install plugin hyperframes"
  # motion-graphic (JakeB-5): brief to a single-file, beat-synced canvas motion graphic; its checker needs puppeteer-core
  claude plugin marketplace add JakeB-5/motion-graphic-skill >/dev/null 2>&1 || claude plugin marketplace update motion-graphic-skill >/dev/null 2>&1
  if claude plugin install motion-graphic@motion-graphic-skill --scope user >/dev/null 2>&1; then
    echo "installed plugin motion-graphic"
    if [ "$NODEPS" = 0 ]; then
      for MG in "$HOME"/.claude/plugins/cache/motion-graphic-skill/motion-graphic/*/skills/motion-graphic/scripts; do
        [ -d "$MG/node_modules/puppeteer-core" ] || npm i --silent --no-audit --no-fund --prefix "$MG" puppeteer-core@23
      done
    fi
  else echo "could not install plugin motion-graphic"; fi
  # watch (claude-video): /watch a video file or link: frames + transcript, or Gemini watches it
  claude plugin marketplace add bradautomates/claude-video >/dev/null 2>&1 || claude plugin marketplace update claude-video >/dev/null 2>&1
  claude plugin install watch@claude-video --scope user >/dev/null 2>&1 && echo "installed plugin watch" || echo "could not install plugin watch"
else
  echo "claude CLI not found: install designer-skills in Claude Code with /plugin marketplace add Owl-Listener/designer-skills"
fi

# 6. Three.js graphics skills (28, MIT), installed by their own npm installer
npx -y threejs-awesome-graphics-agent-skills@latest install --agent claude-code --force >/dev/null 2>&1 && echo "installed 28 threejs-* skills" || echo "could not install the threejs-* skills"

if [ "$NODEPS" = 1 ]; then
  [ "$OPENMONTAGE" = 1 ] && echo "--openmontage skipped with --no-deps"
  exit 0
fi

echo "--- dependencies"
if command -v apt-get >/dev/null; then
  apt-get install -y -q libegl1 >/dev/null 2>&1 || (apt-get update -q >/dev/null 2>&1 && apt-get install -y -q libegl1 >/dev/null 2>&1)
fi
python3 -m pip install -q yt-dlp openai-whisper opencv-python google-genai 'skia-python>=87.6' numpy pillow scipy
# onnxruntime-node (pulled in by HyperFrames) otherwise tries to download GPU files and fails without a GPU
grep -q 'onnxruntime-node-install-cuda' "$HOME/.npmrc" 2>/dev/null || echo 'onnxruntime-node-install-cuda=skip' >> "$HOME/.npmrc"

# ghost-editor sound effects and music beds (downloaded from mixkit.co, not stored in git)
python3 "$DEST/ghost-editor/scripts/library_restore.py" --music-only
python3 "$DEST/ghost-editor/scripts/library_restore.py" --sfx-only

# reanimate script packages (needs bun)
if command -v bun >/dev/null; then (cd "$DEST/reanimate/scripts" && bun install --silent); else echo "bun not found: reanimate needs it (https://bun.sh)"; fi

# animation kit: GSAP from npm (its setup script uses cdnjs, which cloud sessions may block), then the kit's own setup
if [ ! -s "$ANIM/kit/vendor/gsap.min.js" ]; then
  T="$(mktemp -d)"
  (cd "$T" && npm pack -s gsap@3.12.5 >/dev/null && tar xzf gsap-3.12.5.tgz) && mkdir -p "$ANIM/kit/vendor" && cp "$T/package/dist/gsap.min.js" "$ANIM/kit/vendor/"
  rm -rf "$T"
fi
bash "$ANIM/kit/setup.sh"

# Lemo-Opuscar needs ffmpeg 7+ (Ubuntu 24.04 ships 6.1): a checked static build into ~/.local/opt/ffmpeg7,
# used only by Lemo-Opuscar. In a cloud session johnvansickle.com must be an allowed host.
FF7="$HOME/.local/opt/ffmpeg7"
if [ ! -x "$FF7/ffmpeg" ] && ! ffmpeg -version 2>/dev/null | head -1 | grep -qE 'version n?([7-9]|[1-9][0-9])\.'; then
  T="$(mktemp -d)"; U=https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz
  if curl -sSfL -o "$T/ff.tar.xz" "$U" && curl -sSfL -o "$T/ff.md5" "$U.md5" \
     && (cd "$T" && echo "$(cut -d' ' -f1 ff.md5)  ff.tar.xz" | md5sum -c --quiet -) && tar xJf "$T/ff.tar.xz" -C "$T"; then
    mkdir -p "$FF7" && cp "$T"/ffmpeg-*-static/ffmpeg "$T"/ffmpeg-*-static/ffprobe "$FF7"/ && echo "installed ffmpeg 7 in $FF7"
  else
    echo "could not get ffmpeg 7 from johnvansickle.com: lemo-opuscar can't export films until it is installed"
  fi
  rm -rf "$T"
fi
# Lemo-Opuscar: style library and its core packages
sh "$DEST/lemo-opuscar/scripts/setup.sh" && sh "$DEST/lemo-opuscar/scripts/setup.sh" deps

# OpenMontage: a whole project (AGPL), cloned from its own repo
if [ "$OPENMONTAGE" = 1 ]; then
  if [ ! -d "$HOME/openmontage/.git" ]; then git clone -q --depth 1 https://github.com/openmontageinc/openmontage "$HOME/openmontage"; fi
  (cd "$HOME/openmontage" && make setup)
fi

echo "--- checks"
bash "$DEST/ghost-editor/scripts/doctor.sh" 2>&1 | tail -1
python3 "$DEST/cinematic-film/scripts/check_setup.py" 2>&1 | tail -1
echo "Gemini key for ghost-editor: put GEMINI_API_KEY=... in $DEST/ghost-editor/.env (it is never committed)."
echo "Start a new Claude Code session so the skills load."
