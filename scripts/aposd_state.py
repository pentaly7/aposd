#!/usr/bin/env python3
"""Project state for the aposd plugin: change counter, review gate, debt ledger, decisions.

The hooks and the skills share one view of "has the current code been reviewed?"
and of the debt/decision files, and this script is the only thing that reads or
writes them. Callers never parse the files themselves, so the formats can change
here without touching hooks or skills.

Hook commands read Claude Code's hook JSON on stdin:
  track          PostToolUse(Edit|Write|MultiEdit): count significant changed lines
                 in source files, detect exported/public API changes, nudge about
                 open debt in the edited file.
  session-start  SessionStart: summarise decisions and open debt.
  stop-gate      Stop: block finishing while changes above the small-change limit,
                 or any API change, have not been reviewed.

Skill commands (run from the repository root):
  status, task-start, mark-reviewed, diff, defer, hotfix-start, hotfix-end,
  debt-add, debt-list, debt-close, decision-add, decision-list

task-start and mark-reviewed record a git tree snapshot of the whole working
tree (tracked and untracked, minus .aposd/) without touching the user's index,
so `diff --since task|review` can show exactly what changed in this task or
since the last review round, whether or not anything was committed.

Hooks never fail the user's session: on any internal error they print a short
message to stderr and exit 0.
"""

import argparse
import datetime as _dt
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
STATE_SCRIPT = f'python3 "{Path(__file__).resolve()}"'

DEFAULT_CONFIG = {"extensions": [".go", ".java"], "small_change_lines": 5}
IGNORED_DIRS = (".aposd/", "docs/")

DEBT_HEADER = (
    "# APOSD debt ledger\n\n"
    "<!-- Managed by the aposd plugin. Add and close entries with aposd_state.py "
    "(debt-add / debt-close) so the hooks can read them. -->\n\n"
)
DEBT_LINE = re.compile(
    r"^- \[( |x)\] (D-\d+) \| ([^|]*) \| ([^|]*) \| ([^|]*) \| ([^|]*) \| ([^|]*) \| (.*)$"
)
DECISIONS_HEADER = (
    "# Recorded APOSD decisions\n\n"
    "Answers to judgment calls. Reviews and drafts treat these as binding until changed.\n"
)
DECISION_HEAD = re.compile(r"^## (DEC-\d+) — (.*)$")


# ---------------------------------------------------------------- project ---

