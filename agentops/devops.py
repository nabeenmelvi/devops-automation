"""Deterministic validators for DevOps artifacts (no LLM calls involved).

Checks:
  * Dockerfile: FROM, COPY or WORKDIR, and CMD or ENTRYPOINT (+ optional `docker build` if daemon is up)
  * .github/workflows/ci.yml: valid YAML with `on:`, `jobs:`, and a `pytest` run step
  * requirements.txt: present and non-empty
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .tools import Workspace


@dataclass
class DevOpsCheckResult:
    dockerfile_ok: bool
    workflow_ok: bool
    requirements_ok: bool
    docker_build_ok: bool | None = None
    errors: list[str] = field(default_factory=list)

    @property
    def valid(self) -> bool:
        return (
            self.dockerfile_ok
            and self.workflow_ok
            and self.requirements_ok
            and self.docker_build_ok is not False
        )


def validate_dockerfile(root: Path) -> list[str]:
    df = root / "Dockerfile"
    if not df.exists():
        return ["Dockerfile is missing"]
    text = df.read_text(encoding="utf-8", errors="replace")
    instructions: set[str] = set()
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        instructions.add(line.split()[0].upper())
    errs: list[str] = []
    if "FROM" not in instructions:
        errs.append("Dockerfile missing FROM instruction")
    if "COPY" not in instructions and "WORKDIR" not in instructions:
        errs.append("Dockerfile missing COPY or WORKDIR instruction")
    if "CMD" not in instructions and "ENTRYPOINT" not in instructions:
        errs.append("Dockerfile missing CMD or ENTRYPOINT instruction")
    return errs


def _has_pytest_step(jobs: dict) -> bool:
    for job in jobs.values():
        if not isinstance(job, dict):
            continue
        steps = job.get("steps")
        if not isinstance(steps, list):
            continue
        for step in steps:
            if isinstance(step, dict) and "pytest" in str(step.get("run", "")).lower():
                return True
    return False


def validate_workflow(root: Path) -> list[str]:
    wf = root / ".github" / "workflows" / "ci.yml"
    if not wf.exists():
        return [".github/workflows/ci.yml is missing"]
    try:
        import yaml
    except ImportError:
        return ["PyYAML is not installed (pip install pyyaml)"]
    try:
        data = yaml.safe_load(wf.read_text(encoding="utf-8", errors="replace"))
    except yaml.YAMLError as exc:
        return [f".github/workflows/ci.yml invalid YAML: {exc}"]
    if not isinstance(data, dict):
        return [".github/workflows/ci.yml must parse to a YAML mapping"]
    errs: list[str] = []
    # PyYAML uses YAML 1.1 where unquoted `on:` parses as boolean True
    if "on" not in data and True not in data:
        errs.append(".github/workflows/ci.yml missing 'on:' trigger")
    jobs = data.get("jobs")
    if not isinstance(jobs, dict) or not jobs:
        errs.append(".github/workflows/ci.yml missing non-empty 'jobs:'")
    elif not _has_pytest_step(jobs):
        errs.append(".github/workflows/ci.yml missing a step that runs pytest")
    return errs


def validate_requirements(root: Path) -> list[str]:
    req = root / "requirements.txt"
    if not req.exists():
        return ["requirements.txt is missing"]
    lines = [ln.strip() for ln in req.read_text(encoding="utf-8", errors="replace").splitlines()
             if ln.strip() and not ln.strip().startswith("#")]
    if not lines:
        return ["requirements.txt is empty"]
    return []


def try_docker_build(ws: Workspace) -> bool | None:
    """Run `docker build` if a Docker daemon is reachable; return None if Docker is unavailable."""
    probe = ws.run(["docker", "info"], timeout=5)
    if probe.returncode != 0:
        return None
    tag = f"agentops-check-{ws.root.name.lower()}"
    res = ws.run(["docker", "build", "-t", tag, "."], timeout=120)
    ws.run(["docker", "rmi", "-f", tag], timeout=15)
    return res.returncode == 0


def validate_devops(ws: Workspace, check_docker: bool = True) -> DevOpsCheckResult:
    df_errs = validate_dockerfile(ws.root)
    wf_errs = validate_workflow(ws.root)
    req_errs = validate_requirements(ws.root)
    errors = df_errs + wf_errs + req_errs
    docker_ok: bool | None = None
    if check_docker and not df_errs:
        docker_ok = try_docker_build(ws)
        if docker_ok is False:
            errors.append("docker build failed")
    return DevOpsCheckResult(
        dockerfile_ok=not df_errs,
        workflow_ok=not wf_errs,
        requirements_ok=not req_errs,
        docker_build_ok=docker_ok,
        errors=errors,
    )
