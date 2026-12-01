"""Guarded workspace: the ONLY way agents touch the filesystem, run commands or use git.

Guardrails (these are worth describing in the paper's safety section):
  * path-traversal protection and a file-type allow-list
  * per-agent write scopes (e.g. the Coder may never modify tests/)
  * command allow-list (python, git, docker) with a timeout
  * optional Docker container isolation (`sandbox='docker'` / `'auto'`) with no network & cap-drop
  * every change is committed to git, giving a full audit trail and rollback capability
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
DEFAULT_DOCKER_IMAGE = "agentops-sandbox:py311"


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


def docker_available(timeout: int = 4) -> bool:
    """Return True if the Docker CLI and daemon are reachable."""
    docker = shutil.which("docker")
    if not docker:
        return False
    try:
        p = subprocess.run([docker, "info"], capture_output=True, text=True, timeout=timeout)
        return p.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def docker_image_exists(image: str, timeout: int = 4) -> bool:
    docker = shutil.which("docker")
    if not docker:
        return False
    try:
        p = subprocess.run([docker, "image", "inspect", image],
                           capture_output=True, text=True, timeout=timeout)
        return p.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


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

    def __init__(self, root: Path, command_timeout: int = 60, sandbox: str = "host",
                 docker_image: str = DEFAULT_DOCKER_IMAGE):
        self.root = Path(root).resolve()
        self.command_timeout = command_timeout
        self.sandbox = sandbox
        self.docker_image = docker_image
        self.sandbox_used = self._resolve_sandbox()
        self.git_error = ""  # last git failure message ("" = git is working)

    def _resolve_sandbox(self) -> str:
        if self.sandbox == "docker":
            return "docker" if docker_available() else "docker_unavailable"
        if self.sandbox == "auto":
            if docker_available() and docker_image_exists(self.docker_image):
                return "docker"
        return "host_guarded"

    @classmethod
    def create(cls, base: str | Path, command_timeout: int = 60,
               sandbox: str = "host", docker_image: str = DEFAULT_DOCKER_IMAGE) -> "Workspace":
        run_id = time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:4]
        root = Path(base) / run_id
        root.mkdir(parents=True, exist_ok=True)
        ws = cls(root, command_timeout, sandbox=sandbox, docker_image=docker_image)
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
    def _docker_python_argv(self, args: list[str]) -> list[str]:
        docker = shutil.which("docker") or "docker"
        return [
            docker, "run", "--rm",
            "--network=none",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--memory=512m",
            "--cpus=1",
            "--pids-limit=64",
            "-e", "PYTHONDONTWRITEBYTECODE=1",
            "-e", "PYTHONPATH=/workspace",
            "-v", f"{self.root}:/workspace",
            "-w", "/workspace",
            self.docker_image,
            *args,
        ]

    def run(self, args: list[str], timeout: int | None = None) -> CommandResult:
        if not args or args[0] not in self.COMMAND_ALLOWLIST:
            raise SecurityError(f"command not allowed: {args[:1]}")
        argv = list(args)
        if argv[0] == "python":
            if self.sandbox == "docker":
                if self.sandbox_used != "docker":
                    return CommandResult(
                        125, "",
                        "Docker isolation requested (sandbox='docker') but Docker daemon is unavailable",
                    )
                argv = self._docker_python_argv(argv)
            elif self.sandbox_used == "docker":
                argv = self._docker_python_argv(argv)
            else:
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

    def git_restore(self, commit: str) -> bool:
        """Restore workspace tree to a prior commit while preserving git commit history."""
        if not commit:
            return False
        res1 = self.run(["git", "read-tree", "--reset", "-u", commit])
        res2 = self.run(["git", "clean", "-fd", "-e", "hidden_tests"])
        return res1.returncode == 0 and res2.returncode == 0

    def git_log(self) -> list[str]:
        return self.run(["git", "log", "--pretty=%s"]).stdout.strip().splitlines()