class Project:
    """The user's repository as seen by the plugin: where its files live and
    what its configuration says. Creates `.aposd/` lazily, only when something
    must be written, so non-Go/Java projects are never touched."""

    def __init__(self, start=None):
        self.root = _find_root(Path(start or os.getcwd()))
        self.dir = self.root / ".aposd"
        self.state_path = self.dir / "state" / "pending.json"
        self.debt_path = self.dir / "debt.md"
        self.decisions_path = self.dir / "decisions.md"
        self.config = dict(DEFAULT_CONFIG)
        cfg = self.dir / "config.json"
        if cfg.is_file():
            try:
                self.config.update(json.loads(cfg.read_text()))
            except (ValueError, OSError):
                pass

    def rel(self, path):
        """Repository-relative POSIX path for display and ledger matching."""
        p = Path(path)
        try:
            return p.resolve().relative_to(self.root.resolve()).as_posix()
        except ValueError:
            return p.as_posix()

    def is_tracked_source(self, path):
        rel = self.rel(path)
        if any(rel.startswith(d) for d in IGNORED_DIRS):
            return False
        return any(rel.endswith(ext) for ext in self.config["extensions"])

    def looks_relevant(self):
        """True if this repo is one the plugin should talk about at session start."""
        if self.dir.is_dir():
            return True
        markers = ("go.mod", "pom.xml", "build.gradle", "build.gradle.kts")
        return any((self.root / m).exists() for m in markers)

    # --- pending-change state ---

    def load_state(self):
        try:
            return {**_empty_state(), **json.loads(self.state_path.read_text())}
        except (OSError, ValueError):
            return _empty_state()

    def save_state(self, state):
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        ignore = self.state_path.parent / ".gitignore"
        if not ignore.exists():
            ignore.write_text("*\n")
        self.state_path.write_text(json.dumps(state, indent=2))

    def snapshot(self):
        """Git tree id of the current working tree (untracked files included,
        .gitignore respected, .aposd/ excluded), or None outside a git repo.
        Uses a throwaway index so the user's staging area is never touched."""
        if not (self.root / ".git").exists():
            return None
        with tempfile.TemporaryDirectory() as tmp:
            env = {**os.environ, "GIT_INDEX_FILE": str(Path(tmp) / "index")}
            run = lambda *a: subprocess.run(["git", *a], cwd=self.root, env=env,
                                            capture_output=True, text=True)
            run("read-tree", "--empty")
            if run("add", "-A", "--", ".", ":(exclude).aposd").returncode != 0:
                return None
            out = run("write-tree")
            return out.stdout.strip() if out.returncode == 0 else None

    def diff_since(self, base, names_only=False):
        """Unified diff (or changed paths) from tree/commit `base` to now."""
        now = self.snapshot()
        if not base or not now:
            return None
        args = ["git", "diff", "--name-only" if names_only else "--no-color", base, now]
        out = subprocess.run(args, cwd=self.root, capture_output=True, text=True)
        return out.stdout if out.returncode == 0 else None

    def needs_review(self, state):
        return state["changed_lines"] >= int(self.config["small_change_lines"]) or state["api_changed"]


def _find_root(start):
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env and Path(env).is_dir():
        return Path(env)
    p = start.resolve()
    for candidate in (p, *p.parents):
        if (candidate / ".aposd").is_dir() or (candidate / ".git").exists():
            return candidate
    return p


def _empty_state():
    return {
        "changed_lines": 0,
        "api_changed": False,
        "api_examples": [],
        "files": {},
        "hotfix": False,
        "defer": False,
        "session_id": None,
        "nudged": [],
        "last_review": None,
        "task_base": None,
        "review_tree": None,
    }


def _now():
    return _dt.datetime.now().strftime("%Y-%m-%d %H:%M")


# --------------------------------------------------------- change analysis ---

_COMMENT_PREFIXES = ("//", "/*", "*", "*/")


def _significant(line):
    s = line.strip()
    return bool(s) and not s.startswith(_COMMENT_PREFIXES)


def analyse_change(old_text, new_text, path, full_new_text=None):
    """Return (changed_lines, api_lines) for one edit.

    changed_lines counts modified code lines, ignoring blank and comment-only
    lines (adding the owner-required interface comments must not push a tiny
    change into review). A modified line counts once, not as removed+added.
    api_lines are changed lines that declare or alter an exported Go identifier
    or a public/protected Java member. The detection is a heuristic that errs
    towards reporting an API change.
    """
    old_lines = old_text.splitlines()
    new_lines = new_text.splitlines()
    changed, touched = 0, []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old_lines, new_lines).get_opcodes():
        if tag == "equal":
            continue
        removed = [l for l in old_lines[i1:i2] if _significant(l)]
        added = [l for l in new_lines[j1:j2] if _significant(l)]
        changed += max(len(removed), len(added))
        touched += removed + added
    context = full_new_text if full_new_text is not None else new_text
    members = _exported_block_members(context, path) | _exported_block_members(old_text, path)
    api = [l.strip() for l in touched if _is_api_line(l, path, members)]
    return changed, api


_GO_DECL = [
    re.compile(r"^\s*func\s+(\([^)]*\)\s*)?[A-Z]\w*\s*[\[(]"),
    re.compile(r"^\s*type\s+[A-Z]\w*"),
    re.compile(r"^\s*(var|const)\s+[A-Z]\w*"),
]
_JAVA_DECL = re.compile(r"^\s*(@\w+(\([^)]*\))?\s+)*(public|protected)\b")
_GO_BLOCK = re.compile(r"^\s*type\s+([A-Z]\w*)\s+(interface|struct)\s*\{")
_JAVA_BLOCK = re.compile(r"\binterface\s+\w+[^{]*\{")


