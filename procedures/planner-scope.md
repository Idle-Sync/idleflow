# idleflow:planner: plan item 4, when the prompt gives `Scope history: <lines>`. The rules in `agents/planner.md` apply.

4a. **Past growth after agreement.** Each `Scope history:` line is one past run: its scope when it finished, how far its minutes and tasks grew after its plan was agreed, and how many changes it took.
- Read the typical growth from those lines, giving a run with no change its zero.
- Say it once in the "Size and time" part of the brief: how much scope grew after agreement in these runs.
- Widen a task's `estimate_minutes` by that typical growth only where the task has the same kind of open edge those runs grew on: something the issue or the plan leaves undecided. Name the widening and its reason in the task's `notes`.
- Leave every other task's estimate as the time log gives it. Never pad an estimate without saying so.
