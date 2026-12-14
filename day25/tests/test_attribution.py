from geopulse import attribution as at

FULL = at.credit_line() + " Citi Bike. NYC TLC. OpenStreetMap contributors ODbL. Open-Meteo.com CC BY 4.0."


def test_credit_line_names_all_sources():
    assert at.missing_in(at.credit_line()) == []
    line = at.credit_line().lower()
    assert "tlc" in line and "citi bike" in line and "openstreetmap" in line and "open-meteo" in line


def test_missing_in_reports_each_gap():
    assert at.missing_in("") == [s["name"] for s in at.SOURCES]
    assert at.missing_in(FULL) == []
    only_osm = "© OpenStreetMap contributors"
    assert "OpenStreetMap" in at.missing_in(only_osm)                        # needs the licence name too
    assert at.missing_in(only_osm + " ODbL") != at.missing_in(only_osm)


def test_check_files(tmp_path):
    (tmp_path / "README.md").write_text("no credits here")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/day18_looker_studio.md").write_text(FULL)
    res = at.check_files(tmp_path)
    assert set(res) == {"README.md", "docs/day18_looker_studio.md"}          # generated files that do not exist are skipped
    assert len(res["README.md"]) == 4 and res["docs/day18_looker_studio.md"] == []


def test_licence_doc():
    md = at.render_licenses()
    assert md.startswith("# Data Sources") and md.count("| ") > 20 and "ODbL" in md and "CC BY 4.0" in md
    assert at.credit_line() in md
