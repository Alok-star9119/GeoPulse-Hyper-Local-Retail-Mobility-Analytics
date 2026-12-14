# Day 28: Final Report Generator

`python scripts/build_final_report.py` writes `reports/final_report.md`:
Abstract, Objectives, Data, Method, Results, Discussion, Limitations, Recommendations, Reproducibility, Attribution.

- **Results** are embedded from the same generator as the findings draft, so they match the tables.
- **Discussion, Recommendations and the Abstract's key finding** are marked `>> AUTHOR:`. They need your judgement; the generator never invents conclusions. The script prints how many such markers remain; a submitted report should have none.
- Re-running overwrites the file. Write your final text in a copy (for example `docs/final_report_submitted.md`) or after the last run.

## Checklist before submitting
1. Run the pipeline on all months and every analysis script (see `docs/day15_reproducibility.md`).
2. `python scripts/build_final_report.py`, then replace each `>> AUTHOR:` paragraph.
3. Check three numbers against the source tables.
4. `python scripts/check_attribution.py` and `python scripts/check_repo.py`.
