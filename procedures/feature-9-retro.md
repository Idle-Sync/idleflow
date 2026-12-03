# Step 9 of /idleflow:feature: retro and finish. The rules in `commands/feature.md` apply.

**A promotion run's last task**, when `bash "$RUN" get promote` names a mode and every task of the plan merged: replace the `care:` line of `.idleflow/conventions.md` with `care: <that mode>` (add it under "Repo fit" when there is none) and commit that file alone, `chore: idleflow care: <that mode>`, in the commit format in force. A promotion that stops before that leaves the care as it was.

`NOTE=$(bash "$RUN" session-name)` when `docs: yes`. Release tag: if `CLAUDE.md` says `releases: github-tagged` and this run completes a milestone (every box under it in `progress.md` "Milestones" is ticked, or one this run's merged tasks make true), propose the version as `${CLAUDE_PLUGIN_ROOT}/skills/release/SKILL.md` steps 2 and 3 say. Spawn `idleflow:retro` with the run folder path, the time log path, the plugin's `templates/time-log.md` path, the `$NOTE` path, the `$LESSONS` path, the progress and index paths and the sessions folder (`bash "$RUN" path progress|index|sessions`), `index_rewrite` from conventions, the output of `bash "$RUN" conf`, the `docs:` value, the tag when there is one, `Vocabulary: <path>` as **Vocabulary** says, `System: <the folder bash "$RUN" path system prints>` when `track: system`, and `Unseen UI checks: <n>` when `bash "$RUN" unseen` prints n lines.

**Plugin gaps**, before every `finish` in this run (any status), after the retro when it runs: read `.idleflow/runs/active/gaps.md` if it exists, plus any gap you hit yourself. If there are lines, list them and ask once with AskUserQuestion: **Report them to Idle-Sync/idleflow** / **Not now**. On yes, read `${CLAUDE_PLUGIN_ROOT}/commands/plugin-feedback.md` and follow its batch mode with the lines and the run id. Never open an issue without that answer.

Under `learning: teach`, write and commit the learning note now (`procedures/learning.md`, "Teach"), then run the vocabulary check (**Vocabulary**) over the retro's and the note's commits.

Under routing, `bash "$RUN" route report` (keep its lines for the final message), then `bash "$RUN" route learn` (keep each move it prints). Commit `.idleflow/routing-log.md` and, when a kind moved, `.idleflow/routing.conf`, alone: `chore: routing evidence from run <run id>`.

Then remove worktrees: `bash "$RUN" wt list` → `bash "$RUN" wt rm <id>` each. Collect now, for the final message, the `unverified:` entries (step 7, "Reporting them"), what `bash "$RUN" get services_started` prints, the entries of `after-merge.md` (step 8) and the lines `bash "$RUN" unseen` prints: `finish` moves `.idleflow/runs/active/` to `.idleflow/runs/<id>/`. Then `bash "$RUN" finish done`.

**Blueprint**, after `finish`: when the retro's reply names a part (`blueprint: <the part>`), ask once: **Save a blueprint of <the part>** (read `${CLAUDE_PLUGIN_ROOT}/commands/blueprint.md` and follow it with that part) / **Not now**. At most one per run.

**Suggestion**, after `finish`: when the retro replied `1 suggestion`, take the last line of `.idleflow/runs/config-proposals.md` and ask once, with its evidence in the question: **Apply it** (read `${CLAUDE_PLUGIN_ROOT}/commands/customize.md` and follow it with that change) / **Not now** / **Never suggest this** (append `- declined: <KEY> -> <value> (<run id>, <date>)` to `.idleflow/suggestions.md` and commit that file alone: `chore: decline idleflow suggestion <KEY>`). At most one per run.

Final message to the human, and nothing more, in this order:
1. Every choice the run made for a human who was not there (`bash "$RUN" decided --list <run id>`), each with its reason and the options it turned down; under `asking: autopilot`, or when no human was present at **The brief** (step 4), the path `.idleflow/runs/<id>/plan.md`.
2. One line per task (id, title, lines, tests), the run id, whether a lesson was added, whether `progress.md` / `index.md` were updated, the suggestion and the human's choice, any `unchecked:` docs from step 2a, plugin gaps reported or skipped.
3. Under routing, the `route report` lines and each move `route learn` printed.
4. The open findings on merged tasks and the `unverified:` entries (step 7 "Reporting them"), then the findings after merge with their `/idleflow:fix` commands and the word not to push until those have run (step 8).
5. When `unseen` printed lines: first, in one line, `<n> UI checks were never seen rendered (<what was missing>): the UI is not reviewed by eye for them`, then those lines by task.
6. When a design or UX review took screenshots, show them with their findings as `procedures/talking.md` **Showing something visual** says.
7. When `services_started` was not empty, one line saying the run ran that command to start the services and left whatever it started running.
7b. Under `track: system`, the `threat model gaps:` lines of the security reviews: each boundary, asset or actor the threat model lacks, for the human to add to it.
8. The plan's "By hand after merge" lines (changes to git-ignored files the human makes in the main checkout).
9. For each tool the test design proposed: the tool, what it would measure, and that it becomes `coverage:` or `mutation:` in `.idleflow/conventions.md` once the project has it.
10. A proposed tag: one line with it and the two commands of the release skill's step 4, version filled in; never tag or push yourself.
11. Under `learning: teach`, the learning note and the log's path.

Under `report: manager`, write all of this for its reader as `procedures/talking.md` says, with the commands in the closing section.

**Moving up**, after the final message: when the conventions' `care:` is `blitz` or `mvp` (a missing line is `mvp`) and this run's commits ticked a box under "Milestones" in `progress.md` (`git diff <the run's base_sha> HEAD -- <progress path>` adds a `- [x]` line), ask once: **Keep this mode (Recommended)** / **Move up to <the next mode up the ladder>**, with what the next mode adds and that moving up starts a promotion run first. **Move up** starts `/idleflow:feature promote <that mode>` as a new run, in place of the question below. With no human present, keep the mode.

Then ask with AskUserQuestion: **End the session** (runs `/idleflow:endsession`) / **Keep working**. On "End the session", read `${CLAUDE_PLUGIN_ROOT}/commands/endsession.md` and follow it; the human's answer is its yes.

Commit messages in this run follow `co_author_claude` in `CLAUDE.md`, over any attribution the host asks for: under `no`, no line that credits an assistant or links a session (`Co-Authored-By` naming one, `Claude-Session:`, a claude.ai link, "Generated with ..."); under `yes`, exactly the `Co-Authored-By: Claude <noreply@anthropic.com>` trailer and nothing else of that kind; no meta commentary in any message or file.
