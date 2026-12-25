# ICM Adoption Report — DroidTown

**Project:** DroidTown  
**Location:** `/home/coder/DroidTown`  
**Date:** 2026-12-25  
**Scope:** Adoption of the Interpretable Context Methodology (ICM) into the DroidTown AI-droid town  
**Status:** COMPLETE (all 7 steps)  
**Author:** Claude Code (acting as the Planner droid and each droid in turn)

---

## 1. What this report is

This is the single source of truth for everything done to adopt ICM into DroidTown. It plainly explains:

- the roadmap taken,
- the todo list with every item checked off,
- what now exists in the project (with exact file paths),
- how to verify consistency,
- how to send an AI into the project to check it out.

If anything in this report does not match the files on disk, treat the files as authoritative and report the discrepancy.

---

## 2. What ICM is (in this project)

ICM = Interpretable Context Methodology. Ten invariants:

1. One folder, one job.
2. Small entry file (`AGENTS.md`-style) routing 300–800 tokens.
3. Numbering encodes order (`01_`, `02_`, …).
4. Per-working-folder `CONTEXT.md` contract: inputs split into working (mutable) vs reference (read-only), Process numbered short, Outputs, Check.
5. Factory vs product separation (`.factory/` droid slices vs `stages/` product output).
6. Every step ends at a `check.md`: `pass` / `fail: <why>`; a `fail` stops the run.
7. Load only what the step needs (~8k tokens).
8. Plain text, linkable, queryable.
9. Status lives on disk.
10. Instantiate by copying.

Five ICM forms used: Pipeline (`stages/`), Record library (`agent-workspace/domain-skills/`), Knowledge bundle, Context map, System map.

Walk test: a cold agent with no memory must answer "where am I" and "where do I go" from the entry file plus ≤2 more reads. Status stated purely from disk; fix by splitting/moving files, never adding explanation.

---

## 3. Roadmap taken (7 steps)

| Step | Title | Droid responsible | Status |
|------|-------|-------------------|--------|
| 1 | Gap audit — compare DroidTown against the ten ICM invariants | reviewer | COMPLETE |
| 2 | Droid `CONTEXT.md` contracts — one per droid + template | planner | COMPLETE |
| 3 | Domain-skills record library — `_templates/record-template/` + `_index.md` | planner | COMPLETE |
| 4 | Add `## Check` contract sections to all six droid slices | planner | COMPLETE |
| 5 | Scaffold numbered Pipeline workspace — `stages/01_ → 02_ → 03_` | planner | COMPLETE |
| 6 | Walk test on `CLAUDE.md` + `context.md` | planner | COMPLETE |
| 7 | Wire ICM stages into the CLI entrypoint (`cli`) | cli | COMPLETE |

Execution order: `1 → 2 → 6 → 7` (serial); steps `3, 4, 5` ran in parallel after step 2. All seven are now done.

---

## 4. Todo list — everything checked off

### Step 1 — Gap audit
- [x] Read `CLAUDE.md`, `context.md`, `.factory/registry.md`, all six droid slices, `agent-workspace/agent_helpers.py`
- [x] Audited each against the ten ICM invariants
- [x] Compiled 13-gap list (3 HIGH, 6 MEDIUM, 4 LOW)
- [x] Wrote `agent-workspace/icm-gap-audit.md`
- [x] Logged "ICM adoption: IN PROGRESS" in `context.md` Active tasks

### Step 2 — Droid `CONTEXT.md` contracts
- [x] Wrote `agent-workspace/_templates/droid-CONTEXT.md` (L2 contract template)
- [x] Wrote `.factory/droids/reviewer/CONTEXT.md`
- [x] Wrote `.factory/droids/cli/CONTEXT.md`
- [x] Wrote `.factory/droids/browser/CONTEXT.md`
- [x] Wrote `.factory/droids/gpu/CONTEXT.md`
- [x] Wrote `.factory/droids/planner/CONTEXT.md`
- [x] Wrote `.factory/droids/researcher/CONTEXT.md`
- [x] Verified: Inputs (working/reference split), Process (numbered short), Outputs, Check all present
- [x] Verified: no droid slice `.md` was modified (only new `CONTEXT.md` files added)
- [x] Wrote `agent-workspace/check.md` — `pass`

