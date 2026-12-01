"""Per-run metrics. Everything the paper's results tables need is logged here as JSON."""
from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .llm import LLMResponse


@dataclass
class RunMetrics:
    run_id: str = ""
    mode: str = "multi_agent"            # multi_agent | baseline_single_prompt
    variant: str = ""                    # agents | agents_rt | agents_devops | agents_risk | no_heal | no_review | baseline | baseline_devops
    task: str = ""
    model: str = ""
    workspace: str = ""
    sandbox_used: str = ""               # docker | host_guarded
    started_at: float = field(default_factory=time.time)
    finished_at: float = 0.0
    wall_time_s: float = 0.0
    calls: dict = field(default_factory=dict)           # LLM calls per agent
    prompt_tokens: int = 0
    completion_tokens: int = 0
    llm_latency_s: float = 0.0
    truncated_calls: int = 0             # LLM calls cut off by the output cap
    iterations: int = 0                  # test-run attempts
    retries: int = 0                     # self-healing rounds
    rollbacks: int = 0                   # risk-aware rollbacks on repair regression
    tests_passed: int = 0
    tests_failed: int = 0
    review_verdict: str = ""
    human_interventions: int = 0
    human_approved: bool | None = None
    human_wait_s: float = 0.0           # time spent waiting for the human (excluded from machine time)
    machine_time_s: float = 0.0         # wall time minus human wait
    git_ok: bool = True
    hidden_pass: bool | None = None      # held-out reference tests (true correctness)
    success: bool = False
    final_commit: str = ""
    error: str = ""
    sec_findings_before: int | None = None
    sec_findings_after: int | None = None
    sec_retries: int = 0
    dockerfile_valid: bool | None = None
    workflow_valid: bool | None = None
    requirements_valid: bool | None = None
    devops_valid: bool | None = None
    docker_build_ok: bool | None = None
    ci_exec_ok: bool | None = None
    risk_score: float | None = None
    risk_level: str = ""                 # LOW | MEDIUM | HIGH
    risk_action: str = ""                # AUTO_APPROVE | ESCALATE_HUMAN | BLOCK_ROLLBACK
    escalated: bool = False
    blocked_by_risk: bool = False
    events: list = field(default_factory=list)

    def record_call(self, agent: str, resp: LLMResponse) -> None:
        self.calls[agent] = self.calls.get(agent, 0) + 1
        self.prompt_tokens += resp.prompt_tokens
        self.completion_tokens += resp.completion_tokens
        self.llm_latency_s += resp.latency_s
        if getattr(resp, "truncated", False):
            self.truncated_calls += 1
            self.event("truncated", agent=agent)

    def event(self, kind: str, **data) -> None:
        self.events.append({"t": round(time.time() - self.started_at, 2), "kind": kind, **data})

    def finish(self) -> None:
        self.finished_at = time.time()
        self.wall_time_s = round(self.finished_at - self.started_at, 2)
        self.llm_latency_s = round(self.llm_latency_s, 2)
        self.human_wait_s = round(self.human_wait_s, 2)
        self.machine_time_s = round(self.wall_time_s - self.human_wait_s, 2)

    def save(self, runs_dir: str | Path) -> Path:
        out = Path(runs_dir)
        out.mkdir(parents=True, exist_ok=True)
        path = out / f"{self.mode}-{self.run_id}.json"
        path.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")
        return path
