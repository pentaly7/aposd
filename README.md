# aposd — A Philosophy of Software Design, enforced

A Claude Code plugin that holds Go and Java code generation to John Ousterhout's *A Philosophy of Software Design* (2nd ed.). It follows the "design with an elephant, review with a goldfish" idea: Claude drafts with full context, fresh reviewers with no context check the result, and you make the trade-offs.

## What it does

- **Spec before code**: short plan for bug fixes; full spec with *design it twice* for new modules and public interfaces. You pick the design.
- **Writing rules**: interface comments first, deep modules, no pass-throughs, errors defined out of existence, no Clean-Code-only rules.
- **Fresh review**: five goldfish reviewers in parallel (depth, information hiding, errors, comments & names, obviousness & consistency), merged into one report with conflicts shown as options.
- **Loop**: Critical/High must be fixed; Medium/Low fixed if cheap, otherwise logged as debt.
- **Legacy safety**: characterization tests before refactoring; fix and design improvements in separate commits.
- **Memory**: judgment calls are recorded in `.aposd/decisions.md` and not asked again; debt lives in `.aposd/debt.md`.
- **Hooks**: a Stop gate that blocks finishing with unreviewed changes (5+ code lines per task, or any exported/public API change), a debt nudge when you edit a file with open debt, and a session-start summary.

## Commands

| Command | Use |
|---|---|
| `/aposd:code` | Entry point; also triggers automatically on Go/Java coding tasks |
| `/aposd:brainstorm` | Explore a vague idea; fresh challenger |
| `/aposd:draft` | Write the spec / plan |
| `/aposd:implement` | Build an approved spec |
| `/aposd:review` | Fresh five-lens review (code or spec) |
| `/aposd:resolve` | Work through findings |
| `/aposd:lite` | Tiny changes (< 5 lines, no public API) |
| `/aposd:bootstrap` | Map a legacy codebase, settle conventions, seed debt |
| `/aposd:drift-report` | Check code against approved designs |
| `/aposd:hotfix` | Emergency escape hatch (explicit only) |

## Install

```
claude plugin marketplace add pentaly7/aposd
claude plugin install aposd@aposd
```

Requires `python3` on PATH for the hooks. Disable any other APOSD/Clean-Code skills so they don't compete.

## Before relying on it

`references/principles.md` is the plugin's whole understanding of the book, written from Claude's knowledge. Read it against your copy of the 2nd edition once and correct anything that's off — every reviewer cites it.

See `DESIGN.md` for the decisions behind the plugin.
