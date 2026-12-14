# Day 24: Stronger Repository Checks

## Added to `scripts/check_repo.py`
- Every `scripts/x.py` named in the Makefile or README must exist (catches typos and renamed scripts).
- `--deep`: every script that uses argparse is started with `--help`; scripts that fail only because an optional geo package is missing are skipped. Scripts without argparse are only syntax-checked, because `--help` would otherwise *run* them (a first version did exactly that and was fixed after the check executed `check_completion.py`).

```bash
python scripts/check_repo.py          # quick
python scripts/check_repo.py --deep   # also starts every script
```

## Why
A README that tells a reader to run a script that no longer exists is the most common way a project fails to reproduce.

## Limitations
`--help` proves the script starts and its arguments parse, not that it works on real data.
