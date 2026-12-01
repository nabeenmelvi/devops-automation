"""Robust parsing of LLM output. Small local models are unreliable at JSON, so we use
fenced code blocks with a '### FILE:' header instead."""
from __future__ import annotations

import re

_FILE_RE = re.compile(
    r"###\s*FILE:\s*(?P<path>[^\n]+?)\s*\n\s*```[\w+-]*[ \t]*\n(?P<code>.*?)\n?```",
    re.DOTALL,
)


def parse_files(text: str) -> dict[str, str]:
    files: dict[str, str] = {}
    for m in _FILE_RE.finditer(text):
        path = m.group("path").strip().strip("`*'\" ")
        if path:
            files[path] = m.group("code")
    return files


def _last_match(pattern: str, text: str) -> str | None:
    found = re.findall(pattern, text, re.IGNORECASE)
    return found[-1].upper() if found else None


def parse_verdict(text: str) -> str | None:
    return _last_match(r"VERDICT:\s*(APPROVE|REQUEST_CHANGES)", text)


def parse_diagnosis(text: str) -> str | None:
    return _last_match(r"DIAGNOSIS:\s*(SOURCE|TEST)", text)
