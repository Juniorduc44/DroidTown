# Droid CONTEXT contract — <droid-name>

ICM L2 stage control point (~200–500 tokens). One folder, one job. Every step ends at a check.

## Identity
- Droid: `<droid-name>`
- Slice: `.factory/droids/<droid-name>.md` (system prompt / identity / rules / output format)
- Registry: `.factory/registry.md`

## Inputs
### Working (mutable — this droid may edit)
- `<path this droid owns and writes>`

### Reference (read-only — consumed from other droids / factory; never edited here)
- `<path this droid reads only>`

## Process
1. `<short step>`
2. `<short step>`
3. `<short step>`

## Outputs
- `<artifact path>` — `<description>`
- `check.md` — `pass` or `fail: <why>` written beside every output

## Check
- `<acceptance criterion>` → `check.md` `pass` / `fail: <why>`
- `<acceptance criterion>` → `check.md` `pass` / `fail: <why>`
