"""Deterministic validators and local execution checks for DevOps artifacts (no LLM calls).

Checks:
  * Dockerfile: FROM, COPY or WORKDIR, CMD or ENTRYPOINT, plus unsafe-pattern rejection
  * .github/workflows/ci.yml: valid YAML with `on:`, `jobs:` (runs-on + steps), `pytest` step, no secret literals
  * requirements.txt: present and non-empty
  * Local CI simulation: executes the parsed `pytest` command in the workspace
  * Optional Docker build + container run (`docker build` and `docker run --rm --network=none`)
"""
from __future__ import annotations

import re
import shlex
from dataclasses import dataclass, field
from pathlib import Path

from .tools import Workspace

_UNSAFE_DF_RE = re.compile(r"(curl|wget)\b[^\n]*\|\s*(sh|bash)\b|chmod\s+777\b", re.IGNORECASE)
_SECRET_WF_RE = re.compile(r"(ghp_[A-Za-z0-9]{10,}|AWS_SECRET_ACCESS_KEY\s*:|PASSWORD\s*:\s*['\"]?\S+)",
                           re.IGNORECASE)


@dataclass
class DevOpsCheckResult:
    dockerfile_ok: bool
    workflow_ok: bool
    requirements_ok: bool
    docker_build_ok: bool | None = None
    ci_exec_ok: bool | None = None
    errors: list[str] = field(default_factory=list)

    @property
    def valid(self) -> bool:
        return (
            self.dockerfile_ok
            and self.workflow_ok
            and self.requirements_ok
            and self.docker_build_ok is not False
            and self.ci_exec_ok is not False
        )


def validate_dockerfile(root: Path) -> list[str]:
    df = root / "Dockerfile"
    if not df.exists():
        return ["Dockerfile is missing"]
    text = df.read_text(encoding="utf-8", errors="replace")
    instructions: set[str] = set()
    active_lines: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        active_lines.append(line)
        instructions.add(line.split()[0].upper())
    errs: list[str] = []
    if "FROM" not in instructions:
        errs.append("Dockerfile missing FROM instruction")
    if "COPY" not in instructions and "WORKDIR" not in instructions:
        errs.append("Dockerfile missing COPY or WORKDIR instruction")
    if "CMD" not in instructions and "ENTRYPOINT" not in instructions:
        errs.append("Dockerfile missing CMD or ENTRYPOINT instruction")
    if _UNSAFE_DF_RE.search("\n".join(active_lines)):
        errs.append("Dockerfile contains unsafe shell pipe or chmod 777 pattern")
    return errs


def _find_pytest_run(jobs: dict) -> str | None:
    for job in jobs.values():
        if not isinstance(job, dict):
            continue
        steps = job.get("steps")
        if not isinstance(steps, list):
            continue
        for step in steps:
            if isinstance(step, dict):
                cmd = str(step.get("run", ""))
                if "pytest" in cmd.lower():
                    return cmd
    return None


def validate_workflow(root: Path) -> list[str]:
    wf = root / ".github" / "workflows" / "ci.yml"
    if not wf.exists():
        return [".github/workflows/ci.yml is missing"]
    raw_text = wf.read_text(encoding="utf-8", errors="replace")
    try:
        import yaml
    except ImportError:
        return ["PyYAML is not installed (pip install pyyaml)"]
    try:
        data = yaml.safe_load(raw_text)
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
    else:
        for job_name, job in jobs.items():
            if not isinstance(job, dict):
                errs.append(f"job '{job_name}' is not a mapping")
                continue
            if not job.get("runs-on"):
                errs.append(f"job '{job_name}' missing 'runs-on'")
            steps = job.get("steps")
            if not isinstance(steps, list) or not steps:
                errs.append(f"job '{job_name}' missing non-empty 'steps'")
        if _find_pytest_run(jobs) is None:
            errs.append(".github/workflows/ci.yml missing a step that runs pytest")
    if _SECRET_WF_RE.search(raw_text):
        errs.append(".github/workflows/ci.yml appears to contain a hardcoded secret")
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


def extract_pytest_args(root: Path) -> list[str] | None:
    """Extract safe pytest flags from the CI workflow's pytest step."""
    wf = root / ".github" / "workflows" / "ci.yml"
    if not wf.exists():
        return None
    try:
        import yaml
        data = yaml.safe_load(wf.read_text(encoding="utf-8", errors="replace"))
    except Exception:  # noqa: BLE001
        return None
    if not isinstance(data, dict) or not isinstance(data.get("jobs"), dict):
        return None
    cmd = _find_pytest_run(data["jobs"])
    if not cmd:
        return None
    for line in cmd.splitlines():
        if "pytest" in line.lower():
            try:
                parts = shlex.split(line.strip())
            except ValueError:
                return ["python", "-m", "pytest", "-q"]
            for idx, tok in enumerate(parts):
                if tok.endswith("pytest"):
                    tail = [t for t in parts[idx + 1:] if not t.startswith(("&&", ";", "|"))]
                    return ["python", "-m", "pytest", *(tail or ["-q"])]
    return ["python", "-m", "pytest", "-q"]


def run_ci_locally(ws: Workspace) -> tuple[bool | None, str]:
    """Execute the CI workflow's pytest command inside the guarded workspace."""
    argv = extract_pytest_args(ws.root)
    if argv is None:
        return None, ""
    res = ws.run(argv)
    return res.returncode == 0, res.output


def try_docker_build(ws: Workspace) -> bool | None:
    """Run `docker build` + `docker run --rm --network=none` if Docker daemon is reachable."""
    probe = ws.run(["docker", "info"], timeout=5)
    if probe.returncode != 0:
        return None
    tag = f"agentops-check-{ws.root.name.lower()}"
    build_res = ws.run(["docker", "build", "-t", tag, "."], timeout=120)
    if build_res.returncode != 0:
        return False
    run_res = ws.run(["docker", "run", "--rm", "--network=none", tag], timeout=60)
    ws.run(["docker", "rmi", "-f", tag], timeout=15)
    return run_res.returncode == 0


def validate_devops(ws: Workspace, check_docker: bool = True,
                    run_ci: bool = False) -> DevOpsCheckResult:
    df_errs = validate_dockerfile(ws.root)
    wf_errs = validate_workflow(ws.root)
    req_errs = validate_requirements(ws.root)
    errors = df_errs + wf_errs + req_errs
    docker_ok: bool | None = None
    ci_ok: bool | None = None
    if run_ci and not wf_errs:
        ci_ok, ci_out = run_ci_locally(ws)
        if ci_ok is False:
            errors.append(f"local CI pytest execution failed: {ci_out[-200:]}")
    if check_docker and not df_errs:
        docker_ok = try_docker_build(ws)
        if docker_ok is False:
            errors.append("docker build/run failed")
    return DevOpsCheckResult(
        dockerfile_ok=not df_errs,
        workflow_ok=not wf_errs,
        requirements_ok=not req_errs,
        docker_build_ok=docker_ok,
        ci_exec_ok=ci_ok,
        errors=errors,
    )
