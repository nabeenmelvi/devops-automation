from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .config import Config
from .llm import OllamaClient


def _config(args) -> Config:
    cfg = Config()
    if getattr(args, "model", None):
        cfg.model = args.model
    if getattr(args, "max_retries", None) is not None:
        cfg.max_retries = args.max_retries
    if getattr(args, "num_ctx", None):
        cfg.num_ctx = args.num_ctx
    if getattr(args, "sandbox", None):
        cfg.sandbox = args.sandbox
    if getattr(args, "devops", False):
        cfg.devops = True
    if getattr(args, "risk_aware", False):
        cfg.risk_aware = True
    return cfg


def _task_text(args) -> str:
    if args.task_file:
        return Path(args.task_file).read_text(encoding="utf-8").strip()
    if args.task:
        return args.task
    sys.exit("Provide a task string or --task-file.")


def _print_summary(m) -> None:
    print("\n" + "=" * 60)
    print(f"mode={m.mode} variant={m.variant} success={m.success} hidden_pass={m.hidden_pass}")
    print(f"iterations={m.iterations} self-heal rounds={m.retries} rollbacks={m.rollbacks} "
          f"tests passed/failed={m.tests_passed}/{m.tests_failed} sandbox={m.sandbox_used}")
    if m.risk_level:
        print(f"risk={m.risk_level} (R={m.risk_score}, action={m.risk_action}, "
              f"escalated={m.escalated}, blocked={m.blocked_by_risk})")
    if m.devops_valid is not None or m.sec_findings_before is not None:
        print(f"devops_valid={m.devops_valid} (dockerfile={m.dockerfile_valid}, "
              f"workflow={m.workflow_valid}, requirements={m.requirements_valid}, "
              f"ci_exec={m.ci_exec_ok}, docker_build={m.docker_build_ok}) "
              f"security_findings={m.sec_findings_before}->{m.sec_findings_after} "
              f"(sec_retries={m.sec_retries})")
    print(f"LLM calls={m.calls} tokens={m.prompt_tokens}+{m.completion_tokens} "
          f"llm_time={m.llm_latency_s}s machine_time={m.machine_time_s}s "
          f"(human wait {m.human_wait_s}s)")
    print(f"workspace: {m.workspace}")
    if m.error:
        print(f"error: {m.error}")


def main(argv: list[str] | None = None) -> int:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--model", help="Ollama model tag (default qwen2.5-coder:7b)")
    common.add_argument("--max-retries", type=int, help="max self-healing rounds (default 3)")
    common.add_argument("--num-ctx", type=int, help="context window (default 8192)")
    common.add_argument("--sandbox", choices=["auto", "host", "docker"], default="auto",
                        help="execution isolation mode (default auto)")

    p = argparse.ArgumentParser(prog="agentops", description="Local multi-agent dev/DevOps framework")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check", parents=[common], help="verify Ollama + model are ready")

    for name, helptext in (("run", "run the multi-agent pipeline"),
                           ("baseline", "run the single-prompt baseline (B1)")):
        sp = sub.add_parser(name, parents=[common], help=helptext)
        sp.add_argument("task", nargs="?", help="task description")
        sp.add_argument("--task-file")
        sp.add_argument("--hidden-test", help="held-out reference tests for true-correctness eval")
        sp.add_argument("--devops", action="store_true",
                        help="include Security scan (Bandit) + Dockerfile/CI generation")
        if name == "run":
            sp.add_argument("--risk-aware", action="store_true",
                            help="enable risk-aware adaptive gating and regression rollback")
            sp.add_argument("--auto-approve", action="store_true", help="skip the human approval gate")

    sb = sub.add_parser("bench", parents=[common], help="run all tasks in a directory")
    sb.add_argument("--tasks-dir", default="tasks")
    sb.add_argument("--runs", type=int, default=3)
    sb.add_argument("--modes", nargs="+", default=["baseline", "agents"],
                    choices=["baseline", "agents", "agents_rt", "no_heal", "no_review",
                             "baseline_devops", "agents_devops", "agents_risk"])
    sb.add_argument("--out", default="results.csv")
    sb.add_argument("--no-resume", action="store_true", help="do not skip runs already in the CSV")
    sb.add_argument("--retry-errors", action="store_true", help="re-run runs that ended in an error/timeout")

    sd = sub.add_parser("diagnose", help="re-check saved workspaces: which hidden tests fail and why")
    sd.add_argument("--runs-dir", default="runs")
    sd.add_argument("--tasks-dir", default="tasks")
    sd.add_argument("--out", default="report/diagnosis.md")
    sd.add_argument("--model", help="filter saved runs by model tag (e.g. qwen2.5-coder:7b)")

    sr = sub.add_parser("report", help="turn results.csv into tables (Markdown + LaTeX) and a chart")
    sr.add_argument("--csv", default="results.csv")
    sr.add_argument("--out-dir", default="report")

    args = p.parse_args(argv)
    cfg = _config(args)

    if args.cmd == "check":
        from .tools import docker_available, find_git
        ok, msg = OllamaClient(cfg.model, cfg.host).check()
        print(msg)
        git = find_git()
        print(f"git found at: {git}" if git else
              "WARNING: Python cannot find git. Runs still work, but no git audit trail. "
              "Fix: set the AGENTOPS_GIT environment variable to the full path of git.exe.")
        print(f"docker daemon: {'available' if docker_available() else 'unavailable (using host_guarded)'}")
        return 0 if ok else 1

    if args.cmd == "bench":
        from .bench import run_bench
        run_bench(cfg, args.tasks_dir, args.runs, args.modes, args.out, resume=not args.no_resume,
                  retry_errors=args.retry_errors)
        return 0

    if args.cmd == "diagnose":
        from .diagnose import diagnose
        return diagnose(args.runs_dir, args.tasks_dir, args.out, model=args.model)

    if args.cmd == "report":
        from .report import build_report
        return build_report(args.csv, args.out_dir)

    task = _task_text(args)
    hidden = Path(args.hidden_test) if args.hidden_test else None
    if args.cmd == "run":
        from .orchestrator import Orchestrator
        approval = (lambda s: True) if args.auto_approve else None
        m = Orchestrator(cfg, approval_fn=approval).run(task, hidden)
    else:
        from .baselines import run_baseline, run_baseline_devops
        fn = run_baseline_devops if cfg.devops else run_baseline
        m = fn(cfg, task, hidden_test=hidden)
    _print_summary(m)
    return 0 if m.success else 2


if __name__ == "__main__":
    raise SystemExit(main())
