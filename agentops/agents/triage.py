from ..parsing import parse_diagnosis
from ..tools import Workspace
from .base import Agent, format_files


class TriageAgent(Agent):
    """Routes a failing test run to the right fixer (Coder vs Tester).
    Without this, a faulty test would send the Coder into a pointless fix loop."""

    name = "triage"
    system_prompt = (
        "You are the TRIAGE agent. Given a failing pytest run, decide where the fault is.\n"
        "SOURCE = the implementation is wrong or incomplete.\n"
        "TEST = the test is wrong (bad import, syntax error, expects behaviour not in the task).\n"
        "Give a one-line reason, then a final line exactly `DIAGNOSIS: SOURCE` or `DIAGNOSIS: TEST`."
    )

    def diagnose(self, task: str, ws: Workspace, log: str) -> str:
        text = self.ask(
            f"TASK:\n{task}\n\nSOURCE:\n{format_files(ws.source_files())}\n\n"
            f"TESTS:\n{format_files(ws.test_files())}\n\nPYTEST OUTPUT:\n{log}"
        )
        diagnosis = parse_diagnosis(text)
        if diagnosis is None:
            self.metrics.event("triage_parse_failure")
            return "SOURCE"
        return diagnosis
