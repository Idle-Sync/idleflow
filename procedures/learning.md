# Learning modes

Read by `/idleflow:feature` and `/idleflow:fix` when `learning:` under "Talking to the human" in `.idleflow/conventions.md` is `teach` or `shadow`. A missing line, `unset` or `off` means neither: the run builds and reports as it always has. A run's arguments may start with a line `learning: <off | teach | shadow>`: that mode holds for this run alone. Record it after `new` and before `modes` (`bash "$RUN" set learning '"<mode>"'`) and leave that line out of `issue.md`. `bash "$RUN" get learning`, when set, wins over conventions for the rest of the run, a resumed one included. An unknown mode is `off`, said in one line.

Both modes are for a human who is learning to build, so both also talk as `explain: novice` (`procedures/talking.md`) whatever `explain:` says. Neither lowers a bar: the same plan, gate, diff limit, reviews and merge decide when the work is done.

## Teach

idleflow builds as usual, and the human keeps what the run taught.

**The learning note.** In step 9, after the retro and before `finish`, write a note of what this run teaches, from the run's own records only: `issue.md`, `context.md`, `plan.md`, `decisions.md`, the task reports, the gate results, the reviews and the retries. Never claim what the records do not show. Four to eight bullets, each one sentence or two, in the words `explain: novice` uses:

- the ideas the change rests on, each with where in the repo it now shows up;
- one decision the plan or the human made, what it traded off, and when the other choice would have been right;
- what the gate or a reviewer caught and why it mattered, when one did (a retry, a rejection, a finding after merge), with how it was fixed;
- what to try or read next to go further, tied to this change.

No code longer than one line, no secrets, no internal ids on their own.

**The learning log.** Append the note to the file `bash "$RUN" path learning` prints (`learning_log:` under "Records"; `learning.md` in `idleflow-docs/` when unset), creating it with a `# Learning log` heading when it does not exist, under a heading `## <date> — <the issue's title> (run <id>)`. Commit that file alone on the run's branch: `docs: learning note for run <id>`, in the commit style the run uses. The vocabulary check after the retro covers it (`commands/feature.md` **Vocabulary**). The final message shows the note and the log's path.

## Shadow

idleflow plans and explains; the human writes the code; idleflow checks and reviews it. Steps 0 to 4 run as usual, and the plan is explained to the human before any task starts: for each task, what it changes and why, the files it owns, its acceptance criteria and the tests that will prove them.

Wherever the feature procedure spawns an implementer for a task (its build, a retry, an `edit` round, a vocabulary or API docs round, a resume), the human builds instead. A `care: blitz` or `care: mvp` run builds the light way, with no tasks to hand over, so under shadow `bash "$RUN" modes` runs it as `normal`, with a plan the human builds task by task. In this mode the orchestrator commits the human's changes in the task's worktree on their yes and writes the task's `.idleflow-run/result.md`, as below, and changes nothing else there.

1. **The task's worktree** is made as step 5 says (`wt add`, `own`, the status). Tasks are built one at a time, in plan order: one human builds one task at a time, so a group's tasks run in sequence, never in parallel.
2. **Brief the human**, in a message before the question:
   - the worktree path, and that every change is made there, never in the main checkout;
   - the task in plain words, and the files it owns: the reviewers reject any change outside them;
   - each acceptance criterion and the command that checks it;
   - the approach in ideas and steps, never the code;
   - under `tests_first`, to write and commit the tests alone first and run them to see them fail; under `mutation`, to make each listed fault by hand, run the tests, see them fail and undo it. They report what they ran and saw; the review rejects a task whose tests-first run or faults were not run and reported, as it would an implementer's.
   - For a retry or an `edit` round, each finding that sent the task back, with why it matters and the direction of the fix, never the fixed code. For a vocabulary or API docs round, the hits file's path, each hit, and for API docs the exact `bash "$RUN" api-docs stamp --task <task-id> <source>` command to run once the docs are brought up to date.
3. **Ask** with AskUserQuestion: **Done, check it** / **Give me a hint** / **Build this task for me** / **Stop the run**.
   - **Give me a hint**: one more step towards the answer, more concrete than the last, still not the code; then ask again.
   - **Build this task for me**: spawn the task's implementer as the feature procedure says, for this task alone, with the human's commits kept (`Go on from your commits: <base sha>..HEAD`); the next task goes back to the human.
   - **Stop the run**: remove the worktrees, run the **Plugin gaps** question from step 9, and `bash "$RUN" finish needs-human`.
   - The human may also answer that the task needs a file it does not own: write `.idleflow-run/result.md` with `status: blocked` and `blocked_on:` naming the file and why, run `bash "$RUN" report <task-id>`, and handle it as step 5 says. Before step 5 starts the task again in a new worktree (`wt add` resets the task's branch), keep the human's commits: `git branch -f idleflow/<run id>/<task-id>-by-hand idleflow/<run id>/<task-id>`, and tell the human that branch holds their earlier work, to reuse as they choose.
   - With no human present, nothing is built: stop with `needs-human` and say the run waits for the human to build its next task.
4. **Done, check it.** These checks come before any report, and none of them counts a retry:
   - `git -C <worktree> status --porcelain`: uncommitted changes are committed only on the human's yes (**Commit them**, with a subject in the run's commit style that says what the change does / **I'll commit them myself**, then check again).
   - `git status --porcelain` in the main checkout and `bash "$RUN" unowned <task-id>`: a change in the main checkout or outside the owned files is shown to the human, who moves or undoes it.
   - Each `verify:` command of the task and the `Repo gate` line step 5 would give the task's implementer, through `bash "$RUN" exec <task-id> -- <command>`.
   When any of them fails, show the human the command and its failing lines, explain what they mean, and go back to item 3: an unfinished attempt is the normal path of learning, never a plan defect. When all pass, write `.idleflow-run/result.md` in the implementer's report format (`agents/implementer.md`, "Report fields") from what the commits, the checks and the human's account show, never from what you expect them to show:
   - `status: done`, and the commands and outputs that ran;
   - the fields that need a builder's own run (the failing tests under `tests_first`, `ci_red:`, `coverage:`, `mutations:`, `base_failures:`) hold what the human reports having run, quoted, or `not run (built by the human, learning: shadow)`;
   - after an `edit` round, `unfixed:` lists each finding of the round whose cited lines did not change or that the human says they left;
   - `notes_for_reviewer: built by the human (learning: shadow); fields marked "not run" follow the learning procedure`.
   Then go on from step 5's report as for an implementer's: the gate, the reviews and the merge decide as they always do, and a retry or `edit` round comes back to item 2.
5. **A `report` remedy is the orchestrator's**, since it wrote the report: rewrite `result.md` from the rejecting review's findings and the facts, then `bash "$RUN" report <task-id>`, with nothing asked of the human.
6. **Reviews teach.** When a task's reviews come back, tell the human what each finding means for an end user or the code, and why the fix is right, before any next round. An approving review's minor findings are shown too, as things to learn from.

Retries are counted as for an implementer (`MAX_RETRIES`), only for rounds the gate or a review sends back; a task out of retries stops the run as step 7 says.
