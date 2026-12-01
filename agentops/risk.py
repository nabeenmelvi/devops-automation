"""Risk-aware adaptive orchestration: quantitative risk scoring, gating, and regression rollback.

Computes a deterministic risk score R in [0.0, 1.0] from observed verification signals:
  * test suite status and requirement traceability coverage
  * reviewer verdict and parser reliability (fail-closed)
  * Bandit static security severity and sandbox/write-scope anomalies
  * repair non-monotonicity (regressions) and LLM output truncation
  * DevOps artifact / CI execution validation failures

Decisions:
  LOW    (R < 0.25)  -> AUTO_APPROVE (safe for autonomous progression)
  MEDIUM (R < 0.60)  -> ESCALATE_HUMAN (requires explicit human approval)
  HIGH   (R >= 0.60) -> BLOCK_ROLLBACK (block progression and restore best verified state)
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .metrics import RunMetrics

LOW_THRESHOLD = 0.25
HIGH_THRESHOLD = 0.60


@dataclass
class RiskAssessment:
    score: float
    level: str                 # LOW | MEDIUM | HIGH
    action: str                # AUTO_APPROVE | ESCALATE_HUMAN | BLOCK_ROLLBACK
    factors: dict[str, float] = field(default_factory=dict)


def assess_risk(
    m: RunMetrics,
    tests_ok: bool,
    reviewer_ok: bool,
    *,
    sec_severities: list[str] | None = None,
    sec_unavailable: bool = False,
    regressed: bool = False,
    devops_checked: bool = False,
) -> RiskAssessment:
    """Compute bounded risk score R in [0.0, 1.0] and map to adaptive action."""
    factors: dict[str, float] = {}

    if not tests_ok or m.tests_passed == 0:
        factors["tests_failed"] = 0.40

    if not reviewer_ok:
        factors["reviewer_not_approved"] = 0.30
    elif m.review_verdict == "SKIPPED":
        factors["reviewer_skipped"] = 0.15

    parse_failures = sum(
        1 for e in m.events if e.get("kind") in ("review_parse_failure", "triage_parse_failure")
    )
    if parse_failures:
        factors["parse_failure"] = 0.15

    if any(e.get("kind") == "blocked_write" for e in m.events):
        factors["policy_violation_attempt"] = 0.10

    if m.truncated_calls > 0:
        factors["truncated_llm_output"] = 0.10

    if regressed or m.rollbacks > 0:
        factors["repair_regression"] = 0.15

    trace_evs = [e for e in m.events if e.get("kind") == "traceability"]
    if trace_evs:
        reqs = trace_evs[-1].get("requirements", 0)
        cov = trace_evs[-1].get("covered", 0)
        if reqs > 0 and cov < reqs:
            factors["untraced_requirements"] = round(0.15 * (reqs - cov) / reqs, 3)

    if sec_severities:
        upper = {s.upper() for s in sec_severities}
        if "HIGH" in upper:
            factors["security_high"] = 0.35
        elif "MEDIUM" in upper:
            factors["security_medium"] = 0.20
    elif sec_unavailable:
        factors["security_scan_unavailable"] = 0.10

    if devops_checked and m.devops_valid is False:
        factors["devops_invalid"] = 0.15
    if devops_checked and m.ci_exec_ok is False:
        factors["ci_exec_failed"] = 0.15

    score = round(min(1.0, sum(factors.values())), 3)
    if score < LOW_THRESHOLD:
        level, action = "LOW", "AUTO_APPROVE"
    elif score < HIGH_THRESHOLD:
        level, action = "MEDIUM", "ESCALATE_HUMAN"
    else:
        level, action = "HIGH", "BLOCK_ROLLBACK"
    return RiskAssessment(score=score, level=level, action=action, factors=factors)
