## Table 1. Overall results (held-out tests)

| Configuration | Runs | Hidden pass rate % [95% CI] | Own-test pass % | False confidence % | False alarm % | Self-heal rounds | Tokens (mean ± sd) | Time s (mean ± sd) |
|---|---|---|---|---|---|---|---|---|
| B1: single prompt | 24 | 37.5 [21.2, 57.3] | 16.7 | 0.0 | 20.8 | 0.00 | 865 ± 232 | 33 ± 26 |
| Full framework | 24 | 41.7 [24.5, 61.2] | 12.5 | 4.2 | 33.3 | 2.71 | 15149 ± 4751 | 160 ± 50 |
| Framework + traceability | 24 | 37.5 [21.2, 57.3] | 25.0 | 4.2 | 16.7 | 2.33 | 14573 ± 6026 | 169 ± 94 |
| w/o self-healing | 24 | 33.3 [18.0, 53.3] | 8.3 | 0.0 | 25.0 | 0.00 | 4074 ± 1287 | 94 ± 48 |
| w/o Reviewer | 24 | 33.3 [18.0, 53.3] | 25.0 | 4.2 | 12.5 | 2.38 | 13223 ± 5700 | 158 ± 64 |

## Table 2. Hidden-test passes per task (passed/runs)

| Task | B1: single prompt | Full framework | Framework + traceability | w/o self-healing | w/o Reviewer |
|---|---|---|---|---|---|
| t01_stack | 3/3 | 2/3 | 3/3 | 3/3 | 3/3 |
| t02_wordfreq | 3/3 | 3/3 | 2/3 | 2/3 | 2/3 |
| t03_roman | 0/3 | 2/3 | 0/3 | 0/3 | 0/3 |
| t04_bank | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| t05_csvline | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| t06_intervals | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| t07_lru | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| t08_calc | 0/3 | 0/3 | 1/3 | 0/3 | 0/3 |
