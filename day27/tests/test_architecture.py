from pathlib import Path

from geopulse import architecture as ar
from geopulse import pipeline

ROOT = Path(__file__).resolve().parent.parent
# Scripts from Days 2-4 are not in every working copy used for development; the rest must exist.
OLD = {"ingest_tlc.py", "ingest_osm.py"}


def test_every_flow_script_exists():
    missing = [s for s, *_ in ar.FLOW if s not in OLD and not (ROOT / "scripts" / s).exists()]
    assert missing == []


def test_pipeline_steps_are_all_described():
    described = {s for s, *_ in ar.FLOW}
    assert {script for _, script, _, _ in pipeline.STEPS} <= described


def test_layers_are_known():
    assert {l for *_, l in ar.FLOW} <= set(ar.LAYERS)


def test_mermaid_and_render(tmp_path):
    m = ar.mermaid()
    assert m.startswith("flowchart LR") and "build_panel[\"build_panel.py\"]:::clean" in m and "classDef collect" in m
    (tmp_path / "a.py").write_text('"""First line.\n\nMore."""\n')
    (tmp_path / "b.py").write_text("x = 1\n")
    (tmp_path / "__init__.py").write_text("")
    assert ar.module_summaries(tmp_path) == [("a", "First line."), ("b", "(no docstring)")]
    md = ar.render(tmp_path)
    assert "```mermaid" in md and "| `a` | First line. |" in md and "| collect |" in md
