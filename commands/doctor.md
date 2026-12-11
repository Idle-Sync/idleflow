---
description: "Check this repo's idleflow setup and plugin version, then offer safe fixes and cleanups. Use when idleflow misbehaves, after an update, or when asked to check idleflow."
argument-hint: ""
allowed-tools: Bash, Read, Edit, AskUserQuestion
---

Read `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md` now (how you talk to the human).

Check and report first; change nothing until the human picks a fix.

```
RUN="${CLAUDE_PLUGIN_ROOT}/scripts/idleflow-run.sh"     # keep the quotes: the path may contain spaces
```

1. `bash "$RUN" doctor`. Each line is `ok|warn|fail|suggest <check>: <detail>`, with `| fix: <how>` when there is a fix. It exits 1 when a line is a `fail`; that is a result to show, not an error. Outside a git repo it prints no lines and fails: say `Not a git repo: idleflow needs one (git init).` and stop. Then `bash "$RUN" space` with a Bash timeout of 600 seconds; its lines have the same form and join the others.
2. Show the lines as a short checklist: `fail`, then `warn`, then `suggest`, then a one-line count of `ok`. Do not paraphrase the details.
3. If nothing is `warn`, `fail` or `suggest`, reply `idleflow: all <N> checks pass` and stop.
4. Ask once with AskUserQuestion, `multiSelect: true`: one option per `warn` or `fail` line with a fix, and one for a `suggest models-probe` line (its description says it sends one short request per model to the harness, costing a few tokens). Label = the check name; description = the detail and the fix. Leave out an `update` fix while `.idleflow/runs/active/` exists. Selected means fix it.
5. Apply the selected fixes in this order, showing each command's output:
   - `idleflow-run.sh <args>` → `bash "$RUN" <args>`. `migrate` runs before every other fix.
   - the `claude-md` fixes → `${CLAUDE_PLUGIN_ROOT}/procedures/claude-md.md`: **Audit** for `audit CLAUDE.md`, **Replace the block** for `replace the CLAUDE.md block`, then **Audit** for the lines outside the block.
   - `/idleflow:<command>` → read `${CLAUDE_PLUGIN_ROOT}/commands/<command>.md` and follow it, or `${CLAUDE_PLUGIN_ROOT}/skills/<command>/SKILL.md` when the name is a skill; the word after the name picks its step.
   - an update → run the quoted commands exactly, then say the new version takes effect only after a Claude Code restart.
   - the `generated` fixes → `bash "$RUN" docs`, then replace each `(describe)` with one line read from the code; commit the regenerated files alone: `docs: regenerate generated sections`.
   - the `milestones` fix → `procedures/repo-setup.md` R2 step 5 (it shows the diff and asks before committing).
   - the `docs-place` fix → `procedures/repo-setup.md` R2 step 6: ask as it says. While idleflow worktrees exist the move refuses; say so and leave the files.
   - anything else → do it with the smallest edit, show the diff, and commit it alone: `chore: <what was fixed>`.
