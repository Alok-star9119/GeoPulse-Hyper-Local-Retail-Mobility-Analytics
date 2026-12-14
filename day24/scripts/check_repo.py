"""Day 15: check the repository is clean before committing.

Usage
  python scripts/check_repo.py          # quick checks
  python scripts/check_repo.py --deep   # also start every script with --help (slower)

Looks for zip/PDF/raw-data files that would be committed, files over 5 MB, scripts without a
docstring, docs pages not linked from README.md and missing .gitignore rules.
Exit code 1 if any problem is found, so it can be run before every commit.
"""
import argparse
import sys

from geopulse.config import PROJECT_ROOT
from geopulse.hygiene import run_all


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--deep", action="store_true", help="also run every script with --help")
    results = run_all(PROJECT_ROOT, deep=ap.parse_args().deep)
    problems = 0
    for name, items in results.items():
        print(f"[{'ok' if not items else 'PROBLEM'}] {name}")
        for i in items:
            print(f"    - {i}")
        problems += len(items)
    print(f"\n{problems} problem(s)." if problems else "\nRepository looks clean.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
