"""Day 23: write or verify the manifest of generated outputs (reports/ and dashboards/).

Usage
  python scripts/build_manifest.py            # write reports/manifest.csv
  python scripts/build_manifest.py --verify   # compare current outputs with the saved manifest (exit 1 if different)

Output (committed): reports/manifest.csv. Rerunning on unchanged data should leave it unchanged.
"""
import argparse
import sys

import pandas as pd

from geopulse import manifest as mf
from geopulse.config import PROJECT_ROOT, REPORTS_DIR, ensure_directories


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args()
    ensure_directories()
    path = REPORTS_DIR / "manifest.csv"
    if a.verify:
        if not path.exists():
            raise SystemExit("No manifest yet. Run: python scripts/build_manifest.py")
        diff = mf.verify(PROJECT_ROOT, pd.read_csv(path))
        for k, items in diff.items():
            print(f"{k}: {len(items)}")
            for i in items[:20]:
                print(f"   - {i}")
        sys.exit(1 if any(diff.values()) else 0)
    m = mf.build(PROJECT_ROOT)
    m.to_csv(path, index=False)
    print(mf.summary(m))
    print(f"Saved {path}")


if __name__ == "__main__":
    main()
