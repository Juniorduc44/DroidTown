# check.md — ICM adoption Step 4 (droid slice Check contract sections)

Status: `pass`

## Verified outputs
- `.factory/droids/reviewer.md` — `## Check` section added (scan all files; exact paths/line numbers; no fixes unless asked; fail stops run)
- `.factory/droids/cli.md` — `## Check` section added (absolute paths reported; no silent overwrite; destructive ops flagged)
- `.factory/droids/browser.md` — `## Check` section added (re-screenshot verify; visible geometry not selectors; no credentials from screenshots)
- `.factory/droids/gpu.md` — `## Check` section added (VRAM before model rec; model fits VRAM or risk flagged; detect before advise)
- `.factory/droids/planner.md` — `## Check` section added (one droid per sub-task; explicit handoff; context.md updated before handoff; planner never executes)
- `.factory/droids/researcher.md` — `## Check` section added (every claim cited; ≥2 sources cross-referenced; no fabricated references; errors reported)

## Check criteria
- each droid slice has a `## Check` section with pass / fail: <why> criteria → pass
- each criterion names a concrete failure mode → pass
- "a fail stops the run, do not proceed" stated in each → pass
- no existing slice content was altered, only Check sections appended → pass

**Step 4 complete.** Step 5 (numbered Pipeline workspace) next; Steps 6 (walk test) and 7 (CLI integration) serial after.