### Step 3 — Domain-skills record library
- [x] Wrote `agent-workspace/domain-skills/_templates/record-template/record-template.md` (Identity / Source / Content / Check)
- [x] Wrote `agent-workspace/domain-skills/_templates/record-template/check.md` — `pass`
- [x] Wrote `agent-workspace/domain-skills/_index.md` (generated catalog of all domain-skill records)
- [x] Verified compatibility with `agent_helpers.py` save_skill / load_skill / list_skills
- [x] Wrote `agent-workspace/domain-skills/check.md` — `pass`

### Step 4 — Droid slice `## Check` sections
- [x] `.factory/droids/reviewer.md` — Check: scan all files, exact paths/line numbers, no fixes unless asked, fail stops run
- [x] `.factory/droids/cli.md` — Check: absolute paths reported, no silent overwrite, destructive ops flagged, fail stops run
- [x] `.factory/droids/browser.md` — Check: re-screenshot verify state change, visible geometry not selectors, no credentials from screenshots, fail stops run
- [x] `.factory/droids/gpu.md` — Check: VRAM reported before model rec, model fits VRAM or risk flagged, detect before advise, fail stops run
- [x] `.factory/droids/planner.md` — Check: one droid per sub-task, explicit handoff, context.md updated before handoff, planner never executes, fail stops run
- [x] `.factory/droids/researcher.md` — Check: every claim cited, ≥2 sources cross-referenced, no fabricated references, errors/paywalls reported, fail stops run
- [x] Wrote `agent-workspace/check-icm-step4.md` — `pass`

### Step 5 — Numbered Pipeline workspace
- [x] `stages/01_security_scan/CONTEXT.md`, `references/README.md`, `output/README.md`
- [x] `stages/02_findings_report/CONTEXT.md`, `references/README.md`, `output/README.md`
- [x] `stages/03_cve_lookup/CONTEXT.md`, `references/README.md`, `output/README.md`
- [x] Pipeline order: security-scan (reviewer) → findings-report (cli) → cve-lookup (researcher)
- [x] Each stage: Identity / Inputs (working vs reference) / Process / Outputs / Check

### Step 6 — Walk test on `CLAUDE.md` + `context.md`
- [x] Entry file `CLAUDE.md` answers "where am I" (project, root, droid roster, shared state, agent workspace)
- [x] `context.md` answers "where do I go" (Active tasks, Last droid activity, output locations)
- [x] Entry + 1 droid slice = entry + ≤2 reads satisfies walk test
- [x] Status stated purely from disk; no fix needed
- [x] Wrote `agent-workspace/check-icm-step6.md` — `pass`

### Step 7 — Wire ICM stages into CLI entrypoint (`cli`)
- [x] Added `STAGES_DIR` variable pointing at `stages/`
- [x] Added `--list-stages` — lists `stages/NN_name/` with CONTEXT.md / check.md status
- [x] Added `--stage N` — shows stage N's `CONTEXT.md` contract (read-only)
- [x] Added `--pipeline` — validates stages in numeric order; missing `CONTEXT.md` = FAIL stops run; pending check.md reported; pass = all stages pass
- [x] Updated `print_usage` and `Usage:` line
- [x] Verified `bash -n cli` syntax OK
- [x] Verified `--list-stages`, `--stage 01`, `--pipeline` all run correctly
- [x] `CLI_AGENT_CWD` already preserved at line 88 (relative paths resolve from launch directory)

### Context board update
- [x] `context.md` Active tasks: ICM adoption marked COMPLETE with full 7-step summary
- [x] `context.md` Last droid activity table and handoff log unchanged (not part of this task)

---

## 5. What now exists in the project (evidence for consistency checks)

### New files created

