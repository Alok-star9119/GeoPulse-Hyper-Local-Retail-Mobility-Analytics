import pandas as pd

from geopulse import manifest as mf


def tree(tmp_path):
    (tmp_path / "reports/tables").mkdir(parents=True)
    (tmp_path / "reports/tables/a.csv").write_text("x,y\n1,2\n3,4\n")
    (tmp_path / "reports/fig.png").write_bytes(b"\x89PNG")
    (tmp_path / "dashboards/looker").mkdir(parents=True)
    (tmp_path / "dashboards/looker/b.csv").write_text("h\n")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/not_tracked.md").write_text("x")
    return tmp_path


def test_build_is_deterministic_and_counts_rows(tmp_path):
    r = tree(tmp_path)
    m1, m2 = mf.build(r), mf.build(r)
    assert m1.equals(m2) and list(m1.columns) == mf.COLUMNS
    row = m1.set_index("path").loc["reports/tables/a.csv"]
    assert row["rows"] == 2 and row["bytes"] == 12 and len(row["sha256"]) == 64
    assert pd.isna(m1.set_index("path").loc["reports/fig.png", "rows"])
    assert "docs/not_tracked.md" not in set(m1["path"])


def test_manifest_file_itself_is_ignored(tmp_path):
    r = tree(tmp_path)
    mf.build(r).to_csv(r / "reports/manifest.csv", index=False)
    assert "reports/manifest.csv" not in set(mf.build(r)["path"])


def test_verify_detects_changes(tmp_path):
    r = tree(tmp_path)
    saved = mf.build(r)
    assert mf.verify(r, saved) == {"missing": [], "new": [], "changed": []}
    (r / "reports/tables/a.csv").write_text("x,y\n1,2\n3,5\n")
    (r / "reports/fig.png").unlink()
    (r / "dashboards/looker/new.csv").write_text("z\n")
    d = mf.verify(r, saved)
    assert d == {"missing": ["reports/fig.png"], "new": ["dashboards/looker/new.csv"], "changed": ["reports/tables/a.csv"]}


def test_summary(tmp_path):
    assert "3 files" in mf.summary(mf.build(tree(tmp_path)))
    assert mf.summary(mf.build(tmp_path / "empty")) == "No generated outputs found."
