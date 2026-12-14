from geopulse import completion as cp


def make(tmp_path, upto):
    for name, files in cp.OBJECTIVES[:upto]:
        for f in files:
            p = tmp_path / f
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("x")


def test_status_levels(tmp_path):
    make(tmp_path, 2)
    (tmp_path / cp.OBJECTIVES[2][1][0]).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / cp.OBJECTIVES[2][1][0]).write_text("x")                          # one file of the third objective only
    st = {r["objective"]: r["status"] for r in cp.evaluate(tmp_path)}
    assert st[cp.OBJECTIVES[0][0]] == "done" and st[cp.OBJECTIVES[2][0]] == "partial" and st[cp.OBJECTIVES[4][0]] == "missing"
    assert not cp.all_done(tmp_path)


def test_all_done_and_render(tmp_path):
    make(tmp_path, len(cp.OBJECTIVES))
    assert cp.all_done(tmp_path)
    md = cp.render(tmp_path)
    assert md.startswith("# Completion Checklist") and "PARTIAL" not in md and "MISSING" not in md
    assert "run needed" in md                                                      # generated outputs are not claimed
    (tmp_path / "reports").mkdir()
    (tmp_path / "reports/dashboard.html").write_text("x")
    assert {g["path"]: g["present"] for g in cp.generated_status(tmp_path)}["reports/dashboard.html"]


def test_empty_directory_dirs_do_not_count_as_present(tmp_path):
    (tmp_path / "reports/tables").mkdir(parents=True)
    assert not {g["path"]: g["present"] for g in cp.generated_status(tmp_path)}["reports/tables"]
    (tmp_path / "reports/tables/a.csv").write_text("x")
    assert {g["path"]: g["present"] for g in cp.generated_status(tmp_path)}["reports/tables"]


def test_count_tests(tmp_path):
    assert cp.count_tests(tmp_path) == 0
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/test_a.py").write_text("")
    (tmp_path / "tests/helper.py").write_text("")
    assert cp.count_tests(tmp_path) == 1
