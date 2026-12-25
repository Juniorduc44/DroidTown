# Coding Agent Workflow — Headless Software Engineering

Headless, template-driven workflow for autonomous coding tasks: triage → plan → implement → test → review → commit. Run entirely without a GUI; every step is evidenced by logs, exit codes, or test outputs.

## Entry criteria
- Task exists as an issue/note with: title, description, acceptance criteria, definition of done.
- Working tree is clean; branch `claude` is up to date with `origin/claude`.

## Steps

1. **Triage.** Read the task. Confirm scope and acceptance criteria. Flag anything ambiguous instead of guessing.
2. **Plan.** Write a numbered plan mapping each sub-task to the correct droid/tool (reviewer = security audit, cli = file/shell, browser = web, gpu = GPU/Ollama, researcher = research, planner = coordination). Update `context.md` Active tasks.
3. **Implement.** Make the smallest change that satisfies the acceptance criteria. No unrelated refactors. Record every file touched with its absolute path.
4. **Test.** Run every affected smoke test end-to-end against live backends (Ollama `:11434`, llama-server `:11435`, Blender headless, Xvfb/x11vnc `:99`). Capture exit codes and full outputs.
5. **Review.** Apply the security reviewer rules to every changed file: hardcoded credentials, SQL injection, unsafe code execution (`eval`/`exec`/`os.system`/`subprocess shell=True`), weak cryptography, disabled TLS, permissive CORS, missing auth, directory traversal/SSRF, secrets in logs or errors. Fix or document findings.
6. **Lint/compile.** `python3 -m py_compile` on every changed Python file. Fix syntax errors before committing.
7. **Commit.** Detailed commit message referencing the phase/task; end with `Co-Authored-By: Claude Code <noreply@anthropic.com>`. Push to `origin/claude` regularly. Never commit secrets (`.env`, credentials, keys).
8. **Close.** Update `context.md` (Last droid activity + handoff log). Record deviations from the plan and measured numbers (timings, VRAM, exit codes) in `state/` artifacts.

## Definition of done
- All acceptance criteria met, evidenced by test outputs or logs.
- Working tree committed and pushed to `origin/claude`.
- `context.md` updated.

## Rules
- Destructive operations (delete/overwrite) are flagged before and after execution.
- Never force-push shared branches.
- If a step fails, stop and report the exact error and command output before continuing.
