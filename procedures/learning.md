# Learning modes

Read by `/idleflow:feature` and `/idleflow:fix` when `learning:` under "Talking to the human" in `.idleflow/conventions.md` is `teach` or `shadow`. A missing line, `unset` or `off` means neither: the run builds and reports as usual. A run's arguments may start with a line `learning: <off | teach | shadow>`, which holds for this run alone: record it after `new` and before `modes` (`bash "$RUN" set learning '"<mode>"'`) and leave that line out of `issue.md`. `bash "$RUN" get learning`, when set, wins over conventions for the rest of the run, a resumed one included. An unknown mode is `off`, said in one line.

Both modes talk as `explain: novice` (`procedures/talking.md`) whatever `explain:` says. Neither lowers a bar: the same plan, gate, diff limit, reviews and merge decide when the work is done.

## Teach

idleflow builds as usual; the human keeps what the run taught.

**The learning note.** In step 9, after the retro and before `finish`, write a note of what this run teaches, only from the run's records: `issue.md`, `context.md`, `plan.md`, `decisions.md`, task reports, gate results, reviews and retries. Never claim what the records do not show. Four to eight bullets of one or two sentences each, in `explain: novice` words:

- the ideas the change rests on, each with where in the repo it now shows up;
- one decision the plan or the human made, what it traded off, and when the other choice would have been right;
- what the gate or a reviewer caught (a retry, a rejection, a finding after merge) and why it mattered, with how it was fixed, when one did;
- what to try or read next, tied to this change.

No code longer than one line, no secrets, no internal ids alone.

**The learning log.** Append the note to the file `bash "$RUN" path learning` prints (`learning_log:` under "Records"; `learning.md` in `idleflow-docs/` when unset), creating it with a `# Learning log` heading if missing, under `## <date> — <the issue's title> (run <id>)`. Commit that file alone on the run's branch: `docs: learning note on <the issue's title>`, in the run's commit style. The vocabulary check after the retro covers it (`commands/feature.md` **Vocabulary**). The final message shows the note and the log's path.

## Shadow

idleflow plans and explains; the human writes the code; idleflow checks and reviews it. Steps 0 to 4 run as usual, then explain the plan before any task starts: for each task, what it changes and why, the files it owns, its acceptance criteria and the tests that prove them.

Wherever the feature procedure spawns an implementer (build, retry, `edit` round, vocabulary or API docs round, resume), the human builds instead. Under shadow, `bash "$RUN" modes` runs a `care: blitz` or `care: mvp` run as `normal`, with a plan the human builds task by task. The orchestrator commits the human's changes in the task's worktree only on their yes, writes the task's `.idleflow-run/result.md` as below, and changes nothing else there.

1. **The task's worktree** is made as step 5 says (`wt add`, `own`, the status). Build tasks one at a time in plan order; a group's tasks run in sequence, never in parallel.
2. **Brief the human**, in a message before the question:
   - the worktree path, and that every change is made there, never in the main checkout;
   - the task in plain words and the files it owns: reviewers reject any change outside them;
   - each acceptance criterion and the command that checks it;
   - the approach in ideas and steps, never the code;
   - under `tests_first`, write and commit the tests alone first and run them to see them fail; under `mutation`, make each listed fault by hand, run the tests, see them fail and undo it. They report what they ran and saw; the review rejects a task whose tests-first run or faults were not run and reported, as for an implementer.
   - For a retry or `edit` round, each finding that sent the task back, why it matters and the direction of the fix, never the fixed code. For a vocabulary or API docs round, the hits file's path, each hit, and for API docs the exact `bash "$RUN" api-docs stamp --task <task-id> <source>` command to run once the docs are up to date.
3. **Ask** with AskUserQuestion: **Done, check it** / **Give me a hint** / **Build this task for me** / **Stop the run**.
   - **Give me a hint**: one more step towards the answer, more concrete than the last, never the code; then ask again.
   - **Build this task for me**: spawn the task's implementer as the feature procedure says, for this task alone, keeping the human's commits (`Go on from your commits: <base sha>..HEAD`); the next task goes back to the human.
   - **Stop the run**: remove the worktrees, run the **Plugin gaps** question (`commands/feature.md`), and `bash "$RUN" finish needs-human`.
   - If the human answers that the task needs a file it does not own: write `.idleflow-run/result.md` with `status: blocked` and `blocked_on:` naming the file and why, run `bash "$RUN" report <task-id>`, and handle it as step 5 says. Before step 5 restarts the task in a new worktree (`wt add` resets the task's branch), keep the human's commits: `git branch -f idleflow/<run id>/<task-id>-by-hand idleflow/<run id>/<task-id>`, and tell the human that branch holds their earlier work.
   - With no human present, build nothing: stop with `needs-human` and say the run waits for the human to build its next task.
4. **Done, check it.** Run these before any report; none counts as a retry:
   - `git -C <worktree> status --porcelain`: commit uncommitted changes only on the human's yes (**Commit them**, with a subject in the run's commit style saying what the change does / **I'll commit them myself**, then check again).
   - `git status --porcelain` in the main checkout and `bash "$RUN" unowned <task-id>`: show any change in the main checkout or outside the owned files to the human, who moves or undoes it.
   - Each `verify:` command of the task and the `Repo gate` line step 5 would give the implementer, through `bash "$RUN" exec <task-id> -- <command>`.
   When any fails, show the command and its failing lines, explain them, and go back to item 3: an unfinished attempt is normal learning, never a plan defect. When all pass, write `.idleflow-run/result.md` in the implementer's report format (`agents/implementer.md`, "Report fields") from what the commits, checks and the human's account show, never from expectation:
   - `status: done`, and the commands and outputs that ran;
   - fields needing a builder's own run (failing tests under `tests_first`, `ci_red:`, `coverage:`, `mutations:`, `base_failures:`) hold what the human reports having run, quoted, or `not run (built by the human, learning: shadow)`;
   - after an `edit` round, `unfixed:` lists each finding of the round whose cited lines did not change or that the human says they left;
   - `notes_for_reviewer: built by the human (learning: shadow); fields marked "not run" follow the learning procedure`.
   Then continue from step 5's report as for an implementer: gate, reviews and merge decide as always; a retry or `edit` round returns to item 2.
5. **A `report` remedy is the orchestrator's**: rewrite `result.md` from the rejecting review's findings and the facts, then `bash "$RUN" report <task-id>`, asking the human nothing.
6. **Reviews teach.** When a task's reviews come back, before any next round tell the human what each finding means for an end user or the code and why the fix is right. Show an approving review's minor findings too, as things to learn from.

Retries count as for an implementer (`MAX_RETRIES`), only for rounds the gate or a review sends back; a task out of retries stops the run as step 7 says.
