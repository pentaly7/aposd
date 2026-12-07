"""Tests for aposd_state.py. Run: python3 -m unittest test_aposd_state.py (from scripts/)."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import aposd_state as st  # noqa: E402

SCRIPT = HERE / "aposd_state.py"


def run(args, cwd, stdin=None):
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd, input=stdin,
                          capture_output=True, text=True, env=env)


class AnalyseChange(unittest.TestCase):
    def test_comment_and_blank_lines_do_not_count(self):
        old = "func total(x int) int {\n\treturn x\n}\n"
        new = "// total returns x unchanged.\n//\n// It exists for symmetry.\nfunc total(x int) int {\n\n\treturn x\n}\n"
        self.assertEqual(st.analyse_change(old, new, "a.go")[0], 0)

    def test_modified_line_counts_once(self):
        old = "a := 1\nb := 2\nc := 3\n"
        new = "a := 10\nb := 20\nc := 3\n"
        self.assertEqual(st.analyse_change(old, new, "a.go")[0], 2)

    def test_go_exported_func_is_api(self):
        _, api = st.analyse_change("", "func Total(x int) int {\n\treturn x\n}\n", "a.go")
        self.assertTrue(api)

    def test_go_unexported_func_is_not_api(self):
        _, api = st.analyse_change("", "func total(x int) int {\n\treturn x\n}\n", "a.go")
        self.assertEqual(api, [])

    def test_go_exported_interface_method_is_api(self):
        full = "type Store interface {\n\tGet(key string) (string, bool)\n\tPut(key, v string)\n}\n"
        _, api = st.analyse_change("\tGet(key string) string\n", "\tGet(key string) (string, bool)\n", "s.go", full)
        self.assertTrue(api)

    def test_go_exported_struct_field_is_api(self):
        full = "type Config struct {\n\tTimeout time.Duration\n\tretries int\n}\n"
        self.assertTrue(st.analyse_change("", "\tTimeout time.Duration\n", "c.go", full)[1])
        self.assertEqual(st.analyse_change("", "\tretries int\n", "c.go", full)[1], [])

    def test_java_public_member_is_api(self):
        _, api = st.analyse_change("", "    public int total() {\n", "A.java")
        self.assertTrue(api)
        _, api = st.analyse_change("", "    @Override public String toString() {\n", "A.java")
        self.assertTrue(api)

    def test_java_private_member_is_not_api(self):
        _, api = st.analyse_change("", "    private int total() {\n        return 1;\n    }\n", "A.java")
        self.assertEqual(api, [])

    def test_java_interface_method_is_api_but_brace_is_not(self):
        full = "public interface Repo {\n    Item find(long id);\n}\n"
        self.assertTrue(st.analyse_change("", "    Item find(long id);\n", "Repo.java", full)[1])
        self.assertEqual(st.analyse_change("x\n", "}\n", "Repo.java", full)[1], [])


class Hooks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / ".git").mkdir()
        (self.root / "go.mod").write_text("module x\n")

    def tearDown(self):
        self.tmp.cleanup()

    def edit(self, rel, old, new, session="s1"):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(new)
        event = {"tool_name": "Edit", "session_id": session, "cwd": str(self.root),
                 "tool_input": {"file_path": str(path), "old_string": old, "new_string": new}}
        return run(["track"], self.root, json.dumps(event))

    def stop(self, active=False):
        event = {"session_id": "s1", "cwd": str(self.root), "stop_hook_active": active}
        out = run(["stop-gate"], self.root, json.dumps(event)).stdout
        return json.loads(out) if out.strip() else None

    def test_small_private_change_passes_gate(self):
        self.edit("a.go", "x := 1\n", "x := 2\n")
        self.assertIsNone(self.stop())

    def test_five_lines_block_until_reviewed(self):
        self.edit("a.go", "", "a := 1\nb := 2\nc := 3\n")
        self.edit("b.go", "", "d := 1\ne := 2\n")
        out = self.stop()
        self.assertEqual(out["decision"], "block")
        self.assertIn("aposd:review", out["reason"])
        run(["mark-reviewed"], self.root)
        self.assertIsNone(self.stop())

    def test_api_change_blocks_even_if_tiny(self):
        self.edit("a.go", "func Total() int {\n", "func Total(x int) int {\n")
        self.assertEqual(self.stop()["decision"], "block")

    def test_non_source_files_ignored(self):
        self.edit("README.md", "", "a\nb\nc\nd\ne\nf\n")
        self.edit("docs/designs/x.go", "", "a := 1\nb\nc\nd\ne\nf\n")
        self.assertIsNone(self.stop())

    def test_defer_allows_one_stop_until_next_edit(self):
        self.edit("a.go", "", "a\nb\nc\nd\ne\n")
        run(["defer"], self.root)
        self.assertIsNone(self.stop())
        self.edit("a.go", "a\n", "z\n")
        self.assertEqual(self.stop()["decision"], "block")

    def test_hotfix_pauses_gate(self):
        run(["hotfix-start"], self.root)
        self.edit("a.go", "", "a\nb\nc\nd\ne\n")
        self.assertIsNone(self.stop())
        run(["hotfix-end"], self.root)
        self.assertIsNone(self.stop())  # hotfix-end clears the counter: work is in the ledger

    def test_second_stop_logs_debt_instead_of_trapping(self):
        self.edit("a.go", "", "a\nb\nc\nd\ne\n")
        self.assertEqual(self.stop()["decision"], "block")
        out = self.stop(active=True)
        self.assertIn("D-0001", out["systemMessage"])
        listed = run(["debt-list"], self.root).stdout
        self.assertIn("Review skipped", listed)
        self.assertIsNone(self.stop())

    def test_debt_nudge_once_per_file_per_session(self):
        run(["debt-add", "--file", "a.go", "--severity", "Medium", "--source", "review",
             "--concept", "Pass-through method, ch. 7", "--summary", "service forwards | to repo"], self.root)
        first = self.edit("a.go", "x\n", "y\n").stdout
        self.assertIn("D-0001", json.loads(first)["hookSpecificOutput"]["additionalContext"])
        self.assertEqual(self.edit("a.go", "y\n", "z\n").stdout, "")
        self.assertIn("D-0001", self.edit("a.go", "z\n", "w\n", session="s2").stdout)

    def test_debt_close_and_pipe_sanitised(self):
        run(["debt-add", "--file", "a.go", "--severity", "Low", "--source", "review",
             "--concept", "c", "--summary", "has | pipe"], self.root)
        self.assertIn("has / pipe", run(["debt-list"], self.root).stdout)
        run(["debt-close", "D-0001", "--note", "done"], self.root)
        self.assertIn("no matching debt", run(["debt-list"], self.root).stdout)
        self.assertIn("[x] D-0001", run(["debt-list", "--all"], self.root).stdout)

    def test_session_start_summary(self):
        silent = run(["session-start"], self.root, json.dumps({"session_id": "s1", "cwd": str(self.root)}))
        self.assertIn("aposd:code", silent.stdout)
        run(["decision-add", "--topic", "go-errcheck", "--choice", "a", "--why", "idiom"], self.root)
        run(["debt-add", "--file", "a.go", "--severity", "High", "--source", "hotfix",
             "--concept", "Tactical programming, ch. 3", "--summary", "patched nil"], self.root)
        out = json.loads(run(["session-start"], self.root,
                             json.dumps({"session_id": "s2", "cwd": str(self.root)})).stdout)
        ctx = out["hookSpecificOutput"]["additionalContext"]
        self.assertIn("1 recorded decision", ctx)
        self.assertIn("patched nil", ctx)

    def test_session_start_silent_in_unrelated_repo(self):
        (self.root / "go.mod").unlink()
        out = run(["session-start"], self.root, json.dumps({"session_id": "s1", "cwd": str(self.root)}))
        self.assertEqual(out.stdout, "")

    def test_bad_hook_input_never_fails(self):
        out = run(["track"], self.root, "{not json")
        self.assertEqual(out.returncode, 0)


if __name__ == "__main__":
    unittest.main()
