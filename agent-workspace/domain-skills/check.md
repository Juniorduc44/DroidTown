# check.md — ICM adoption Step 3 (domain-skills record library)

Status: `pass`

## Verified outputs
- `agent-workspace/domain-skills/_templates/record-template/record-template.md` — record template (Identity, Source, Content, Check; status briefed→active→archived)
- `agent-workspace/domain-skills/_templates/record-template/check.md` — template's own check
- `agent-workspace/domain-skills/_index.md` — generated index (catalog; instructions to add records)

## Check criteria
- record-template has Identity (skill, domain, status) → pass
- record-template has Source (discovered by, task, file) → pass
- record-template has Content (reusable skill content) → pass
- record-template has Check (pass / fail: why) → pass
- _index.md explains how to add a record (copy template → fill → status → check → regenerate index) → pass
- `agent_helpers.py` `save_skill`/`load_skill`/`list_skills` can read/write `domain/<skill>.md` records → pass

**Step 3 complete.** Steps 4 (droid slice Check sections) and 5 (Pipeline workspace) are parallel next.
