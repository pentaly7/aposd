---
name: bootstrap
description: One-time APOSD onboarding of an existing (legacy) Go or Java codebase — map its modules and layers, rate depth and information hiding of the central modules with fresh reviewers, settle idiom-vs-APOSD conventions as recorded decisions, and seed the debt ledger; writes docs/designs/system-map.md. Use when the user says bootstrap, onboard this repo, map the codebase, set up aposd here, or when aposd:code runs in a repo with no .aposd/ folder and substantial existing code.
---

# aposd:bootstrap — map a legacy codebase

Plugin root: `<base>/../..`.

Goal: give every later task a shared map, the project's conventions decided once, and an honest debt baseline. It does not change code.

## Steps

1. **Size it.** Count packages/modules and lines (`go list ./...`, `find . -name '*.java' | wc -l`, build files). For large repos, agree with the user which part to map first.
2. **Map** (use Explore subagents for wide sweeps if available, spawned with `model: "sonnet"` and `effort: "low"` — mapping is reading, not judging): packages/modules, what each claims to own, its exported/public surface, who calls it, layer structure (handler/controller → service → repository, etc.), error-handling style, comment coverage, test coverage per package (presence, not percentage).
3. **Pick the central modules** — the 5–10 most depended-on or most changed (`git log --format= --name-only | sort | uniq -c | sort -rn | head`).
4. **Fresh assessment.** One module at a time — each costs a full review round, so after each one show the result and ask before starting the next. For each central module, spawn the five goldfish lenses as in `aposd:review`, in **baseline mode** (module files as the changed-files list, `Subject: baseline review of <module> (legacy)`). Everything they find is pre-existing, so it becomes debt, not work. Merge with `findings-merger`.
5. **Settle conventions.** Collect every idiom clash found (see `<root>/references/go-java.md` part B) and ask the user to decide each — a few per message, as options. Record each with `decision-add`. This is what stops later reviews from re-asking.
6. **Seed debt.** Add Critical/High/Medium findings to the ledger with `--source bootstrap`. Skip Low unless the user wants them.
7. **Write `docs/designs/system-map.md`**: one section per module — what it hides (or should), depth verdict, key red flags with debt IDs, test safety net (yes/partial/none). Then a short "where complexity concentrates" section.
8. Create `.aposd/state/` (the script does this on first use) and tell the user which files to commit.
