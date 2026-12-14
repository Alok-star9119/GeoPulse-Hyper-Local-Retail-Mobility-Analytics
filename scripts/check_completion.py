"""Day 30: check the project against the internship objectives and write docs/completion_checklist.md.

Usage
  python scripts/check_completion.py

Exit code 1 if an objective has missing evidence files. Outputs that only exist after running on real
data (dashboard, result tables) are listed as 'run needed' and do not fail the check.
"""
import sys

from geopulse import completion as cp
from geopulse.config import PROJECT_ROOT


def main() -> None:
    out = PROJECT_ROOT / "docs" / "completion_checklist.md"
    out.write_text(cp.render(PROJECT_ROOT), encoding="utf-8")
    for r in cp.evaluate(PROJECT_ROOT):
        print(f"[{r['status']:7s}] {r['objective']} ({r['have']}/{r['total']})" + (f"  missing: {', '.join(r['missing'])}" if r["missing"] else ""))
    print(f"\nWrote {out}")
    sys.exit(0 if cp.all_done(PROJECT_ROOT) else 1)


if __name__ == "__main__":
    main()
