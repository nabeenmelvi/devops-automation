"""Benchmark runner: every task x mode x repetition -> one CSV row (append-only, crash-safe).
Repeat runs matter: LLM output is non-deterministic, so report mean +/- CI over several runs.

Modes
  baseline        : B1, single prompt, no agents, no feedback loop
  agents          : full framework (Planner, Coder, Tester, Triage, Reviewer, self-healing)
  agents_rt       : full framework + requirement-traceable planning/testing/review
  no_heal         : ablation - self-healing disabled (max_retries = 0)
  no_review       : ablation - Reviewer agent removed
  baseline_devops : B1 + single-shot Dockerfile/CI workflow (no validation/repair)
  agents_devops   : full framework + Security (Bandit) + CI/CD generation & validation (gated)
  agents_risk     : risk-aware adaptive orchestration + verified DevOps + regression rollback
"""
from __future__ import annotations

import csv
import dataclasses
from pathlib import Path

from .baselines import run_baseline, run_baseline_devops
from .config import Config
from .llm import OllamaClient
from .orchestrator import Orchestrator

MODES = ["baseline", "agents", "agents_rt", "no_heal", "no_review",
         "baseline_devops", "agents_devops", "agents_risk"]
FIELDS = ["task_id", "mode", "run", "model", "success", "hidden_pass", "iterations", "retries",
          "prompt_tokens", "completion_tokens", "llm_latency_s", "wall_time_s", "machine_time_s",
          "git_ok", "error"]
DEVOPS_FIELDS = ["sec_before", "sec_after", "sec_retries", "dockerfile_ok", "workflow_ok",
                 "requirements_ok", "devops_ok", "docker_build_ok", "ci_exec_ok",
                 "risk_score", "risk_level", "escalated", "blocked_by_risk", "rollbacks",
                 "sandbox_used"]


def _done(path: Path) -> set[tuple[str, str, int]]:
    if not path.exists():
        return set()
    with path.open(encoding="utf-8") as fh:
        return {(r["task_id"], r["mode"], int(r["run"])) for r in csv.DictReader(fh)}


def drop_error_rows(path: Path) -> int:
    """Remove rows that ended in an error (e.g. timeouts) so they get re-run. Keeps a .bak copy."""
    if not path.exists():
        return 0
    with path.open(encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        fields = list(reader.fieldnames or FIELDS)
        rows = list(reader)
    keep = [r for r in rows if not r.get("error", "").strip()]
    dropped = len(rows) - len(keep)
    if dropped:
        path.with_suffix(".csv.bak").write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
        with path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(keep)
    return dropped


def _csv_fields(out: Path, modes: list[str]) -> list[str]:
    if out.exists():
        with out.open(encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames:
                return list(reader.fieldnames)
    if any(m in ("baseline_devops", "agents_devops", "agents_risk") for m in modes):
        return FIELDS + DEVOPS_FIELDS
    return FIELDS


def run_bench(cfg: Config, tasks_dir: str, runs: int, modes: list[str], out_csv: str,
              resume: bool = True, retry_errors: bool = False) -> None:
    llm = OllamaClient(cfg.model, cfg.host, cfg.request_timeout, cfg.num_ctx,
                       cfg.max_output_tokens)
    out = Path(out_csv)
    if retry_errors:
        n = drop_error_rows(out)
        print(f"retry-errors: {n} failed run(s) will be re-run (backup: {out.with_suffix('.csv.bak')})")
    done = _done(out) if resume else set()
    new_file = not out.exists()
    fields = _csv_fields(out, modes)
    task_dirs = [d for d in sorted(Path(tasks_dir).iterdir()) if (d / "task.md").exists()]
    total = len(task_dirs) * len(modes) * runs
    counter = 0
    with out.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        if new_file:
            writer.writeheader()
        # order: run -> task -> mode, so an interrupted benchmark still has balanced data
        for i in range(1, runs + 1):
            for tdir in task_dirs:
                task = (tdir / "task.md").read_text(encoding="utf-8").strip()
                hidden = tdir / "hidden_test.py"
                hidden = hidden if hidden.exists() else None
                for mode in modes:
                    counter += 1
                    if (tdir.name, mode, i) in done:
                        print(f"[{counter}/{total}] skip {tdir.name} | {mode} | run {i} (already done)")
                        continue
                    print(f"\n=== [{counter}/{total}] {tdir.name} | {mode} | run {i}/{runs} ===", flush=True)
                    if mode == "baseline":
                        m = run_baseline(cfg, task, llm, hidden)
                    elif mode == "baseline_devops":
                        m = run_baseline_devops(cfg, task, llm, hidden)
                    else:
                        mcfg = dataclasses.replace(
                            cfg,
                            max_retries=0 if mode == "no_heal" else cfg.max_retries,
                            use_reviewer=(mode != "no_review"),
                            requirement_trace=(mode == "agents_rt"),
                            devops=(mode in ("agents_devops", "agents_risk")),
                            risk_aware=(mode == "agents_risk"),
                        )
                        m = Orchestrator(mcfg, llm, approval_fn=lambda s: True, verbose=False).run(task, hidden)
                    row = {
                        "task_id": tdir.name, "mode": mode, "run": i, "model": m.model,
                        "success": m.success, "hidden_pass": m.hidden_pass, "iterations": m.iterations,
                        "retries": m.retries, "prompt_tokens": m.prompt_tokens,
                        "completion_tokens": m.completion_tokens, "llm_latency_s": m.llm_latency_s,
                        "wall_time_s": m.wall_time_s, "machine_time_s": m.machine_time_s,
                        "git_ok": m.git_ok, "error": m.error,
                        "sec_before": m.sec_findings_before, "sec_after": m.sec_findings_after,
                        "sec_retries": m.sec_retries, "dockerfile_ok": m.dockerfile_valid,
                        "workflow_ok": m.workflow_valid, "requirements_ok": m.requirements_valid,
                        "devops_ok": m.devops_valid, "docker_build_ok": m.docker_build_ok,
                        "ci_exec_ok": m.ci_exec_ok,
                        "risk_score": m.risk_score, "risk_level": m.risk_level,
                        "escalated": m.escalated, "blocked_by_risk": m.blocked_by_risk,
                        "rollbacks": m.rollbacks, "sandbox_used": m.sandbox_used,
                    }
                    writer.writerow(row)
                    fh.flush()
                    extra = (f" devops_ok={m.devops_valid} sec={m.sec_findings_before}->{m.sec_findings_after}"
                             if m.devops_valid is not None else "")
                    rinfo = f" risk={m.risk_level}({m.risk_score})" if m.risk_level else ""
                    print(f"hidden_pass={m.hidden_pass} own_tests_ok={m.success} retries={m.retries}"
                          f"{extra}{rinfo} time={m.machine_time_s}s", flush=True)
