"""Guarded workspace: the ONLY way agents touch the filesystem, run commands or use git.

Guardrails (these are worth describing in the paper's safety section):
  * path-traversal protection and a file-type allow-list
  * per-agent write scopes (e.g. the Coder may never modify tests/)
  * command allow-list (python, git) with a timeout
  * every change is committed to git, giving a full audit trail
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
import uuid
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

MAX_LOG_CHARS = 3000


class SecurityError(Exception):
    pass


_WINDOWS_GIT_PATHS = (
    r"C:\Program Files\Git\cmd\git.exe",
    r"C:\Program Files (x86)\Git\cmd\git.exe",
    r"%LOCALAPPDATA%\Programs\Git\cmd\git.exe",
)


def find_git() -> str | None:
    """Locate git: AGENTOPS_GIT env var -> PATH -> common Windows install folders."""
    override = os.environ.get("AGENTOPS_GIT")
    if override and Path(override).exists():
        return override
    found = shutil.which("git")
    if found:
        return found
    for candidate in _WINDOWS_GIT_PATHS:
        candidate = os.path.expandvars(candidate)
        if Path(candidate).exists():
            return candidate
    return None


def _to_text(value) -> str:
    if value is None:
        return ""
    return value.decode("utf-8", "replace") if isinstance(value, bytes) else str(value)


@dataclass
class CommandResult:
    returncode: int
    stdout: str
    stderr: str

    @property
    def output(self) -> str:
        """Combined log, truncated to the tail so it fits in a small model's context."""
        return (self.stdout + "\n" + self.stderr).strip()[-MAX_LOG_CHARS:]


class Workspace:
    ALLOWED_SUFFIXES = {".py", ".md", ".txt", ".json", ".toml", ".cfg", ".ini", ".yml", ".yaml"}
    ALLOWED_NAMES = {"Dockerfile", ".dockerignore"}
    COMMAND_ALLOWLIST = {"python", "git", "docker"}
    IGNORED_DIRS = {".git", "__pycache__", ".pytest_cache", "hidden_tests"}

    def __init__(self, root: Path, command_timeout: int = 60):
        self.root = Path(root).resolve()
        self.command_timeout = command_timeout
        self.git_error = ""  # last git failure message ("" = git is working)

    @classmethod
    def create(cls, base: str | Path, command_timeout: int = 60) -> "Workspace":
        run_id = time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:4]
        root = Path(base) / run_id
        root.mkdir(parents=True, exist_ok=True)
        ws = cls(root, command_timeout)
        ws.git_init()
        return ws

    # ---- files -------------------------------------------------------------
    def _safe(self, rel: str) -> Path:
        p = PurePosixPath(str(rel).replace("\\", "/"))
        if not p.parts or p.is_absolute() or ".." in p.parts or ".git" in p.parts:
            raise SecurityError(f"unsafe path: {rel!r}")
        if p.suffix not in self.ALLOWED_SUFFIXES and p.name not in self.ALLOWED_NAMES:
            raise SecurityError(f"file type not allowed: {rel!r}")
        full = (self.root / Path(*p.parts)).resolve()
        if self.root not in full.parents:
            raise SecurityError(f"path escapes workspace: {rel!r}")
        return full

    def write_files(
        self,
        files: dict[str, str],
        allowed_prefixes: tuple[str, ...] | None = None,
        forbidden_prefixes: tuple[str, ...] = (),
    ) -> tuple[list[str], list[str]]:
        """Write files; returns (written, blocked). Blocked paths are never written."""
        written: list[str] = []
        blocked: list[str] = []
        for rel, content in files.items():
            try:
                path = self._safe(rel)
            except SecurityError:
                blocked.append(rel)
                continue
            posix = path.relative_to(self.root).as_posix()
            if any(posix == f or posix.startswith(f) for f in forbidden_prefixes):
                blocked.append(rel)
                continue
            if allowed_prefixes is not None and not any(posix.startswith(a) for a in allowed_prefixes):
                blocked.append(rel)
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content.rstrip("\n") + "\n", encoding="utf-8")
            written.append(posix)
        return written, blocked

    def read_files(self) -> dict[str, str]:
        out: dict[str, str] = {}
        for f in sorted(self.root.rglob("*.py")):
            rel_parts = f.relative_to(self.root).parts
            if any(part in self.IGNORED_DIRS for part in rel_parts) or rel_parts == ("conftest.py",):
                continue
            out["/".join(rel_parts)] = f.read_text(encoding="utf-8", errors="replace")
        return out

    def source_files(self) -> dict[str, str]:
        return {k: v for k, v in self.read_files().items() if not k.startswith("tests/")}

    def test_files(self) -> dict[str, str]:
        return {k: v for k, v in self.read_files().items() if k.startswith("tests/")}

    # ---- commands ----------------------------------------------------------
    def run(self, args: list[str], timeout: int | None = None) -> CommandResult:
        if not args or args[0] not in self.COMMAND_ALLOWLIST:
            raise SecurityError(f"command not allowed: {args[:1]}")
        argv = list(args)
        if argv[0] == "python":
            argv[0] = sys.executable
        elif argv[0] == "git":
            git = find_git()
            if git is None:
                return CommandResult(127, "", "git executable not found by Python "
                                     "(searched PATH and common install folders; set AGENTOPS_GIT)")
            argv[0] = git
        extra = os.environ.get("PYTHONPATH", "")
        env = {
            **os.environ,
            "PYTHONPATH": str(self.root) + (os.pathsep + extra if extra else ""),
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        try:
            p = subprocess.run(
                argv, cwd=self.root, capture_output=True, text=True,
                timeout=timeout or self.command_timeout, env=env,
            )
            return CommandResult(p.returncode, p.stdout, p.stderr)
        except subprocess.TimeoutExpired as exc:
            return CommandResult(124, _to_text(exc.stdout), _to_text(exc.stderr) + "\nTIMEOUT")
        except (FileNotFoundError, NotADirectoryError, PermissionError, OSError) as exc:
            return CommandResult(127, "", f"could not run {args[0]!r}: {type(exc).__name__}: {exc}")

    # ---- git ---------------------------------------------------------------
    def git_init(self) -> str:
        self.run(["git", "init", "-q"])
        (self.root / ".gitignore").write_text("__pycache__/\n.pytest_cache/\n", encoding="utf-8")
        (self.root / "conftest.py").write_text("", encoding="utf-8")
        return self.git_commit("init workspace")

    def git_commit(self, message: str) -> str:
        steps = [
            ["git", "add", "-A"],
            ["git", "-c", "user.name=agentops", "-c", "user.email=agentops@localhost",
             "commit", "-q", "--allow-empty", "-m", message],
        ]
        for args in steps:
            res = self.run(args)
            if res.returncode != 0:
                self.git_error = (res.stderr or res.stdout).strip()[:300]
                return ""
        return self.run(["git", "rev-parse", "--short", "HEAD"]).stdout.strip()

    def git_log(self) -> list[str]:
        return self.run(["git", "log", "--pretty=%s"]).stdout.strip().splitlines()