**Pipeline stages (`stages/`):**
```
stages/01_security_scan/CONTEXT.md
stages/01_security_scan/references/README.md
stages/01_security_scan/output/README.md
stages/02_findings_report/CONTEXT.md
stages/02_findings_report/references/README.md
stages/02_findings_report/output/README.md
stages/03_cve_lookup/CONTEXT.md
stages/03_cve_lookup/references/README.md
stages/03_cve_lookup/output/README.md
```

**Droid contracts (new, read-only — slices not modified):**
```
.factory/droids/reviewer/CONTEXT.md
.factory/droids/cli/CONTEXT.md
.factory/droids/browser/CONTEXT.md
.factory/droids/gpu/CONTEXT.md
.factory/droids/planner/CONTEXT.md
.factory/droids/researcher/CONTEXT.md
```

**Record library:**
```
agent-workspace/domain-skills/_templates/record-template/record-template.md
agent-workspace/domain-skills/_templates/record-template/check.md
agent-workspace/domain-skills/_index.md
agent-workspace/domain-skills/check.md
```

**Contract template:**
```
agent-workspace/_templates/droid-CONTEXT.md
```

**Step check logs:**
```
agent-workspace/check.md                    (Step 2)
agent-workspace/check-icm-step4.md          (Step 4)
agent-workspace/check-icm-step6.md          (Step 6)
```

**Gap audit:**
```
agent-workspace/icm-gap-audit.md
```

**This report:**
```
ICM_ADOPTION_REPORT.md   (project root — put here so it is easy to find)
```

### Modified files

| File | Change |
|------|--------|
| `.factory/droids/reviewer.md` | Appended `## Check` section |
| `.factory/droids/cli.md` | Appended `## Check` section |
| `.factory/droids/browser.md` | Appended `## Check` section |
| `.factory/droids/gpu.md` | Appended `## Check` section |
| `.factory/droids/planner.md` | Appended `## Check` section |
| `.factory/droids/researcher.md` | Appended `## Check` section |
| `cli` | Added `STAGES_DIR`, `--list-stages`, `--stage N`, `--pipeline`, updated usage |
| `context.md` | ICM adoption Active tasks entry updated to COMPLETE |

### Unchanged files (confirmed not touched)

- All six droid slices' existing content (only `## Check` sections appended)
- `CLAUDE.md`
- `context.md` Active tasks rows other than ICM adoption
- `agent-workspace/agent_helpers.py`
- `.factory/registry.md`

---

## 6. Droid-by-droid summary (who owns what now)

| Droid | Slice | Contract | Check stage | Pipeline stage |
|-------|-------|----------|-------------|----------------|
| reviewer | `.factory/droids/reviewer.md` | `.factory/droids/reviewer/CONTEXT.md` | Step 4 | `01_security_scan` |
| cli | `.factory/droids/cli.md` | `.factory/droids/cli/CONTEXT.md` | Step 4 | `02_findings_report` |
| browser | `.factory/droids/browser.md` | `.factory/droids/browser/CONTEXT.md` | Step 4 | — |
| gpu | `.factory/droids/gpu.md` | `.factory/droids/gpu/CONTEXT.md` | Step 4 | — |
| planner | `.factory/droids/planner.md` | `.factory/droids/planner/CONTEXT.md` | Step 4 | — |
| researcher | `.factory/droids/researcher.md` | `.factory/droids/researcher/CONTEXT.md` | Step 4 | `03_cve_lookup` |

---

## 7. Pipeline stage reference (for sending an AI in)

**Stage 01 — `stages/01_security_scan`** (reviewer)
- Contract: `stages/01_security_scan/CONTEXT.md`
- Read-only inputs: `.factory/droids/reviewer.md`, `CLAUDE.md`, `context.md`, target scan paths
- Mutable output: `stages/01_security_scan/output/`
- Expected output: `findings.md` + `check.md`
- Check: every file in scope scanned; exact paths/line numbers; no fixes unless asked

