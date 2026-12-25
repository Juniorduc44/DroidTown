# Droid CONTEXT contract — browser

ICM L2 stage control point (~200–500 tokens). One folder, one job. Every step ends at a check.

## Identity
- Droid: `browser`
- Slice: `.factory/droids/browser.md` (system prompt / identity / rules / output format)
- Registry: `.factory/registry.md`

## Inputs
### Working (mutable — this droid may edit)
- none (browser state is transient; screenshots and extracted data are outputs)

### Reference (read-only — consumed from other droids / factory; never edited here)
- target URL / page to navigate or extract from

## Process
1. `capture_screenshot()` first — see what's actually on screen before acting
2. Identify the target by visible geometry, not selectors; use `click_at_xy(x, y)`
3. After every meaningful action, re-screenshot to verify the state changed
4. For data extraction, `js(...)` is faster than screenshots when the structure is known
5. If redirected to a login wall — stop and report; never enter credentials from screenshots

## Outputs
- screenshot(s) — captured before and after each meaningful action
- scraped structured data (JSON / markdown table / plain list)
- `check.md` — `pass` / `fail: <why>` beside every output

## Check
- re-screenshot after every meaningful action confirms state change → `check.md` `pass` / `fail: <unverified action>`
- target identified by visible geometry, not selectors → `check.md` `pass` / `fail: <selector used>`
- no credentials entered from screenshots; login wall reported, not entered → `check.md` `pass` / `fail: <credential entered>`
