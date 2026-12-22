# Step 8 of /idleflow:feature: merge and verify. The rules in `commands/feature.md` apply.

**The group's gate.** Before a group of two or more tasks merges: read and follow `${CLAUDE_PLUGIN_ROOT}/procedures/feature-8-group-gate.md`, then merge the group as below.

Then, in plan merge order, the group's tasks: `bash "$RUN" merge <task-id>`. Repeat any `merge <id>: uncommitted in the worktree, not merged` line to the human.
- Exit 3 (`CONFLICT`): the ownership map was wrong; never resolve by hand. Re-run the later task against the new base (`wt rm`, `wt add <id> HEAD`, `set tasks.<id>.status '"building"'`, re-spawn with the same prompt), re-gate, re-review, merge. One attempt; then stop and ask the human as in step 7.
- Exit 4, `not at <sha>, the commit its reviewers approved`: set it back to `building` (`bash "$RUN" set tasks.<id>.status '"building"'`), re-gate (step 6) and re-run every reviewer of the task (step 7) before merging; no retry counted. When its approval names no commit, run `bash "$RUN" approved <id>` once its current reviews all approve, then merge.
- Exit 4 for any other reason: show the message, remove the worktrees, run the **Plugin gaps** question (`commands/feature.md`), and `bash "$RUN" finish needs-human`.

When `gate:` in conventions is still `unset` after a group's merges, make the **Gate proposal** below then, so the groups after it are gated. Then the next group starts at step 5, once the session has room: `bash "$RUN" context pct` prints how much of the context window is used (nothing printed: go on). At or above the `warn` share in `config/context.conf` (or `.idleflow/context.conf`), with the human present, ask **Hand off now (Recommended)** (finish the run `needs-human` and run `/idleflow:endsession`; `/idleflow:feature resume <id>` goes on in a fresh session) / **Go on in this session**; under `asking: autopilot`, go on. Never judge how full the context is without that number.

After the last group's merges, in order:
1. the services check (step 0);
2. `bash "$RUN" repo-gate main` when the run has a gate;
3. the plan's "Verification after merge" command;
4. `bash "$RUN" api-docs check --since <bash "$RUN" get base_sha>` when `api_docs:` names a folder: each line it prints is a finding after merge for that docs file, fixed with `/idleflow:api-docs check`, never a failed verification.

A gate failure the base did not have is a failed verification, unless its output shows an `environment` cause as `review-correct` defines it: then ask as in step 7: **Fixed, run it again** (re-run the gate) / **Finish without it** (append `- repo gate on main — environment: <the cause> — <the quoted output line>` under an `unverified:` line in `review/merged-correct.md`, created with that line when missing) / **Stop the run**.

**Browser check after merge** and **Polish pass after merge**, when the above passes and any task is `ui: true` or has a `verify: browser after merge` criterion: read and follow `${CLAUDE_PLUGIN_ROOT}/procedures/feature-8-ui-after-merge.md`.

Under `asking: pair`, the run's last checkpoint comes once the verification passed, before the retro. Only when the gate, the verification command and the browser check all pass, run `bash "$RUN" docs`; when it prints `regenerated <files>`, commit exactly those files: `docs: regenerate generated sections`. On a failed verification (the gate, the verification command or a browser-check `reject`) or a failing `docs`, show the human the head of the failing output or the findings, remove the worktrees, run the **Plugin gaps** question (`commands/feature.md`), and finish with `needs-human`; skip the gate proposal below. A stop before the browser check also lists, as not checked, the `verify: browser after merge` criteria and the screenshot items it would have covered. Never spawn agents to fix a red suite; **Findings after merge** hands it to a new run.

**Findings after merge.** Nothing raised after a group has merged, on files a merged task changed, is fixed in this run, and you never edit code yourself. Such a finding is: a gate on main failing beyond the base's failures for a cause other than `environment`, a failing "Verification after merge" command, a `reject` or a finding of the browser check after merge, and anything the host or the human raises once merges began. Record each as it is raised:
- `bash "$RUN" history bad <task-id> "<the finding>"` against the merged task it implicates;
- one entry in `.idleflow/runs/active/after-merge.md`: a line `- <file, or the check> — <the finding in one sentence> — <where it came from>` and under it `  /idleflow:fix "<the finding> in <file, or the check> (found after run <id>)"`, any double quote in the finding written as a single one.

Every message that ends the run (the final message and a `needs-human` stop) lists those entries with their commands after step 7's "Reporting them" items (a browser-check finding once, here), and tells the human not to push until they have run. A `needs-human` stop that lists any ends with the **End the session** / **Keep working** question of step 9.

**Gate proposal**, after a group's merges and after a passing verification: when `gate:` in conventions is `unset` and `bash "$RUN" detect` prints a `suggest gate:` line, ask with AskUserQuestion: **Make it the gate (Recommended)**, showing the exact command / **Not now** (append `- declined: gate -> <command> (run <ID>)` to `.idleflow/suggestions.md`). On a yes, write the `gate:` line in conventions, commit only that file (`chore: set the repo gate`), then `bash "$RUN" approve gate`. When groups are still to come and `gate_runs:` is not `once`, run its baseline on the code merged so far, `bash "$RUN" repo-gate base`, and handle its exit as **The repo's gate** in `procedures/feature-0-start.md` says.

**Shared resources proposal**, after a passing verification: when the plan's "## Shared resources" names a resource that `shared_resources:` in conventions does not, ask with AskUserQuestion: **Record it in conventions (Recommended)**, showing each `<name> — <what uses it>` / **Not now** (append `- declined: shared_resources -> <name> (run <ID>)` to `.idleflow/suggestions.md`). On a yes, add each to the `shared_resources:` line (in place of `unset` or `none`, parts separated by `;`) and commit only that file (`chore: declare the resources the repo's commands share`).
