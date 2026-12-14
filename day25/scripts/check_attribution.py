"""Day 25: check that data credits appear where results are shown, and write docs/data_licenses.md.

Usage
  python scripts/check_attribution.py            # check README, Looker guide, dashboard, final report
  python scripts/check_attribution.py --write    # also (re)write docs/data_licenses.md

Exit code 1 if any existing file lacks a required credit.
"""
import argparse
import sys

from geopulse import attribution as at
from geopulse.config import PROJECT_ROOT


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    if a.write:
        out = PROJECT_ROOT / "docs" / "data_licenses.md"
        out.write_text(at.render_licenses(), encoding="utf-8")
        print(f"Wrote {out}")
    res = at.check_files(PROJECT_ROOT)
    bad = 0
    for f, missing in res.items():
        print(f"[{'ok' if not missing else 'MISSING'}] {f}" + (": " + ", ".join(missing) if missing else ""))
        bad += len(missing)
    print("\nCredit line:", at.credit_line())
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
