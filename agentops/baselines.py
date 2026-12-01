"""Baseline B1: a single LLM prompt (no agents, no feedback loop). Used to show what the
multi-agent framework adds. Same model, same tasks, same hidden tests."""
from __future__ import annotations

from pathlib import Path

from .agents.base import FILE_FORMAT, Agent
from .agents.security import SecurityAgent
from .agents.tester import parse_pytest_summary
from .config import Config
from .devops import validate_devops
from .llm import LLMClient, OllamaClient
from .metrics import RunMetrics
from .orchestrator import run_hidden_tests
from .tools import Workspace


class SinglePromptAgent(Agent):
    name = "baseline"
    system_prompt = (
        "You are an expert Python developer. Implement the task using only the standard library. "
        "Also write pytest tests in tests/test_main.py that import your module by name."
    )


class SinglePromptDevOpsAgent(Agent):
    name = "baseline_devops"
    system_prompt = (
        "You are an expert Python & DevOps developer. Implement the task using only the standard library, "
        "write pytest tests in tests/test_main.py that import your module by name, AND also output "
        "Dockerfile, .github/workflows/ci.yml, and requirements.txt (listing pytest>=7.0)."
    )


def run_baseline(cfg: Config, task: str, llm: LLMClient | None = None,
                 hidden_test: Path | None = None) -> RunMetrics:
    llm = llm or OllamaClient(cfg.model, cfg.host, cfg.request_timeout, cfg.num_ctx,
                                       cfg.max_output_tokens)
    ws = Workspace.create(cfg.workspace_root, cfg.command_timeout, sandbox=cfg.sandbox)
    m = RunMetrics(run_id=ws.root.name, mode="baseline_single_prompt", variant="baseline", task=task,
                   model=cfg.model, workspace=str(ws.root), sandbox_used=ws.sandbox_used)
    try:
        files = SinglePromptAgent(llm, m, cfg.temperature).ask_files(f"TASK:\n{task}\n\n{FILE_FORMAT}")
        written, blocked = ws.write_files(files)
        m.event("files_written", files=written, blocked=blocked)
        res = ws.run(["python", "-m", "pytest", "-q", "--tb=short"])
        r = parse_pytest_summary(res.returncode, res.output)
        m.iterations, m.tests_passed, m.tests_failed = 1, r.n_passed, r.n_failed + r.n_errors
        m.success = r.passed
        ws.git_commit("baseline: single-shot result")
        if hidden_test is not None:
            m.hidden_pass = run_hidden_tests(ws, hidden_test)
    except Exception as exc:  # noqa: BLE001
        m.error = f"{type(exc).__name__}: {exc}"
    finally:
        m.finish()
        m.save(cfg.runs_dir)
    return m


def run_baseline_devops(cfg: Config, task: str, llm: LLMClient | None = None,
                        hidden_test: Path | None = None) -> RunMetrics:
    """Single-prompt DevOps baseline: generates code + tests + Dockerfile + CI workflow in one shot,
    with no validation or security repair loop."""
    llm = llm or OllamaClient(cfg.model, cfg.host, cfg.request_timeout, cfg.num_ctx,
                                       cfg.max_output_tokens)
    ws = Workspace.create(cfg.workspace_root, cfg.command_timeout, sandbox=cfg.sandbox)
    m = RunMetrics(run_id=ws.root.name, mode="baseline_devops", variant="baseline_devops", task=task,
                   model=cfg.model, workspace=str(ws.root), sandbox_used=ws.sandbox_used)
    try:
        files = SinglePromptDevOpsAgent(llm, m, cfg.temperature).ask_files(
            f"TASK:\n{task}\n\n{FILE_FORMAT}"
        )
        written, blocked = ws.write_files(files)
        m.event("files_written", files=written, blocked=blocked)
        res = ws.run(["python", "-m", "pytest", "-q", "--tb=short"])
        r = parse_pytest_summary(res.returncode, res.output)
        m.iterations, m.tests_passed, m.tests_failed = 1, r.n_passed, r.n_failed + r.n_errors
        m.success = r.passed
        ws.git_commit("baseline_devops: single-shot result")

        scan = SecurityAgent(llm, m).scan(ws)
        if scan.available:
            m.sec_findings_before = scan.n_findings
            m.sec_findings_after = scan.n_findings
            m.event("security_scan", round=0, total=scan.total_findings, med_high=scan.n_findings)

        check = validate_devops(ws, check_docker=cfg.docker_build, run_ci=True)
        m.dockerfile_valid = check.dockerfile_ok
        m.workflow_valid = check.workflow_ok
        m.requirements_valid = check.requirements_ok
        m.devops_valid = check.valid
        m.docker_build_ok = check.docker_build_ok
        m.ci_exec_ok = check.ci_exec_ok
        m.event("devops_validate", attempt=1, valid=check.valid, errors=check.errors,
                docker_build_ok=check.docker_build_ok, ci_exec_ok=check.ci_exec_ok)

        if hidden_test is not None:
            m.hidden_pass = run_hidden_tests(ws, hidden_test)
    except Exception as exc:  # noqa: BLE001
        m.error = f"{type(exc).__name__}: {exc}"
    finally:
        m.finish()
        m.save(cfg.runs_dir)
    return m
