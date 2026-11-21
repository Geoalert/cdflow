#!/usr/bin/env bash
# Build a publishable folder: tool page + one project's data.
# Usage: scripts/assemble.sh talgar   ->  dist/talgar/{index.html,points.json,sprites/}
set -euo pipefail
cd "$(dirname "$0")/.."
p="${1:?project name under projects/}"
rm -rf "dist/$p"; mkdir -p "dist/$p"
cp tool/index.html "dist/$p/"
cp "projects/$p/points.json" "dist/$p/"
cp -r "projects/$p/sprites" "dist/$p/"
echo "dist/$p ready: serve it (python3 -m http.server 8765 -d dist/$p) or publish its files as an artifact"
