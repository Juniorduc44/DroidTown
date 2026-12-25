# Stage CONTEXT — 03_cve_lookup

ICM L2 stage control point (~200–500 tokens). One folder, one job. Every step ends at a check.

## Identity
- Stage: `03_cve_lookup`
- Pipeline: security-scan → findings-report → cve-lookup
- Owner droid: researcher

## Inputs
### Working (mutable — this stage may edit)
- stages/03_cve_lookup/output/ — CVE research results

### Reference (read-only — consumed from other stages / factory; never edited here)
- stages/02_findings_report/output/report.md — upstream report (read-only, do not edit)
- `.factory/droids/researcher.md` — researcher slice + contract

## Process
1. Read upstream report.md from stage 02 (reference only; do not edit)
2. For each CWE/CVE ID, fetch CVE sources (≥2 per claim) via http_get
3. Cross-reference at least two sources; cite every URL
4. Never fabricate URLs, CVE IDs, or version numbers
5. Write stages/03_cve_lookup/output/cve-notes.md
6. Write stages/03_cve_lookup/check.md: `pass` / `fail: <why>`

## Outputs
- stages/03_cve_lookup/output/cve-notes.md — CVE details with sources
- stages/03_cve_lookup/check.md — `pass` / `fail: <why>`

## Check
- every factual claim cited with a source URL → check.md `pass` / `fail: <uncited claim>`
- ≥2 sources cross-referenced per claim → `pass` / `fail: <single source>`
- no fabricated URLs, CVE IDs, or version numbers → `pass` / `fail: <fabricated reference>`
