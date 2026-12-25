# ICM Gap Audit — DroidTown

Audit of `.factory/droids/`, `CLAUDE.md`, `context.md`, `registry.md`, and `agent-workspace/` against the ten ICM invariants (from `icm-architect/SKILL.md` and `references/core.md`).

**Invariants:**
1. One folder, one job
2. Small entry file (AGENTS.md routing, ~300–800 tokens)
3. Numbering encodes order
4. Per-folder `CONTEXT.md` contract (Inputs working/reference split, Process, Outputs, Check)
5. Factory vs. product separation
6. Check discipline (every step ends at a check; `check.md` = `pass` or `fail: <why>`)
7. Load only what the step needs (~8 kB token limit per contract + inputs)
8. Plain text, linkable, queryable
9. Status lives on disk
10. Instantiate by copying

**Five-layer context hierarchy (core.md):**
- L0 `AGENTS.md` routing (~300–800 tokens)
- L1 root `CONTEXT.md` routing (~200–500 tokens)
- L2 stage `CONTEXT.md` control point (~200–500 tokens)
- L3 `references/` / `_shared` factory (500–2k)
- L4 output/run artifacts (product)

---

## 1. CLAUDE.md — entry file / L0 routing

**Path:** `/home/coder/DroidTown/CLAUDE.md` (~200 lines)

| Invariant | Status | Detail |
|-----------|--------|--------|
| 1. One folder, one job | PARTIAL | States "one droid, one slice" but CLAUDE.md itself is a monolithic entry (roster + rules + structure + runtime) rather than a small routing file that points down. |
| 2. Small entry file | MISSING | No AGENTS.md-style small routing file (~300–800 tokens). CLAUDE.md carries full content instead of pointing at it. |
| 3. Numbering encodes order | MISSING | No numbering convention anywhere in the project. |
| 4. Per-folder CONTEXT.md contract | MISSING | No `CONTEXT.md` contracts referenced or present. |
| 5. Factory vs. product | MISSING | No factory/product distinction. `.factory/` exists but holds droid slices, not a separation of factory (authoring) from product (running). |
| 6. Check discipline | MISSING | No check.md convention, no "every step ends at a check" rule. |
| 7. ~8 kB token load limit | MISSING | No token budget guidance; CLAUDE.md and context.md both load in full every session. |
| 8. Plain text, linkable, queryable | PARTIAL | Files are plain text and `@` links work, but no generated `_index.md` or catalog of routable entries. |
| 9. Status lives on disk | PARTIAL | context.md holds status in tables, but not as `check.md` files beside outputs. |
| 10. Instantiate by copying | MISSING | No copy-from-template convention for droids, stages, or skills. |

**Gaps in CLAUDE.md:** No ICM invariants referenced; no contract format; no walk test; no stage scaffolding guidance.

---

## 2. context.md — shared state / L1 routing

**Path:** `/home/coder/DroidTown/context.md` (large, growing file)

| Invariant | Status | Detail |
|-----------|--------|--------|
| 1. One folder, one job | PARTIAL | Serves as town state board (active tasks, last activity, environment, handoff log) — multiple jobs in one file. |
| 2. Small entry file | MISSING | No L1 `CONTEXT.md` routing (~200–500 tokens). File is large and accumulates phase history (Local AI Ecosystem Phases 0–10, Qwen 4 35B, etc.). |
| 3. Numbering encodes order | MISSING | No numbering. |
| 4. Per-folder CONTEXT.md contract | MISSING | Not written as a contract (no Inputs/Process/Outputs/Check). |
| 5. Factory vs. product | MISSING | No factory/product separation. |
| 6. Check discipline | MISSING | Status is in a table row, not a `check.md` pass/fail file beside output. |
| 7. ~8 kB token load limit | RISK | File is already large (~200 lines with dense phase history) and grows with every completed task; loads in full every session. |
| 8. Plain text, linkable, queryable | PARTIAL | Plain text; `@` link from CLAUDE.md. No `_index.md` catalog. |
| 9. Status lives on disk | PARTIAL | Table-based status, but not atomic `check.md` verdicts. |
| 10. Instantiate by copying | MISSING | No template for a new context board. |