**Stage 02 — `stages/02_findings_report`** (cli)
- Contract: `stages/02_findings_report/CONTEXT.md`
- Read-only input: `stages/01_security_scan/output/findings.md` (never edited)
- Mutable output: `stages/02_findings_report/output/`
- Expected output: `report.md` + `check.md`
- Check: absolute path reported; no silent overwrite; upstream not modified

**Stage 03 — `stages/03_cve_lookup`** (researcher)
- Contract: `stages/03_cve_lookup/CONTEXT.md`
- Read-only input: `stages/02_findings_report/output/report.md` (never edited)
- Mutable output: `stages/03_cve_lookup/output/`
- Expected output: `cve-notes.md` + `check.md`
- Check: every claim cited with source URL; ≥2 sources per claim; no fabricated URLs/CVE IDs/versions

**Entry point:** `./cli --pipeline` validates all stages in order; `./cli --list-stages` lists them; `./cli --stage N` shows a stage's contract.

---

## 8. Security constraints preserved (verbatim)

- **Reviewer:** never modifies any files; never explains fixes unless asked; reports exact file paths and line numbers; scans every file in scope, none skipped.
- **CLI:** resolves paths from `CLI_AGENT_CWD`/cwd; never silently overwrites; flags destructive operations (delete/overwrite) before and after; reports resolved absolute paths.
- **Browser:** captures screenshot first; clicks by visible geometry (not selectors); re-screenshots after every meaningful action; login wall → stop and report, never enters credentials from screenshots.
- **GPU:** detects before advising; reports exact VRAM (total/free) before any model recommendation; never recommends a model that won't fit without flagging risk.
- **Planner:** never performs file edits/shell commands/browser actions itself; names receiving droid explicitly; updates `context.md` before handoff; single-droid tasks stop planning.
- **Researcher:** ≥2 sources cross-referenced per claim; cites every source with URL; never fabricates URLs/CVE IDs/version numbers; reports errors/paywalls and tries an alternative source.
- **All droids:** every step ends at `check.md`; `pass` / `fail: <why>`; a `fail` stops the run, do not proceed.

---

## 9. How to verify consistency (send an AI in)

1. **Open the entry file:** read `CLAUDE.md` — confirms DroidTown identity, droid roster, shared state (`@context.md`), agent workspace (`agent-workspace/`).
2. **Read the state board:** read `context.md` — Active tasks shows "ICM adoption: COMPLETE" with all 7 steps listed; Last droid activity table shows each droid's status and output location.
3. **Confirm the pipeline:** run `./cli --list-stages` — should show `01_security_scan`, `02_findings_report`, `03_cve_lookup`, each with `CONTEXT.md: present`.
4. **Confirm pipeline validation:** run `./cli --pipeline` — should report `0 pass, 3 pending, 0 failed` (stages not yet executed, which is expected; contracts exist).
5. **Spot-check a droid contract:** read `.factory/droids/reviewer/CONTEXT.md` — should have Identity / Inputs / Process / Outputs / Check sections.
6. **Spot-check a droid slice Check section:** read `.factory/droids/cli.md` and scroll to `## Check` — should have pass / `fail: <why>` criteria with "fail stops the run."
7. **Spot-check the record library:** read `agent-workspace/domain-skills/_index.md` — should catalog domain-skill records; `record-template.md` should define Identity / Source / Content / Check.
8. **Compare this report to disk:** every file path listed in Section 5 should exist; every "Modified files" entry should show the described change; no file listed in "Unchanged files" should have been modified.

If any check above does not match what is on disk, the files on disk are authoritative — report the mismatch.

---

## 10. Where this report lives

**Primary:** `/home/coder/DroidTown/ICM_ADOPTION_REPORT.md` (project root — placed here so it is the first thing anyone sees when entering the project)

**Referenced from:** `context.md` Active tasks (ICM adoption row) and `agent-workspace/icm-gap-audit.md` (the Step 1 gap audit that preceded this work).

Send an AI into the project with: read `CLAUDE.md`, then `context.md`, then this report (`ICM_ADOPTION_REPORT.md`), then run `./cli --list-stages` and `./cli --pipeline`.
