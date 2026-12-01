"""LLM clients. OllamaClient talks to a local Ollama server (no paid API, no cloud)."""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Callable


@dataclass
class LLMResponse:
    text: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    latency_s: float = 0.0
    truncated: bool = False   # True if the model hit the output-token cap


class LLMClient:
    def chat(self, system: str, user: str, temperature: float = 0.2) -> LLMResponse:
        raise NotImplementedError


class OllamaClient(LLMClient):
    def __init__(self, model: str, host: str, timeout: int = 420, num_ctx: int = 8192,
                 num_predict: int = 3072):
        self.model = model
        self.host = host.rstrip("/")
        self.timeout = timeout
        self.num_ctx = num_ctx
        self.num_predict = num_predict   # hard cap on generated tokens: stops runaway generation

    def chat(self, system: str, user: str, temperature: float = 0.2) -> LLMResponse:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "stream": False,
            "options": {"temperature": temperature, "num_ctx": self.num_ctx,
                        "num_predict": self.num_predict},
        }
        req = urllib.request.Request(
            f"{self.host}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        t0 = time.time()
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.load(resp)
        except urllib.error.URLError as exc:
            raise RuntimeError(
                f"Cannot reach Ollama at {self.host}. Is it running? (`ollama serve`)"
            ) from exc
        except TimeoutError as exc:
            raise RuntimeError(f"LLM call timed out after {self.timeout}s") from exc
        return LLMResponse(
            text=data["message"]["content"],
            prompt_tokens=data.get("prompt_eval_count", 0),
            completion_tokens=data.get("eval_count", 0),
            latency_s=time.time() - t0,
            truncated=data.get("done_reason") == "length",
        )

    def check(self) -> tuple[bool, str]:
        """Verify the server is up and the model has been pulled."""
        try:
            with urllib.request.urlopen(f"{self.host}/api/tags", timeout=10) as resp:
                names = [m["name"] for m in json.load(resp).get("models", [])]
        except Exception as exc:  # noqa: BLE001
            return False, f"Ollama not reachable at {self.host}: {exc}"
        wanted = self.model if ":" in self.model else self.model + ":latest"
        if wanted not in names:
            return False, f"Model '{self.model}' not found. Run: ollama pull {self.model}"
        return True, f"Ollama OK, model '{self.model}' available."


class MockLLM(LLMClient):
    """Deterministic stand-in used by the unit tests (handler(system, user) -> text)."""

    def __init__(self, handler: Callable[[str, str], str]):
        self.handler = handler
        self.calls = 0

    def chat(self, system: str, user: str, temperature: float = 0.2) -> LLMResponse:
        self.calls += 1
        text = self.handler(system, user)
        return LLMResponse(text=text, prompt_tokens=len(user) // 4, completion_tokens=len(text) // 4)
