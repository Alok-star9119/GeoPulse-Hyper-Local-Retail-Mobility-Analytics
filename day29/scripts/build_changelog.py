"""Day 29: generate CHANGELOG.md from docs/progress_log.md and set the release version.

Usage
  python scripts/build_changelog.py                  # write CHANGELOG.md (version from src/geopulse/__init__.py)
  python scripts/build_changelog.py --version 1.0.0  # also set the version in __init__.py (and setup.py if it has one)

Output (committed): CHANGELOG.md
"""
import argparse
import re

from geopulse import release as rl
from geopulse.config import PROJECT_ROOT


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version")
    a = ap.parse_args()
    init = PROJECT_ROOT / "src" / "geopulse" / "__init__.py"
    if a.version:
        if not re.fullmatch(r"\d+\.\d+\.\d+", a.version):
            raise SystemExit("Version must look like 1.0.0")
        changed = rl.set_version(init, a.version)
        setup = PROJECT_ROOT / "setup.py"
        if setup.exists() and rl.setup_version(setup) not in (None, a.version):
            setup.write_text(re.sub(r'version\s*=\s*"[^"]+"', f'version="{a.version}"', setup.read_text(encoding="utf-8"), count=1), encoding="utf-8")
        print(f"Version set to {a.version}" + ("" if changed else " (already)"))
    version = rl.read_version(init) or "unknown"
    rows = rl.parse_log((PROJECT_ROOT / "docs" / "progress_log.md").read_text(encoding="utf-8"))
    (PROJECT_ROOT / "CHANGELOG.md").write_text(rl.render_changelog(rows, version), encoding="utf-8")
    print(f"CHANGELOG.md written: {len(rows)} day(s), version {version}")
    for p in rl.version_problems(PROJECT_ROOT, version):
        print("WARNING:", p)


if __name__ == "__main__":
    main()
