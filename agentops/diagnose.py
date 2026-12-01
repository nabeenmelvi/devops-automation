"""Failure analysis over already-saved runs (no LLM calls needed).

For every run in runs/*.json it re-runs the task's hidden tests inside the saved workspace and records
  * WHICH hidden tests fail, and (when pytest shows it) the exact input / assertion that failed
  * the fraction of hidden test functions passed (a finer measure than all-or-nothing pass/fail)
This answers: is a task failing because of the model or because the hidden tests are unfair, and
what are the typical failure modes?
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from .tools import Workspace

_FAILED_RE = re.compile(r"^FAILED\s+\S*?::(\w+)", re.MULTILINE)
_ERROR_RE = re.compile(r"^ERROR\s+\S+(?:\s+-\s+(.*))?$", re.MULTILINE)
_BLOCK_RE = re.compile(r"^_{3,}\s+(\w+)\s+_{3,}\s*$", re.MULTILINE)
_LOCAL_RE = re.compile(r"^\s*(bad|args)\s+=\s+(.+)$", re.MULTILINE)
_PASSED_RE = re.compile(r"(\d+) passed")
_MODULE_RE = re.compile(r"module `(\w+)\.py`")
VARIANT_ORDER = ["baseline", "agents", "agents_rt", "no_heal", "no_review",
                 "baseline_devops", "agents_devops", "agents_risk"]


def parse_pytest_failures(output: str) -> tuple[list[str], list[str]]:
    """Return (names of failed tests, collection/import error messages)."""
    failed = _FAILED_RE.findall(output)
    errors = [(m or "collection error").strip()[:80] for m in _ERROR_RE.findall(output)]
    return failed, errors


def parse_failure_details(output: str) -> dict[str, str]:
    """Map failed test name -> short detail (first 'E' line plus the failing input if pytest shows it)."""
    details: dict[str, str] = {}
    parts = _BLOCK_RE.split(output)            # [pre, name1, body1, name2, body2, ...]
    for i in range(1, len(parts) - 1, 2):
        name, body = parts[i], parts[i + 1]
        e_lines = [ln[1:].strip() for ln in body.splitlines() if ln.startswith("E ")]
        text = (e_lines[0] if e_lines else "")[:90]
        loc = _LOCAL_RE.search(body)
        if loc:
            text += f" [{loc.group(1)}={loc.group(2).strip()[:40]}]"
        details[name] = text.strip()
    return details


def _task_index(tasks_dir: Path) -> dict[str, tuple[str, Path, str]]:
    idx = {}
    for d in sorted(tasks_dir.iterdir()):
        if (d / "task.md").exists() and (d / "hidden_test.py").exists():
            text = (d / "task.md").read_text(encoding="utf-8").strip()
            m = _MODULE_RE.search(text)
            idx[text] = (d.name, d / "hidden_test.py", m.group(1) if m else "")
    return idx


def _variant(m: dict) -> str:
    if m.get("variant"):
        return m["variant"]
    if m["mode"].startswith("baseline"):
        return "baseline"
    if any(e.get("kind") == "traceability" for e in m.get("events", [])):
        return "agents_rt"
    return "no_review" if m.get("review_verdict") == "SKIPPED" else "agents"


def diagnose(runs_dir: str, tasks_dir: str, out_path: str, model: str | None = None) -> int:
    runs = sorted(Path(runs_dir).glob("*.json"))
    if not runs:
        print(f"No run files in {runs_dir}/")
        return 1
    index = _task_index(Path(tasks_dir))
    by_cell: dict[tuple[str, str], list[dict]] = defaultdict(list)

    for rf in runs:
        m = json.loads(rf.read_text(encoding="utf-8"))
        if model and m.get("model") != model:
            continue
        info = index.get(m.get("task", "").strip())
        if info is None:
            continue                                   # not one of the benchmark tasks (e.g. a demo run)
        task_id, hidden, module = info
        hidden_text = hidden.read_text(encoding="utf-8")
        total = max(1, len(re.findall(r"^def test_", hidden_text, re.MULTILINE)))
        ws_path = Path(m.get("workspace", ""))
        rec = {"run": m["run_id"], "error": m.get("error", ""), "truncated": m.get("truncated_calls", 0),
               "failed": [], "errors": [], "details": {}, "passed": False, "missing_module": False,
               "no_workspace": False, "n_passed": 0, "total": total}
        if not ws_path.exists():
            rec["no_workspace"] = True
        else:
            ws = Workspace(ws_path)
            rec["missing_module"] = bool(module) and not (ws_path / f"{module}.py").exists()
            dest = ws_path / "hidden_tests"
            dest.mkdir(exist_ok=True)
            (dest / "test_hidden.py").write_text(hidden_text, encoding="utf-8")
            res = ws.run(["python", "-m", "pytest", "hidden_tests", "-q", "-rfE", "--tb=short", "-l"])
            out = res.stdout + "\n" + res.stderr
            rec["passed"] = res.returncode == 0
            rec["failed"], rec["errors"] = parse_pytest_failures(out)
            rec["details"] = parse_failure_details(out)
            hit = _PASSED_RE.search(out)
            rec["n_passed"] = min(total, int(hit.group(1))) if hit else 0
        by_cell[(task_id, _variant(m))].append(rec)

    variants = [v for v in VARIANT_ORDER if any(k[1] == v for k in by_cell)]
    tasks = sorted({k[0] for k in by_cell})
    header = "# Failure diagnosis (hidden tests re-run on saved workspaces" + (f", model={model}" if model else "") + ")\n"
    lines = [header]

    # ---- finer-grained score: fraction of hidden test functions passed ----
    lines += ["## Test-level score: mean fraction of hidden tests passed\n",
              "| Task | " + " | ".join(variants) + " |", "|---|" + "---|" * len(variants)]
    overall: dict[str, list[float]] = defaultdict(list)
    for t in tasks:
        cells = []
        for v in variants:
            recs = by_cell.get((t, v), [])
            fr = [r["n_passed"] / r["total"] for r in recs]
            overall[v] += fr
            cells.append(f"{100 * sum(fr) / len(fr):.0f}% (n={len(fr)})" if fr else "-")
        lines.append(f"| {t} | " + " | ".join(cells) + " |")
    lines.append("| **overall** | " + " | ".join(
        f"**{100 * sum(overall[v]) / len(overall[v]):.1f}%**" if overall[v] else "-" for v in variants) + " |")
    lines.append("")

    for task_id in tasks:
        lines.append(f"## {task_id}\n")
        for v in variants:
            recs = by_cell.get((task_id, v), [])
            if not recs:
                continue
            lines.append(f"**{v}**: {sum(r['passed'] for r in recs)}/{len(recs)} runs pass all hidden tests")
            causes: Counter = Counter()
            for r in recs:
                if r["passed"]:
                    continue
                if r["no_workspace"]:
                    causes["workspace folder missing"] += 1
                elif r["error"]:
                    causes[f"run error: {r['error'][:60]}"] += 1
                if r["missing_module"]:
                    causes["expected module file was never created (wrong file name?)"] += 1
                for e in r["errors"]:
                    causes[f"collection error: {e}"] += 1
                for name in r["failed"]:
                    d = r["details"].get(name, "")
                    causes[f"failed test: {name}" + (f"  -> {d}" if d else "")] += 1
            for cause, n in causes.most_common(12):
                lines.append(f"- {cause}  (x{n})")
            trunc = sum(1 for r in recs if r["truncated"])
            if trunc:
                lines.append(f"- runs with output cut off by the token cap: {trunc}")
            lines.append("")

    text = "\n".join(lines)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    with out.with_suffix(".csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["task_id", "variant", "run_id", "tests_passed", "tests_total", "all_pass"])
        for (t, v), recs in sorted(by_cell.items()):
            for r in recs:
                w.writerow([t, v, r["run"], r["n_passed"], r["total"], r["passed"]])
    print(text)
    print(f"Saved to {out} and {out.with_suffix('.csv')}")
    return 0
