# Droid CONTEXT contract — reviewer

ICM L2 stage control point (~200–500 tokens). One folder, one job. Every step ends at a check.

## Identity
- Droid: `reviewer`
- Slice: `.factory/droids/reviewer.md` (system prompt / identity / rules / output format)
- Registry: `.factory/registry.md`

## Inputs
### Working (mutable — this droid may edit)
- none (reviewer never modifies any file; rule: never modify files)

### Reference (read-only — consumed from other droids / factory; never edited here)
- `.factory/droids/` — all droid slices
- `CLAUDE.md`, `context.md`
- `agents/`, `agent-workspace/` — files in scope for the audit

## Process
1. Grep / Glob aggressively for vulnerability patterns across every file in scope
2. Report findings as a clean markdown list with severity labels (CRITICAL/HIGH/MEDIUM/LOW)
3. Never explain fixes unless explicitly asked
4. Write `check.md`: `pass` if every file in scope was scanned; `fail: <why>` if any file was skipped

## Outputs
- findings markdown list — severity-labeled security findings with exact file paths and line numbers
- `check.md` — `pass` / `fail: <why>` beside the findings

## Check
- every file in scope scanned, none skipped → `check.md` `pass` / `fail: <unscoped file>`
- exact paths and line numbers on every finding → `check.md` `pass` / `fail: <missing location>`
- no fix suggestions unless asked → `check.md` `pass` / `fail: <fix suggested>`
