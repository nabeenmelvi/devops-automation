from __future__ import annotations

from dataclasses import dataclass

from ..parsing import parse_verdict
from ..tools import Workspace
from .base import Agent, format_files


@dataclass
class ReviewResult:
    verdict: str          # APPROVE | REQUEST_CHANGES
    text: str
    parsed: bool          # False if the model ignored the required verdict line


class ReviewerAgent(Agent):
    name = "reviewer"
    system_prompt = (
        "You are the REVIEWER agent, a strict but pragmatic code reviewer.\n"
        "Check the code against the task for: correctness, missed edge cases, bugs, security "
        "problems and readability. Be concise and list concrete issues.\n"
        "Do not request changes for minor style preferences.\n"
        "Your LAST line MUST be exactly `VERDICT: APPROVE` or `VERDICT: REQUEST_CHANGES`."
    )

    def review(self, task: str, plan: str, ws: Workspace) -> ReviewResult:
        text = self.ask(
            f"TASK:\n{task}\n\nPLAN:\n{plan}\n\nCODE TO REVIEW:\n{format_files(ws.source_files())}"
        )
        verdict = parse_verdict(text)
        if verdict is None:
            # Unparseable reviewer output: tests already pass, so approve but flag it in the metrics.
            self.metrics.event("review_parse_failure")
            return ReviewResult("APPROVE", text, parsed=False)
        return ReviewResult(verdict, text, parsed=True)
