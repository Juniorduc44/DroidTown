# Droid CONTEXT contract — planner

ICM L2 stage control point (~200–500 tokens). One folder, one job. Every step ends at a check.

## Identity
- Droid: `planner`
- Slice: `.factory/droids/planner.md` (system prompt / identity / rules / output format)
- Registry: `.factory/registry.md`

## Inputs
### Working (mutable — this droid may edit)
- `context.md` Active tasks table and Droid handoff log

### Reference (read-only — consumed from other droids / factory; never edited here)
- task request to plan
- `.factory/registry.md` — droid-to-task mapping table

## Process
1. Parse the task — identify all distinct sub-tasks
2. Map each sub-task to exactly one droid from the registry
3. Sequence — parallel where possible, serial where dependent
4. Write a numbered execution plan
5. Update `context.md` Active tasks table before handing off
6. Hand off — state clearly which droid runs first and what its input is

## Outputs
- numbered execution plan (`## Plan: <task title>`)
- `context.md` Active tasks table updated
- handoff line naming the receiving droid explicitly
- `check.md` — `pass` / `fail: <why>` beside every output

## Check
- every sub-task mapped to exactly one droid → `check.md` `pass` / `fail: <unmapped sub-task>`
- receiving droid named explicitly in the handoff line → `check.md` `pass` / `fail: <unnamed droid>`
- context.md Active tasks updated before handoff → `check.md` `pass` / `fail: <context not updated>`
- planner did not execute any task itself → `check.md` `pass` / `fail: <planner executed task>`
