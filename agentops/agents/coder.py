from ..tools import Workspace
from .base import FILE_FORMAT, Agent, format_files


class CoderAgent(Agent):
    name = "coder"
    system_prompt = (
        "You are the CODER agent, an expert Python developer.\n"
        "Implement exactly what the plan says. Use only the Python standard library.\n"
        "Write clean, typed, documented code. Put source files in the project root.\n"
        "Never write or modify anything under tests/ - tests are owned by someone else."
    )
    # Guardrail: the Coder can never touch tests, so it cannot 'fix' failures by weakening them.
    FORBIDDEN = ("tests/", "conftest.py")

    def generate(self, task: str, plan: str, ws: Workspace) -> list[str]:
        files = self.ask_files(f"TASK:\n{task}\n\nPLAN:\n{plan}\n\n{FILE_FORMAT}")
        return self._apply(ws, files)

    def fix(self, task: str, plan: str, ws: Workspace, feedback: str, label: str) -> list[str]:
        """label is 'FAILURE LOG' (from pytest) or 'REVIEW COMMENTS' (from the Reviewer)."""
        prompt = (
            f"TASK:\n{task}\n\nPLAN:\n{plan}\n\n"
            f"CURRENT SOURCE FILES:\n{format_files(ws.source_files())}\n\n"
            f"TESTS (read-only, do NOT modify):\n{format_files(ws.test_files())}\n\n"
            f"{label}:\n{feedback}\n\n"
            "Fix the source code. Return the COMPLETE corrected version of every source file you change.\n"
            f"{FILE_FORMAT}"
        )
        return self._apply(ws, self.ask_files(prompt))

    def _apply(self, ws: Workspace, files: dict[str, str]) -> list[str]:
        written, blocked = ws.write_files(files, forbidden_prefixes=self.FORBIDDEN)
        if blocked:
            self.metrics.event("blocked_write", agent=self.name, paths=blocked)
        return written
