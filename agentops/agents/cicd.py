"""CI/CD agent: generates Dockerfile, GitHub Actions workflow, and requirements.txt."""
from __future__ import annotations

from ..tools import Workspace
from .base import FILE_FORMAT, Agent, format_files

DEVOPS_PATHS = ("Dockerfile", ".github/workflows/ci.yml", "requirements.txt")


def read_devops_files(ws: Workspace) -> dict[str, str]:
    out: dict[str, str] = {}
    for rel in DEVOPS_PATHS:
        p = ws.root / rel
        if p.exists():
            out[rel] = p.read_text(encoding="utf-8", errors="replace")
    return out


class CICDAgent(Agent):
    name = "cicd"
    ALLOWED = ("Dockerfile", ".github/workflows/", "requirements.txt")
    system_prompt = (
        "You are the CI/CD agent, a DevOps engineer.\n"
        "Generate three files for the Python project:\n"
        "1. `Dockerfile` using `FROM python:3.11-slim`, `WORKDIR /app`, `COPY . .`, "
        "`RUN pip install --no-cache-dir -r requirements.txt`, and `CMD [\"python\", \"-m\", \"pytest\", \"-q\"]`.\n"
        "2. `.github/workflows/ci.yml` — a valid GitHub Actions YAML workflow with `on:` (push/pull_request), "
        "`jobs:`, checkout, setup-python, install dependencies, and a step running `pytest`.\n"
        "3. `requirements.txt` listing `pytest>=7.0` (standard-library project needs only pytest to test).\n"
        "Do NOT modify Python source or test files."
    )

    def generate(self, task: str, plan: str, ws: Workspace) -> list[str]:
        prompt = (
            f"TASK:\n{task}\n\n"
            f"PLAN:\n{plan[:1500]}\n\n"
            f"PROJECT FILES:\n{format_files(ws.source_files())}\n\n"
            f"{FILE_FORMAT}"
        )
        return self._apply(ws, self.ask_files(prompt))

    def fix(self, task: str, ws: Workspace, errors: str) -> list[str]:
        prompt = (
            f"TASK:\n{task}\n\n"
            f"CURRENT DEVOPS FILES:\n{format_files(read_devops_files(ws))}\n\n"
            f"VALIDATION ERRORS:\n{errors}\n\n"
            "Fix the DevOps files. Return the COMPLETE corrected Dockerfile, "
            ".github/workflows/ci.yml, and requirements.txt.\n"
            f"{FILE_FORMAT}"
        )
        return self._apply(ws, self.ask_files(prompt))

    def _apply(self, ws: Workspace, files: dict[str, str]) -> list[str]:
        written, blocked = ws.write_files(files, allowed_prefixes=self.ALLOWED)
        if blocked:
            self.metrics.event("blocked_write", agent=self.name, paths=blocked)
        return written
