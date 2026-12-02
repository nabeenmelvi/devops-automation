## Table 1. Overall results (held-out tests)

| Configuration | Runs | Hidden pass rate % [95% CI] | Own-test pass % | False confidence % | False alarm % | Self-heal rounds | Tokens (mean ± sd) | Time s (mean ± sd) |
|---|---|---|---|---|---|---|---|---|
| B1: single prompt + DevOps | 24 | 33.3 [18.0, 53.3] | 25.0 | 4.2 | 12.5 | 0.00 | 1452 ± 928 | 58 ± 55 |
| Framework + DevOps | 24 | 37.5 [21.2, 57.3] | 25.0 | 0.0 | 12.5 | 2.38 | 16609 ± 9264 | 252 ± 264 |

## Table 2. Hidden-test passes per task (passed/runs)

| Task | B1: single prompt + DevOps | Framework + DevOps |
|---|---|---|
| t01_stack | 3/3 | 3/3 |
| t02_wordfreq | 2/3 | 3/3 |
| t03_roman | 0/3 | 0/3 |
| t04_bank | 0/3 | 0/3 |
| t05_csvline | 0/3 | 0/3 |
| t06_intervals | 0/3 | 0/3 |
| t07_lru | 3/3 | 3/3 |
| t08_calc | 0/3 | 0/3 |

## Table 3. DevOps & Security results

| Configuration | Runs | DevOps executed | DevOps valid % (of exec) | Dockerfile valid % | Workflow valid % | Security findings (before -> after) |
|---|---|---|---|---|---|---|
| B1: single prompt + DevOps | 24 | 24/24 | 87.5 | 87.5 | 91.7 | 0 -> 0 |
| Framework + DevOps | 24 | 24/24 | 100.0 | 100.0 | 100.0 | 0 -> 0 |
