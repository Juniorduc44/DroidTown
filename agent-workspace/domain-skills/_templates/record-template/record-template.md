# Domain-skill record template

Copy this folder (`cp -r _templates/record-template/ records/<skill-name>/`) to instantiate a new domain-skill record. Status line: `briefed → active → archived`.

## Identity
- Skill: `<skill-name>`
- Domain: `<domain>`
- Status: `briefed` ← set to `active` when first used; `archived` when superseded

## Source
- Discovered by: `<droid-name>`
- Task: `<task that produced this skill>`
- File: `agent-workspace/domain-skills/<domain>/<skill-name>.md`

## Content
`<reusable skill content: what the droid learned, how to apply it, why it matters>`

## Check
- status line set to one of briefed / active / archived → check.md `pass` / `fail: <bad status>`
- source (droid, task, file) all filled in → check.md `pass` / `fail: <missing source>`
- content is reusable by other droids, not task-specific only → check.md `pass` / `fail: <not reusable>`
