"""Phase D (DevOps stage) unit tests: validators, SecurityAgent, CICDAgent, pipeline, and reporting."""
import csv
import tempfile
import unittest
from pathlib import Path

from agentops.agents.security import SecurityAgent, parse_bandit_json
from agentops.baselines import run_baseline_devops
from agentops.bench import DEVOPS_FIELDS, FIELDS
from agentops.config import Config
from agentops.devops import (validate_devops, validate_dockerfile, validate_requirements,
                             validate_workflow)
from agentops.llm import MockLLM
from agentops.orchestrator import Orchestrator
from agentops.report import build_report
from agentops.tools import Workspace

GOOD_DOCKERFILE = (
    "FROM python:3.11-slim\n"
    "WORKDIR /app\n"
    "COPY . .\n"
    "RUN pip install --no-cache-dir -r requirements.txt\n"
    'CMD ["python", "-m", "pytest", "-q"]\n'
)
BAD_DOCKERFILE = "FROM python:3.11-slim\nRUN echo hi\n"

GOOD_WORKFLOW = (
    "name: CI\n"
    "on: [push, pull_request]\n"
    "jobs:\n"
    "  test:\n"
    "    runs-on: ubuntu-latest\n"
    "    steps:\n"
    "      - uses: actions/checkout@v4\n"
    "      - run: pip install -r requirements.txt\n"
    "      - run: pytest -q\n"
)
BAD_WORKFLOW = "name: CI\njobs:\n  test:\n    steps:\n      - run: echo hi\n"

SAFE_CODE = (
    "### FILE: calc.py\n```python\n"
    "def add(a: int, b: int) -> int:\n    return a + b\n```"
)
INSECURE_CODE = (
    "### FILE: calc.py\n```python\n"
    "def add(a: int, b: int) -> int:\n"
    '    return int(eval(f"{a} + {b}"))\n```'
)
CALC_TESTS = (
    "### FILE: tests/test_calc.py\n```python\nfrom calc import add\n\n"
    "def test_add():\n    assert add(2, 3) == 5\n```"
)


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_dockerfile_validator(self):
        self.assertTrue(validate_dockerfile(self.root))
        (self.root / "Dockerfile").write_text(GOOD_DOCKERFILE, encoding="utf-8")
        self.assertEqual(validate_dockerfile(self.root), [])
        (self.root / "Dockerfile").write_text("# FROM commented\n" + BAD_DOCKERFILE, encoding="utf-8")
        errs = validate_dockerfile(self.root)
        self.assertEqual(len(errs), 2)

    def test_workflow_validator_handles_unquoted_on(self):
        self.assertTrue(validate_workflow(self.root))
        wf = self.root / ".github" / "workflows" / "ci.yml"
        wf.parent.mkdir(parents=True, exist_ok=True)
        wf.write_text(GOOD_WORKFLOW, encoding="utf-8")
        self.assertEqual(validate_workflow(self.root), [])
        wf.write_text(BAD_WORKFLOW, encoding="utf-8")
        errs = validate_workflow(self.root)
        self.assertTrue(any("on:" in e for e in errs))
        self.assertTrue(any("pytest" in e for e in errs))
        wf.write_text(":::invalid: [yaml", encoding="utf-8")
        self.assertTrue(any("invalid YAML" in e for e in validate_workflow(self.root)))

    def test_requirements_validator(self):
        self.assertTrue(validate_requirements(self.root))
        (self.root / "requirements.txt").write_text("# comment only\n", encoding="utf-8")
        self.assertTrue(validate_requirements(self.root))
        (self.root / "requirements.txt").write_text("pytest>=7.0\n", encoding="utf-8")
        self.assertEqual(validate_requirements(self.root), [])

    def test_parse_bandit_json_with_prefix(self):
        ok, res = parse_bandit_json('[main] INFO running\n{"results": [{"issue_severity": "HIGH"}]}')
        self.assertTrue(ok)
        self.assertEqual(len(res), 1)
        self.assertEqual(parse_bandit_json("not json"), (False, []))


class SecurityAndPipelineTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.cfg = Config(
            model="mock",
            workspace_root=f"{self._tmp.name}/ws",
            runs_dir=f"{self._tmp.name}/runs",
            max_retries=2,
            devops=True,
            docker_build=False,
        )

    def tearDown(self):
        self._tmp.cleanup()

    def test_bandit_scan_detects_high_finding(self):
        ws = Workspace.create(self.cfg.workspace_root)
        ws.write_files({"calc.py": "import subprocess\ncmd = input()\nsubprocess.run(cmd, shell=True)\n"})
        from agentops.metrics import RunMetrics
        scan = SecurityAgent(MockLLM(lambda s, u: ""), RunMetrics()).scan(ws)
        if not scan.available:
            self.skipTest(f"bandit not available: {scan.error}")
        self.assertGreaterEqual(scan.n_findings, 1)

    def test_devops_pipeline_heals_security_and_invalid_cicd(self):
        cicd_calls = {"n": 0}

        def handler(system: str, user: str) -> str:
            if "PLANNER" in system:
                return "calc.py with add(a, b)"
            if "CODER" in system:
                if "SECURITY FINDINGS" in user:
                    return SAFE_CODE
                return INSECURE_CODE
            if "TESTER" in system:
                return CALC_TESTS
            if "REVIEWER" in system:
                return "looks fine\nVERDICT: APPROVE"
            if "CI/CD" in system:
                cicd_calls["n"] += 1
                if cicd_calls["n"] == 1:
                    return (
                        f"### FILE: Dockerfile\n```dockerfile\n{BAD_DOCKERFILE}\n```\n"
                        f"### FILE: .github/workflows/ci.yml\n```yaml\n{BAD_WORKFLOW}\n```\n"
                        "### FILE: requirements.txt\n```text\npytest>=7.0\n```\n"
                        "### FILE: calc.py\n```python\n# should be blocked!\n```"
                    )
                return (
                    f"### FILE: Dockerfile\n```dockerfile\n{GOOD_DOCKERFILE}\n```\n"
                    f"### FILE: .github/workflows/ci.yml\n```yaml\n{GOOD_WORKFLOW}\n```\n"
                    "### FILE: requirements.txt\n```text\npytest>=7.0\n```"
                )
            raise AssertionError(f"unexpected prompt: {system}")

        m = Orchestrator(self.cfg, llm=MockLLM(handler), approval_fn=lambda s: True, verbose=False).run(
            "Create calc.py with add(a, b)"
        )
        self.assertTrue(m.success, m.error)
        self.assertEqual(m.variant, "agents_devops")
        self.assertGreaterEqual(m.sec_findings_before or 0, 1)
        self.assertEqual(m.sec_findings_after, 0)
        self.assertEqual(m.sec_retries, 1)
        self.assertTrue(m.devops_valid)
        self.assertTrue(m.dockerfile_valid)
        self.assertTrue(m.workflow_valid)
        self.assertTrue(m.requirements_valid)
        self.assertEqual(cicd_calls["n"], 2)
        blocked = [e for e in m.events if e["kind"] == "blocked_write" and e["agent"] == "cicd"]
        self.assertTrue(blocked and "calc.py" in blocked[0]["paths"])
        self.assertIn("def add(a: int, b: int)", (Path(m.workspace) / "calc.py").read_text(encoding="utf-8"))

    def test_baseline_devops_measures_without_repair(self):
        def handler(system: str, user: str) -> str:
            return (
                f"{INSECURE_CODE}\n{CALC_TESTS}\n"
                f"### FILE: Dockerfile\n```dockerfile\n{BAD_DOCKERFILE}\n```\n"
                f"### FILE: .github/workflows/ci.yml\n```yaml\n{BAD_WORKFLOW}\n```"
            )

        m = run_baseline_devops(self.cfg, "Create calc.py", llm=MockLLM(handler))
        self.assertEqual(m.mode, "baseline_devops")
        self.assertTrue(m.success)
        self.assertFalse(m.devops_valid)
        self.assertGreaterEqual(m.sec_findings_before or 0, 1)
        self.assertEqual(m.sec_findings_before, m.sec_findings_after)

    def test_report_includes_devops_table(self):
        p = Path(self._tmp.name) / "devops.csv"
        all_fields = FIELDS + DEVOPS_FIELDS
        with p.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=all_fields)
            w.writeheader()
            base = {k: "" for k in all_fields}
            base.update(model="m", iterations=1, retries=0, prompt_tokens=100, completion_tokens=50,
                        llm_latency_s=1, wall_time_s=2, machine_time_s=2, git_ok=True)
            w.writerow({**base, "task_id": "t01", "mode": "baseline_devops", "run": 1,
                        "success": True, "hidden_pass": True, "sec_before": 2, "sec_after": 2,
                        "dockerfile_ok": False, "workflow_ok": True, "devops_ok": False})
            w.writerow({**base, "task_id": "t01", "mode": "agents_devops", "run": 1,
                        "success": True, "hidden_pass": True, "sec_before": 2, "sec_after": 0,
                        "dockerfile_ok": True, "workflow_ok": True, "devops_ok": True})
        out = Path(self._tmp.name) / "rep"
        self.assertEqual(build_report(str(p), str(out)), 0)
        md = (out / "tables.md").read_text(encoding="utf-8")
        tex = (out / "tables.tex").read_text(encoding="utf-8")
        self.assertIn("Table 3. DevOps & Security results", md)
        self.assertIn("2 -> 0", md)
        self.assertIn(r"\label{tab:devops}", tex)


if __name__ == "__main__":
    unittest.main()