def _is_api_line(line, path, members):
    if path.endswith(".go"):
        if any(p.match(line) for p in _GO_DECL):
            return True
        s = line.strip()
        return s in members and s[:1].isupper()
    if path.endswith(".java"):
        return bool(_JAVA_DECL.match(line)) or line.strip() in members
    return False


def _exported_block_members(text, path):
    """Stripped lines that are members of exported Go structs/interfaces or of
    Java interfaces (implicitly public) in `text`."""
    if not text:
        return set()
    lines = text.splitlines()
    pattern = _GO_BLOCK if path.endswith(".go") else _JAVA_BLOCK if path.endswith(".java") else None
    if pattern is None:
        return set()
    members = set()
    for i, line in enumerate(lines):
        if not pattern.search(line):
            continue
        depth = line.count("{") - line.count("}")
        j = i + 1
        while j < len(lines) and depth > 0:
            if depth == 1 and _significant(lines[j]) and lines[j].strip() not in ("{", "}", "};"):
                members.add(lines[j].strip())
            depth += lines[j].count("{") - lines[j].count("}")
            j += 1
    return members


def _edits_from_tool(tool_name, tool_input):
    """Yield (old_text, new_text) pairs for a file-editing tool call."""
    if tool_name == "Edit":
        yield tool_input.get("old_string", ""), tool_input.get("new_string", "")
    elif tool_name == "MultiEdit":
        for e in tool_input.get("edits", []):
            yield e.get("old_string", ""), e.get("new_string", "")
    elif tool_name == "Write":
        # The previous content is gone by PostToolUse; count the whole file.
        # Over-counting only ever makes the gate stricter.
        yield "", tool_input.get("content", "")


# ------------------------------------------------------------------ ledger ---

def read_debt(project):
    items = []
    if not project.debt_path.is_file():
        return items
    for line in project.debt_path.read_text().splitlines():
        m = DEBT_LINE.match(line)
        if m:
            items.append({
                "open": m.group(1) == " ", "id": m.group(2), "date": m.group(3).strip(),
                "source": m.group(4).strip(), "severity": m.group(5).strip(),
                "file": m.group(6).strip(), "concept": m.group(7).strip(),
                "summary": m.group(8).strip(),
            })
    return items


def add_debt(project, file, severity, source, concept, summary):
    items = read_debt(project)
    next_no = max([int(i["id"][2:]) for i in items] or [0]) + 1
    debt_id = f"D-{next_no:04d}"
    clean = lambda s: " ".join(str(s).replace("|", "/").split())
    line = (f"- [ ] {debt_id} | {_now()} | {clean(source)} | {clean(severity)} | "
            f"{clean(project.rel(file) if file else '-')} | {clean(concept)} | {clean(summary)}\n")
    project.debt_path.parent.mkdir(parents=True, exist_ok=True)
    if not project.debt_path.exists():
        project.debt_path.write_text(DEBT_HEADER)
    with project.debt_path.open("a") as f:
        f.write(line)
    return debt_id


def close_debt(project, debt_id, note):
    if not project.debt_path.is_file():
        return False
    out, found = [], False
    for line in project.debt_path.read_text().splitlines(keepends=True):
        m = DEBT_LINE.match(line.rstrip("\n"))
        if m and m.group(2) == debt_id and m.group(1) == " ":
            line = line.replace("- [ ]", "- [x]", 1).rstrip("\n")
            line += f" (closed {_now()}{': ' + note if note else ''})\n"
            found = True
        out.append(line)
    project.debt_path.write_text("".join(out))
    return found


