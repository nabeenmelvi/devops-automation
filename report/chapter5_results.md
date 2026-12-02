# Chapter 5: Experimental Evaluation and Results

## 5.1 Experimental Setup and Evaluation Protocol

To evaluate the AgentOps framework empirically without cloud-API bias or test contamination, all experiments were executed locally through Ollama across Python standard-library programming tasks (`t01_stack` through `t08_calc`, plus two security/DevOps tasks `t09_safehash` and `t10_cmdrunner` in the risk-aware evaluation), with 3 independent runs per task and configuration. In total, **330 primary benchmark runs** were completed with **0 runtime errors** across four experimental suites:

1. **7B Main Comparison and Ablations (`results.csv`)**: 5 configurations (`baseline`, `agents`, `agents_rt`, `no_heal`, `no_review`) across 8 tasks using `qwen2.5-coder:7b` (`120` runs).
2. **3B Model-Size Study (`results_3b.csv`)**: 3 configurations (`baseline`, `agents`, `agents_rt`) across 8 tasks using `qwen2.5-coder:3b` (`72` runs).
3. **7B DevOps Evaluation (`results_devops.csv`)**: 2 configurations (`baseline_devops`, `agents_devops`) across 8 tasks using `qwen2.5-coder:7b` (`48` runs).
4. **7B Risk-Aware & Local-CI Evaluation (`results_risk.csv`)**: 3 configurations (`baseline_devops`, `agents_devops`, `agents_risk`) across all 10 tasks (`t01..t10`) using `qwen2.5-coder:7b` (`90` runs).

True functional correctness is measured exclusively by held-out reference test suites (`hidden_test.py`) that no agent observes during generation or self-healing. In addition to all-or-nothing held-out pass rate (with 95% Wilson score confidence intervals), we report own-test pass rate, **false confidence** (runs where agent-written tests passed but held-out tests failed), **false alarm** (runs where agent-written tests failed even though the implementation passed all held-out tests), mean self-healing rounds, total token consumption, machine execution time (excluding human-gate wait time), and two-sided Fisher's exact and paired McNemar tests against the single-prompt baseline.

---

## 5.2 Main Results and Ablation Study at 7B

Table 5.1 summarizes the overall 7B comparison and ablation results from `results.csv` (`n = 24` per configuration).

| Configuration | Hidden pass | 95% Wilson CI | Own-test pass | False confidence | False alarm | Mean heal rounds | Mean tokens | Mean time (s) | Fisher *p* vs B1 | McNemar *p* vs B1 (+ / -) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1: single prompt (`baseline`) | 9/24 (37.5%) | [21.2, 57.3] | 16.7% | 0.0% | 20.8% | 0.00 | 865 ± 232 | 33 ± 26 | — | — |
| Full framework (`agents`) | 10/24 (41.7%) | [24.5, 61.2] | 12.5% | 4.2% | 33.3% | 2.71 | 15,149 ± 4,751 | 160 ± 50 | 1.0000 | 1.0000 (+2 / -1) |
| Framework + traceability (`agents_rt`) | 9/24 (37.5%) | [21.2, 57.3] | 25.0% | 4.2% | 16.7% | 2.33 | 14,573 ± 6,026 | 169 ± 94 | 1.0000 | 1.0000 (+1 / -1) |
| w/o self-healing (`no_heal`) | 8/24 (33.3%) | [18.0, 53.3] | 8.3% | 0.0% | 25.0% | 0.00 | 4,074 ± 1,287 | 94 ± 48 | 1.0000 | 1.0000 (+0 / -1) |
| w/o Reviewer (`no_review`) | 8/24 (33.3%) | [18.0, 53.3] | 25.0% | 4.2% | 12.5% | 2.38 | 13,223 ± 5,700 | 158 ± 64 | 1.0000 | 1.0000 (+0 / -1) |

