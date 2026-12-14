"""Day 23: a manifest (path, size, SHA-256, rows) of every generated output, to prove what a run produced.

The manifest has no timestamps, so rerunning the pipeline on the same data gives an identical file
(or shows exactly which outputs changed). `verify` compares the folder with a saved manifest.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

TRACKED_DIRS = ["reports", "dashboards"]
SKIP_NAMES = {"manifest.csv", ".gitkeep"}
COLUMNS = ["path", "bytes", "sha256", "rows"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def count_rows(path: Path) -> int | None:
    if path.suffix.lower() != ".csv":
        return None
    with open(path, "rb") as f:
        return max(sum(1 for _ in f) - 1, 0)


def build(root: Path, dirs: list[str] = TRACKED_DIRS) -> pd.DataFrame:
    rows = []
    for d in dirs:
        base = Path(root) / d
        if not base.exists():
            continue
        for f in sorted(p for p in base.rglob("*") if p.is_file() and p.name not in SKIP_NAMES):
            rows.append({"path": f.relative_to(root).as_posix(), "bytes": f.stat().st_size, "sha256": sha256(f), "rows": count_rows(f)})
    return pd.DataFrame(rows, columns=COLUMNS)


def verify(root: Path, saved: pd.DataFrame, dirs: list[str] = TRACKED_DIRS) -> dict[str, list[str]]:
    now = build(root, dirs).set_index("path")
    old = saved.set_index("path")
    return {"missing": sorted(set(old.index) - set(now.index)),
            "new": sorted(set(now.index) - set(old.index)),
            "changed": sorted(p for p in set(old.index) & set(now.index) if old.loc[p, "sha256"] != now.loc[p, "sha256"])}


def summary(m: pd.DataFrame) -> str:
    if m.empty:
        return "No generated outputs found."
    by = m.assign(kind=m["path"].str.split("/").str[:2].str.join("/")).groupby("kind").size()
    return f"{len(m)} files, {m['bytes'].sum() / 1e6:.1f} MB: " + ", ".join(f"{k} ({v})" for k, v in by.items())
