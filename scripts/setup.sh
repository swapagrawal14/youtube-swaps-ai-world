#!/usr/bin/env bash
# Setup for Swap's AI World: get the engine (video-director-skill) next to this repo's files and install its Python deps.
# The engine is NOT copied into this repo. It lives in ./engine (gitignored), or wherever VDS_ENGINE points.
#   bash scripts/setup.sh            clone or pull the engine, pip install its requirements + scipy
#   bash scripts/setup.sh --full     also run the engine's own setup (npm, fonts, headless Chromium) and its tests
# Needs: git, python3, ffmpeg (for renders). Never prints keys.
set -euo pipefail
cd "$(dirname "$0")/.."
REPO_URL="https://github.com/swapagrawal14/video-director-skill.git"
ENGINE="${VDS_ENGINE:-$PWD/engine}"

for c in git python3; do command -v "$c" >/dev/null || { echo "Install $c first"; exit 1; }; done
command -v ffmpeg >/dev/null || echo "Note: ffmpeg not found. You need it to render, burn captions and finish."

if [ -d "$ENGINE/.git" ]; then
  echo "Engine found at $ENGINE: pulling main"
  git -C "$ENGINE" pull --ff-only || { echo "Engine pull failed (local changes?). Fix it in $ENGINE, never force."; exit 1; }
else
  echo "Cloning engine into $ENGINE"
  git clone --depth 1 "$REPO_URL" "$ENGINE"
fi
echo "Engine at commit: $(git -C "$ENGINE" log --oneline -1)"

python3 -m pip install -q -r "$ENGINE/requirements.txt"
python3 -m pip install -q scipy

if [ "${1:-}" = "--full" ]; then
  bash "$ENGINE/scripts/setup.sh"
  python3 -m pip install -q pytest
  if [ -d "$ENGINE/tests" ]; then (cd "$ENGINE" && python3 -m pytest -q tests || echo "Engine tests reported failures: read them before rendering."); fi
fi

if [ "$ENGINE" != "$PWD/engine" ]; then
  echo "Engine is outside the repo. Before running episode scripts: export VDS_ENGINE=\"$ENGINE\""
fi
echo "Setup done. Next: read AGENTS.md, then engine/AGENTS.md."
