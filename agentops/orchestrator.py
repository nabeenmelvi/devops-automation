"""Orchestrator: runs the agents as a pipeline with a self-healing feedback loop.

    Planner -> Coder -> Tester(write) -> [ run tests -> (fail) Triage -> Coder | Tester ]
                                         [           -> (pass) Reviewer -> (changes) Coder ]
                                         -> risk assessment & human approval gate -> final commit
                                         [ -> (if devops & verified) Security (Bandit) -> CICD + validators ]
"""
from __future__ import annotations

from pathlib import Path
import time
from typing import Callable

from .agents import (CICDAgent, CoderAgent, PlannerAgent, ReviewerAgent, SecurityAgent,
                     TesterAgent, TriageAgent)
from .agents.security import format_findings
from .config import Config
from .devops import validate_devops
from .llm import LLMClient, OllamaClient
from .metrics import RunMetrics
from .risk import assess_risk
from .tools import Workspace
from .traceability import (TRACE_PLANNER, TRACE_REVIEWER, TRACE_TESTER, covered_ids,
                           requirement_ids)


def say(agent: str, msg: str) -> None:
    print(f"[{agent:<10}] {msg}", flush=True)


def cli_approval(summary: str) -> bool:
    print("\n" + summary)
    try:
        return input("Approve and finalize? [y/N]: ").strip().lower() in ("y", "yes")
    except EOFError:
        return False


def run_hidden_tests(ws: Workspace, hidden_test: Path) -> bool:
    """Run held-out reference tests that no agent has ever seen (measures TRUE correctness)."""
    dest = ws.root / "hidden_tests"
    dest.mkdir(exist_ok=True)
    (dest / "test_hidden.py").write_text(Path(hidden_test).read_text(encoding="utf-8"), encoding="utf-8")
    return ws.run(["python", "-m", "pytest", "hidden_tests", "-q", "--tb=line"]).returncode == 0


