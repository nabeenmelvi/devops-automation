"""Turn results.csv into paper-ready tables (Markdown + LaTeX) and an optional chart.
Everything is computed from the CSV, so the paper's numbers always match the real experiments."""
from __future__ import annotations

import csv
import math
import statistics as st
from collections import defaultdict
from pathlib import Path

MODE_LABEL = {
    "baseline": "B1: single prompt",
    "agents": "Full framework",
    "agents_rt": "Framework + traceability",
    "no_heal": "w/o self-healing",
    "no_review": "w/o Reviewer",
    "baseline_devops": "B1: single prompt + DevOps",
    "agents_devops": "Framework + DevOps",
    "agents_risk": "Framework + Risk-Aware DevOps",
}
MODE_ORDER = ["baseline", "agents", "agents_rt", "no_heal", "no_review",
              "baseline_devops", "agents_devops", "agents_risk"]


def _bool(v: str) -> bool:
    return str(v).strip().lower() == "true"


def _opt_int(v: str | None) -> int | None:
    s = str(v or "").strip()
    if not s or s.lower() == "none":
        return None
    return int(float(s))


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson score interval for a proportion (sound for the small n we have)."""
    if n == 0:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, centre - half), min(1.0, centre + half)


def load(csv_path: str) -> list[dict]:
    with open(csv_path, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["hidden_ok"] = _bool(r["hidden_pass"])
        r["own_ok"] = _bool(r["success"])
        r["errored"] = bool(r["error"].strip())
        r["tokens"] = int(float(r["prompt_tokens"] or 0)) + int(float(r["completion_tokens"] or 0))
        r["retries_n"] = int(float(r["retries"] or 0))
        r["time"] = float(r["machine_time_s"] or r["wall_time_s"] or 0)
        r["has_devops"] = str(r.get("devops_ok", "")).strip() != ""
        r["devops_valid_ok"] = _bool(r.get("devops_ok", ""))
        r["dockerfile_valid_ok"] = _bool(r.get("dockerfile_ok", ""))
        r["workflow_valid_ok"] = _bool(r.get("workflow_ok", ""))
        r["sec_before_n"] = _opt_int(r.get("sec_before"))
        r["sec_after_n"] = _opt_int(r.get("sec_after"))
        r["blocked_ok"] = _bool(r.get("blocked_by_risk", ""))
        r["escalated_ok"] = _bool(r.get("escalated", ""))
        rs = str(r.get("risk_score", "")).strip()
        r["risk_n"] = float(rs) if rs and rs.lower() != "none" else None
    return rows


def _mean_std(xs: list[float]) -> tuple[float, float]:
    return (st.mean(xs), st.stdev(xs) if len(xs) > 1 else 0.0) if xs else (0.0, 0.0)


def summarize(rows: list[dict]) -> list[dict]:
    by_mode: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_mode[r["mode"]].append(r)
    out = []
    for mode in [m for m in MODE_ORDER if m in by_mode] + sorted(set(by_mode) - set(MODE_ORDER)):
        rs = by_mode[mode]
        n = len(rs)
        k = sum(r["hidden_ok"] for r in rs)
        lo, hi = wilson(k, n)
        tok_m, tok_s = _mean_std([r["tokens"] for r in rs])
        t_m, t_s = _mean_std([r["time"] for r in rs])
        dev_rs = [r for r in rs if r["has_devops"]]
        sec_b = [r["sec_before_n"] for r in rs if r["sec_before_n"] is not None]
        sec_a = [r["sec_after_n"] for r in rs if r["sec_after_n"] is not None]
        risk_vals = [r["risk_n"] for r in rs if r["risk_n"] is not None]
        out.append({
            "mode": mode, "label": MODE_LABEL.get(mode, mode), "n": n,
            "hidden_rate": k / n, "ci_lo": lo, "ci_hi": hi,
            "own_rate": sum(r["own_ok"] for r in rs) / n,
            # tests written by the system passed, yet held-out tests fail = false confidence
            "false_conf": sum(r["own_ok"] and not r["hidden_ok"] for r in rs) / n,
            # system's own tests failed although the code was actually correct (bad tests)
            "false_alarm": sum((not r["own_ok"]) and r["hidden_ok"] for r in rs) / n,
            "retries": st.mean(r["retries_n"] for r in rs),
            "tokens_m": tok_m, "tokens_s": tok_s, "time_m": t_m, "time_s": t_s,
            "errors": sum(r["errored"] for r in rs),
            "has_devops": bool(dev_rs),
            "devops_exec_n": len(dev_rs),
            "devops_rate": (sum(r["devops_valid_ok"] for r in dev_rs) / len(dev_rs)) if dev_rs else 0.0,
            "dockerfile_rate": (sum(r["dockerfile_valid_ok"] for r in dev_rs) / len(dev_rs)) if dev_rs else 0.0,
            "workflow_rate": (sum(r["workflow_valid_ok"] for r in dev_rs) / len(dev_rs)) if dev_rs else 0.0,
            "sec_before": sum(sec_b) if sec_b else 0,
            "sec_after": sum(sec_a) if sec_a else 0,
            "has_risk": bool(risk_vals),
            "risk_mean": st.mean(risk_vals) if risk_vals else 0.0,
            "escalated_n": sum(r["escalated_ok"] for r in rs),
            "blocked_n": sum(r["blocked_ok"] for r in rs),
        })
    return out


def per_task(rows: list[dict]) -> tuple[list[str], list[str], dict]:
    tasks = sorted({r["task_id"] for r in rows})
    modes = [m for m in MODE_ORDER if any(r["mode"] == m for r in rows)]
    table: dict = {}
    for t in tasks:
        for m in modes:
            rs = [r for r in rows if r["task_id"] == t and r["mode"] == m]
            table[(t, m)] = (sum(r["hidden_ok"] for r in rs), len(rs))
    return tasks, modes, table


def _pct(x: float) -> str:
    return f"{100 * x:.1f}"


def to_markdown(summary: list[dict], tasks, modes, table) -> str:
    lines = ["## Table 1. Overall results (held-out tests)\n",
             "| Configuration | Runs | Hidden pass rate % [95% CI] | Own-test pass % | False confidence % | False alarm % | Self-heal rounds | Tokens (mean ± sd) | Time s (mean ± sd) |",
             "|---|---|---|---|---|---|---|---|---|"]
    for s in summary:
        lines.append(f"| {s['label']} | {s['n']} | {_pct(s['hidden_rate'])} [{_pct(s['ci_lo'])}, {_pct(s['ci_hi'])}] | "
                     f"{_pct(s['own_rate'])} | {_pct(s['false_conf'])} | {_pct(s['false_alarm'])} | {s['retries']:.2f} | "
                     f"{s['tokens_m']:.0f} ± {s['tokens_s']:.0f} | {s['time_m']:.0f} ± {s['time_s']:.0f} |")
    lines += ["", "## Table 2. Hidden-test passes per task (passed/runs)\n",
              "| Task | " + " | ".join(MODE_LABEL.get(m, m) for m in modes) + " |",
              "|---|" + "---|" * len(modes)]
    for t in tasks:
        lines.append(f"| {t} | " + " | ".join(f"{table[(t, m)][0]}/{table[(t, m)][1]}" for m in modes) + " |")
    dev = [s for s in summary if s.get("has_devops")]
    if dev:
        lines += ["", "## Table 3. DevOps & Security results\n",
                  "| Configuration | Runs | DevOps executed | DevOps valid % (of exec) | Dockerfile valid % | Workflow valid % | Security findings (before -> after) |",
                  "|---|---|---|---|---|---|---|"]
        for s in dev:
            lines.append(f"| {s['label']} | {s['n']} | {s['devops_exec_n']}/{s['n']} | {_pct(s['devops_rate'])} | "
                         f"{_pct(s['dockerfile_rate'])} | {_pct(s['workflow_rate'])} | "
                         f"{s['sec_before']} -> {s['sec_after']} |")
    risk_rows = [s for s in summary if s.get("has_risk")]
    if risk_rows:
        lines += ["", "## Table 4. Risk-aware gating summary\n",
                  "| Configuration | Runs | Mean risk score | Escalated | Blocked |",
                  "|---|---|---|---|---|"]
        for s in risk_rows:
            lines.append(f"| {s['label']} | {s['n']} | {s['risk_mean']:.3f} | "
                         f"{s['escalated_n']} | {s['blocked_n']} |")
    return "\n".join(lines) + "\n"


def _tex(s: str) -> str:
    return s.replace("_", r"\_").replace("%", r"\%")


def to_latex(summary: list[dict], tasks, modes, table) -> str:
    t1 = [r"\begin{table}[t]", r"\caption{Overall results on held-out tests.}", r"\label{tab:overall}",
          r"\centering\footnotesize", r"\begin{tabular}{lcccccc}", r"\hline",
          r"Configuration & Runs & Pass rate (\%) [95\% CI] & Own tests (\%) & Heal rounds & Tokens & Time (s) \\", r"\hline"]
    for s in summary:
        t1.append(f"{_tex(s['label'])} & {s['n']} & {_pct(s['hidden_rate'])} [{_pct(s['ci_lo'])}, {_pct(s['ci_hi'])}] & "
                  f"{_pct(s['own_rate'])} & {s['retries']:.2f} & {s['tokens_m']:.0f} & {s['time_m']:.0f} \\\\")
    t1 += [r"\hline", r"\end{tabular}", r"\end{table}", ""]
    t2 = [r"\begin{table}[t]", r"\caption{Held-out test passes per task (passed/runs).}", r"\label{tab:pertask}",
          r"\centering\footnotesize", r"\begin{tabular}{l" + "c" * len(modes) + "}", r"\hline",
          "Task & " + " & ".join(_tex(MODE_LABEL.get(m, m)) for m in modes) + r" \\", r"\hline"]
    for t in tasks:
        t2.append(_tex(t) + " & " + " & ".join(f"{table[(t, m)][0]}/{table[(t, m)][1]}" for m in modes) + r" \\")
    t2 += [r"\hline", r"\end{tabular}", r"\end{table}", ""]
    t3: list[str] = []
    dev = [s for s in summary if s.get("has_devops")]
    if dev:
        t3 = [r"\begin{table}[t]", r"\caption{DevOps artifact validity and Bandit security findings.}",
              r"\label{tab:devops}", r"\centering\footnotesize", r"\begin{tabular}{lcccccc}", r"\hline",
              r"Configuration & Runs & Executed & DevOps (\%) & Dockerfile (\%) & Workflow (\%) & Findings (before $\rightarrow$ after) \\",
              r"\hline"]
        for s in dev:
            t3.append(f"{_tex(s['label'])} & {s['n']} & {s['devops_exec_n']}/{s['n']} & {_pct(s['devops_rate'])} & "
                      f"{_pct(s['dockerfile_rate'])} & {_pct(s['workflow_rate'])} & "
                      f"{s['sec_before']} $\\rightarrow$ {s['sec_after']} \\\\")
        t3 += [r"\hline", r"\end{tabular}", r"\end{table}", ""]
    return "\n".join(t1 + t2 + t3)


def make_chart(summary: list[dict], path: Path) -> str:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return "matplotlib not installed - chart skipped (pip install matplotlib)"
    labels = [s["label"] for s in summary]
    vals = [100 * s["hidden_rate"] for s in summary]
    err = [[100 * (s["hidden_rate"] - s["ci_lo"]) for s in summary],
           [100 * (s["ci_hi"] - s["hidden_rate"]) for s in summary]]
    fig, ax = plt.subplots(figsize=(3.4, 2.4), dpi=300)
    ax.bar(range(len(vals)), vals, yerr=err, capsize=3, color="#4c78a8")
    ax.set_xticks(range(len(vals)))
    ax.set_xticklabels(labels, rotation=20, ha="right", fontsize=7)
    ax.set_ylabel("Hidden-test pass rate (%)", fontsize=8)
    ax.set_ylim(0, 105)
    ax.tick_params(axis="y", labelsize=7)
    fig.tight_layout()
    fig.savefig(path)
    return f"chart saved to {path}"


def build_report(csv_path: str, out_dir: str) -> int:
    if not Path(csv_path).exists():
        print(f"{csv_path} not found. Run `python -m agentops bench` first.")
        return 1
    rows = load(csv_path)
    if not rows:
        print("CSV is empty.")
        return 1
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    summary = summarize(rows)
    tasks, modes, table = per_task(rows)
    md = to_markdown(summary, tasks, modes, table)
    (out / "tables.md").write_text(md, encoding="utf-8")
    (out / "tables.tex").write_text(to_latex(summary, tasks, modes, table), encoding="utf-8")
    note = make_chart(summary, out / "pass_rate.png")
    print(md)
    print(f"Saved: {out / 'tables.md'}, {out / 'tables.tex'}; {note}")
    errs = sum(s["errors"] for s in summary)
    if errs:
        print(f"NOTE: {errs} run(s) ended with an error (counted as failures). Check the 'error' column.")
    return 0
