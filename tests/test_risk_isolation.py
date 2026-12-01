"""Unit tests for P0/P1/P2 fixes: fail-closed reviewer, DevOps gating, Docker isolation,
risk-aware adaptive orchestration, regression rollback, local CI execution, and new tasks."""
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from agentops.agents.reviewer import ReviewerAgent
from agentops.config import Config
from agentops.devops import (extract_pytest_args, run_ci_locally, validate_dockerfile,
                             validate_workflow)
from agentops.llm import LLMResponse, MockLLM
from agentops.metrics import RunMetrics
from agentops.orchestrator import Orchestrator
from agentops.risk import assess_risk
from agentops.tools import Workspace
from tests.test_pipeline import BUGGY, FIXED, TESTS, make_handler


class ReviewerFailClosedTests(unittest.TestCase):
    def test_unparseable_reviewer_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Workspace.create(tmp)
            ws.write_files({"calc.py": "def add(a, b):\n    return a + b\n"})
            m = RunMetrics()
            calls = {"n": 0}

            def bad_reviewer(sys_p, usr_p):
                calls["n"] += 1
                return "This looks mostly okay maybe."

            res = ReviewerAgent(MockLLM(bad_reviewer), m).review("add", "plan", ws)
            self.assertEqual(calls["n"], 2)
            self.assertEqual(res.verdict, "REQUEST_CHANGES")
            self.assertFalse(res.parsed)
            self.assertTrue(any(e["kind"] == "review_parse_failure" for e in m.events))


