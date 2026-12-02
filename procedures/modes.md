# Modes: how much a run asks, and how careful it is

Two settings change what a `/idleflow:feature` or `/idleflow:fix` run does, not only how it talks. They are independent: any asking mode goes with any care mode. `asking:` (under "Talking to the human") and `care:` (under "Repo fit") in `.idleflow/conventions.md` are the repo's own; the human can name another mode for one run when they start it, and that holds for that run alone. `bash "$RUN" modes [--asking <mode>] [--care <mode>]` prints the two in force and records them in `run.json`; every later step reads them from there (`bash "$RUN" get asking`, `get care`).

## How much the run asks

- **`normal`**: the questions the steps ask, as they stand.
- **`pair`**: the human sees and steers each step. Besides every question `normal` asks, the run stops at each **checkpoint** below and asks **Go on (Recommended)** / **Change something** / **Stop the run**:
  - once the plan is locked, before any worktree exists: this checkpoint is the plan review question of `commands/feature.md` step 4 (**The brief**), which shows the plan's "Brief for the human" and asks **Build it (Recommended)** / **Change something** / **Stop** in place of the three answers above;
  - for each task, once its gate passed, before its reviewers;
  - for each task, once its reviews are in and decided, before its merge (an approved task) or its fix round (a rejected one);
  - after the last merge's verification, before the retro.

  **Change something** takes the human's words as they are. At the plan, they go to `decisions.md` and the planner revises the plan, its brief included, as **The brief** in `commands/feature.md` step 4 says; the plan check runs again and the brief is shown again, for at most two changes. At the other checkpoints, they are appended to `.idleflow/runs/active/steer.md` under a `## <checkpoint>` heading. At a task, the task's implementer runs a fix round with its original prompt, `Fix mode: edit` and the `steer.md` path, then its report, its gate and every reviewer of the task again; such a round counts as a fix, not a retry. After the verification, the words become an entry of `after-merge.md` with its `/idleflow:fix` command, since a run never edits merged code. **Stop the run** stops as a `needs-human` stop does at that step.
- **`autopilot`**: the run decides for itself and reports at the end. Each question a step would ask is answered with the answer that step gives when the human is not present, and where a step gives none, with its recommended option. Each such answer is recorded as `procedures/talking.md` **Deciding for a human who is not there** says, with its reason and every option it turned down, and the final message lists them all before anything else. Autopilot never answers these, which are always asked:
  - approving a repo command, pushing, starting a workflow, starting services, installing anything or changing the human's Claude Code setup, and opening an issue or anything else outside the repo;
  - a step whose answer would lose work or data, or that cannot be undone from git;
  - a question that has no recommended option and no answer for a human not present;
  - whether to keep a quick run for a request that looks too big or risky for it (the step-up check of `procedures/quick.md`) when the human named the light way for this run; otherwise autopilot takes the recommendation.

  With no human present to ask, such a question stops the run with `needs-human`, as each step says.

The asking mode never changes what is checked, and no mode skips a stop the steps make on a failure.

## How careful the run is

- **`normal`**: the pipeline as `commands/feature.md` describes it.
- **`strict`**: test-first and fully checked, on top of `normal`:
  - the planner marks every task `tests_first: true` and `mutation: true`, whatever context.md shows, and gives every rule the task adds or changes an acceptance criterion with a test of its own; when the test design ran, its cases are among those criteria, so they are the tests written first;
  - each implementer writes the tests for its acceptance first and commits them alone, before any code, runs them and records that they fail for the reason the criterion names, then writes the code until they pass, then refactors with them green; its report names that commit and the head of the failing run, and the share of changed lines its tests cover, with the command that measured it;
  - both the correctness and the conformance reviewer run at every size; they check that the task's commits put its tests before its code and that the recorded failing run belongs to that test commit, and reject a task whose code came before its tests, whose criteria include a rule with no test, or whose changed lines its tests leave uncovered;
  - the diff limit is half of what it would be, so the run makes smaller tasks.

  Every agent of a strict run gets `Care: strict` in its prompt. A changed line no test runs fails a strict task, with no exception for a line the implementer says no test can reach. A repo with no tool that measures coverage gets an `unverified:` entry `tool: no coverage tool` for it, reported as checks no tool could make, never a pass.
- **`blitz`**: build first, think later, for prototypes and small tools with a handful of end users, where bugs are acceptable and correctness comes later. What it does is in **Blitz** below.

## Blitz

`care: blitz` is prototyping mode (`procedures/quick.md` **Prototyping mode**). A blitz run has no plan, no debate, no worktrees, and no implementers or second reviewer: it is `/idleflow:quick` (`${CLAUDE_PLUGIN_ROOT}/skills/quick/SKILL.md`), whose steps the orchestrator follows and whose build it writes itself. That is the one place idleflow's orchestrator writes code.

Under `learning: shadow`, `bash "$RUN" modes` turns blitz into `normal`: shadow hands the human each task of a plan, and blitz has neither (`procedures/learning.md` **Shadow**). A `/idleflow:feature` or `/idleflow:fix` run that is not under `care: blitz` may still go the light way for a small ask, as `commands/feature.md` **A small ask** says. A `/idleflow:feature` or `/idleflow:fix` run under `care: blitz` decides at the end of step 0, once `issue.md` is written:
- When the human named blitz, quick or a prototype for this run, follow `skills/quick/SKILL.md` from its step 2, with this run and the issue as the ask.
- When blitz comes from the conventions, ask **The light version: /idleflow:quick (Recommended)** / **The full command**. The light version goes on as above. **The full command** runs `bash "$RUN" modes --care normal` (with the run's `--asking`) and goes on with step 1 as `normal`.

## The debt file

The debt file (`bash "$RUN" path debt`, `.idleflow/debt.md` by default, conventions "Records") keeps what blitz and quick runs left, so the next session and every later run know about it, not only the human who was there. Each `## ` entry names what it is, where it is, the run that left it, and what fixing it takes.

- The explorer lists the entries whose files the issue touches in `context.md`, and the planner gives each one to the task that changes those files: the task fixes it, or the plan says under "Open questions" why it stays.
- A task that fixes an entry removes it from the debt file in the same commit as the fix. The debt file is shared by every task, as `shared_files` are, so no task needs to own it. It is never merged by union, since a union of two removals would bring both entries back, so the planner gives the entries of one group to one task, or puts the tasks that fix them in different groups.
- `/idleflow:progress` and `/idleflow:endsession` name the open entries, and `/idleflow:doctor` counts them (`bash "$RUN" debt`).
