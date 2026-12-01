"""Security agent: runs Bandit static analysis on generated Python source files."""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from ..tools import Workspace
from .base import Agent

SEVERITIES = {"MEDIUM", "HIGH"}


@dataclass
class SecurityScan:
    available: bool
    findings: list[dict] = field(default_factory=list)
    total_findings: int = 0
    error: str = ""

    @property
    def n_findings(self) -> int:
        return len(self.findings)

    @property
    def clean(self) -> bool:
        return self.available and not self.findings


def parse_bandit_json(output: str) -> tuple[bool, list[dict]]:
    """Parse Bandit JSON stdout, tolerating leading log lines before the JSON object."""
    start = output.find("{")
    if start == -1:
        return False, []
    try:
        data = json.loads(output[start:])
    except json.JSONDecodeError:
        return False, []
    results = data.get("results")
    if not isinstance(results, list):
        return False, []
    return True, results


def format_findings(findings: list[dict]) -> str:
    if not findings:
        return "(none)"
    lines = []
    for f in findings:
        fname = f.get("filename", "?")
        line = f.get("line_number", "?")
        sev = f.get("issue_severity", "?")
        conf = f.get("issue_confidence", "?")
        tid = f.get("test_id", "")
        text = f.get("issue_text", "").strip()
        lines.append(f"- {fname}:{line} [{sev}/{conf} {tid}] {text}")
    return "\n".join(lines)


class SecurityAgent(Agent):
    name = "security"

    def scan(self, ws: Workspace) -> SecurityScan:
        """Run Bandit on workspace source files (excluding tests/ and hidden_tests/)."""
        res = ws.run([
            "python", "-m", "bandit", "-r", ".", "-f", "json", "-q",
            "-x", "tests,hidden_tests,.git,__pycache__,.pytest_cache",
        ])
        ok, all_results = parse_bandit_json(res.stdout)
        if not ok:
            err = (res.stderr or res.stdout or "bandit output unparseable").strip()[:300]
            return SecurityScan(available=False, error=err)
        med_high = [
            r for r in all_results
            if str(r.get("issue_severity", "")).upper() in SEVERITIES
        ]
        return SecurityScan(
            available=True,
            findings=med_high,
            total_findings=len(all_results),
        )
