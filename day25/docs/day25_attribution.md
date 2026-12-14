# Day 25: Data Licences and Attribution

## Why
All four sources are open data with credit requirements (OpenStreetMap under ODbL and Open-Meteo under
CC BY 4.0 are the strictest). Credit must appear wherever results are shown, including slides and dashboards.

## What was added
- `src/geopulse/attribution.py`: the sources, their licences and required credit text.
- `python scripts/check_attribution.py [--write]`: checks the README, Looker guide, dashboard and final report for every credit and writes `docs/data_licenses.md`.
- `docs/day18_looker_studio.md` now tells you to add the credit line as a text box on every Looker Studio page.

## Credit line
Data: NYC Taxi & Limousine Commission (TLC) Trip Record Data; Citi Bike system data (Lyft / NYC Bike Share); (c) OpenStreetMap contributors (ODbL); Weather data by Open-Meteo.com (CC BY 4.0).

## Limitations
The licence names and links were recorded from the providers' terms known at the time; re-check the linked pages before publishing. This is not legal advice.
