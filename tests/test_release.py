from geopulse import release as rl

LOG = """# Progress Log

| Day | Date | Work |
|---|---|---|
| 1 | 2026-11-01 | Setup |
| 8 | 2026-11-15 | Zones mapped to hubs |
| 22 | 2026-12-10 | Scorecards |
| 30 | 2026-12-20 | Completion check |
Some note with | pipes | that is not a row
"""


def test_parse_and_weeks():
    rows = rl.parse_log(LOG)
    assert [r[0] for r in rows] == [1, 8, 22, 30] and rows[1] == (8, "2026-11-15", "Zones mapped to hubs")
    assert [rl.week_of(d) for d in (1, 7, 8, 14, 15, 21, 22, 30, 31)] == [1, 1, 2, 2, 3, 3, 4, 4, 4]


def test_changelog_newest_first():
    md = rl.render_changelog(rl.parse_log(LOG), "1.0.0")
    assert md.index("## Week 4") < md.index("## Week 2") < md.index("## Week 1") and "## Week 3" not in md
    assert "- **Day 30** (2026-12-20): Completion check" in md and "**1.0.0**" in md
    assert "No progress-log rows" in rl.render_changelog([], "1.0.0")


def test_version_read_write(tmp_path):
    init = tmp_path / "src/geopulse/__init__.py"
    init.parent.mkdir(parents=True)
    init.write_text('"""Doc."""\n\n__version__ = "0.1.0"\n')
    assert rl.read_version(init) == "0.1.0"
    assert rl.set_version(init, "1.0.0") and rl.read_version(init) == "1.0.0"
    assert not rl.set_version(init, "1.0.0")                                   # second call changes nothing
    init.write_text('"""No version."""\n')
    assert rl.read_version(init) is None and rl.set_version(init, "2.0.0") and rl.read_version(init) == "2.0.0"


def test_version_problems(tmp_path):
    (tmp_path / "src/geopulse").mkdir(parents=True)
    (tmp_path / "src/geopulse/__init__.py").write_text('__version__ = "1.0.0"\n')
    (tmp_path / "setup.py").write_text('setup(name="x", version="0.1.0")\n')
    assert rl.version_problems(tmp_path, "1.0.0") == ["setup.py has version 0.1.0, expected 1.0.0"]
    (tmp_path / "setup.py").write_text('setup(name="x", version="1.0.0")\n')
    assert rl.version_problems(tmp_path, "1.0.0") == []
