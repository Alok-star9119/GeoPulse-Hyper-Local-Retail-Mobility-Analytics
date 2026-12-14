# Day 19: Robustness of the Retail-Mobility Correlations

## Why
Day 10 reported rank correlations between the retail mix around a hub and its mobility. With about ten hubs,
a single unusual hub can create or destroy a correlation, so a number alone is not enough.

## Checks
- **Leave-one-hub-out (LOO):** recompute rho without each hub in turn; report the range and the most influential hub.
- **Bootstrap:** resample hubs with replacement (2000 times, fixed seed) and report the 95% percentile interval of rho.
- **Robust** = the interval excludes 0, and every LOO value keeps the same sign with |rho| >= 0.3. With fewer than 6 hubs the checks are undefined and the report says so.

## How to run
```bash
python scripts/run_robustness.py --year 2024 --month 1
```
Outputs: `reports/tables/robustness_YYYY-MM.csv`, `reports/day19_robustness_YYYY-MM.md`.

## Findings
_Fill in after running on real data: how many of the correlations are robust, which hub is most influential, and whether the robust ones are also the ones that repeat across months (Day 11)._

## Limitations
- Intervals are wide with ten hubs; that is information, not a failure of the method.
- Many pairs are tested, so some will pass by chance. Passing is not proof of a causal link.
