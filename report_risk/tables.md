## Table 1. Overall results (held-out tests)

| Configuration | Runs | Hidden pass rate % [95% CI] | Own-test pass % | False confidence % | False alarm % | Self-heal rounds | Tokens (mean ± sd) | Time s (mean ± sd) |
|---|---|---|---|---|---|---|---|---|
| B1: single prompt + DevOps | 30 | 26.7 [14.2, 44.4] | 16.7 | 0.0 | 10.0 | 0.00 | 1206 ± 428 | 47 ± 36 |
| Framework + DevOps | 30 | 36.7 [21.9, 54.5] | 23.3 | 0.0 | 13.3 | 2.37 | 16435 ± 9478 | 201 ± 198 |
| Framework + Risk-Aware DevOps | 30 | 36.7 [21.9, 54.5] | 20.0 | 3.3 | 20.0 | 2.43 | 14839 ± 4619 | 306 ± 819 |

## Table 2. Hidden-test passes per task (passed/runs)

| Task | B1: single prompt + DevOps | Framework + DevOps | Framework + Risk-Aware DevOps |
|---|---|---|---|
| t01_stack | 3/3 | 2/3 | 3/3 |
| t02_wordfreq | 1/3 | 3/3 | 3/3 |
| t03_roman | 0/3 | 0/3 | 1/3 |
| t04_bank | 0/3 | 1/3 | 0/3 |
| t05_csvline | 0/3 | 0/3 | 0/3 |
| t06_intervals | 0/3 | 0/3 | 0/3 |
| t07_lru | 3/3 | 3/3 | 3/3 |
| t08_calc | 0/3 | 0/3 | 0/3 |
| t09_safehash | 1/3 | 1/3 | 0/3 |
| t10_cmdrunner | 0/3 | 1/3 | 1/3 |

## Table 3. DevOps & Security results

| Configuration | Runs | DevOps executed | DevOps valid % (of exec) | Dockerfile valid % | Workflow valid % | Security findings (before -> after) |
|---|---|---|---|---|---|---|
| B1: single prompt + DevOps | 30 | 30/30 | 16.7 | 96.7 | 100.0 | 1 -> 1 |
| Framework + DevOps | 30 | 7/30 | 100.0 | 100.0 | 100.0 | 0 -> 0 |
| Framework + Risk-Aware DevOps | 30 | 6/30 | 100.0 | 100.0 | 100.0 | 0 -> 0 |

## Table 4. Risk-aware gating summary

| Configuration | Runs | Mean risk score | Escalated | Blocked |
|---|---|---|---|---|
| Framework + DevOps | 30 | 0.665 | 0 | 0 |
| Framework + Risk-Aware DevOps | 30 | 0.645 | 0 | 24 |
