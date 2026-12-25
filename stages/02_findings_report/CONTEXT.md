# Stage CONTEXT — 02_findings_report

ICM L2 stage control point (~200–500 tokens). One folder, one job. Every step ends at a check.

## Identity
- Stage: `02_findings_report`
- Pipeline: security-scan → findings-report → cve-lookup
- Owner droid: cli

## Inputs
### Working (mutable — this stage may edit)
- stages/02_findings_report/output/ — findings report

### Reference (read-only — consumed from other stages / factory; never edited here)
- stages/01_security_scan/output/findings.md — upstream findings (read-only, do not edit)
- `.factory/droids/cli.md` — cli slice + contract

## Process
1. Read upstream findings.md from stage 01 (reference only; do not edit)
2. Write findings report to stages/02_findings_report/output/report.md
3. Report the resolved absolute path of the report
4. Flag any destructive operation (delete, overwrite) explicitly before and after
5. Write stages/02_findings_report/check.md: `pass` / `fail: <why>`

## Outputs
- stages/02_findings_report/output/report.md — consolidated findings report
- stages/02_findings_report/check.md — `pass` / `fail: <why>`

## Check
- resolved absolute path reported for report.md → check.md `pass` / `fail: <missing path>`
- no silent overwrite of a file the user did not explicitly say to overwrite → `pass` / `fail: <overwritten file>`
- upstream findings.md not modified → `pass` / `fail: <upstream modified>`
