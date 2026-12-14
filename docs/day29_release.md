# Day 29: Release Preparation

## What
- `CHANGELOG.md` generated from `docs/progress_log.md` (grouped by week, newest first), so the two cannot disagree.
- Version 1.0.0 set in `src/geopulse/__init__.py` (and `setup.py` if it carries a version).
- `make release-check`: tests, repository check (deep), attribution check and manifest verification in one command.

```bash
python scripts/build_changelog.py --version 1.0.0
make release-check
git tag -a v1.0.0 -m "GeoPulse 1.0.0"      # optional, after the final commit
```

## Limitations
The changelog is only as good as the progress log; keep one honest row per day.
