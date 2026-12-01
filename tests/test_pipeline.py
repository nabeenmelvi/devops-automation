"""End-to-end pipeline tests with a scripted MockLLM (no Ollama needed)."""
import tempfile
import unittest

from agentops.config import Config
from agentops.llm import MockLLM
from agentops.orchestrator import Orchestrator

BUGGY = "### FILE: calc.py\n```python\ndef add(a, b):\n    return a - b\n```"
FIXED = "### FILE: calc.py\n```python\ndef add(a, b):\n    return a + b\n```"
TESTS = ("### FILE: tests/test_calc.py\n```python\nfrom calc import add\n\n"
         "def test_add():\n    assert add(2, 3) == 5\n```")
WEAK = ("### FILE: tests/test_calc.py\n```python\ndef test_add():\n    assert True\n```")


def make_handler(fix_always_fails=False, tamper_tests=False, reviewer="APPROVE", diagnosis="SOURCE"):
    def handler(system: str, user: str) -> str:
        if "PLANNER" in system:
            return "calc.py with add(a, b) returning the sum"
        if "CODER" in system:
            if "FAILURE LOG" in user and not fix_always_fails:
                return FIXED + ("\n" + WEAK if tamper_tests else "")
            return BUGGY
        if "TESTER" in system:
            return TESTS
        if "TRIAGE" in system:
            return f"reason\nDIAGNOSIS: {diagnosis}"
        if "REVIEWER" in system:
            return f"review text\nVERDICT: {reviewer}"
        raise AssertionError("unknown agent")
    return handler


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.cfg = Config(model="mock", workspace_root=f"{self._tmp.name}/ws",
                          runs_dir=f"{self._tmp.name}/runs", max_retries=2)

    def tearDown(self):
        self._tmp.cleanup()

    def run_pipeline(self, handler, approve=True):
        orch = Orchestrator(self.cfg, llm=MockLLM(handler), approval_fn=lambda s: approve, verbose=False)
        return orch.run("Write add(a, b)")

    def test_self_healing_fixes_bug(self):
        m = self.run_pipeline(make_handler())
        self.assertTrue(m.success, m.error)
        self.assertEqual(m.retries, 1)
        self.assertEqual(m.iterations, 2)
        self.assertEqual(m.review_verdict, "APPROVE")
        self.assertTrue(m.human_approved)
        self.assertGreater(m.prompt_tokens, 0)
        self.assertIn("triage", [e["kind"] for e in m.events])

    def test_gives_up_after_max_retries(self):
        m = self.run_pipeline(make_handler(fix_always_fails=True))
        self.assertFalse(m.success)
        self.assertEqual(m.retries, self.cfg.max_retries)
        self.assertEqual(m.iterations, self.cfg.max_retries + 1)

    def test_coder_cannot_tamper_with_tests(self):
        m = self.run_pipeline(make_handler(tamper_tests=True))
        self.assertTrue(m.success, m.error)
        blocked = [e for e in m.events if e["kind"] == "blocked_write"]
        self.assertTrue(blocked and "tests/test_calc.py" in blocked[0]["paths"])

    def test_human_rejection_means_not_success(self):
        m = self.run_pipeline(make_handler(), approve=False)
        self.assertFalse(m.success)
        self.assertFalse(m.human_approved)
        self.assertEqual(m.human_interventions, 1)

    def test_reviewer_rejection_triggers_fix(self):
        calls = {"n": 0}
        base = make_handler()

        def handler(system, user):
            if "REVIEWER" in system:
                calls["n"] += 1
                return "needs work\nVERDICT: " + ("REQUEST_CHANGES" if calls["n"] == 1 else "APPROVE")
            if "CODER" in system and "REVIEW COMMENTS" in user:
                return FIXED
            return base(system, user)

        m = self.run_pipeline(handler)
        self.assertTrue(m.success, m.error)
        self.assertGreaterEqual(m.retries, 2)   # one test fix + one review fix

    def test_metrics_file_written(self):
        from pathlib import Path
        self.run_pipeline(make_handler())
        self.assertEqual(len(list(Path(self.cfg.runs_dir).glob("multi_agent-*.json"))), 1)


if __name__ == "__main__":
    unittest.main()


class GitAndTimingTests(unittest.TestCase):
    def test_git_failure_is_reported(self):
        from agentops.tools import Workspace
        with tempfile.TemporaryDirectory() as tmp:
            ws = Workspace.create(tmp)
            self.assertEqual(ws.git_error, "")
            (ws.root / ".git").rename(ws.root / "gone")        # simulate broken git
            self.assertEqual(ws.git_commit("x"), "")
            self.assertTrue(ws.git_error)

    def test_human_wait_excluded_from_machine_time(self):
        import time
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Config(model="mock", workspace_root=f"{tmp}/ws", runs_dir=f"{tmp}/runs", max_retries=2)

            def slow_human(summary):
                time.sleep(1.5)
                return True

            m = Orchestrator(cfg, llm=MockLLM(make_handler()), approval_fn=slow_human, verbose=False).run("t")
            self.assertGreaterEqual(m.human_wait_s, 1.5)
            self.assertLess(m.machine_time_s, m.wall_time_s - 1.4)
            self.assertTrue(m.git_ok)


class FindGitTests(unittest.TestCase):
    def test_env_override_and_missing(self):
        import os
        from unittest import mock
        from agentops import tools
        with tempfile.TemporaryDirectory() as tmp:
            fake = os.path.join(tmp, "git-fake.exe")
            open(fake, "w").close()
            with mock.patch.dict(os.environ, {"AGENTOPS_GIT": fake}):
                self.assertEqual(tools.find_git(), fake)
            with mock.patch.dict(os.environ, {"AGENTOPS_GIT": ""}), \
                 mock.patch("agentops.tools.shutil.which", return_value=None), \
                 mock.patch.object(tools, "_WINDOWS_GIT_PATHS", ()):
                self.assertIsNone(tools.find_git())
                ws = tools.Workspace(tmp)
                res = ws.run(["git", "--version"])
                self.assertEqual(res.returncode, 127)
                self.assertIn("AGENTOPS_GIT", res.stderr)

    def test_real_git_works_when_available(self):
        from agentops.tools import Workspace, find_git
        if find_git() is None:
            self.skipTest("git not installed here")
        with tempfile.TemporaryDirectory() as tmp:
            ws = Workspace.create(tmp)
            self.assertEqual(ws.git_error, "")
            self.assertTrue(ws.git_commit("x"))
