from __future__ import annotations

from ..llm import LLMClient
from ..metrics import RunMetrics
from ..parsing import parse_files

FILE_FORMAT = """Output every file in EXACTLY this format (no diffs, no snippets, COMPLETE files only):

### FILE: relative/path.py
```python
<complete file content>
```
"""


def format_files(files: dict[str, str]) -> str:
    return "\n\n".join(f"### FILE: {p}\n```python\n{c.rstrip()}\n```" for p, c in files.items()) or "(none)"


class Agent:
    """Base class: one system prompt + one LLM. Each agent = one role in the pipeline."""

    name = "agent"
    system_prompt = ""

    def __init__(self, llm: LLMClient, metrics: RunMetrics, temperature: float = 0.2):
        self.llm = llm
        self.metrics = metrics
        self.temperature = temperature

    def ask(self, user_prompt: str) -> str:
        resp = self.llm.chat(self.system_prompt, user_prompt, self.temperature)
        self.metrics.record_call(self.name, resp)
        return resp.text

    def ask_files(self, user_prompt: str, max_attempts: int = 2) -> dict[str, str]:
        """Ask for files; if the model ignores the format, re-ask once with a reminder."""
        prompt = user_prompt
        for attempt in range(1, max_attempts + 1):
            files = parse_files(self.ask(prompt))
            if files:
                return files
            self.metrics.event("format_failure", agent=self.name, attempt=attempt)
            prompt = (user_prompt + "\n\nYour previous answer did not follow the required "
                      "'### FILE:' format. Answer again using exactly that format.")
        return {}