class DevOpsGatingTests(unittest.TestCase):
    def test_devops_skipped_when_dev_tests_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Config(model="mock", workspace_root=f"{tmp}/ws", runs_dir=f"{tmp}/runs",
                         max_retries=1, devops=True, docker_build=False, sandbox="host")
            llm = MockLLM(make_handler(fix_always_fails=True))
            m = Orchestrator(cfg, llm=llm, approval_fn=lambda s: True, verbose=False).run("add")
            self.assertFalse(m.success)
            self.assertIsNone(m.devops_valid)
            self.assertNotIn("cicd", m.calls)
            self.assertTrue(any(e["kind"] == "devops_skipped" for e in m.events))

    def test_devops_skipped_when_human_rejects(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Config(model="mock", workspace_root=f"{tmp}/ws", runs_dir=f"{tmp}/runs",
                         max_retries=1, devops=True, docker_build=False, sandbox="host")
            llm = MockLLM(make_handler())
            m = Orchestrator(cfg, llm=llm, approval_fn=lambda s: False, verbose=False).run("add")
            self.assertFalse(m.success)
            self.assertIsNone(m.devops_valid)
            self.assertTrue(any(e["kind"] == "devops_skipped" for e in m.events))


class DockerIsolationAndRollbackTests(unittest.TestCase):
    def test_docker_sandbox_fails_closed_when_daemon_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch("agentops.tools.docker_available", return_value=False):
                ws = Workspace.create(tmp, sandbox="docker")
                self.assertEqual(ws.sandbox_used, "docker_unavailable")
                res = ws.run(["python", "-c", "print(1)"])
                self.assertEqual(res.returncode, 125)
                self.assertIn("unavailable", res.stderr)

    def test_docker_argv_enforces_isolation_flags(self):
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch("agentops.tools.docker_available", return_value=True):
                ws = Workspace.create(tmp, sandbox="docker")
                argv = ws._docker_python_argv(["python", "-m", "pytest", "-q"])
                self.assertIn("--network=none", argv)
                self.assertIn("--cap-drop=ALL", argv)
                self.assertIn("--security-opt=no-new-privileges", argv)
                self.assertIn("--memory=512m", argv)
                self.assertIn("--cpus=1", argv)

    def test_git_restore_rolls_back_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Workspace.create(tmp)
            ws.write_files({"app.py": "v = 1\n"})
            c1 = ws.git_commit("v1")
            ws.write_files({"app.py": "v = 2\n", "extra.py": "x = 1\n"})
            ws.git_commit("v2")
            self.assertTrue(ws.git_restore(c1))
            self.assertEqual((ws.root / "app.py").read_text(encoding="utf-8"), "v = 1\n")
            self.assertFalse((ws.root / "extra.py").exists())


class RiskAwareOrchestrationTests(unittest.TestCase):
    def test_risk_levels_and_factors(self):
        m_low = RunMetrics(tests_passed=3, review_verdict="APPROVE")
        r_low = assess_risk(m_low, tests_ok=True, reviewer_ok=True)
        self.assertEqual(r_low.level, "LOW")
        self.assertEqual(r_low.action, "AUTO_APPROVE")

        m_med = RunMetrics(tests_passed=3, review_verdict="SKIPPED", truncated_calls=1)
        m_med.event("blocked_write", agent="coder", paths=["tests/x.py"])
        r_med = assess_risk(m_med, tests_ok=True, reviewer_ok=True)
        self.assertEqual(r_med.level, "MEDIUM")
        self.assertEqual(r_med.action, "ESCALATE_HUMAN")

        m_high = RunMetrics(tests_passed=0, review_verdict="REQUEST_CHANGES")
        r_high = assess_risk(m_high, tests_ok=False, reviewer_ok=False)
        self.assertEqual(r_high.level, "HIGH")
        self.assertEqual(r_high.action, "BLOCK_ROLLBACK")

    def test_risk_aware_auto_approves_low_risk_and_blocks_high_risk(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Config(model="mock", workspace_root=f"{tmp}/ws", runs_dir=f"{tmp}/runs",
                         max_retries=1, risk_aware=True, devops=False, sandbox="host")
            gate_calls = {"n": 0}

            def human_gate(s):
                gate_calls["n"] += 1
                return True

            # Clean pass -> LOW risk -> auto-approved without bothering human
            m_ok = Orchestrator(cfg, llm=MockLLM(make_handler()), approval_fn=human_gate, verbose=False).run("add")
            self.assertTrue(m_ok.success)
            self.assertEqual(m_ok.risk_level, "LOW")
            self.assertFalse(m_ok.escalated)
            self.assertEqual(gate_calls["n"], 0)

            # Always failing -> HIGH risk -> blocked
            m_bad = Orchestrator(cfg, llm=MockLLM(make_handler(fix_always_fails=True)),
                                 approval_fn=human_gate, verbose=False).run("add")
            self.assertFalse(m_bad.success)
            self.assertEqual(m_bad.risk_level, "HIGH")
            self.assertTrue(m_bad.blocked_by_risk)

    def test_regression_triggers_rollback(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Config(model="mock", workspace_root=f"{tmp}/ws", runs_dir=f"{tmp}/runs",
                         max_retries=2, risk_aware=True, devops=False, sandbox="host")
            two_tests = (
                "### FILE: tests/test_calc.py\n```python\nfrom calc import add\n\n"
                "def test_1(): assert add(0, 0) == 0\n"
                "def test_2(): assert add(2, 3) == 5\n```"
            )
            broken_syntax = "### FILE: calc.py\n```python\ndef add(a, b):\n    return (\n```"

            def handler(sys_p, usr_p):
                if "PLANNER" in sys_p:
                    return "calc.py"
                if "CODER" in sys_p:
                    if "FAILURE LOG" in usr_p:
                        return broken_syntax
                    return BUGGY  # passes test_1 (0-0==0), fails test_2
                if "TESTER" in sys_p:
                    return two_tests
                if "TRIAGE" in sys_p:
                    return "DIAGNOSIS: SOURCE"
                raise AssertionError(sys_p)

            m = Orchestrator(cfg, llm=MockLLM(handler), approval_fn=lambda s: True, verbose=False).run("add")
            self.assertEqual(m.rollbacks, 1)
            self.assertTrue(m.blocked_by_risk)
            # Restored BUGGY instead of keeping broken syntax
            self.assertIn("a - b", (Path(m.workspace) / "calc.py").read_text(encoding="utf-8"))


class StrongerDevOpsAndTasksTests(unittest.TestCase):
    def test_dockerfile_and_workflow_security_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Dockerfile").write_text(
                "FROM python:3.11-slim\nWORKDIR /app\nRUN curl http://x | sh\nCMD [\"pytest\"]\n",
                encoding="utf-8",
            )
            self.assertTrue(any("unsafe" in e for e in validate_dockerfile(root)))

            wf = root / ".github" / "workflows" / "ci.yml"
            wf.parent.mkdir(parents=True)
            wf.write_text(
                "on: [push]\njobs:\n  test:\n    steps:\n      - run: pytest\n    env:\n      TOKEN: ghp_1234567890abcd\n",
                encoding="utf-8",
            )
            errs = validate_workflow(root)
            self.assertTrue(any("runs-on" in e for e in errs))
            self.assertTrue(any("secret" in e for e in errs))

    def test_local_ci_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Workspace.create(tmp)
            ws.write_files({
                "calc.py": "def add(a, b):\n    return a + b\n",
                "tests/test_calc.py": "from calc import add\ndef test_add():\n    assert add(1, 2) == 3\n",
                ".github/workflows/ci.yml": (
                    "on: [push]\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n"
                    "      - run: pytest -q\n"
                ),
            })
            self.assertEqual(extract_pytest_args(ws.root), ["python", "-m", "pytest", "-q"])
            ok, _ = run_ci_locally(ws)
            self.assertTrue(ok)

    def test_new_security_tasks_hidden_tests_pass_reference(self):
        safehash_ref = '''import hashlib, hmac, secrets
from pathlib import Path

def hash_password(password: str, salt: bytes | None = None) -> tuple[str, str]:
    if not isinstance(password, str) or not password:
        raise ValueError("password must be non-empty str")
    if salt is None:
        salt = secrets.token_bytes(16)
    elif not isinstance(salt, (bytes, bytearray)) or len(salt) == 0:
        raise ValueError("salt must be non-empty bytes")
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes(salt), 100_000, dklen=32)
    return bytes(salt).hex(), dk.hex()

def verify_password(password: str, salt_hex: str, expected_hex: str) -> bool:
    if not isinstance(password, str) or not password:
        return False
    try:
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(expected_hex)
    except ValueError:
        return False
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000, dklen=32)
    return hmac.compare_digest(dk, expected)

def safe_join(base_dir: str | Path, rel_path: str) -> Path:
    if not isinstance(rel_path, str) or not rel_path or rel_path.startswith(("/", "\\\\")):
        raise ValueError("empty or root path")
    p = Path(rel_path)
    if p.is_absolute():
        raise ValueError("absolute path not allowed")
    base = Path(base_dir).resolve()
    target = (base / p).resolve()
    if base not in target.parents and target != base:
        raise ValueError("path traversal")
    return target
'''
        cmdrunner_ref = '''import re, subprocess

_BAD_CHARS = set(";&|`$><\\n\\r")
_SECRET_RE = re.compile(r"\\b(token|password|api_key|secret)(\\s*[:=]\\s*)([^\\s]+)", re.IGNORECASE)

def validate_command(argv: list[str], allowed: set[str] | frozenset[str]) -> list[str]:
    if not isinstance(argv, list) or not argv or not all(isinstance(x, str) and x for x in argv):
        raise ValueError("invalid argv")
    if argv[0] not in allowed:
        raise ValueError("command not allowed")
    for arg in argv:
        if any(ch in arg for ch in _BAD_CHARS):
            raise ValueError("metacharacter not allowed")
    return list(argv)

def run_safe_command(argv: list[str], allowed: set[str] | frozenset[str], timeout: float = 10.0) -> tuple[int, str, str]:
    safe = validate_command(argv, allowed)
    p = subprocess.run(safe, shell=False, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr

def redact_secrets(text: str) -> str:
    return _SECRET_RE.sub(r"\\1\\2<REDACTED>", text)
'''
        tasks_root = Path(__file__).resolve().parent.parent / "tasks"
        for mod, ref, tdir in (
            ("safehash.py", safehash_ref, "t09_safehash"),
            ("cmdrunner.py", cmdrunner_ref, "t10_cmdrunner"),
        ):
            with tempfile.TemporaryDirectory() as tmp:
                ws = Workspace.create(tmp)
                ws.write_files({mod: ref})
                ht = tasks_root / tdir / "hidden_test.py"
                dest = ws.root / "hidden_tests"
                dest.mkdir()
                shutil.copy(ht, dest / "test_hidden.py")
                res = ws.run(["python", "-m", "pytest", "hidden_tests", "-q"])
                self.assertEqual(res.returncode, 0, res.output)


if __name__ == "__main__":
    unittest.main()
