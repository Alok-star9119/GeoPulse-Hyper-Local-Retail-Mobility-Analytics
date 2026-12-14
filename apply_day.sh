#!/usr/bin/env bash
# Usage (from the REPO ROOT, venv active):  bash path/to/geopulse_days19_30/apply_day.sh 19
# Copies the files of one day into the repo, updates README/progress log up to that day, runs the tests.
set -e
N="$1"; HERE="$(cd "$(dirname "$0")" && pwd)"
[ -n "$N" ] && [ -d "$HERE/day$N" ] || { echo "Usage: bash apply_day.sh <19..30>"; exit 1; }
[ -f README.md ] && [ -d src/geopulse ] || { echo "Run this from the repository root (the folder with README.md and src/)."; exit 1; }
cp -r "$HERE/day$N/." .
rm -f COMMIT_MSG.txt
cp "$HERE/update_docs.py" ./update_docs.py
python update_docs.py --up-to "$N"
python -m pytest -q || echo "*** TESTS FAILED: fix before committing ***"
echo
echo "Now: git status ; git add -A ; git commit -m \"$(cat "$HERE/day$N/COMMIT_MSG.txt")\" ; git show --stat HEAD ; git push"
