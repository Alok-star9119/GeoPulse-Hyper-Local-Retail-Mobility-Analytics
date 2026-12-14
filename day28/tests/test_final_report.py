import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from test_keynumbers import make                      # synthetic tables (hand-made, NOT real data)
from test_multimonth import MONTHS

from geopulse import attribution as at
from geopulse import final_report as fr


def test_report_sections_and_credits(tmp_path):
    make(tmp_path)
    md = fr.render(tmp_path, MONTHS, tmp_path)
    for h in ("## Abstract", "## 1. Objectives", "## 2. Data", "## 3. Method", "## 4. Results", "## 5. Discussion", "## 6. Limitations",
              "## 7. Recommendations and future work", "## 8. Reproducibility", "## 9. Attribution"):
        assert h in md
    assert at.missing_in(md) == []                                       # every required data credit is present
    assert "15 automated data-quality checks" in md and "2024-01, 2024-02, 2024-03" in md
    assert "### 1. Coverage" in md and "## 7. Limitations to state" not in md      # findings embedded, its own limitations not duplicated


def test_author_sections_are_marked_not_invented(tmp_path):
    make(tmp_path)
    md = fr.render(tmp_path, MONTHS, tmp_path)
    todo = fr.author_todos(md)
    assert len(todo) == 3 and all(l.count(">> AUTHOR") == 1 for l in todo)
    assert fr.author_todos(md.replace(">> AUTHOR: ", "")) == []


def test_empty_project_still_renders(tmp_path):
    md = fr.render(tmp_path / "none", [], tmp_path)
    assert "none processed yet" in md and "No processed months found" in md
