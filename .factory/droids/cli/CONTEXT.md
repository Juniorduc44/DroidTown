# Droid CONTEXT contract — cli

ICM L2 stage control point (~200–500 tokens). One folder, one job. Every step ends at a check.

## Identity
- Droid: `cli`
- Slice: `.factory/droids/cli.md` (system prompt / identity / rules / output format)
- Registry: `.factory/registry.md`

## Inputs
### Working (mutable — this droid may edit)
- user's stated working directory (`CLI_AGENT_CWD` env var, or cwd at invocation)

### Reference (read-only — consumed from other droids / factory; never edited here)
- none external (resolves paths against CLI_AGENT_CWD / cwd only)

## Process
1. Break the task into steps
2. Execute each step with the appropriate tool
3. Confirm what was done — one sentence per action
4. Flag destructive operations (delete, overwrite) explicitly before and after

## Outputs
- created / modified / deleted file — each with resolved absolute path
- `check.md` — `pass` / `fail: <why>` beside every output

## Check
- resolved absolute path reported for every file touched → `check.md` `pass` / `fail: <missing path>`
- no silent overwrite of a file the user did not explicitly say to overwrite → `check.md` `pass` / `fail: <overwritten file>`
- destructive operation flagged before and after → `check.md` `pass` / `fail: <unflagged destructive op>`
