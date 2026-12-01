# AgentOps
A multi-agent software engineering & DevOps framework where local LLMs (via **Ollama**, no paid API) plan, write, test, review, self-repair, security-scan, and containerize/CI-configure code, with a human approval gate. Every run is logged to JSON for reproducible evaluation.

```
Task -> Planner -> Coder -> Tester (tests written from the spec, not the code)
          ┌────────────────────────────────────────────────────────────────┐
          │ run tests ─fail─> Triage ──SOURCE──> Coder fixes               │  self-healing loop
          │     │                └─────TEST────> Tester fixes  (max N)     │  (git commit each round)
          │    pass                                                        │
          │     └──> Reviewer ──REQUEST_CHANGES──> Coder fixes             │
          └────────────────────────────────────────────────────────────────┘
                          APPROVE -> human approval gate -> final commit
                          (if --devops) -> Security (Bandit, max 2 fixes)
                                        -> CI/CD (Dockerfile, ci.yml, requirements.txt)
                                        -> Validators (1 repair round)
```

## 1. Setup
```bash
# 1) Install Ollama: https://ollama.com/download  (Windows/macOS installer, or on Linux:)
curl -fsSL https://ollama.com/install.sh | sh

# 2) Pull a coding model (pick by your hardware, approximate):
ollama pull qwen2.5-coder:3b     # ~8 GB RAM, CPU only
ollama pull qwen2.5-coder:7b     # ~16 GB RAM or 6-8 GB VRAM  (default)
ollama pull qwen2.5-coder:14b    # ~12+ GB VRAM

# 3) Project
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m agentops check                             # verifies Ollama + model + git
```

## 2. Use
```bash
python -m agentops run "Create calc.py with add, subtract, multiply, divide (divide by zero raises ValueError)"
python -m agentops run --task-file tasks/t01_stack/task.md --hidden-test tasks/t01_stack/hidden_test.py --auto-approve
python -m agentops run --task-file tasks/t01_stack/task.md --hidden-test tasks/t01_stack/hidden_test.py --devops --auto-approve
python -m agentops run --task-file tasks/t09_safehash/task.md --hidden-test tasks/t09_safehash/hidden_test.py --devops --risk-aware
python -m agentops baseline --task-file tasks/t01_stack/task.md --hidden-test tasks/t01_stack/hidden_test.py
python -m agentops bench --runs 3 --modes baseline agents --model qwen2.5-coder:7b   # -> results.csv
```
Output: generated project in `workspaces/<run>/` (a git repo, one commit per agent step) and metrics in `runs/*.json`.

## 2b. Full experiment suite
```powershell
# keep the laptop plugged in and set Sleep to "Never"; runs are resumable (Ctrl+C is safe)
python -m agentops bench --runs 3 --modes baseline agents agents_rt                # main comparison
python -m agentops bench --runs 3 --modes no_heal no_review                         # ablations
python -m agentops bench --runs 3 --modes baseline_devops agents_devops --out results_devops.csv
python -m agentops bench --runs 3 --modes agents_risk --out results_risk.csv       # risk-aware DevOps
python -m agentops bench --runs 3 --modes baseline agents agents_rt --model qwen2.5-coder:3b --out results_3b.csv
python -m agentops report --csv results.csv --out-dir report                        # -> tables.md, tables.tex, pass_rate.png
python -m agentops diagnose --model qwen2.5-coder:7b --out report/diagnosis_7b.md   # per-test failure analysis
```
`results.csv` is append-only and re-running the same command skips finished runs (`--retry-errors` re-runs failed/timed-out rows).

## 3. Layout
| Path | Purpose |
|---|---|
| `agentops/orchestrator.py` | pipeline + self-healing loop + risk gate + verified DevOps stage |
| `agentops/risk.py` | quantitative risk score `R ∈ [0,1]`, adaptive gating (`LOW`/`MEDIUM`/`HIGH`), regression rollback |
| `agentops/agents/` | planner, coder, tester, reviewer (fail-closed), triage, security (Bandit), cicd |
| `agentops/devops.py` | deterministic validators, local CI execution (`pytest`), optional `docker build` & `docker run` |
| `agentops/traceability.py` | requirement-traceable mode (`agents_rt`: `R1..Rn` tracking across Planner, Tester, Reviewer) |
| `agentops/tools.py` | guarded workspace: path/file-type allow-list, write scopes, `--sandbox {auto,host,docker}` isolation, git rollback |
| `agentops/llm.py` | Ollama client with output-token cap & truncation flag (+ `MockLLM` for tests) |
| `agentops/metrics.py` | tokens, latency, retries, rollbacks, risk score/level, DevOps/security metrics, events per run |
| `agentops/baselines.py` | B1 single-prompt baselines (`baseline`, `baseline_devops`) |
| `agentops/bench.py` | task x mode x repetition -> CSV (resumable; 8 modes including `agents_risk`) |
| `agentops/diagnose.py` | offline failure diagnosis on saved workspaces (test-level scores + failure causes) |
| `agentops/report.py` | CSV -> Markdown/LaTeX tables (with 95% Wilson CIs, DevOps & Risk tables) + chart |
| `tasks/*/` | 10 tasks (`t01..t10`, including security/DevOps tasks `t09_safehash`, `t10_cmdrunner`): `task.md` + `hidden_test.py` |

## 4. Design choices worth defending in the paper
* **Tests are written from the spec only**, so they don't just mirror bugs in the code.
* **Write-scope guardrails**: Coder cannot touch `tests/` or `conftest.py`, Tester can only write `tests/`, and CI/CD can only write `Dockerfile`, `.github/workflows/`, and `requirements.txt`.
* **Triage agent** routes failures to Coder or Tester, avoiding futile fix loops on faulty tests.
* **Hidden reference tests** measure real correctness; agent-written tests alone exhibit both false confidence and false alarms.
* **Deterministic DevOps validators** catch missing/invalid CI/CD artifacts (`100%` valid vs. `87.5%` single-prompt in 24-run evaluation).
* **`### FILE:` fenced format** instead of JSON, because small local models break JSON often.
* **Bounded retries + human gate**, for cost control and safety.

## 5. Known limitations
* Generated code runs on the host with a timeout and allow-lists (plus optional `docker build` validation), not inside a full container sandbox during execution.
* Python-only, standard-library-only tasks for now.
* DevOps validators check structural validity (`Dockerfile` instructions, YAML + `pytest` step) rather than executing a live GitHub Actions runner; Bandit covers static Python patterns only.
* Small local models (3B/7B) are weaker than frontier APIs; results should be reported per model size.

## 6. Tests (no Ollama needed)
```bash
python -m unittest discover -s tests -t . -v
```
