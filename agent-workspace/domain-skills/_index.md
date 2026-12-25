# Domain-skill records index

Generated `_index.md` — catalog of all domain-skill records. Status lives on disk; each record's status line is `briefed → active → archived`.

## Records
_(none yet — copy `_templates/record-template/` into `records/<skill-name>/` to add the first record)_

## How to add a record
1. `cp -r agent-workspace/domain-skills/_templates/record-template/ agent-workspace/domain-skills/records/<skill-name>/`
2. Fill in Identity, Source, Content, Check in `records/<skill-name>/record-template.md`
3. Set status line: `briefed` → `active` (first use) → `archived` (superseded)
4. Write `records/<skill-name>/check.md`: `pass` / `fail: <why>`
5. Regenerate this `_index.md` to list the new record
