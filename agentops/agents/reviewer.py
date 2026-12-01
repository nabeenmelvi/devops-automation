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

    def review(self, task: str, plan: str, ws: Workspace, max_attempts: int = 2) -> ReviewResult:
        prompt = f"TASK:\n{task}\n\nPLAN:\n{plan}\n\nCODE TO REVIEW:\n{format_files(ws.source_files())}"
        text = ""
        for attempt in range(1, max_attempts + 1):
            text = self.ask(prompt)
            verdict = parse_verdict(text)
            if verdict is not None:
                return ReviewResult(verdict, text, parsed=True)
            self.metrics.event("review_parse_failure", attempt=attempt)
            prompt = (
                f"{prompt}\n\nYour previous review omitted the required final line. "
                "Reply with your review ending with EXACTLY `VERDICT: APPROVE` or "
                "`VERDICT: REQUEST_CHANGES`."
            )
        # Fail-closed: an unparseable review must never silently approve unverified code.
        return ReviewResult("REQUEST_CHANGES", text + "\n[Reviewer output unparseable: fail-closed]",
                            parsed=False)
