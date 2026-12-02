# AgentOps — Consolidated Experimental Analysis (Phase F)

This summary aggregates all completed benchmark datasets (**330 primary runs** across 4 CSVs, 0 errors):
1. **7B Main & Ablations** (`results.csv`, `qwen2.5-coder:7b`, 120 runs = 5 modes × 8 tasks × 3 runs)
2. **3B Model-Size Study** (`results_3b.csv`, `qwen2.5-coder:3b`, 72 runs = 3 modes × 8 tasks × 3 runs)
3. **7B DevOps Evaluation (8 tasks, ungated)** (`results_devops.csv`, `qwen2.5-coder:7b`, 48 runs = 2 modes × 8 tasks × 3 runs)
4. **7B Risk-Aware & Local-CI Evaluation (10 tasks, gated)** (`results_risk.csv`, `qwen2.5-coder:7b`, 90 runs = 3 modes × 10 tasks × 3 runs, including security tasks `t09_safehash` and `t10_cmdrunner`)

---

## 1. 7B Main Comparison & Ablations (`results.csv`, n = 24 per mode)

| Configuration | Hidden pass | 95% Wilson CI | Own-test pass | False confidence | False alarm | Mean heal rounds | Mean tokens | Mean time (s) | Fisher *p* vs B1 | McNemar *p* vs B1 (+ / -) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1: single prompt (`baseline`) | 9/24 (37.5%) | [21.2, 57.3] | 16.7% | 0.0% | 20.8% | 0.00 | 865 ± 232 | 33 ± 26 | — | — |
| Full framework (`agents`) | 10/24 (41.7%) | [24.5, 61.2] | 12.5% | 4.2% | 33.3% | 2.71 | 15,149 ± 4,751 | 160 ± 50 | 1.0000 | 1.0000 (+2 / -1) |
| Framework + traceability (`agents_rt`) | 9/24 (37.5%) | [21.2, 57.3] | 25.0% | 4.2% | 16.7% | 2.33 | 14,573 ± 6,026 | 169 ± 94 | 1.0000 | 1.0000 (+1 / -1) |
| w/o self-healing (`no_heal`) | 8/24 (33.3%) | [18.0, 53.3] | 8.3% | 0.0% | 25.0% | 0.00 | 4,074 ± 1,287 | 94 ± 48 | 1.0000 | 1.0000 (+0 / -1) |
| w/o Reviewer (`no_review`) | 8/24 (33.3%) | [18.0, 53.3] | 25.0% | 4.2% | 12.5% | 2.38 | 13,223 ± 5,700 | 158 ± 64 | 1.0000 | 1.0000 (+0 / -1) |

