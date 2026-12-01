from __future__ import annotations

import os
from dataclasses import dataclass


def _default_host() -> str:
    host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    return host if host.startswith("http") else f"http://{host}"


@dataclass
class Config:
    """Runtime configuration. Everything runs locally through Ollama."""

    model: str = os.getenv("AGENTOPS_MODEL", "qwen2.5-coder:7b")
    host: str = ""
    temperature: float = 0.2
    num_ctx: int = 8192                  # context window requested from Ollama
    max_retries: int = 3                 # max self-healing rounds per task
    max_security_retries: int = 2        # max Coder repair rounds for Bandit security findings
    request_timeout: int = 420           # seconds per LLM call
    max_output_tokens: int = 3072        # cap per LLM call (prevents runaway generation)
    command_timeout: int = 60            # seconds per sandboxed command (pytest, git, ...)
    sandbox: str = "auto"                # host | docker | auto (uses Docker when daemon is up)
    requirement_trace: bool = False      # requirement-traceable mode (see traceability.py)
    use_reviewer: bool = True            # ablation switch: False = skip the Reviewer agent
    devops: bool = False                 # Phase D: Security scan + CI/CD artifact generation & validation
    require_verified_for_devops: bool = True  # fail-closed: only run DevOps after verified dev gate
    risk_aware: bool = False             # risk-aware adaptive gating, escalation & regression rollback
    docker_build: bool = True            # try `docker build` + container pytest when daemon is up
    workspace_root: str = "workspaces"
    runs_dir: str = "runs"

    def __post_init__(self) -> None:
        self.host = self.host or _default_host()
