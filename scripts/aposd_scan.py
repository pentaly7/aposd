#!/usr/bin/env python3
"""Mechanical pre-review scan for the aposd plugin.

Finds the things a reviewer can check without judgment, so no model spends
tokens on them:
  - which Go/Java declarations (functions, methods, constructors, types) a
    change touches,
  - which of those have no interface comment (owner rule: every touched
    declaration needs one),
  - which changed lines alter an exported Go identifier or a public/protected
    Java member,
  - new Go packages without a package comment.

The result is a short Markdown report that the review skill hands to the
lenses. The scan is a heuristic (regexes, not a parser): it errs towards
reporting, and the comments lens confirms its list.

Usage (from the repository root):
  aposd_scan.py --since task|review --out scan.md      # code review
  aposd_scan.py --all FILE... --out scan.md            # baseline review
"""

import argparse
import difflib
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aposd_state as st  # noqa: E402

TEST_PATH = re.compile(r"(_test\.go$|(^|/)src/test/)")

_GO_FUNC = re.compile(r"^func\s+(?:\([^)]*\)\s*)?(\w+)")
_GO_TYPE = re.compile(r"^type\s+(\w+)")
_GO_PKG_DOC = re.compile(r"^// Package \w+")
_JAVA_TYPE = re.compile(
    r"^\s*(?:@\w+(?:\([^)]*\))?\s+)*(?:(?:public|protected|private|abstract|static|final|sealed|non-sealed|strictfp)\s+)*"
    r"(?:class|interface|enum|record)\s+(\w+)")
_JAVA_METHOD = re.compile(
    r"^\s*(?:@\w+(?:\([^)]*\))?\s+)*((?:(?:public|protected|private|abstract|static|final|synchronized|native|default|strictfp)\s+)*)"
    r"(?:<[^>]+>\s+)?([\w.$]+(?:<[^;{}()]*>)?(?:\[\])*\s+)?(\w+)\s*\(")
_NOT_METHODS = {"if", "for", "while", "switch", "catch", "return", "new", "else", "throw", "try", "do",
                "synchronized", "super", "this"}


class Decl:
    """One declaration found in a file: its kind, name and line span (1-based, inclusive)."""

    def __init__(self, kind, name, start, end, documented):
        self.kind, self.name, self.start, self.end, self.documented = kind, name, start, end, documented

    def touched_by(self, lines):
        return any(self.start <= n <= self.end for n in lines)


def declarations(text, path):
    """All function/method/type declarations in a Go or Java source text."""
    lines = text.splitlines()
    if path.endswith(".go"):
        return list(_go_decls(lines))
    if path.endswith(".java"):
        return list(_java_decls(lines))
    return []


def _block_end(lines, i):
    """Line index where the brace block opened on or after line i closes."""
    depth, opened = 0, False
    for j in range(i, len(lines)):
        depth += lines[j].count("{") - lines[j].count("}")
        opened = opened or "{" in lines[j]
        if opened and depth <= 0:
            return j
        if not opened and lines[j].rstrip().endswith(";"):
            return j
    return len(lines) - 1


def _go_decls(lines):
    for i, line in enumerate(lines):
        m = _GO_FUNC.match(line) or _GO_TYPE.match(line)
        if not m:
            continue
        kind = "func" if line.startswith("func") else "type"
        end = _block_end(lines, i) if "{" in line else i
        prev = lines[i - 1].strip() if i > 0 else ""
        yield Decl(kind, m.group(1), i + 1, end + 1, prev.startswith("//") or prev.endswith("*/"))


def _java_decls(lines):
    in_interface = any(re.search(r"\binterface\s+\w+", l) for l in lines)
    class_names = {m.group(1) for l in lines for m in [_JAVA_TYPE.match(l)] if m}
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith(("//", "*", "/*", "return ", "throw ")):
            continue
        m = _JAVA_TYPE.match(line)
        if m:
            yield Decl("type", m.group(1), i + 1, _block_end(lines, i) + 1, _javadoc_above(lines, i))
            continue
        m = _JAVA_METHOD.match(line)
        if not m or m.group(3) in _NOT_METHODS or "=" in line.split("(")[0]:
            continue
        modifiers, rtype, name = m.group(1), m.group(2), m.group(3)
        is_ctor = not rtype and name in class_names
        if not (modifiers or rtype or is_ctor):
            continue  # a bare call like foo(x)
        if stripped.endswith(";") and not (in_interface and stripped.endswith(");")):
            continue  # a statement, not a declaration
        yield Decl("method", name, i + 1, _block_end(lines, i) + 1, _javadoc_above(lines, i))


