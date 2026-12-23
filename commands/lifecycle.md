---
description: "Find bugs that appear only over time by playing each lifecycle out with a controlled clock in the project's tests."
argument-hint: "[the part of the code to hunt]"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, Agent, AskUserQuestion
---

How you talk to the human (plain language, `language:`, `tone:` and `explain:` from conventions): `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md`; read it now.

You run the hunt and report. `idleflow:lifecycle-hunter` hunts in a worktree that is never merged; fixes go through an idleflow run this command starts. Spawn agents as `commands/feature.md` **Spawning an agent** says (`bash "$RUN" agent <name>` first).

```bash
RUN="${CLAUDE_PLUGIN_ROOT}/scripts/idleflow-run.sh"     # keep the quotes: the path may contain spaces
```

## 1. The hunt's worktree

When `.idleflow/conventions.md` is missing, run R1 of `${CLAUDE_PLUGIN_ROOT}/procedures/repo-setup.md` first, then commit what it wrote (`chore: idleflow conventions`).

`bash "$RUN" commands`; on an `uncommitted` line, the run would start without that command as it is on disk, since it takes its commands as committed: when `git check-ignore -q .idleflow/conventions.md` succeeds, say an ignore rule keeps the conventions out of git, so no run can use their commands, and stop; otherwise commit that file alone (`git commit -m "chore: idleflow conventions" -- .idleflow/conventions.md`, after `git add` of it) and run `bash "$RUN" commands` again.

`bash "$RUN" new --audit lifecycle`; keep the id it prints. When it parks an active run, repeat its line and that `/idleflow:feature resume <id>` brings it back. When it refuses (a job or preview of that run still runs), show its message and stop.

`bash "$RUN" commands`; for each `unapproved` line among `worktree_setup`, `gate` and `services`, ask as `procedures/feature-0-start.md` **Repo commands** says (step 0 of `commands/feature.md`). Then `WT=$(bash "$RUN" wt add HUNT)`. When it exits non-zero (no path printed): show the end of its message, run `bash "$RUN" wt rm HUNT`, `git branch -D idleflow/<the run id>/HUNT` (when the branch exists) and `bash "$RUN" finish needs-human`, and stop. Then `bash "$RUN" own HUNT '["**"]'` (the hunt may write probes anywhere in its worktree). When the repo has an approved `services:` check, run it as `procedures/feature-0-start.md` **The services the tests need** says before the hunt.

## 2. The hunt

Spawn `idleflow:lifecycle-hunter` with: the worktree path `$WT`, `Run commands with: bash "<absolute path of idleflow-run.sh>" exec HUNT -- <command>, with --alone before -- for a whole test or gate run`, the repo's test command (under `gate_runs: once` in conventions, `Repo gate: <gate_quick from conventions>` when set; otherwise `Repo gate: <bash "$RUN" get gate>`, or `Repo gate: none` when that is empty), the scope (the human's argument, or `all`), `${CLAUDE_PLUGIN_ROOT}/procedures/lifecycle-hunt.md`, and two absolute paths in the main checkout: the output path `<repo root>/.idleflow/runs/active/lifecycle/report.md` and `Failing tests: <repo root>/.idleflow/runs/active/lifecycle/tests/`.

After it replies, before removing anything: the report must exist (`test -s`), and the failing-tests folder too when its reply counts bugs. On a miss, re-spawn it once with the same prompt; on a second miss, tell the human the hunt wrote no report. Then `bash "$RUN" wt rm HUNT` and `git branch -D idleflow/<the run id>/HUNT` (probes are not kept). With no report, `bash "$RUN" finish needs-human` and stop.

## 3. The report

Read `report.md`. Tell the human how many lifecycles were mapped and hunted, which could not be hunted and what was missing, and each bug in one line: the lifecycle, what goes wrong after which step, its severity and its rarity with its conditions. Give the paths of the report and the failing tests as they will be after the run finishes: `.idleflow/runs/<the run id>/lifecycle/`.

With no bug, `bash "$RUN" finish done` and stop. Otherwise ask, offering only choices that pick at least one bug and, of two that pick the same bugs, only the first listed: **Fix them all** / **Fix the blocking and major ones** / **Fix the common and occasional ones** / **Report only**. On report only, `bash "$RUN" finish done` and stop.

## 4. The fix

1. Write `.idleflow/runs/active/lifecycle/fix-issue.md`, titled `Lifecycle bugs: <the lifecycles>`. For each chosen bug: its scenario, the failing rule, the step and the cause, the full text of its failing test with its path in the repo, and its fix. Acceptance: each test is added at that path and passes, the repo's other tests still pass, and the cause is fixed where the report names it, not where the symptom shows.
2. `bash "$RUN" finish done`. The fix issue is now `.idleflow/runs/<the run id>/lifecycle/fix-issue.md`.
3. Read `${CLAUDE_PLUGIN_ROOT}/commands/fix.md` and follow it with that path as the issue.

## Rules

- Nothing from the hunt's worktree reaches the repo except through the fix run.
- Never present a suspicion as a bug: a bug in the report has a test that fails on it.
