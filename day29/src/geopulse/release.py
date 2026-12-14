"""Day 29: release preparation - changelog from the progress log, version consistency.

The progress log (docs/progress_log.md) is the single record of what each day delivered. The changelog is
generated from it, grouped by week, so the two can never disagree.
"""
from __future__ import annotations

import re
from pathlib import Path

ROW = re.compile(r"^\|\s*(\d+)\s*\|\s*([0-9-]+)\s*\|\s*(.+?)\s*\|\s*$")
WEEKS = [(1, 7), (8, 14), (15, 21), (22, 30)]


def parse_log(text: str) -> list[tuple[int, str, str]]:
    rows = [(int(m.group(1)), m.group(2), m.group(3)) for l in text.splitlines() if (m := ROW.match(l))]
    return sorted(rows)


def week_of(day: int) -> int:
    for i, (a, b) in enumerate(WEEKS, 1):
        if a <= day <= b:
            return i
    return len(WEEKS)


def render_changelog(rows: list[tuple[int, str, str]], version: str) -> str:
    L = ["# Changelog", "", f"Generated from `docs/progress_log.md` by `scripts/build_changelog.py`. Current version: **{version}**.", ""]
    if not rows:
        return "\n".join(L + ["No progress-log rows found.", ""])
    for wk in sorted({week_of(d) for d, _, _ in rows}, reverse=True):
        L += [f"## Week {wk}", ""]
        L += [f"- **Day {d}** ({date}): {what}" for d, date, what in reversed(rows) if week_of(d) == wk]
        L.append("")
    return "\n".join(L)


def read_version(init_py: Path) -> str | None:
    m = re.search(r'__version__\s*=\s*"([^"]+)"', Path(init_py).read_text(encoding="utf-8"))
    return m.group(1) if m else None


def set_version(init_py: Path, version: str) -> bool:
    """Write the version into __init__.py. Returns True if the file changed."""
    p = Path(init_py)
    text = p.read_text(encoding="utf-8")
    new = re.sub(r'__version__\s*=\s*"[^"]+"', f'__version__ = "{version}"', text) if "__version__" in text else text.rstrip("\n") + f'\n\n__version__ = "{version}"\n'
    if new == text:
        return False
    p.write_text(new, encoding="utf-8")
    return True


def setup_version(setup_py: Path) -> str | None:
    p = Path(setup_py)
    m = re.search(r'version\s*=\s*"([^"]+)"', p.read_text(encoding="utf-8")) if p.exists() else None
    return m.group(1) if m else None


def version_problems(root: Path, expected: str) -> list[str]:
    bad = []
    v = read_version(Path(root) / "src" / "geopulse" / "__init__.py")
    if v != expected:
        bad.append(f"src/geopulse/__init__.py has version {v}, expected {expected}")
    s = setup_version(Path(root) / "setup.py")
    if s is not None and s != expected:
        bad.append(f"setup.py has version {s}, expected {expected}")
    return bad
