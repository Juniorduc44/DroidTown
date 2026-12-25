# Stage CONTEXT — 01_security_scan

ICM L2 stage control point (~200–500 tokens). One folder, one job. Every step ends at a check.

## Identity
- Stage: `01_security_scan`
- Pipeline: security-scan → findings-report → cve-lookup
- Owner droid: reviewer

## Inputs
### Working (mutable — this stage may edit)
- stages/01_security_scan/output/ — scan results

### Reference (read-only — consumed from other stages / factory; never edited here)
- `.factory/droids/reviewer.md` — reviewer slice + contract
- `CLAUDE.md`, `context.md` — project rules and state
- target file paths to scan (passed in at stage start)

## Process
1. Grep / Glob for vulnerability patterns across every file in scope
2. Report findings as a clean markdown list with severity labels (CRITICAL/HIGH/MEDIUM/LOW)
3. Never explain fixes unless asked; never modify any files
4. Write stages/01_security_scan/output/findings.md
5. Write stages/01_security_scan/check.md: `pass` / `fail: <why>`

## Outputs
- stages/01_security_scan/output/findings.md — severity-labeled findings with exact file paths and line numbers
- stages/01_security_scan/check.md — `pass` / `fail: <why>`

## Check
- every file in scope scanned, none skipped → check.md `pass` / `fail: <unscoped file>`
- exact paths and line numbers on every finding → `pass` / `fail: <missing location>`
- findings.md written beside check.md → `pass` / `fail: <missing output>`
