---
description: "Check this repo's idleflow setup and whether a newer idleflow is out. Reports every check (layout, where idleflow's files live, conventions, lessons, what the team shares, ignore rules, leftover runs, every worktree and whether it can go, project docs, customizations), then offers the safe fixes. Use when idleflow behaves oddly, after updating the plugin, when a teammate joins, or when asked \"is idleflow set up right\", \"check idleflow\", \"idleflow doctor\". Usage: /idleflow:doctor"
argument-hint: ""
allowed-tools: Bash, Read, Edit, AskUserQuestion
---

How you talk to the human (plain language, `language:`, `tone:` and `explain:` from conventions): `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md`; read it now.

You check and report first; you change nothing until the human picks a fix.

```
RUN="${CLAUDE_PLUGIN_ROOT}/scripts/run.sh"     # keep the quotes: the path may contain spaces
```

1. `bash "$RUN" doctor`. Each line is `ok|warn|fail|suggest <check>: <detail>`, with `| fix: <how>` when there is a fix. Outside a git repo it fails; say `Not a git repo: idleflow needs one (git init).` and stop.
2. Show the human the lines as a short checklist, `fail` first, then `warn`, then `suggest`, then a one-line count of `ok`. Do not paraphrase the details.
3. If nothing is `warn`, `fail` or `suggest`, reply `idleflow: all <N> checks pass` and stop.
4. Ask once with AskUserQuestion, `multiSelect: true`, one option per `warn` or `fail` line that has a fix, and one for a `suggest models-probe` line (its description says it sends one short request per model to the harness, which costs a few tokens) (label = the check name; description = the detail and the fix). Leave out an `update` fix while `.idleflow/runs/active/` exists: a plugin update mid-run mixes versions. Selected means fix it.
5. Apply the selected fixes in this order, and show each command's output:
   - `run.sh <args>` → `bash "$RUN" <args>`. `migrate` runs before every other fix.
   - the `claude-md` fixes → `${CLAUDE_PLUGIN_ROOT}/procedures/claude-md.md`: **Audit** for `audit CLAUDE.md`, **Replace the block** for `replace the CLAUDE.md block`, then **Audit** for the lines outside the block.
   - `/idleflow:<command>` → read `${CLAUDE_PLUGIN_ROOT}/commands/<command>.md` and follow it, or `${CLAUDE_PLUGIN_ROOT}/skills/<command>/SKILL.md` when the name is a skill; the word after the name picks its step.
   - an update → run the quoted commands exactly, then tell the human the new version takes effect after a Claude Code restart, not before.
   - the `generated` fixes → `bash "$RUN" docs`, then replace each `(describe)` with one line read from the code; commit the regenerated files alone: `docs: regenerate generated sections`.
   - the `milestones` fix → `procedures/repo-setup.md` R2 step 5 (it shows the diff and asks before committing).
   - the `docs-place` fix → `procedures/repo-setup.md` R2 step 6: show the files it would move and ask **Move them (Recommended)** (`bash "$RUN" layout move`) / **Keep them where they are** (`bash "$RUN" layout keep`). While idleflow worktrees exist the move refuses; say so and leave the files where they are.
   - anything else → do it with the smallest edit, show the diff, and commit it alone: `chore: <what was fixed>`.
6. `suggest fit <key>` lines are settings that would fit this repo's own rules better, with the evidence: offer them together (multi-select) and apply the chosen ones by following `${CLAUDE_PLUGIN_ROOT}/commands/setup.md` step 2b for those keys only; a declined one gets `- declined: <key> -> <value> (doctor, <date>)` in `.idleflow/suggestions.md`. A `suggest release` line says software recorded as unreleased now has a release tag: offer **It has end users or outside callers now** (set `release: live` in `.idleflow/conventions.md` and commit that file alone: `chore: idleflow release: live`) / **Not now** / **Never suggest this** (append `- declined: release -> live (doctor, <date>)` to `.idleflow/suggestions.md` and commit that file alone). A `suggest code_map` line says a large repo has no code map: offer **Research the options now** (start a run with `bash "$RUN" new code-map`, stopping as `/idleflow:setup` step 0 says when it refuses; run R3 from `${CLAUDE_PLUGIN_ROOT}/procedures/repo-setup.md` with `greenfield` false for the `code-map` candidate alone, whatever "Stack decisions" already holds; then R6, the approvals R3 step 5 names, and `bash "$RUN" finish done`) / **Not now** / **Never suggest this** (append `- declined: code_map -> none (doctor, <date>)` to `.idleflow/suggestions.md` and commit that file alone). A `suggest care: no care: line` line says runs use the default `mvp` because the conventions name no care: ask which care mode the work from here on runs in, with the four options and their estimates as `${CLAUDE_PLUGIN_ROOT}/commands/setup.md` step 2b asks it, write the answer into the `care:` line under "Repo fit", and commit that file alone (`chore: idleflow care: <mode>`); never start a promotion for it. Any other `suggest care` line says runs were built under a lower care than the conventions' `care:` and their code is still to be brought up to its bar (`procedures/modes.md` **Moving between modes**): offer **Promote now** (read `${CLAUDE_PLUGIN_ROOT}/commands/feature.md` and follow it with `promote <the care the line names>`, once the other fixes are done) / **Not now**. Other `suggest` lines are the retro's customization suggestions that are still open. Offer each once, after the fixes, with its evidence: **Apply it** (read `${CLAUDE_PLUGIN_ROOT}/commands/customize.md` and follow it with that change) / **Not now** / **Never suggest this** (append `- declined: <KEY> -> <value> (doctor, <date>)` to `.idleflow/suggestions.md` and commit that file alone: `chore: decline idleflow suggestion <KEY>`).
7. `bash "$RUN" doctor` again and reply with only the lines that are still `warn` or `fail`, or `idleflow: all <N> checks pass`.

Never fix something the human did not select, and never delete a run folder, a worktree with uncommitted work, or a lessons line.