**Key findings at 7B:**
- **No statistically significant correctness gap**: Full framework (`41.7%`) vs. single prompt (`37.5%`) gives Fisher *p* = `1.0000` (McNemar `+2/-1`, *p* = `1.0000`), while consuming **17.5×** more tokens (`15,149` vs. `865`) and **4.8×** more machine time (`160 s` vs. `33 s`).
- **Ablations**: Removing self-healing (`no_heal`) or the Reviewer (`no_review`) both lowered held-out pass rate from `41.7%` (10/24) to `33.3%` (8/24), though differences are not statistically significant at `n = 24`.
- **Self-test signal is the bottleneck**: In `agents`, `33.3%` of runs were *false alarms* (8/10 held-out-passing runs were marked failed by the agents' own tests). Requirement tracing (`agents_rt`) doubled own-test pass rate (`12.5% -> 25.0%`) and halved false alarms (`33.3% -> 16.7%`), without raising held-out pass rate (`37.5%`).

---

## 2. 3B Model-Size Study (`results_3b.csv`, n = 24 per mode)

| Configuration | Hidden pass | 95% Wilson CI | Own-test pass | False confidence | False alarm | Mean heal rounds | Mean tokens | Mean time (s) | Fisher *p* vs B1 | McNemar *p* vs B1 (+ / -) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1: single prompt (`baseline`) | 4/24 (16.7%) | [6.7, 35.9] | 8.3% | 4.2% | 12.5% | 0.00 | 1,903 ± 1,240 | 28 ± 17 | — | — |
| Full framework (`agents`) | 6/24 (25.0%) | [12.0, 44.9] | 8.3% | 4.2% | 20.8% | 2.75 | 17,137 ± 5,345 | 94 ± 29 | 0.7238 | 0.6250 (+3 / -1) |
| Framework + traceability (`agents_rt`) | 5/24 (20.8%) | [9.2, 40.5] | 16.7% | 4.2% | 8.3% | 2.58 | 20,906 ± 10,283 | 109 ± 54 | 1.0000 | 1.0000 (+1 / -0) |

**Key finding on model scale:**
- On the weaker 3B model, the multi-agent framework delivered a larger relative lift over B1 (**+8.3 percentage points**, `25.0%` vs `16.7%`, +50% relative) than at 7B (**+4.2 percentage points**, `41.7%` vs `37.5%`), though still non-significant at `n = 24` (*p* = `0.7238`).
- `t07_lru` illustrates the scaffolding effect at 3B: `baseline` passed `0/3`, whereas `agents` passed `2/3` and `agents_rt` passed `1/3`.

---

## 3. DevOps Stage Evaluation (`results_devops.csv`, n = 24 per mode, `qwen2.5-coder:7b`)

| Configuration | Hidden pass | Own-test pass | DevOps valid % | Dockerfile valid % | Workflow valid % | Requirements valid % | Bandit Med/High (before → after) | Mean tokens | Mean time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1: single prompt + DevOps (`baseline_devops`) | 8/24 (33.3%) | 25.0% | 87.5% (21/24) | 87.5% (21/24) | 91.7% (22/24) | 91.7% (22/24) | 0 → 0 | 1,452 ± 928 | 58 ± 55 |
| Framework + DevOps (`agents_devops`) | 9/24 (37.5%) | 25.0% | **100.0% (24/24)** | **100.0% (24/24)** | **100.0% (24/24)** | **100.0% (24/24)** | 0 → 0 | 16,609 ± 9,264 | 252 ± 264 |

**Key DevOps findings:**
- **Deterministic validation + 1-shot repair eliminated all DevOps artifact failures**: `agents_devops` achieved **24/24 (100.0%)** valid `Dockerfile`, `.github/workflows/ci.yml`, and `requirements.txt`, compared to **21/24 (87.5%)** in `baseline_devops` (Fisher *p* = `0.2340`, McNemar `+3/-0`, *p* = `0.2500`).
- **Measured repair impact from run logs**: Out of the 24 `agents_devops` benchmark runs, **20/24** passed validation on the first attempt and **4/24** initially failed (`Dockerfile`, workflow, and `requirements.txt` missing after first CI/CD call); **4/4 (100%)** were repaired to valid on the second attempt.
- **Security scan (`bandit`)**: All generated standard-library modules had `0` Medium/High Bandit findings before and after (`docker_build` was skipped because the Docker daemon was inactive during the benchmark).

---

## 4. Test-Level Failure Diagnosis (Fine-Grained Hidden-Test Pass Fraction)

From `report/diagnosis_7b.md` and `report_3b/diagnosis_3b.md`:
- **7B overall mean hidden-test pass fraction**: `agents` **75.1%**, `no_review` **71.7%**, `agents_rt` **71.0%**, `baseline` **69.9%**, `no_heal` **68.4%** (`baseline_devops` **78.4%**, `agents_devops` **72.4%**).
- **3B overall mean hidden-test pass fraction**: `agents` **68.5%**, `baseline` **62.8%**, `agents_rt` **58.7%**.
- **Dominant task-level failure modes** (why all-or-nothing pass rates understate partial correctness):
  - `t03_roman`: missing upper-bound validation (`to_roman(4000)` did not raise `ValueError`) or invalid numeral rejection (`IIII`).
  - `t04_bank`: transfer history recorded `withdraw` + `transfer_out` instead of `transfer_out` only, or non-atomic transfer ordering.
  - `t05_csvline`: missing `ValueError` on malformed quotes or trailing empty fields.
  - `t06_intervals`: mutating the caller's list in place (`sort()` instead of `sorted()`).
  - `t08_calc`: unary minus handling, malformed spacing (`1 2`), and decimal tokenization.

---

## 5. 10-Task Risk-Aware & Local-CI Evaluation (`results_risk.csv`, n = 30 per mode, `qwen2.5-coder:7b`)

| Configuration | Hidden pass | 95% Wilson CI | Own-test pass | DevOps executed | DevOps & Local-CI valid (of exec) | Mean risk score | Blocked | Rollbacks | Bandit Med/High | Fisher *p* (CI valid vs B1) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1: single prompt + DevOps (`baseline_devops`) | 8/30 (26.7%) | [14.2, 44.4] | 16.7% | 30/30 | 5/30 (16.7%) | — | 0 | 0 | 1 → 1 | — |
| Framework + DevOps (`agents_devops`) | 11/30 (36.7%) | [21.9, 54.5] | 23.3% | 7/30 | **7/7 (100.0%)** | 0.665 | 0 | 0 | 0 → 0 | **0.0001** |
| Framework + Risk-Aware DevOps (`agents_risk`) | 11/30 (36.7%) | [21.9, 54.5] | 20.0% | 6/30 | **6/6 (100.0%)** | 0.645 | 24/30 | 3 | 0 → 0 | **0.0002** |

**Key findings from the 90-run risk-aware & CI-execution study:**
- **Local CI execution exposes single-prompt fragility (`p = 0.0001`)**: While `baseline_devops` produced valid YAML syntax in `30/30` runs and valid Dockerfiles in `29/30` runs, **only `5/30` (16.7%) actually passed local `pytest` CI execution (`ci_exec_ok`)**. By contrast, fail-closed gating prevented all `23/30` (`agents_devops`) and `24/30` (`agents_risk`) unverified runs from entering DevOps, and **100% of verified runs (`7/7` and `6/6`) passed both structural checks and local CI execution** (Fisher *p* = `0.0001` and `0.0002`).
- **Regression rollback preserved working solutions**: In `agents_risk`, automatic Git rollback (`git_restore`) triggered in **3/30** runs (`t01_stack` run 3, `t07_lru` run 2, `t08_calc` run 1) when a Coder repair regressed passing tests; both `t01_stack` and `t07_lru` retained `hidden_pass = True` after rollback.
- **Security task sensitivity**: Bandit detected **1 Medium/High finding** in `t10_cmdrunner` (`baseline_devops` run 2), whereas all verified `agents_devops` and `agents_risk` runs recorded `0` findings.