**Gaps in context.md:** Not an L1 contract; needs splitting into routing (small) + archive (large phase history); needs check.md references; needs per-folder contract pointers.

---

## 3. .factory/registry.md — droid capability map

**Path:** `/home/coder/DroidTown/.factory/registry.md`

| Invariant | Status | Detail |
|-----------|--------|--------|
| 1. One folder, one job | PARTIAL | One file, one job (droid map) — OK. |
| 2. Small entry file | PARTIAL | Small enough, but not a `CONTEXT.md` contract; it's a registry/catalog. |
| 3. Numbering encodes order | MISSING | No numbering. |
| 4. Per-folder CONTEXT.md contract | MISSING | No Inputs/Process/Outputs/Check format. |
| 5. Factory vs. product | PARTIAL | `.factory/` suggests factory, but registry mixes capability map + model routing + add-droid steps. |
| 6. Check discipline | MISSING | No check.md. |
| 7. ~8 kB token load limit | OK | Small file. |
| 8. Plain text, linkable, queryable | OK | Plain text, `@`-referenceable from CLAUDE.md. |
| 9. Status lives on disk | MISSING | No status; it's a static map. |
| 10. Instantiate by copying | MISSING | No template. |

**Gaps in registry.md:** Not a contract; missing check.md; no numbering; no factory/product boundary.

---

## 4. Droid slices (.factory/droids/*.md)

All six slices have YAML frontmatter (`name`, `description`, `model`, `tools`) and contain identity, tool list, rules, and output format. That matches ICM's "one droid, one slice" spirit. Gaps below apply to all six unless noted.

**Paths:**
- `/home/coder/DroidTown/.factory/droids/reviewer.md`
- `/home/coder/DroidTown/.factory/droids/cli.md`
- `/home/coder/DroidTown/.factory/droids/browser.md`
- `/home/coder/DroidTown/.factory/droids/gpu.md`
- `/home/coder/DroidTown/.factory/droids/planner.md`
- `/home/coder/DroidTown/.factory/droids/researcher.md`

| Invariant | Status | Detail |
|-----------|--------|--------|
| 1. One folder, one job | PARTIAL | Each slice is one droid's job, but they are flat `.md` files, not working folders with internal `CONTEXT.md` + `references/` + `output/`. |
| 2. Small entry file | PARTIAL | Slices are self-contained; none delegate to a smaller routing file. |
| 3. Numbering encodes order | MISSING | No numbered stages within any droid's scope. |
| 4. Per-folder CONTEXT.md contract | MISSING | No `CONTEXT.md` inside any droid folder. No explicit Inputs (working/reference split), Process, Outputs, Check. |
| 5. Factory vs. product | MISSING | Slices contain both authoring guidance (rules) and product (output format) mixed together. |
| 6. Check discipline | MISSING | No `check.md` convention; no "every step ends at a check" rule in any slice. |
| 7. ~8 kB token load limit | OK | Each slice is small and loadable individually. |
| 8. Plain text, linkable, queryable | OK | Plain text, `@`-referenceable. |
| 9. Status lives on disk | MISSING | Status lives in context.md table, not beside droid output as `check.md`. |
| 10. Instantiate by copying | MISSING | No copy-from-template for a new droid slice beyond the manual steps in registry.md. |

**Per-slice notes:**
- `reviewer.md` — security-only mandate; has no ICM contract (inputs/outputs/check). Does not reference ICM invariants.
- `cli.md` — has tool list and output format; no contract; no check.md.
- `browser.md` — has approach steps and rules; no contract; no check.md.
- `gpu.md` — has detection sequence and tuning table; no contract; no check.md.
- `planner.md` — has planning process (parse/map/sequence/write/handoff) which mirrors ICM sequencing, but no contract; no check.md.
- `researcher.md` — has approach and CVE pattern; no contract; no check.md.

---

## 5. agent-workspace/

