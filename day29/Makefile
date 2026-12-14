# Shortcuts for common tasks. Usage: make <target>   (activate the venv first)
PY ?= python
YEAR ?= 2024
MONTH ?= 1
MONTHS ?= 2024-02 2024-03

.PHONY: test check deepcheck month months compare forecast dashboard numbers findings looker experiments robustness events scorecards sensitivity manifest report release-check

test:       ## run the unit tests
	$(PY) -m pytest -q

check:      ## repository hygiene check
	$(PY) scripts/check_repo.py

deepcheck:  ## hygiene check that also starts every script with --help
	$(PY) scripts/check_repo.py --deep

month:      ## panel, quality review, EDA and retail analysis for one month (needs the Day 3-5 inputs)
	$(PY) scripts/build_panel.py --year $(YEAR) --month $(MONTH)
	$(PY) scripts/quality_review.py --year $(YEAR) --month $(MONTH)
	$(PY) scripts/eda_hub_rhythm.py --year $(YEAR) --month $(MONTH)
	$(PY) scripts/retail_vs_mobility.py --year $(YEAR) --month $(MONTH)

months:     ## full pipeline for MONTHS (downloads data)
	$(PY) scripts/run_months.py --months $(MONTHS)

compare:    ## cross-month comparison
	$(PY) scripts/compare_months.py

forecast:   ## baseline forecasts for one month
	$(PY) scripts/forecast_baseline.py --year $(YEAR) --month $(MONTH)

dashboard:  ## offline HTML dashboard
	$(PY) scripts/build_dashboard.py

numbers:    ## headline numbers for the summary
	$(PY) scripts/week2_key_numbers.py

findings:   ## findings draft and table catalog (run after the steps above)
	$(PY) scripts/build_findings.py

looker:     ## flat CSV exports for Looker Studio (dashboards/looker/)
	$(PY) scripts/export_for_looker.py

experiments: ## hub clusters vs rule labels, rain by daypart (one month)
	$(PY) scripts/run_experiments.py --year $(YEAR) --month $(MONTH)

robustness: ## leave-one-hub-out and bootstrap checks (one month)
	$(PY) scripts/run_robustness.py --year $(YEAR) --month $(MONTH)

events:     ## unusual days (one month)
	$(PY) scripts/detect_events.py --year $(YEAR) --month $(MONTH)

scorecards: ## hub scorecards (one month)
	$(PY) scripts/build_scorecards.py --year $(YEAR) --month $(MONTH)

sensitivity: ## rhythm label sensitivity (one month)
	$(PY) scripts/run_sensitivity.py --year $(YEAR) --month $(MONTH)

manifest:   ## write the manifest of generated outputs
	$(PY) scripts/build_manifest.py

report:     ## final report draft
	$(PY) scripts/build_final_report.py

release-check: ## tests + deep repo check + attribution + manifest verification
	$(PY) -m pytest -q
	$(PY) scripts/check_repo.py --deep
	$(PY) scripts/check_attribution.py
	$(PY) scripts/build_manifest.py --verify