def _javadoc_above(lines, i):
    j = i - 1
    while j >= 0 and lines[j].strip().startswith("@"):
        j -= 1
    if j < 0 or not lines[j].strip().endswith("*/"):
        return False
    while j >= 0 and "/*" not in lines[j]:
        j -= 1
    return j >= 0 and "/**" in lines[j]


def changed_new_lines(old_text, new_text):
    """1-based line numbers in new_text that were added or modified; a pure
    deletion marks the lines on either side of it."""
    old, new = old_text.splitlines(), new_text.splitlines()
    out = set()
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new).get_opcodes():
        if tag == "equal":
            continue
        if j1 == j2:
            out.update({j1, j1 + 1})
        else:
            out.update(range(j1 + 1, j2 + 1))
    return out


def scan(project, files, base):
    """Scan `files` (repo-relative). base is a git tree/commit to compare with,
    or None to treat every line as new (baseline review)."""
    report = {"missing": [], "api": [], "touched": [], "pkg": [], "skipped_tests": 0}
    include_tests = bool(project.config.get("comment_rule_tests", False))
    for rel in files:
        path = project.root / rel
        if not project.is_tracked_source(path) or not path.is_file():
            continue
        new_text = path.read_text(errors="replace")
        old_text = _old_text(project, base, rel) if base else ""
        changed = changed_new_lines(old_text, new_text)
        if not changed:
            continue
        _, api = st.analyse_change(old_text, new_text, rel, new_text)
        new_lines = new_text.splitlines()
        for a in api:
            n = next((k + 1 for k, l in enumerate(new_lines) if l.strip() == a), None)
            report["api"].append((f"{rel}:{n}" if n else f"{rel} (removed)", a))
        is_test = bool(TEST_PATH.search(rel))
        for d in declarations(new_text, rel):
            if not d.touched_by(changed):
                continue
            report["touched"].append((rel, d))
            if not d.documented:
                if is_test and not include_tests:
                    report["skipped_tests"] += 1
                else:
                    report["missing"].append((rel, d))
        if rel.endswith(".go") and not old_text:
            pkg_files = [f for f in path.parent.glob("*.go") if not f.name.endswith("_test.go")]
            # A package is new when none of its files existed at the base.
            is_new_pkg = base is None or not any(_old_text(project, base, project.rel(f)) for f in pkg_files)
            if is_new_pkg and not any(_GO_PKG_DOC.search(f.read_text(errors="replace")) for f in pkg_files):
                report["pkg"].append(project.rel(path.parent) or ".")
    return report


def _old_text(project, base, rel):
    out = subprocess.run(["git", "show", f"{base}:{rel}"], cwd=project.root, capture_output=True, text=True)
    return out.stdout if out.returncode == 0 else ""


def render(report, mode):
    lines = ["# Mechanical scan", "", f"Mode: {mode}. Generated by aposd_scan.py (heuristic; confirm before reporting).", ""]
    lines.append("## Touched declarations without an interface comment (owner rule: High)")
    lines += [f"- {rel}:{d.start} {d.kind} `{d.name}`" for rel, d in report["missing"]] or ["- none"]
    if report["skipped_tests"]:
        lines.append(f"- ({report['skipped_tests']} test declaration(s) not listed: tests are exempt unless "
                     "`comment_rule_tests` is true in .aposd/config.json)")
    for pkg in sorted(set(report["pkg"])):
        lines.append(f"- {pkg}: new Go package without a `// Package` comment")
    lines += ["", "## Exported/public API changes"]
    lines += [f"- {where}: `{text}`" for where, text in report["api"]] or ["- none"]
    lines += ["", "## Touched declarations"]
    lines += [f"- {rel}:{d.start}-{d.end} {d.kind} `{d.name}`" for rel, d in report["touched"]] or ["- none"]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--since", choices=["task", "review"], help="scan files changed since the task start or last review")
    g.add_argument("--all", nargs="+", metavar="FILE", help="baseline: treat every line of these files as new")
    ap.add_argument("--out", help="write the report here instead of stdout")
    a = ap.parse_args(argv)
    project = st.Project()
    if a.all:
        files = []
        for f in a.all:
            p = Path(f)
            files += [project.rel(x) for x in sorted(p.rglob("*") if p.is_dir() else [p]) if x.is_file()]
        report, mode = scan(project, files, None), "baseline"
    else:
        s = project.load_state()
        base = s["task_base"] if a.since == "task" else s["review_tree"]
        if not base:
            sys.exit(f"no {a.since} snapshot recorded; use --all FILE... instead")
        names = project.diff_since(base, names_only=True) or ""
        report, mode = scan(project, [n for n in names.splitlines() if n], base), f"since {a.since}"
    text = render(report, mode)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text)
        print(f"wrote {a.out}: {len(report['missing'])} missing comment(s), {len(report['api'])} API change(s)")
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
