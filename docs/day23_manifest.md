# Day 23: Output Manifest

## Why
To show what a run produced, and to notice when a result changed unexpectedly, every generated file in
`reports/` and `dashboards/` is listed with its size, SHA-256 checksum and (for CSVs) row count. The manifest
contains no timestamps, so re-running on unchanged data gives the same file.

## How to use
```bash
python scripts/build_manifest.py            # write reports/manifest.csv
python scripts/build_manifest.py --verify   # exit 1 if a file is missing, new or changed
```
Use `--verify` before a mentor review to confirm the committed numbers still match the files.

## Limitations
- Checksums prove a file is unchanged, not that it is correct. Correctness comes from the tests and the quality review.
- Figures can differ byte-for-byte between library versions even when the data are identical.
