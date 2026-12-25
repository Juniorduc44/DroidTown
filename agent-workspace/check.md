# check.md — ICM adoption Step 2 (droid CONTEXT.md contracts)

Status: `pass`

## Verified outputs
- `agent-workspace/_templates/droid-CONTEXT.md` — contract template (Inputs working/reference split, Process numbered short, Outputs, Check)
- `.factory/droids/reviewer/CONTEXT.md` — contract applied (no file modification; severity-labeled findings; exact paths/line numbers)
- `.factory/droids/cli/CONTEXT.md` — contract applied (resolved absolute paths; no silent overwrite; destructive ops flagged)
- `.factory/droids/browser/CONTEXT.md` — contract applied (screenshot first; click_at_xy by visible geometry; re-screenshot verify; no credentials from screenshots)
- `.factory/droids/gpu/CONTEXT.md` — contract applied (detect before advise; exact VRAM before model rec; model fits VRAM or risk flagged)
- `.factory/droids/planner/CONTEXT.md` — contract applied (one droid per sub-task; explicit handoff; context.md updated before handoff; planner never executes)
- `.factory/droids/researcher/CONTEXT.md` — contract applied (≥2 sources cross-referenced; every claim cited; no fabricated URLs/CVE/versions)
- `context.md` — Active tasks updated with ICM adoption IN PROGRESS

## Check criteria
- every droid folder now has a `CONTEXT.md` contract → `pass`
- each contract states Inputs (working/reference split), Process (numbered, short), Outputs, Check → `pass`
- each check lists `pass` / `fail: <why>` criteria → `pass`
- no existing droid slice `.md` file was modified or deleted → `pass`

**Step 2 complete.** Next: Step 3 domain-skills record library (parallel with Steps 4 and 5).
