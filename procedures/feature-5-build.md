# Step 5 of /idleflow:feature: build in parallel worktrees. The rules in `commands/feature.md` apply.

Before the group's worktrees: the services check (step 0, "The services the tests need"). Steps 5 to 8 run once per group, in plan order: a group's tasks are built, gated, reviewed and merged before the next group's worktrees exist. Within a group, all tasks run in parallel, at most the implementer cap (a larger group is a planner error: split it into waves):

0. **Blocked tasks first.** For every task in the group whose `blocked_until:` (`bash "$RUN" plan-field <task-id> blocked_until`) is neither empty nor `none`, find the evidence it waits for in what earlier groups left: their reports, review files, and the CI or verification output that names it. When it is not there, ask the human for it with AskUserQuestion; with no human present, stop with `needs-human` and say what the task waits for.

   **CI evidence.** A field `ci <job> — …` waits for that CI job's result on what earlier groups merged: read and follow `${CLAUDE_PLUGIN_ROOT}/procedures/feature-5-ci.md` **CI evidence** to get that evidence.

   Then spawn `idleflow:planner` for a one-task revision with the issue path, the task id, the field's text and that evidence (for a `ci` field, the evidence file's path); it sets `blocked_until: none`. Re-read that section. Never edit the field yourself.
1. For every task in the group:
   ```
   WT=$(bash "$RUN" wt add <task-id>)
   bash "$RUN" own <task-id> '<json array of the task's owned globs from plan.md>'
   bash "$RUN" set tasks.<task-id>.status '"building"'
   ```
   `wt add` exits:
   - 8: the task is still `blocked_until`: run step 0's revision once more; on a second 8, remove the group's worktrees, run the **Plugin gaps** question (`commands/feature.md`) and `bash "$RUN" finish needs-human` with the field's text.
   - 7: `worktree_setup` is not approved (it changed mid-run): ask again, then re-run `wt add`.
   - 6: the repo's `worktree_setup` failed or changed a tracked file: show its message and the setup log path, remove the group's worktrees, run the **Plugin gaps** question (`commands/feature.md`), and `bash "$RUN" finish needs-human`.
   - 9: a sub-task's `from:` names work that cannot be found (step 6, `split`): when the sub-task owns nothing yet, register its ownership and re-run `wt add`; when the split task's branch or base sha is gone, have the planner set `from: none` in a one-task revision, re-run the plan check, and re-run `wt add`.

   The task's own base sha (`bash "$RUN" get tasks.<task-id>.base_sha`), not the run's, is what the gate, the auditor and the reviewers diff against.
2. Spawn one implementer per task in a single message: `idleflow:implementer` for a tier below `frontier` (`model: standard`), `idleflow:implementer-hard` for `frontier` or above (`bash "$RUN" models tier <the value>` turns an older model name into its tier). Prompt each with only:
   - its task id and worktree path;
   - the task's plan extract: paste the output of `bash "$RUN" extract <task-id>` (the one exception to the no-paste rule);
   - the absolute paths of `context.md` and `.idleflow/conventions.md`;
   - `co_author_claude: <value>` (from `AGENTS.md` or `CLAUDE.md`; `no` when absent), `Commit format: <what bash "$RUN" commit-style prints>`, with `, no ids` after it under a purpose `solo` or `oneoff` (`bash "$RUN" purpose`);
   - `Run commands with: bash "<absolute path of idleflow-run.sh>" exec <task-id> -- <command>, with --alone before -- for a whole test or gate run`;
   - `Repo gate: <command>`, or `Repo gate: none` when `bash "$RUN" get gate` is empty (under `gate_runs: once`, the line that paragraph names);
   - `Known base failures: <absolute path>` when `.idleflow/runs/active/known-failures.md` exists; `Care: strict` under that mode;
   - for a `ui: true` task: the `design.md`, `DESIGN_SYSTEM` and `${CLAUDE_PLUGIN_ROOT}/procedures/design.md` paths; when the repo has an approved preview, the commands that start and stop it, as the design reviewer gets them; and `Component installer: bash "<absolute path of idleflow-run.sh>" component-add <task-id> <name>` when `bash "$RUN" get component_add` is not empty;
   - for a sub-task of a split (`from:` in its section): the `[idleflow] wt add:` lines its `wt add` printed on stderr (`bash "$RUN" get tasks.<task-id>.brought` gives the same).
3. Wait for all of them. When the harness reports an agent's token use, record it (`bash "$RUN" set tasks.<task-id>.tokens <n>`, added up across retries); never estimate. For each, `bash "$RUN" report <task-id>` copies its report to `.idleflow/runs/active/tasks/<task-id>/report.md`; read `status`, `deviations`, `blocked_on`, `base_failures` and `anomalies` there; show the human each `anomalies:` line marked `deviation`, with its cause and evidence. Append each `base_failures:` line not already listed to `.idleflow/runs/active/known-failures.md`, as `- <test or check> — <fails | flaky k of n, cause: <its cause or what was ruled out>> — "<the failure line>" — <task-id> base job <n>`. Run `report` again after every later implementer run for the task before reading it. Never edit a stored report: a wrong report goes back to the implementer.

   **Retries are per task.** A task may be retried while `bash "$RUN" get tasks.<task-id>.retries` is below `MAX_RETRIES` (unset counts as 0). Each retry runs `bash "$RUN" inc tasks.<task-id>.retries` and `bash "$RUN" inc retries`, except a retry for a rejection, which step 7's `round` counts. A task out of retries stops the run as in step 7.
   - `blocked` with `blocked_on: environment: …` → not a retry: ask with AskUserQuestion, showing the cause and its evidence: **Fixed, run it again** (re-spawn with the same prompt; no retry counted) / **Stop the run** (remove the worktrees, run the **Plugin gaps** question (`commands/feature.md`), `bash "$RUN" finish needs-human`, and name the cause).
   - `blocked` on a file → if it belongs to another task in this group, finish and merge the group, then re-run the blocked task in group N+1 in a new worktree (`wt rm <task-id>`, then `wt add <task-id>`), with the extra glob added by `bash "$RUN" own` **and** in the task's `owns:` list in plan.md. If the file belongs to no task, add it the same way and re-spawn once. Neither is a retry (`bash "$RUN" inc tasks.<task-id>.extensions`); a task blocked on a file a second time takes the retry path. A test from before the task: add its full path the same way only when an acceptance criterion changes what that test checks; otherwise the change broke it, so re-spawn as a retry, with the test left as it is.
   - `partial` whose `deviations` are `none` or name only A-ids listed under `after_merge:`, each written `verify: browser after merge` in the task's extract → `done`; no retry. An A-id there whose `verify:` is anything else is a deviation like any other.
   - `partial` with any other deviation → a plan defect, and a retry: send the deviation and the issue path to the planner for a one-task revision, run **Scope change** (step 3) with `--by agent`, then re-spawn on `idleflow:implementer-hard`, as every retry is.
   - `done` → continue.
