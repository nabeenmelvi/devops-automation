import tempfile
import unittest
from pathlib import Path

from agentops.parsing import parse_diagnosis, parse_files, parse_verdict
from agentops.tools import SecurityError, Workspace


class ParsingTests(unittest.TestCase):
    def test_parse_files_multiple(self):
        text = (
            "Here you go\n### FILE: a.py\n```python\nx = 1\n```\n"
            "### FILE: `tests/test_a.py`\n```\ndef test_x():\n    assert True\n```\n"
        )
        files = parse_files(text)
        self.assertEqual(files["a.py"], "x = 1")
        self.assertIn("tests/test_a.py", files)

    def test_parse_files_none(self):
        self.assertEqual(parse_files("no code here"), {})

    def test_verdict_and_diagnosis(self):
        self.assertEqual(parse_verdict("ok\nverdict: approve"), "APPROVE")
        self.assertEqual(parse_verdict("VERDICT: REQUEST_CHANGES"), "REQUEST_CHANGES")
        self.assertIsNone(parse_verdict("no verdict"))
        self.assertEqual(parse_diagnosis("bad import\nDIAGNOSIS: TEST"), "TEST")


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.ws = Workspace.create(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_path_traversal_blocked(self):
        written, blocked = self.ws.write_files({"../evil.py": "x", "/abs.py": "x", "ok.py": "x = 1"})
        self.assertEqual(written, ["ok.py"])
        self.assertEqual(len(blocked), 2)

    def test_file_type_allowlist(self):
        _, blocked = self.ws.write_files({"run.sh": "rm -rf /", "a.exe": "x"})
        self.assertEqual(len(blocked), 2)

    def test_scopes(self):
        w, b = self.ws.write_files({"tests/test_a.py": "x", "a.py": "x"}, allowed_prefixes=("tests/",))
        self.assertEqual((w, b), (["tests/test_a.py"], ["a.py"]))
        w, b = self.ws.write_files({"tests/test_b.py": "x", "b.py": "x"}, forbidden_prefixes=("tests/",))
        self.assertEqual((w, b), (["b.py"], ["tests/test_b.py"]))

    def test_command_allowlist(self):
        with self.assertRaises(SecurityError):
            self.ws.run(["rm", "-rf", "/"])

    def test_timeout(self):
        self.ws.write_files({"slow.py": "import time\ntime.sleep(5)"})
        res = self.ws.run(["python", "slow.py"], timeout=1)
        self.assertEqual(res.returncode, 124)

    def test_git_audit_trail(self):
        self.ws.write_files({"a.py": "x = 1"})
        self.ws.git_commit("add a")
        self.assertEqual(self.ws.git_log()[0], "add a")


if __name__ == "__main__":
    unittest.main()
