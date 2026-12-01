## Table 1. Overall results (held-out tests)

| Configuration | Runs | Hidden pass rate % [95% CI] | Own-test pass % | False confidence % | False alarm % | Self-heal rounds | Tokens (mean ± sd) | Time s (mean ± sd) |
|---|---|---|---|---|---|---|---|---|
| B1: single prompt | 24 | 16.7 [6.7, 35.9] | 8.3 | 4.2 | 12.5 | 0.00 | 1903 ± 1240 | 28 ± 17 |
| Full framework | 24 | 25.0 [12.0, 44.9] | 8.3 | 4.2 | 20.8 | 2.75 | 17137 ± 5345 | 94 ± 29 |
| Framework + traceability | 24 | 20.8 [9.2, 40.5] | 16.7 | 4.2 | 8.3 | 2.58 | 20906 ± 10283 | 109 ± 54 |

## Table 2. Hidden-test passes per task (passed/runs)

| Task | B1: single prompt | Full framework | Framework + traceability |
|---|---|---|---|
| t01_stack | 3/3 | 3/3 | 3/3 |
| t02_wordfreq | 0/3 | 0/3 | 0/3 |
| t03_roman | 0/3 | 0/3 | 0/3 |
| t04_bank | 1/3 | 1/3 | 1/3 |
| t05_csvline | 0/3 | 0/3 | 0/3 |
| t06_intervals | 0/3 | 0/3 | 0/3 |
| t07_lru | 0/3 | 2/3 | 1/3 |
| t08_calc | 0/3 | 0/3 | 0/3 |
