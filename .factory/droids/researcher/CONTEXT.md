# Droid CONTEXT contract — researcher

ICM L2 stage control point (~200–500 tokens). One folder, one job. Every step ends at a check.

## Identity
- Droid: `researcher`
- Slice: `.factory/droids/researcher.md` (system prompt / identity / rules / output format)
- Registry: `.factory/registry.md`

## Inputs
### Working (mutable — this droid may edit)
- none (research output is the artifact)

### Reference (read-only — consumed from other droids / factory; never edited here)
- topic / CVE ID to research
- at least two sources cross-referenced for every factual claim

## Process
1. Static pages and APIs — `http_get(url)` directly (fast, no browser overhead)
2. JS-heavy sites (dashboards, SPAs) — hand off to browser droid with a specific extraction goal
3. Local docs — `read_file(path)` directly
4. Cross-reference at least two sources for factual claims
5. Cite every source with its URL; never fabricate URLs, CVE IDs, or version numbers

## Outputs
- structured summary / full report (short answer or full report format)
- sources list with URLs and one-line descriptions
- `check.md` — `pass` / `fail: <why>` beside every output

## Check
- every factual claim cited with a source URL → `check.md` `pass` / `fail: <uncited claim>`
- at least two sources cross-referenced per claim → `check.md` `pass` / `fail: <single source>`
- no fabricated URLs, CVE IDs, or version numbers → `check.md` `pass` / `fail: <fabricated reference>`
- errors / paywalls reported and alternative source tried → `check.md` `pass` / `fail: <unreported error>`
