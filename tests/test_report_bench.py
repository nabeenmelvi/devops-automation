import csv
import tempfile
import unittest
from pathlib import Path

from agentops.bench import FIELDS, _done
from agentops.config import Config
from agentops.llm import MockLLM
from agentops.orchestrator import Orchestrator
from agentops.report import load, summarize, wilson, per_task, to_latex, to_markdown, build_report
from tests.test_pipeline import make_handler


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            base = dict(task_id="t01", mode="agents", run=1, model="m", success=True, hidden_pass=True,
                        iterations=1, retries=0, prompt_tokens=100, completion_tokens=50,
                        llm_latency_s=1, wall_time_s=2, machine_time_s=2, git_ok=True, error="")
            base.update(r)
            w.writerow(base)


class ReportTests(unittest.TestCase):
    def test_wilson_bounds(self):
        lo, hi = wilson(0, 0)
        self.assertEqual((lo, hi), (0.0, 0.0))
        lo, hi = wilson(8, 10)
        self.assertTrue(0.4 < lo < 0.8 < hi <= 1.0)
        lo, hi = wilson(10, 10)
        self.assertEqual(hi, 1.0)

    def test_summary_and_false_confidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "r.csv"
            write_csv(p, [
                dict(mode="baseline", run=1, success=True, hidden_pass=False),   # false confidence
                dict(mode="baseline", run=2, success=True, hidden_pass=True),
                dict(mode="agents", run=1), dict(mode="agents", run=2),
                dict(mode="agents", run=3, success=False, hidden_pass="", error="Boom"),
            ])
            s = {x["mode"]: x for x in summarize(load(str(p)))}
            self.assertAlmostEqual(s["baseline"]["hidden_rate"], 0.5)
            self.assertAlmostEqual(s["baseline"]["false_conf"], 0.5)
            self.assertAlmostEqual(s["agents"]["hidden_rate"], 2 / 3)
            self.assertEqual(s["agents"]["errors"], 1)

    def test_build_report_writes_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "r.csv"
            write_csv(p, [dict(mode="baseline"), dict(mode="agents"), dict(mode="no_heal")])
            self.assertEqual(build_report(str(p), f"{tmp}/rep"), 0)
            tex = (Path(tmp) / "rep" / "tables.tex").read_text()
            self.assertIn(r"\begin{tabular}", tex)
            self.assertIn("no\\_heal".replace("no\\_heal", "w/o self-healing"), tex)
            self.assertTrue((Path(tmp) / "rep" / "tables.md").exists())
            self.assertEqual(build_report(f"{tmp}/missing.csv", f"{tmp}/x"), 1)

    def test_resume_detects_done_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "r.csv"
            write_csv(p, [dict(task_id="t02", mode="agents", run=2)])
            self.assertEqual(_done(p), {("t02", "agents", 2)})
            self.assertEqual(_done(Path(tmp) / "none.csv"), set())


class AblationTests(unittest.TestCase):
    def test_no_reviewer_skips_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Config(model="mock", workspace_root=f"{tmp}/ws", runs_dir=f"{tmp}/r", max_retries=2,
                         use_reviewer=False)
            llm = MockLLM(make_handler())
            m = Orchestrator(cfg, llm, approval_fn=lambda s: True, verbose=False).run("t")
            self.assertTrue(m.success, m.error)
            self.assertNotIn("reviewer", m.calls)
            self.assertEqual(m.review_verdict, "SKIPPED")

    def test_no_heal_fails_on_first_bug(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Config(model="mock", workspace_root=f"{tmp}/ws", runs_dir=f"{tmp}/r", max_retries=0)
            m = Orchestrator(cfg, MockLLM(make_handler()), approval_fn=lambda s: True, verbose=False).run("t")
            self.assertFalse(m.success)
            self.assertEqual(m.retries, 0)
            self.assertNotIn("triage", m.calls)


if __name__ == "__main__":
    unittest.main()
