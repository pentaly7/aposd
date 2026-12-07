"""Tests for aposd_scan.py and the snapshot/diff commands. Run from scripts/:
python3 -m unittest test_aposd_scan.py"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import aposd_scan as sc  # noqa: E402

STATE = HERE / "aposd_state.py"
SCAN = HERE / "aposd_scan.py"

GO_OLD = """package pricing

// ApplyDiscount returns the total after the code's discount.
func ApplyDiscount(total int64, code string) int64 {
	return total
}

func helper(x int) int {
	return x
}
"""

JAVA = """package a;

/** A cart. */
public class Cart {
    private final java.util.Map<String, Integer> q = new java.util.HashMap<>();

    public Cart() {
    }

    /** Adds qty of sku. */
    @Deprecated
    public void add(String sku, int qty) {
        q.merge(sku, qty, Integer::sum);
        helper(sku);
    }

    void remove(String sku) {
        if (q.containsKey(sku)) {
            q.remove(sku);
        }
    }

    private static <T> java.util.List<T> listOf(T x) {
        return java.util.List.of(x);
    }
}
"""


class Declarations(unittest.TestCase):
    def test_go(self):
        ds = {d.name: d for d in sc.declarations(GO_OLD, "p.go")}
        self.assertTrue(ds["ApplyDiscount"].documented)
        self.assertFalse(ds["helper"].documented)
        self.assertEqual((ds["helper"].start, ds["helper"].end), (8, 10))

    def test_java(self):
        ds = {d.name: d for d in sc.declarations(JAVA, "Cart.java")}
        self.assertEqual(set(ds), {"Cart", "add", "remove", "listOf"})
        self.assertTrue(ds["add"].documented)  # Javadoc above an annotation
        self.assertFalse(ds["remove"].documented)
        self.assertFalse(ds["listOf"].documented)
        self.assertEqual((ds["remove"].start, ds["remove"].end), (17, 21))

    def test_java_interface_methods(self):
        src = "public interface Repo {\n    /** Finds it. */\n    Item find(long id);\n    void save(Item i);\n}\n"
        ds = {d.name: d for d in sc.declarations(src, "Repo.java")}
        self.assertTrue(ds["find"].documented)
        self.assertFalse(ds["save"].documented)

    def test_changed_lines(self):
        self.assertEqual(sc.changed_new_lines("a\nb\nc\n", "a\nB\nc\n"), {2})
        self.assertEqual(sc.changed_new_lines("a\nb\nc\n", "a\nc\n"), {1, 2})


class EndToEnd(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
        self.git("init", "-q")
        (self.root / "go.mod").write_text("module x\n")
        (self.root / "pricing").mkdir()
        (self.root / "pricing" / "discount.go").write_text(GO_OLD)
        self.git("add", "-A")
        self.git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "init")

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *a):
        return subprocess.run(["git", *a], cwd=self.root, capture_output=True, text=True, env=self.env)

    def run_py(self, script, *a):
        return subprocess.run([sys.executable, str(script), *a], cwd=self.root, capture_output=True,
                              text=True, env=self.env)

    def test_task_scan_and_review_diff(self):
        self.assertRegex(self.run_py(STATE, "task-start").stdout.strip(), r"^[0-9a-f]{40}$")
        index_before = self.git("diff", "--cached", "--name-only").stdout
        go = (self.root / "pricing" / "discount.go")
        go.write_text(GO_OLD.replace("return x\n", "return x * 2\n").replace(
            "return total\n", "return max(total, 0)\n"))
        (self.root / "pricing" / "new.go").write_text("package pricing\n\nfunc Extra() {}\n")
        out = self.run_py(SCAN, "--since", "task").stdout
        self.assertIn("pricing/discount.go:8 func `helper`", out)          # touched, undocumented
        self.assertNotIn("func `ApplyDiscount`\n", out.split("## Exported")[0])  # documented
        self.assertIn("pricing/new.go:3 func `Extra`", out)
        self.assertNotIn("new Go package", out)  # pricing already has files
        self.assertIn("`func Extra() {}`", out)                             # API change
        self.assertEqual(self.git("diff", "--cached", "--name-only").stdout, index_before)  # index untouched

        self.run_py(STATE, "mark-reviewed")
        go.write_text(go.read_text().replace("x * 2", "x * 3"))
        diff = self.run_py(STATE, "diff", "--since", "review").stdout
        self.assertIn("+\treturn x * 3", diff)
        self.assertNotIn("Extra", diff)  # already reviewed
        task_diff = self.run_py(STATE, "diff", "--since", "task", "--names").stdout.split()
        self.assertEqual(sorted(task_diff), ["pricing/discount.go", "pricing/new.go"])

    def test_baseline_and_new_package(self):
        (self.root / "store").mkdir()
        (self.root / "store" / "s.go").write_text("package store\n\nfunc Put() {}\n")
        out = self.run_py(SCAN, "--all", "store").stdout
        self.assertIn("store/s.go:3 func `Put`", out)
        self.assertIn("store: new Go package without a `// Package` comment", out)

    def test_tests_exempt_by_default(self):
        (self.root / "pricing" / "discount_test.go").write_text("package pricing\n\nfunc TestX(t *T) {}\n")
        out = self.run_py(SCAN, "--all", "pricing/discount_test.go").stdout
        self.assertNotIn("`TestX`\n", out.split("## Exported")[0].split("(1 test")[0])
        self.assertIn("1 test declaration(s) not listed", out)

    def test_outside_git(self):
        with tempfile.TemporaryDirectory() as plain:
            out = subprocess.run([sys.executable, str(STATE), "task-start"], cwd=plain,
                                 capture_output=True, text=True, env=self.env)
            self.assertIn("not a git repository", out.stdout)


if __name__ == "__main__":
    unittest.main()