def read_decisions(project):
    if not project.decisions_path.is_file():
        return []
    return [m.groups() for m in map(DECISION_HEAD.match, project.decisions_path.read_text().splitlines()) if m]


def add_decision(project, topic, choice, why, scope):
    existing = read_decisions(project)
    next_no = max([int(d[0][4:]) for d in existing] or [0]) + 1
    dec_id = f"DEC-{next_no:03d}"
    project.decisions_path.parent.mkdir(parents=True, exist_ok=True)
    if not project.decisions_path.exists():
        project.decisions_path.write_text(DECISIONS_HEADER)
    with project.decisions_path.open("a") as f:
        f.write(f"\n## {dec_id} — {topic}\n- Choice: {choice}\n- Why: {why}\n"
                f"- Scope: {scope or 'whole project'}\n- Date: {_now()}\n")
    return dec_id


# ------------------------------------------------------------------- hooks ---

def hook_track(event):
    tool_name = event.get("tool_name", "")
    tool_input = event.get("tool_input") or {}
    path = tool_input.get("file_path") or tool_input.get("path")
    if tool_name not in ("Edit", "MultiEdit", "Write") or not path:
        return
    project = Project(event.get("cwd"))
    if not project.is_tracked_source(path):
        return
    try:
        full_text = Path(path).read_text()
    except OSError:
        full_text = None
    lines, api = 0, []
    for old, new in _edits_from_tool(tool_name, tool_input):
        n, a = analyse_change(old, new, path, full_text)
        lines += n
        api += a
    state = project.load_state()
    if state["session_id"] != event.get("session_id"):
        # Only the nudge list is per session. The hotfix flag is set by a CLI
        # call that has no session id, and is cleared at SessionStart instead.
        state.update(session_id=event.get("session_id"), nudged=[])
    rel = project.rel(path)
    state["changed_lines"] += lines
    state["files"][rel] = state["files"].get(rel, 0) + lines
    if api:
        state["api_changed"] = True
        state["api_examples"] = (state["api_examples"] + [f"{rel}: {a}" for a in api])[:5]
    state["defer"] = False
    context = None
    open_here = [d for d in read_debt(project) if d["open"] and d["file"] == rel]
    if open_here and rel not in state["nudged"]:
        state["nudged"].append(rel)
        listed = "; ".join(f"{d['id']} [{d['severity']}] {d['concept']}: {d['summary']}" for d in open_here[:5])
        context = (f"aposd: {rel} has {len(open_here)} open design-debt item(s): {listed}. "
                   "If one is cheap to pay off inside this task, do it (and debt-close it); "
                   "otherwise mention it to the user.")
    project.save_state(state)
    if context:
        _emit({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": context}})


def hook_session_start(event):
    project = Project(event.get("cwd"))
    if not project.looks_relevant():
        return
    state = project.load_state()
    if state["session_id"] != event.get("session_id"):
        state.update(session_id=event.get("session_id"), nudged=[], hotfix=False, defer=False)
        if project.dir.is_dir():
            project.save_state(state)
    debt = [d for d in read_debt(project) if d["open"]]
    decisions = read_decisions(project)
    parts = ["aposd plugin active: for any Go/Java code change in this repo, use the aposd:code skill."]
    if decisions:
        parts.append(f"{len(decisions)} recorded decision(s) in .aposd/decisions.md are binding — read them before designing or reviewing.")
    if debt:
        by_sev = {}
        for d in debt:
            by_sev[d["severity"]] = by_sev.get(d["severity"], 0) + 1
        counts = ", ".join(f"{k} {v}" for k, v in sorted(by_sev.items()))
        parts.append(f"Open design debt: {len(debt)} ({counts}).")
        urgent = [d for d in debt if d["source"] in ("hotfix", "auto")]
        for d in urgent[:5]:
            parts.append(f"  - {d['id']} [{d['source']}] {d['file']}: {d['summary']}")
        if urgent:
            parts.append("Remind the user about these hotfix/unreviewed items at a natural point.")
    if project.needs_review(state) and not state["hotfix"]:
        parts.append(f"{state['changed_lines']} changed line(s) from an earlier session were never reviewed "
                     f"({', '.join(state['files'])}). Offer to run aposd:review on them.")
    _emit({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "\n".join(parts)}})


def hook_stop_gate(event):
    project = Project(event.get("cwd"))
    if not project.state_path.is_file():
        return
    state = project.load_state()
    if state["hotfix"] or state["defer"] or not project.needs_review(state):
        return
    files = ", ".join(f"{f} ({n})" for f, n in state["files"].items())
    if event.get("stop_hook_active"):
        # Claude was already told once and stopped again without reviewing.
        # Don't trap the session; record the skipped review so it surfaces later.
        ids = [add_debt(project, f, "High", "auto", "Review skipped (aposd gate)",
                        f"{n} changed line(s) not reviewed")
               for f, n in state["files"].items()] or [
               add_debt(project, "", "High", "auto", "Review skipped (aposd gate)", "API change not reviewed")]
        project.save_state({**_empty_state(), "session_id": state["session_id"], "nudged": state["nudged"],
                            "task_base": state["task_base"], "review_tree": project.snapshot()})
        _emit({"systemMessage": f"aposd: changes were not reviewed; logged as debt {', '.join(ids)}."})
        return
    api = ""
    if state["api_changed"]:
        api = " Exported/public API changed: " + "; ".join(state["api_examples"][:3]) + "."
    reason = (f"aposd review gate: {state['changed_lines']} significant changed line(s) in source files since "
              f"the last review (limit {project.config['small_change_lines']}).{api} Files: {files}. "
              "Before finishing, run the aposd:review skill on these changes, then aposd:resolve. "
              f"If you are stopping only to ask the user a question, first run: {STATE_SCRIPT} defer")
    _emit({"decision": "block", "reason": reason})


def _emit(obj):
    sys.stdout.write(json.dumps(obj))


# ---------------------------------------------------------------- commands ---

def cmd_status(project, _):
    s = project.load_state()
    print(f"changed lines since last review: {s['changed_lines']} (limit {project.config['small_change_lines']})")
    print(f"exported/public API changed: {'yes' if s['api_changed'] else 'no'}")
    for ex in s["api_examples"]:
        print(f"  {ex}")
    for f, n in s["files"].items():
        print(f"  {f}: {n}")
    print(f"review required: {'yes' if project.needs_review(s) else 'no'}")
    print(f"hotfix open: {'yes' if s['hotfix'] else 'no'}; defer: {'yes' if s['defer'] else 'no'}")
    print(f"last review: {s['last_review'] or 'never'}")


def cmd_mark_reviewed(project, _):
    s = project.load_state()
    project.save_state({**_empty_state(), "session_id": s["session_id"], "nudged": s["nudged"],
                        "hotfix": s["hotfix"], "last_review": _now(), "task_base": s["task_base"],
                        "review_tree": project.snapshot()})
    print("review recorded; change counter reset")


def cmd_task_start(project, _):
    s = project.load_state()
    s["task_base"] = project.snapshot()
    s["review_tree"] = None
    project.save_state(s)
    print(s["task_base"] or "not a git repository: review the changed files directly")


def cmd_diff(project, a):
    s = project.load_state()
    base = s["task_base"] if a.since == "task" else s["review_tree"]
    if not base:
        sys.exit(f"no {a.since} snapshot recorded" + (" (run task-start first)" if a.since == "task" else
                 " (no review round yet: use --since task)"))
    out = project.diff_since(base, names_only=a.names)
    if out is None:
        sys.exit("git diff failed")
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(out)
        print(f"wrote {a.out} ({len(out.splitlines())} lines)")
    else:
        sys.stdout.write(out)


def _set_flag(name, value, message):
    def run(project, _):
        s = project.load_state()
        s[name] = value
        if name == "hotfix" and not value:
            s.update(changed_lines=0, api_changed=False, api_examples=[], files={})
        project.save_state(s)
        print(message)
    return run


def cmd_debt_add(project, a):
    print(add_debt(project, a.file, a.severity, a.source, a.concept, a.summary))


def cmd_debt_list(project, a):
    rel = project.rel(a.file) if a.file else None
    items = [d for d in read_debt(project) if (a.all or d["open"]) and (rel is None or d["file"] == rel)]
    if not items:
        print("no matching debt")
    for d in items:
        mark = " " if d["open"] else "x"
        print(f"[{mark}] {d['id']} {d['severity']:<8} {d['source']:<9} {d['file']} — {d['concept']}: {d['summary']}")


def cmd_debt_close(project, a):
    if close_debt(project, a.id, a.note):
        print(f"closed {a.id}")
    else:
        sys.exit(f"no open debt item {a.id}")


def cmd_decision_add(project, a):
    print(add_decision(project, a.topic, a.choice, a.why, a.scope))


def cmd_decision_list(project, _):
    if not project.decisions_path.is_file():
        print("no recorded decisions")
        return
    print(project.decisions_path.read_text())


def main(argv=None):
    parser = argparse.ArgumentParser(description="aposd plugin state")
    sub = parser.add_subparsers(dest="cmd", required=True)
    for hook in ("track", "session-start", "stop-gate"):
        sub.add_parser(hook)
    sub.add_parser("status")
    sub.add_parser("mark-reviewed")
    sub.add_parser("task-start")
    p = sub.add_parser("diff")
    p.add_argument("--since", choices=["task", "review"], required=True)
    p.add_argument("--names", action="store_true", help="changed paths only")
    p.add_argument("--out", help="write to this file instead of stdout")
    sub.add_parser("defer")
    sub.add_parser("hotfix-start")
    sub.add_parser("hotfix-end")
    p = sub.add_parser("debt-add")
    p.add_argument("--file", default="")
    p.add_argument("--severity", required=True, choices=["Critical", "High", "Medium", "Low"])
    p.add_argument("--source", required=True, choices=["review", "hotfix", "bootstrap", "drift", "auto"])
    p.add_argument("--concept", required=True)
    p.add_argument("--summary", required=True)
    p = sub.add_parser("debt-list")
    p.add_argument("--file")
    p.add_argument("--all", action="store_true")
    p = sub.add_parser("debt-close")
    p.add_argument("id")
    p.add_argument("--note", default="")
    p = sub.add_parser("decision-add")
    p.add_argument("--topic", required=True)
    p.add_argument("--choice", required=True)
    p.add_argument("--why", required=True)
    p.add_argument("--scope", default="")
    sub.add_parser("decision-list")
    args = parser.parse_args(argv)

    hooks = {"track": hook_track, "session-start": hook_session_start, "stop-gate": hook_stop_gate}
    if args.cmd in hooks:
        try:
            raw = sys.stdin.read()
            hooks[args.cmd](json.loads(raw) if raw.strip() else {})
        except Exception as exc:  # never break the user's session
            print(f"aposd hook {args.cmd} skipped: {exc}", file=sys.stderr)
        return

    commands = {
        "status": cmd_status,
        "mark-reviewed": cmd_mark_reviewed,
        "task-start": cmd_task_start,
        "diff": cmd_diff,
        "defer": _set_flag("defer", True, "stop allowed until the next edit"),
        "hotfix-start": _set_flag("hotfix", True, "hotfix open: review gate paused"),
        "hotfix-end": _set_flag("hotfix", False, "hotfix closed: review gate active"),
        "debt-add": cmd_debt_add,
        "debt-list": cmd_debt_list,
        "debt-close": cmd_debt_close,
        "decision-add": cmd_decision_add,
        "decision-list": cmd_decision_list,
    }
    commands[args.cmd](Project(), args)


if __name__ == "__main__":
    main()
