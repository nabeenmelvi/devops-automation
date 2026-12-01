from __future__ import annotations

import re
from dataclasses import dataclass

from ..tools import Workspace
from .base import FILE_FORMAT, Agent, format_files


@dataclass
class TestResult:
    __test__ = False  # stop test runners from collecting this class
    passed: bool
    n_passed: int
    n_failed: int
    n_errors: int
    output: str


def parse_pytest_summary(returncode: int, output: str) -> TestResult:
    def count(word: str) -> int:
        m = re.search(rf"(\d+) {word}", output)
        return int(m.group(1)) if m else 0

    n_passed, n_failed, n_errors = count("passed"), count("failed"), count("errors?")
    return TestResult(returncode == 0 and n_passed > 0, n_passed, n_failed, n_errors, output)


class TesterAgent(Agent):
    name = "tester"
    system_prompt = (
        "You are the TESTER agent, a QA engineer.\n"
        "Write pytest tests in files named tests/test_*.py, importing modules by name from the "
        "project root (e.g. `from calculator import add`).\n"
        "Tests must be deterministic: no network, no randomness, no sleeping.\n"
        "Cover normal cases, edge cases and invalid input.\n"
        "Test ONLY behaviour stated in the task/plan - do not invent requirements."
    )

    def write_tests(self, task: str, plan: str, ws: Workspace) -> list[str]:
        # Tests are written from the spec ONLY (not from the code), so they do not just mirror bugs.
        files = self.ask_files(f"TASK:\n{task}\n\nPLAN:\n{plan}\n\n{FILE_FORMAT}")
        return self._apply(ws, files)

    def fix_tests(self, task: str, plan: str, ws: Workspace, log: str) -> list[str]:
        prompt = (
            f"TASK:\n{task}\n\nPLAN:\n{plan}\n\n"
            f"SOURCE UNDER TEST (read-only):\n{format_files(ws.source_files())}\n\n"
            f"CURRENT TESTS:\n{format_files(ws.test_files())}\n\n"
            f"FAILURE LOG:\n{log}\n\n"
            "The tests are faulty (wrong expectation, bad import, or behaviour not in the task). "
            "Return corrected COMPLETE test files.\n" + FILE_FORMAT
        )
        return self._apply(ws, self.ask_files(prompt))

    def run_tests(self, ws: Workspace) -> TestResult:
        res = ws.run(["python", "-m", "pytest", "-q", "--tb=short"])
        return parse_pytest_summary(res.returncode, res.output)

    def _apply(self, ws: Workspace, files: dict[str, str]) -> list[str]:
        # Guardrail: the Tester may only write under tests/.
        written, blocked = ws.write_files(files, allowed_prefixes=("tests/",))
        if blocked:
            self.metrics.event("blocked_write", agent=self.name, paths=blocked)
        return written
