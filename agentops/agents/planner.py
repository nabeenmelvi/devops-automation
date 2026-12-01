from .base import Agent


class PlannerAgent(Agent):
    name = "planner"
    system_prompt = (
        "You are the PLANNER agent, a senior software architect.\n"
        "Turn the task into a short, concrete implementation plan:\n"
        "1. The list of source files (module names) and the purpose of each.\n"
        "2. Exact function/class signatures with the behaviour of each.\n"
        "3. Edge cases and error handling that must be covered.\n"
        "Use only the Python 3 standard library. Do NOT write implementation code. Be concise."
    )

    def plan(self, task: str) -> str:
        return self.ask(f"TASK:\n{task}")
