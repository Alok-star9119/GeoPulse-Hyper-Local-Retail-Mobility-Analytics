# GeoPulse Days 19-30

One folder per day (day19 ... day30). Apply one day at a time, from the repo root with the venv active:

    bash ~/Downloads/geopulse_days19_30/apply_day.sh 19
    git status
    git add -A
    git commit -m "Day 19: robustness checks for retail-mobility correlations"
    git show --stat HEAD
    git push

Order matters (Day 21 before 22 ...). Commit each day on the day you do it; do not backdate.
Day 24 overwrites hygiene.py, check_repo.py and test_hygiene.py (Day 15 versions), Day 26 overwrites eda.py (adds an optional
thresholds argument; behaviour unchanged), Day 29 overwrites the Makefile (adds targets).

Extra commands that create real changes for the day (run them after apply_day.sh, before committing):
  Day 21: python scripts/build_weekly_report.py --week 3          (adds your real results to the report)
  Day 25: python scripts/check_attribution.py --write
  Day 27: python scripts/build_architecture.py
  Day 29: python scripts/build_changelog.py --version 1.0.0       (creates CHANGELOG.md, sets version 1.0.0)
  Day 30: python scripts/build_weekly_report.py --week 4 ; python scripts/check_completion.py
Run the analysis scripts for days 19, 20, 22, 26 on your real months (see each docs/dayNN_*.md) to get numbers.