6. Then the `suggest` lines:
   - `suggest trim conventions` (the conventions file still holds explanations an earlier template had; the guide holds them now): offer **Slim it** (`bash "$RUN" trim conventions --commit`, which keeps every setting and every line of the repo's own and commits that file alone; repeat its line) / **Later** / **Never suggest this** (append `- declined: conventions -> slim (doctor, <date>)` to `.idleflow/suggestions.md` and commit that file alone; under a local purpose, append it without a commit).
   - `suggest trim` (what agents read grew by a quarter or more since the last trim): offer **Trim now** (run `${CLAUDE_PLUGIN_ROOT}/commands/trim.md`) / **Later** (nothing recorded; the line comes back until the next `trim record`)
   - `suggest space drop` and `suggest space parallel` (cleanups; the detail says what each frees and costs): offer together (multi-select, the detail as each option's description) and run each chosen fix as in step 5. Never offer or delete a folder the space lines report without a `suggest`.
   - `suggest fit <key>` (settings that would fit this repo's rules better, with evidence): offer together (multi-select); apply the chosen ones by following `${CLAUDE_PLUGIN_ROOT}/commands/setup.md` step 2b for those keys only; a declined one gets `- declined: <key> -> <value> (doctor, <date>)` in `.idleflow/suggestions.md`.
   - `suggest agents-md` (idleflow's rules sit in `CLAUDE.md`, which only Claude Code reads): offer **Move them to `AGENTS.md`** (`bash "$RUN" agents-md move`: other coding tools read it too, and `CLAUDE.md` imports it; commits the two alone) / **Not now** / **Never suggest this** (append `- declined: agents-md -> move (doctor, <date>)` to `.idleflow/suggestions.md` and commit that file alone).
   - `suggest code-map` (the generated code map lacks the parsers of languages this project uses): offer **Install them** (`bash "$RUN" code-map install`: prebuilt parsers of those languages alone, from PyPI into `~/.idleflow/codemap`, shared by every project; nothing is sent anywhere when it is used) / **Not now** / **Never suggest this** (append `- declined: code-map -> install (doctor, <date>)` to `.idleflow/suggestions.md` and commit that file alone).
   - `suggest release` (software recorded as unreleased now has a release tag): offer **It has end users or outside callers now** (set `release: live` in `.idleflow/conventions.md` and commit that file alone: `chore: idleflow release: live`) / **Not now** / **Never suggest this** (append `- declined: release -> live (doctor, <date>)` to `.idleflow/suggestions.md` and commit that file alone).
   - `suggest code_map` (a large repo has no code map): offer **Research the options now** (start a run with `bash "$RUN" new code-map`, stopping as `/idleflow:setup` step 0 says when it refuses; run R3 from `${CLAUDE_PLUGIN_ROOT}/procedures/repo-setup.md` with `greenfield` false for the `code-map` candidate alone, whatever "Stack decisions" already holds; then R6, the approvals R3 step 5 names, and `bash "$RUN" finish done`) / **Not now** / **Never suggest this** (append `- declined: code_map -> none (doctor, <date>)` to `.idleflow/suggestions.md` and commit that file alone).
   - `suggest care: no care: line` (runs use the default `mvp` because conventions name no care): ask which care mode work runs in from here on, with the four options and their estimates as `${CLAUDE_PLUGIN_ROOT}/commands/setup.md` step 2b asks it, write the answer into the `care:` line under "Repo fit", and commit that file alone (`chore: idleflow care: <mode>`); never start a promotion for it.
   - any other `suggest care` (runs built under a lower care than the conventions' `care:`, code still to be brought up to its bar, `procedures/modes.md` **Moving between modes**): offer **Promote now** (read `${CLAUDE_PLUGIN_ROOT}/commands/feature.md` and follow it with `promote <the care the line names>`, once the other fixes are done) / **Not now**.
   - `suggest rollover` (nothing can restart this session, so `/idleflow:rollover` cannot hand it off by itself): say in two lines what a restart needs, then offer **Start sessions in tmux** (give the command that starts the next one inside tmux: `tmux new-session -s <repo folder name> -c <repo path> 'claude'`) / **Name its systemd unit** (ask for the unit, whose start command must open a new conversation that runs `/idleflow:session-start`, and run `git config --local idleflow.rollover-unit <unit>`) / **Not now** / **Never suggest this** (`git config --local idleflow.rollover-declined true`: kept in this clone, since how a machine runs its sessions is not the team's).
   - other `suggest` lines (open retro customization suggestions): offer each once, after the fixes, with its evidence: **Apply it** (read `${CLAUDE_PLUGIN_ROOT}/commands/customize.md` and follow it with that change) / **Not now** / **Never suggest this** (append `- declined: <KEY> -> <value> (doctor, <date>)` to `.idleflow/suggestions.md` and commit that file alone: `chore: decline idleflow suggestion <KEY>`).
7. `bash "$RUN" doctor` again; reply with only the lines still `warn` or `fail`, or `idleflow: all <N> checks pass`.

Never fix something the human did not select, and never delete a run folder, a worktree with uncommitted work, or a lessons line.