class Orchestrator:
    def __init__(self, cfg: Config, llm: LLMClient | None = None,
                 approval_fn: Callable[[str], bool] | None = None, verbose: bool = True):
        self.cfg = cfg
        self.llm = llm or OllamaClient(cfg.model, cfg.host, cfg.request_timeout, cfg.num_ctx,
                                       cfg.max_output_tokens)
        self.approval_fn = approval_fn or cli_approval
        self.verbose = verbose

    def _say(self, agent: str, msg: str) -> None:
        if self.verbose:
            say(agent, msg)

    def run(self, task: str, hidden_test: Path | None = None) -> RunMetrics:
        cfg = self.cfg
        ws = Workspace.create(cfg.workspace_root, cfg.command_timeout, sandbox=cfg.sandbox)
        variant = ("no_review" if not cfg.use_reviewer else "no_heal" if cfg.max_retries == 0
                   else "agents_risk" if cfg.risk_aware
                   else "agents_devops" if cfg.devops
                   else "agents_rt" if cfg.requirement_trace else "agents")
        m = RunMetrics(run_id=ws.root.name, task=task, model=cfg.model, workspace=str(ws.root),
                       variant=variant, sandbox_used=ws.sandbox_used)
        try:
            self._pipeline(task, ws, m)
            if hidden_test is not None:
                m.hidden_pass = run_hidden_tests(ws, hidden_test)
                self._say("eval", f"hidden reference tests passed: {m.hidden_pass}")
        except Exception as exc:  # noqa: BLE001 - record any failure instead of losing the run
            m.error = f"{type(exc).__name__}: {exc}"
            m.success = False
            self._say("error", m.error)
        finally:
            m.git_ok = not ws.git_error
            if ws.git_error:
                self._say("WARNING", "git commits are failing, so no audit trail was recorded: "
                                     + ws.git_error)
            m.finish()
            path = m.save(cfg.runs_dir)
            self._say("metrics", f"saved to {path}")
        return m

    @staticmethod
    def _head_commit(ws: Workspace) -> str:
        res = ws.run(["git", "rev-parse", "--short", "HEAD"])
        return res.stdout.strip() if res.returncode == 0 else ""

    # ------------------------------------------------------------------
    def _pipeline(self, task: str, ws: Workspace, m: RunMetrics) -> None:
        cfg, llm, t = self.cfg, self.llm, self.cfg.temperature
        planner, coder = PlannerAgent(llm, m, t), CoderAgent(llm, m, t)
        tester, reviewer, triage = TesterAgent(llm, m, t), ReviewerAgent(llm, m, t), TriageAgent(llm, m, t)

        if cfg.requirement_trace:
            planner.system_prompt += TRACE_PLANNER
            tester.system_prompt += TRACE_TESTER
            reviewer.system_prompt += TRACE_REVIEWER

        self._say("planner", "creating plan ...")
        plan = planner.plan(task)
        m.event("plan", text=plan[:6000])
        ws.write_files({"PLAN.md": plan})        # keep the full plan with the run (audit + coverage checks)

        self._say("coder", "writing implementation ...")
        files = coder.generate(task, plan, ws)
        m.event("code_written", files=files)
        ws.git_commit("coder: initial implementation")

        self._say("tester", "writing tests from the spec ...")
        tests = tester.write_tests(task, plan, ws)
        m.event("tests_written", files=tests)
        best_commit = ws.git_commit("tester: add tests") or self._head_commit(ws)
        best_score: tuple[int, int] = (-1, -999999)
        regressed = False
        if cfg.requirement_trace:
            reqs, cov = requirement_ids(plan), covered_ids(ws.test_files())
            m.event("traceability", requirements=len(reqs), covered=len(set(reqs) & set(cov)))
            self._say("tracing", f"{len(set(reqs) & set(cov))}/{len(reqs)} requirements have a test")

        tests_ok = reviewer_ok = False
        for attempt in range(1, cfg.max_retries + 2):
            m.iterations = attempt
            last_attempt = attempt > cfg.max_retries
            res = tester.run_tests(ws)
            m.tests_passed, m.tests_failed = res.n_passed, res.n_failed + res.n_errors
            tests_ok = res.passed
            m.event("test_run", attempt=attempt, passed=res.passed,
                    n_passed=res.n_passed, n_failed=res.n_failed, n_errors=res.n_errors)
            self._say("tester", f"attempt {attempt}: passed={res.n_passed} "
                                f"failed={res.n_failed} errors={res.n_errors}")

            score = (res.n_passed, -(res.n_failed + res.n_errors))
            if attempt > 1 and score < best_score:
                regressed = True
                if cfg.risk_aware and best_commit and ws.git_restore(best_commit):
                    m.rollbacks += 1
                    m.event("rollback", attempt=attempt, to_commit=best_commit,
                            reason="test_regression")
                    self._say("risk", f"regression detected -> rolled back to {best_commit}")
                    restored = tester.run_tests(ws)
                    m.tests_passed, m.tests_failed = restored.n_passed, restored.n_failed + restored.n_errors
                    tests_ok = restored.passed
                    break
            elif score >= best_score:
                best_score = score
                best_commit = self._head_commit(ws) or best_commit

            if not res.passed:
                if last_attempt:
                    break
                diagnosis = triage.diagnose(task, ws, res.output)
                m.event("triage", attempt=attempt, diagnosis=diagnosis)
                self._say("triage", f"fault is in the {diagnosis}")
                if diagnosis == "TEST":
                    tester.fix_tests(task, plan, ws, res.output)
                else:
                    coder.fix(task, plan, ws, res.output, "FAILURE LOG")
                m.retries += 1
                ws.git_commit(f"self-heal #{m.retries}: fix {diagnosis.lower()}")
                continue

            if not cfg.use_reviewer:           # ablation: no reviewer
                m.review_verdict = "SKIPPED"
                reviewer_ok = True
                break

            review = reviewer.review(task, plan, ws)
            m.review_verdict = review.verdict
            m.event("review", attempt=attempt, verdict=review.verdict, parsed=review.parsed,
                    text=review.text[:800])
            self._say("reviewer", review.verdict)
            reviewer_ok = review.verdict == "APPROVE"
            if reviewer_ok or last_attempt:
                break
            coder.fix(task, plan, ws, review.text, "REVIEW COMMENTS")
            m.retries += 1
            ws.git_commit(f"self-heal #{m.retries}: address review")

        automated_ok = tests_ok and reviewer_ok
        risk = assess_risk(m, tests_ok, reviewer_ok, regressed=regressed)
        m.risk_score, m.risk_level, m.risk_action = risk.score, risk.level, risk.action
        m.event("risk_assessment", phase="pre_gate", score=risk.score, level=risk.level,
                action=risk.action, factors=risk.factors)

        m.success = automated_ok
        if cfg.risk_aware:
            if not automated_ok or risk.level == "HIGH":
                m.blocked_by_risk = True
                m.success = False
                m.event("risk_gate", decision="BLOCKED_HIGH_RISK", score=risk.score)
                self._say("risk", f"BLOCKED ({risk.level}, R={risk.score})")
            elif risk.level == "LOW":
                m.human_approved = True
                m.final_commit = ws.git_commit("approved: low-risk autonomous")
                m.event("risk_gate", decision="AUTO_APPROVED", score=risk.score)
                m.success = True
                self._say("risk", f"LOW risk (R={risk.score}) -> auto-approved")
            else:  # MEDIUM risk -> escalate to human gate
                m.escalated = True
                summary = (f"Task: {task[:120]}\nRisk: {risk.level} (R={risk.score}, factors={list(risk.factors)})\n"
                           f"Tests passed: {m.tests_passed} | self-heal rounds: {m.retries} | reviewer: {m.review_verdict}\n"
                           f"Workspace: {ws.root}")
                m.human_interventions += 1
                t_gate = time.time()
                m.human_approved = bool(self.approval_fn(summary))
                m.human_wait_s += time.time() - t_gate
                m.event("human_gate", approved=m.human_approved, escalated=True, score=risk.score)
                m.success = m.human_approved
                if m.human_approved:
                    m.final_commit = ws.git_commit("approved: final")
        elif automated_ok:
            summary = (f"Task: {task[:120]}\nTests passed: {m.tests_passed} | "
                       f"self-heal rounds: {m.retries} | reviewer: {m.review_verdict}\n"
                       f"Workspace: {ws.root}")
            m.human_interventions += 1
            t_gate = time.time()
            m.human_approved = bool(self.approval_fn(summary))
            m.human_wait_s += time.time() - t_gate
            m.event("human_gate", approved=m.human_approved)
            m.success = m.human_approved
            if m.human_approved:
                m.final_commit = ws.git_commit("approved: final")
                self._say("human", f"approved -> commit {m.final_commit or '(git unavailable)'}")
            else:
                self._say("human", "rejected")
        else:
            self._say("orchestrator", "gave up: max self-healing rounds reached")

        if cfg.devops:
            if cfg.require_verified_for_devops and not m.success:
                m.event("devops_skipped", reason="unverified_or_rejected",
                        automated_ok=automated_ok, human_approved=m.human_approved,
                        blocked_by_risk=m.blocked_by_risk)
                self._say("devops", "skipped: verification/approval gate did not pass")
            else:
                self._devops_stage(task, plan, ws, m, coder, tester, tests_ok, reviewer_ok, regressed)

    def _devops_stage(self, task: str, plan: str, ws: Workspace, m: RunMetrics,
                      coder: CoderAgent, tester: TesterAgent,
                      tests_ok: bool, reviewer_ok: bool, regressed: bool) -> None:
        cfg, llm, t = self.cfg, self.llm, self.cfg.temperature
        security = SecurityAgent(llm, m, t)
        cicd = CICDAgent(llm, m, t)

        scan = security.scan(ws)
        if scan.available:
            m.sec_findings_before = scan.n_findings
            m.event("security_scan", round=0, total=scan.total_findings, med_high=scan.n_findings)
            self._say("security", f"initial scan: {scan.n_findings} medium/high finding(s)")
            for sec_round in range(1, cfg.max_security_retries + 1):
                if scan.clean:
                    break
                coder.fix(task, plan, ws, format_findings(scan.findings), "SECURITY FINDINGS")
                m.sec_retries += 1
                ws.git_commit(f"security-heal #{m.sec_retries}: fix bandit findings")
                scan = security.scan(ws)
                m.event("security_scan", round=sec_round, total=scan.total_findings,
                        med_high=scan.n_findings)
                self._say("security", f"after fix #{sec_round}: {scan.n_findings} medium/high finding(s)")
            m.sec_findings_after = scan.n_findings
            if m.sec_retries > 0:
                res = tester.run_tests(ws)
                m.tests_passed, m.tests_failed = res.n_passed, res.n_failed + res.n_errors
                tests_ok = res.passed
                m.event("test_run", attempt="post_security", passed=res.passed,
                        n_passed=res.n_passed, n_failed=res.n_failed, n_errors=res.n_errors)
        else:
            m.event("security_unavailable", error=scan.error)
            self._say("security", f"scan unavailable: {scan.error}")

        self._say("cicd", "generating Dockerfile, CI workflow, and requirements.txt ...")
        devops_files = cicd.generate(task, plan, ws)
        m.event("cicd_written", files=devops_files)
        ws.git_commit("cicd: add Dockerfile, workflow, requirements")

        check = validate_devops(ws, check_docker=cfg.docker_build, run_ci=True)
        m.event("devops_validate", attempt=1, valid=check.valid, errors=check.errors,
                docker_build_ok=check.docker_build_ok, ci_exec_ok=check.ci_exec_ok)
        self._say("devops", "artifacts valid" if check.valid
                  else f"validation failed: {'; '.join(check.errors)}")
        if not check.valid:
            cicd.fix(task, ws, "\n".join(check.errors))
            ws.git_commit("cicd: repair artifacts after validation")
            check = validate_devops(ws, check_docker=cfg.docker_build, run_ci=True)
            m.event("devops_validate", attempt=2, valid=check.valid, errors=check.errors,
                    docker_build_ok=check.docker_build_ok, ci_exec_ok=check.ci_exec_ok)
            self._say("devops", "artifacts valid after repair" if check.valid
                      else f"validation failed after repair: {'; '.join(check.errors)}")

        m.dockerfile_valid = check.dockerfile_ok
        m.workflow_valid = check.workflow_ok
        m.requirements_valid = check.requirements_ok
        m.devops_valid = check.valid
        m.docker_build_ok = check.docker_build_ok
        m.ci_exec_ok = check.ci_exec_ok

        severities = [str(f.get("issue_severity", "")) for f in scan.findings] if scan.available else None
        post_risk = assess_risk(
            m, tests_ok, reviewer_ok,
            sec_severities=severities,
            sec_unavailable=not scan.available,
            regressed=regressed,
            devops_checked=True,
        )
        m.risk_score, m.risk_level, m.risk_action = post_risk.score, post_risk.level, post_risk.action
        m.event("risk_assessment", phase="post_devops", score=post_risk.score,
                level=post_risk.level, action=post_risk.action, factors=post_risk.factors)
        if cfg.risk_aware and post_risk.level == "HIGH":
            m.blocked_by_risk = True
            m.success = False
            m.event("risk_gate", decision="BLOCKED_POST_DEVOPS", score=post_risk.score)