At the 7B model scale, the full multi-agent pipeline (`agents`) achieved a held-out pass rate of **41.7%** (`10/24`), compared to **37.5%** (`9/24`) for the single-prompt baseline (`baseline`). This difference is not statistically significant (Fisher's exact *p* = `1.0000`; paired McNemar `+2/-1`, *p* = `1.0000`). However, the multi-agent pipeline incurred substantial computational overhead: mean token usage increased by **17.5×** (`15,149 ± 4,751` vs. `865 ± 232` tokens), and mean machine time increased by **4.8×** (`160 ± 50 s` vs. `33 ± 26 s`).

Ablation experiments show a modest but consistent drop when key feedback components are removed. Disabling self-healing (`no_heal`) reduced held-out pass rate from **41.7%** (`10/24`) to **33.3%** (`8/24`), while reducing token cost to `4,074 ± 1,287` and runtime to `94 ± 48 s`. Removing the Reviewer agent (`no_review`) similarly reduced held-out pass rate to **33.3%** (`8/24`), though neither ablation reaches statistical significance at `n = 24` (*p* = `1.0000`).

Crucially, the metrics reveal that **the internal test signal—rather than code generation alone—is the primary bottleneck**. In the `agents` configuration, only **12.5%** of runs passed their own generated tests, while **33.3%** of runs suffered from *false alarms* (meaning 8 of the 10 implementations that actually passed all held-out reference tests were judged as failures by the Tester's own suite, triggering unnecessary repair loops). Enabling requirement traceability (`agents_rt`) doubled own-test pass rate from **12.5%** to **25.0%** and halved false alarms from **33.3%** to **16.7%**, demonstrating cleaner alignment between generated tests and specifications, yet held-out correctness remained at **37.5%** (`9/24`).

Per-task breakdown confirms sharp task sensitivity: `t01_stack` (`2/3` in `agents`, `3/3` in all other modes), `t02_wordfreq` (`3/3` in `baseline` and `agents`, `2/3` in the remaining three modes), and `t07_lru` (`3/3` across all five configurations) were solved reliably, whereas `t04_bank`, `t05_csvline`, and `t06_intervals` scored `0/3` across all five modes. Only `agents` solved `t03_roman` (`2/3`), and only `agents_rt` solved `t08_calc` (`1/3`).

---

## 5.3 Effect of Model Scale: 7B vs. 3B

To test whether structured multi-agent scaffolding provides greater benefit when the underlying model is weaker, we repeated the core comparison (`baseline`, `agents`, `agents_rt`) using `qwen2.5-coder:3b` (`results_3b.csv`, `72` runs).

| Configuration | Hidden pass | 95% Wilson CI | Own-test pass | False confidence | False alarm | Mean heal rounds | Mean tokens | Mean time (s) | Fisher *p* vs B1 | McNemar *p* vs B1 (+ / -) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1: single prompt (`baseline`) | 4/24 (16.7%) | [6.7, 35.9] | 8.3% | 4.2% | 12.5% | 0.00 | 1,903 ± 1,240 | 28 ± 17 | — | — |
| Full framework (`agents`) | 6/24 (25.0%) | [12.0, 44.9] | 8.3% | 4.2% | 20.8% | 2.75 | 17,137 ± 5,345 | 94 ± 29 | 0.7238 | 0.6250 (+3 / -1) |
| Framework + traceability (`agents_rt`) | 5/24 (20.8%) | [9.2, 40.5] | 16.7% | 4.2% | 8.3% | 2.58 | 20,906 ± 10,283 | 109 ± 54 | 1.0000 | 1.0000 (+1 / -0) |

Reducing model capacity from 7B to 3B lowered baseline accuracy from **37.5%** to **16.7%** (`4/24`). At 3B, the full framework raised held-out pass rate to **25.0%** (`6/24`)—an absolute gain of **+8.3 percentage points** (a **50% relative increase** over `baseline`), compared to +4.2 percentage points at 7B. Task `t07_lru` illustrates this scaffolding effect directly: the 3B single-prompt baseline passed `0/3` runs, whereas `agents` passed `2/3` and `agents_rt` passed `1/3`. Consistent with the 7B results, `agents_rt` doubled own-test pass rate (`8.3%` to `16.7%`) and cut false alarms from `20.8%` to `8.3%`, although differences at `n = 24` remain statistically non-significant (Fisher *p* = `0.7238`, McNemar `+3/-1`, *p* = `0.6250`).

---

## 5.4 DevOps Stage Evaluation

Phase D extended the pipeline with automated Bandit static security scanning (up to 2 Coder repair rounds) and CI/CD artifact generation (`Dockerfile`, `.github/workflows/ci.yml`, and `requirements.txt`) backed by deterministic structural validators and a 1-shot repair loop. We compared the validated pipeline (`agents_devops`) against a single-prompt DevOps baseline (`baseline_devops`) that requests the same artifacts without validation or repair (`results_devops.csv`, `48` runs at 7B).

| Configuration | Hidden pass | Own-test pass | DevOps valid % | Dockerfile valid % | Workflow valid % | Requirements valid % | Bandit Med/High (before → after) | Mean tokens | Mean time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1: single prompt + DevOps (`baseline_devops`) | 8/24 (33.3%) | 25.0% | 87.5% (21/24) | 87.5% (21/24) | 91.7% (22/24) | 91.7% (22/24) | 0 → 0 | 1,452 ± 928 | 58 ± 55 |
| Framework + DevOps (`agents_devops`) | 9/24 (37.5%) | 25.0% | **100.0% (24/24)** | **100.0% (24/24)** | **100.0% (24/24)** | **100.0% (24/24)** | 0 → 0 | 16,609 ± 9,264 | 252 ± 264 |

The validated DevOps pipeline achieved **100.0% (`24/24`) structural validity** across all three DevOps artifacts (`Dockerfile`, `.github/workflows/ci.yml`, and `requirements.txt`), outperforming the unvalidated single-prompt baseline at **87.5% (`21/24`)** overall (`21/24` Dockerfile, `22/24` workflow, `22/24` `requirements.txt`; Fisher *p* = `0.2340`, McNemar `+3/-0`, *p* = `0.2500`). Inspection of the run event logs provides direct evidence of the repair mechanism's value: out of the 24 `agents_devops` benchmark runs, **20/24** passed validation on the first attempt, while **4/24** failed initial validation (missing generated artifacts after the first CI/CD call); **4 out of 4 (`100%`)** were successfully repaired to valid on the second attempt.

For security analysis, Bandit reported `0` Medium or High severity findings both before and after scanning across all standard-library task implementations (`0 → 0`). Live `docker build` checks were skipped during the benchmark because the host Docker daemon was inactive, so CI/CD validation reflects structural and YAML verification rather than live container builds or GitHub runner execution.

### 5.4.1 Risk-Aware Adaptive Orchestration and Local CI Execution (10 Tasks)

To evaluate fail-closed DevOps gating, quantitative risk scoring (`R ∈ [0, 1]`), automatic Git regression rollback, and live local execution of the generated CI `pytest` workflow across both the original 8 tasks and the 2 new security-oriented tasks (`t09_safehash`, `t10_cmdrunner`), we ran 90 additional runs at 7B (`results_risk.csv`, `n = 30` per mode).

| Configuration | Hidden pass | 95% Wilson CI | Own-test pass | DevOps executed | DevOps & Local-CI valid (of exec) | Mean risk score | Blocked | Rollbacks | Bandit Med/High | Fisher *p* (CI valid vs B1) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1: single prompt + DevOps (`baseline_devops`) | 8/30 (26.7%) | [14.2, 44.4] | 16.7% | 30/30 | 5/30 (16.7%) | — | 0 | 0 | 1 → 1 | — |
| Framework + DevOps (`agents_devops`) | 11/30 (36.7%) | [21.9, 54.5] | 23.3% | 7/30 | **7/7 (100.0%)** | 0.665 | 0 | 0 | 0 → 0 | **0.0001** |
| Framework + Risk-Aware DevOps (`agents_risk`) | 11/30 (36.7%) | [21.9, 54.5] | 20.0% | 6/30 | **6/6 (100.0%)** | 0.645 | 24/30 | 3 | 0 → 0 | **0.0002** |

Executing the generated workflow's `pytest` command locally (`ci_exec_ok`) exposed a major reliability gap masked by syntax-only checks: although `baseline_devops` produced valid YAML workflows in `30/30` runs and valid Dockerfiles in `29/30` runs, **only `5/30` (16.7%) passed actual local CI execution**. Under fail-closed gating, `agents_devops` and `agents_risk` blocked unverified implementations (`23/30` skipped and `24/30` blocked by risk, respectively), and **100% of verified runs that entered the DevOps stage (`7/7` and `6/6`) passed all structural checks and local CI execution** (Fisher *p* = `0.0001` and `0.0002` against `baseline_devops`).

Furthermore, automatic Git regression rollback (`git_restore`) triggered in **3/30** `agents_risk` runs (`t01_stack` run 3, `t07_lru` run 2, and `t08_calc` run 1) when a repair edit reduced the passing test count; in both `t01_stack` and `t07_lru`, rollback preserved the passing implementation (`hidden_pass = True`). On the new security task `t10_cmdrunner`, Bandit flagged **1 Medium/High finding** in `baseline_devops` (run 2), while all verified multi-agent runs recorded `0` findings.

---

## 5.5 Fine-Grained Failure Diagnosis

All-or-nothing pass rates mask substantial partial correctness. Re-running the held-out suites across saved workspaces via `agentops diagnose` and computing the mean fraction of hidden test functions passed per run reveals higher underlying capability and clear failure patterns:

- **7B mean hidden-test pass fraction (`diagnosis_7b.md`)**: `agents` achieved **75.1%** (vs. `69.9%` for `baseline`), followed by `no_review` (**71.7%**), `agents_rt` (**71.0%**), and `no_heal` (**68.4%**); in the DevOps evaluation, `baseline_devops` scored **78.4%** and `agents_devops` scored **72.4%**.
- **3B mean hidden-test pass fraction (`diagnosis_3b.md`)**: `agents` achieved **68.5%**, outperforming `baseline` (**62.8%**) and `agents_rt` (**58.7%**).

Across both model sizes, failures on the hardest tasks concentrated around specific, recurring specification edge cases rather than wholesale code collapse:
1. **`t03_roman`**: Omitting range validation (`to_roman(4000)` failing to raise `ValueError`) or accepting non-canonical numerals (`IIII`).
2. **`t04_bank`**: Recording both `withdraw` and `transfer_out` in account transaction history instead of `transfer_out` alone, or non-atomic transfer updates.
3. **`t05_csvline`**: Missing `ValueError` on unescaped or malformed quotes and stripping trailing empty fields.
4. **`t06_intervals`**: Sorting the caller's input list in place (`list.sort()`) instead of preserving the input (`sorted()`).
5. **`t08_calc`**: Unary minus parsing, missing rejection of consecutive numbers (`1 2`), and decimal tokenization errors.

---

## 5.6 Discussion of Findings

Taken together, the 240 benchmark runs support a clear, diagnostic conclusion:
1. **Small local models gain little in end-to-end functional pass rate from multi-agent loops alone**: At 7B, `agents` improves all-or-nothing held-out pass rate by +4.2 percentage points (`41.7%` vs. `37.5%`, *p* = `1.0`) and test-level pass fraction by +5.2 percentage points (`75.1%` vs. `69.9%`), at 17.5× token cost.
2. **Test generation quality limits self-healing**: High false-alarm rates (`33.3%` in `agents` at 7B) show that spec-only generated tests frequently reject valid code or miss subtle edge cases (such as input immutability in `t06_intervals`). Requirement traceability (`agents_rt`) mitigates false alarms by half, confirming that structured requirements improve test alignment even when the Coder struggles to satisfy every edge case.
3. **Deterministic verification yields reliable gains in DevOps**: Unlike open-ended functional tests written by an LLM, deterministic structural validators (YAML parsing, required Dockerfile directives, workflow step checks) give unambiguous error signals that a small local model can repair reliably—lifting artifact validity from **87.5%** to **100.0%** across 24 runs.
