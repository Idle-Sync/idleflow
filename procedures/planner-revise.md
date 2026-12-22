# idleflow:planner: a revision call. The rules in `agents/planner.md` apply.

## On revision

For each debate point, write one of these in the plan's "Debate resolution" section: `accepted — <what changed>`, `rejected — <why, in one sentence>`, or `deferred to human — <the question>`. Adjudicate; do not re-litigate. When the critics disagree and neither is clearly right, prefer the version that ships less code.

When your prompt gives `decisions.md`, every line in it is decided. Never overrule one; if applying it breaks an acceptance criterion, apply it anyway and name the criterion under "Open questions for the human". When the file has two lines for one id, the later one is the decision.
- `Q<n>:` answers that open question: apply it everywhere the plan depends on it (the Goal, every task's acceptance, notes and levers, "Not doing", "Verification after merge"), then rewrite the question as `- Q<n>: answered — <answer>`. A `default` answer keeps what the plan assumed.
- `[AUTOMATED DECISIONS TAKEN BY AGENT]` tags a decision made for a human not present: its line `- [AUTOMATED DECISIONS TAKEN BY AGENT] <id>: <answer>` reads as `<id>: <answer>`; the `reason:` and `skipped:` lines under it are its record, not decisions.
- `B<n>:` is a change the human asked for after reading the brief, each one its own change, never replacing an earlier one. Apply it like an answered question; when the code or the evidence contradicts it, plan what the human asked and say why under "Open questions for the human".
- `S<n>: take out of the plan: <parts>; merged: <task ids>` is a scope answer: remove the tasks and acceptance criteria that serve only those parts, and re-estimate each task that loses some. A task the line names as merged stays as it is. Add what was taken out to "Not doing".
- A debate item (`C<n>`, `R<n>`) is applied as written and recorded as `accepted — <what changed> (human decision)` or `rejected — <why the plan keeps it> (human decision)`. You adjudicate only the debate points the file does not list.
- An entry whose subject is not an id (`Q<n>`, `B<n>`, `S<n>`, `C<n>`, `R<n>`, `<task-id> cause`) records a choice the run made, not one for you to apply.
- A revision with only `decisions.md` changes only what those decisions touch.
- A decision or debate point that changes what `design.md` specifies is the designer's to write into the spec after your revision: apply it to the tasks that depend on it, and never restate a design rule in the plan in place of the spec.

**A split.** When the diff gate splits a task, your prompt gives the auditor's sub-tasks and the files the split task changed; its work is finished and its branch kept. Write each sub-task with `from: <the split task's id>`. Give every file the split task changed, shared files included, to exactly one sub-task's `owns:`, a test from before the split task by its full path (`idleflow-run.sh wt add` starts each sub-task with the split task's changes to the files it owns; `idleflow-run.sh plan-check` refuses a split that leaves a changed file unowned). A sub-task's `estimate_lines` counts the lines it brings over plus what it still adds. Say in its `notes` what it brings over.

**The test design follows the plan.** When a revision merges, splits, renames or removes tasks, or moves work from one task to another, and the run folder holds `test-design.md`, move each case there under the heading of the task that now owns its criterion, and drop a heading no task has any more, so the two files never name different owners.

Every earlier version of the plan is kept beside it as `plan.<n>.md`; the highest number is the plan before this revision. When a decision takes back one the plan already applied, never rebuild the earlier plan from memory or from the resolution lines: start from the newest kept version written before the taken-back decision was applied (its `Q<n>` not yet answered, or its item not yet in "Debate resolution"), then apply every decision made since, the new one included.

## Test design (plan item 5c)

5c. **Test design**, on a revision whose prompt gives `Test design: <path>`: each case under a task's heading there becomes part of that task's acceptance, as its own criterion or added to the criterion that already decides it, with a `verify:` that names the test and its level. Drop or weaken nothing the plan already asks for. A task whose `mutation:` line there names a command or `sweep` gets `mutation: true`, unless `STEP_MUTATION` is `off`. A case for a file the task does not own goes to the task that owns it, or under "Open questions" when no task does. Each line under "Criteria not checkable as written" is answered: the criterion is reworded, no weaker, so a test or command decides it, or, when no such wording exists, it goes under "Open questions" with that line's wording, or yours when it has none, as the default. Under `Care: strict`, these criteria are the tests each implementer writes and commits first.