**Path:** `/home/coder/DroidTown/agent-workspace/`

| Item | Status | Detail |
|------|--------|--------|
| `agent_helpers.py` | EXISTS | Has `write_report`, `load_skill`/`save_skill`/`list_skills`, `run`/`run_ok`, `update_context_task`. |
| `domain-skills/` | EMPTY | Directory exists but contains no skills, no `_templates/`, no `record-template/`, no `_index.md`. |

| Invariant | Status | Detail |
|-----------|--------|--------|
| 1. One folder, one job | PARTIAL | `agent-workspace/` holds helpers + domain skills; `agent_helpers.py` is shared code, not a contract. |
| 2. Small entry file | MISSING | No entry/catalog file for the workspace. |
| 3. Numbering encodes order | MISSING | No numbering. |
| 4. Per-folder CONTEXT.md contract | MISSING | No `CONTEXT.md` in `agent-workspace/` or `domain-skills/`. |
| 5. Factory vs. product | MISSING | `_templates/` missing; templates and records not separated. |
| 6. Check discipline | MISSING | `update_context_task` writes to a table, not `check.md`. |
| 7. ~8 kB token load limit | OK | Small helpers file. |
| 8. Plain text, linkable, queryable | MISSING | No `_index.md` catalog; skills not indexed. |
| 9. Status lives on disk | MISSING | No per-skill status line (briefed → active → archived). |
| 10. Instantiate by copying | MISSING | No `record-template/` to copy from. |

**Gaps in agent-workspace/:** Empty `domain-skills/` with no record template, no `_index.md`, no status convention; no `_templates/` folder; no workspace entry/catalog.

---

## 6. Compiled gap list (backlog for Steps 2–7)

| # | Gap | File(s) | Invariant | Severity |
|---|-----|---------|-----------|----------|
| G1 | No AGENTS.md-style small L0 entry routing file (~300–800 tokens) | `CLAUDE.md` | 2 | HIGH |
| G2 | No per-folder `CONTEXT.md` contracts (Inputs working/reference, Process, Outputs, Check) | `.factory/droids/*`, `agent-workspace/`, root | 4 | HIGH |
| G3 | No `check.md` check-discipline convention anywhere | all | 6 | HIGH |
| G4 | `context.md` is a large accumulating state board, not a small L1 contract (~200–500 tokens) | `context.md` | 2, 7 | HIGH |
| G5 | `domain-skills/` empty — no record template, no `_index.md`, no status convention | `agent-workspace/domain-skills/` | 1, 8, 9, 10 | HIGH |
| G6 | No `_templates/` folder (record template, droid-CONTEXT template) | `agent-workspace/` | 5, 10 | HIGH |
| G7 | No numbering convention (`NN_kebab-name` stages) anywhere | all | 3 | MEDIUM |
| G8 | No factory vs. product separation (templates separate from records/runs) | all | 5 | MEDIUM |
| G9 | Droid slices are flat `.md` files, not working folders with internal `CONTEXT.md`/`references/`/`output/` | `.factory/droids/*` | 1, 4 | MEDIUM |
| G10 | No ~8 kB token load-limit guidance | `CLAUDE.md`, `context.md` | 7 | MEDIUM |
| G11 | No `_index.md` catalog for routable entries / domain skills | `agent-workspace/` | 8 | MEDIUM |
| G12 | No walk test or instantiation-by-copying convention | `CLAUDE.md` | 10 | LOW |
| G13 | `CLAUDE.md` mixes entry routing + full droid roster + rules + structure tree | `CLAUDE.md` | 1 | LOW |

**Total: 13 gaps. 3 HIGH, 6 MEDIUM, 4 LOW.**

---

## Check — step 1.1 (entry-file audit)

**Check:** `pass` — all three entry/state files (`CLAUDE.md`, `context.md`, `registry.md`) audited against all ten invariants; gap list compiled with file paths and severity.

**Next:** Step 2 — write `agent-workspace/_templates/droid-CONTEXT.md` contract template, then apply a `CONTEXT.md` to each of the six droid folders.
