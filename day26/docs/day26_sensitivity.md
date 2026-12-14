# Day 26: Sensitivity of the Rhythm Labels

## Why
The Day 9 labels depend on hand-chosen cut-offs (for example "30% of weekday volume in rush hours"). If a small change in a cut-off changes a hub's label, the label is borderline.

## Method
Each of the five thresholds is scaled by 0.8, 0.9, 1.1 and 1.2, one at a time (20 perturbations), and the labels are recomputed from the saved shares. `eda.classify_rhythm` gained an optional `thresholds` argument for this; default behaviour is unchanged (tested).

```bash
python scripts/run_sensitivity.py --year 2024 --month 1
```
Outputs: `label_sensitivity_YYYY-MM.csv`, `label_stability_YYYY-MM.csv`, `reports/day26_label_sensitivity_YYYY-MM.md`.

## Findings
_Fill in: how many labels never changed, which hubs are borderline and between which labels._

## Limitations
Only one threshold changes at a time; combinations are not explored. Borderline hubs are better described by their rush and evening shares than by a label.
