# Modes: how much a run asks, and how careful it is

Two settings change what a `/idleflow:feature` or `/idleflow:fix` run does, not only how it talks. They are independent: any asking mode goes with any care mode. `asking:` (under "Talking to the human") and `care:` (under "Repo fit") in `.idleflow/conventions.md` are the repo's own; the human can name another mode for one run when they start it, and that holds for that run alone. `bash "$RUN" modes [--asking <mode>] [--care <mode>]` prints the two in force and records them in `run.json`; every later step reads them from there (`bash "$RUN" get asking`, `get care`).

## How much the run asks

- **`normal`**: the questions the steps ask, as they stand.
- **`pair`**: the human sees and steers each step. Besides every question `normal` asks, the run stops at each **checkpoint** below and asks **Go on (Recommended)** / **Change something** / **Stop the run**:
  - once the plan is locked, before any worktree exists;
  - for each task, once its gate passed, before its reviewers;
  - for each task, once its reviews are in and decided, before its merge (an approved task) or its fix round (a rejected one);
  - after the last merge's verification, before the retro.

  **Change something** takes the human's words as they are, appended to `.idleflow/runs/active/steer.md` under a `## <checkpoint>` heading. At the plan, the planner revises the plan with the issue and `steer.md` paths, as it does for an answered open question, and the plan check runs again. At a task, the task's implementer runs a fix round with its original prompt, `Fix mode: edit` and the `steer.md` path, then its report, its gate and every reviewer of the task again; such a round counts as a fix, not a retry. After the verification, the words become an entry of `after-merge.md` with its `/idleflow:fix` command, since a run never edits merged code. **Stop the run** stops as a `needs-human` stop does at that step.
- **`autopilot`**: the run decides for itself and reports at the end. Each question a step would ask is answered with the answer that step gives when the human is not present, and where a step gives none, with its recommended option. Each such answer is appended to `.idleflow/runs/active/decisions.md` as `<what was decided>: <the answer> (autopilot)`, and the final message lists them all, one line each, before anything else. Autopilot never answers these, which are always asked:
  - approving a repo command, pushing, starting a workflow, starting services, installing anything or changing the human's Claude Code setup, and opening an issue or anything else outside the repo;
  - a step whose answer would lose work or data, or that cannot be undone from git;
  - a question that has no recommended option and no answer for a human not present;
  - whether to keep blitz for a request that looks too big or risky for it (**Blitz**, step 1) when the human named blitz for this run; when blitz came from the conventions, autopilot takes the recommendation.

  With no human present to ask, such a question stops the run with `needs-human`, as each step says.

The asking mode never changes what is checked, and no mode skips a stop the steps make on a failure.

## How careful the run is

- **`normal`**: the pipeline as `commands/feature.md` describes it.
- **`strict`**: test-first and fully checked, on top of `normal`:
  - the planner marks every task `tests_first: true` and `mutation: true`, whatever context.md shows, and gives every rule the task adds or changes an acceptance criterion with a test of its own;
  - each implementer writes the tests for its acceptance first and commits them alone, before any code, runs them and records that they fail for the reason the criterion names, then writes the code until they pass, then refactors with them green; its report names that commit and the head of the failing run, and the share of changed lines its tests cover, with the command that measured it;
  - both the correctness and the conformance reviewer run at every size; they check that the task's commits put its tests before its code and that the recorded failing run belongs to that test commit, and reject a task whose code came before its tests, whose criteria include a rule with no test, or whose changed lines its tests leave uncovered;
  - the diff limit is half of what it would be, so the run makes smaller tasks.

  Every agent of a strict run gets `Care: strict` in its prompt. A repo with no tool that measures coverage gets an `unverified:` entry `tool: no coverage tool` for it, reported as checks no tool could make, never a pass.
- **`blitz`**: build first, think later, for prototypes and small tools with a handful of end users, where bugs are acceptable and correctness comes later. The steps are in **Blitz** below.

## Blitz

A blitz run has no plan, no debate, no worktrees, and no implementers or reviewers. The orchestrator builds the whole change itself, in one pass, and checks only that it runs. That is the one place idleflow's orchestrator writes code.

1. **Is blitz right for this?** Step 0 runs as it stands, then the explorer and the classifier (steps 1 and 2). When the classifier says size L or `risk: high`, or the context shows the change could lose data, reaches end users beyond its own few, moves money, or touches sign-in, permissions or secrets, say so in one sentence with the evidence and ask **Run it as normal (Recommended)** / **Keep blitz**. On **Run it as normal**, run `bash "$RUN" modes --care normal` (with the run's `--asking` when it has one) and go on with step 2 of `commands/feature.md` after the classification. On **Keep blitz**, append `care: blitz kept (<the reason it looked risky>)` to `decisions.md` and go on.
2. **Commands and services.** The repo command approvals (step 0, "Repo commands") and, when `bash "$RUN" get services` is not empty, the services check (step 0, "The services the tests need"), as a normal run asks them; nothing a repo command does runs without its approval. When the run has a gate (`bash "$RUN" get gate`, approved), its baseline: `bash "$RUN" repo-gate base`, so a failure the checkout already had is never this run's.
3. **A branch of its own.** `bash "$RUN" blitz` creates the branch `idleflow/<run id>/blitz` from the checkout and switches to it; it refuses while tracked files have uncommitted changes (show its message and stop). Nothing it commits reaches the human's branch until they merge it.
4. **Build.** Write the change in the main checkout as the issue asks, reading `context.md` and `.idleflow/conventions.md` first. Commit as you go, in the format `bash "$RUN" commit-style` prints and with the repo's attribution rule. Keep a list as you build of everything you skip or let through: a path with no test, a shortcut, missing error handling, a structure that will need refactoring, and any bug you know of, each with where it is.
5. **Check that it runs.** `bash "$RUN" repo-gate main --quick` when the run has an approved `gate_quick`, else `bash "$RUN" repo-gate main`. A failure the baseline did not have and you can fix is fixed and checked again; one you cannot is a known bug on the list. A failure whose output shows a cause outside the change (a service down, a missing tool, the network) is no bug of the change: say so in the final message and leave it off the list. With no gate, or one not approved (`repo gate: none`, exit 7), nothing checks that it runs: the final message says so, and the list gets an untested path for the whole change. Under `asking: pair`, this is the blitz run's one checkpoint, before the debt is written.
6. **Write the debt.** For each item on the list, add an entry to the debt file (`bash "$RUN" path debt`; copy `${CLAUDE_PLUGIN_ROOT}/templates/debt.md` first when it does not exist) in the template's form, with this run's id. Commit it alone: `docs: record what the blitz run skipped`, in the commit format in force.
7. **Finish.** No retro runs. The **Plugin gaps** question of step 9 comes first, as before every `finish`; then `bash "$RUN" finish done`, leaving the checkout on the blitz branch so the human can try the change at once. A blitz run that stops before this (a refusal, a stop the human chose) finishes `needs-human` the same way, and is started again rather than resumed: it has no plan to resume from. The final message opens with the `(autopilot)` choices under `asking: autopilot`, then names the branch and how to bring it in (`git switch <the branch the run started from> && git merge idleflow/<run id>/blitz`), says in one line that correctness and structure come later, and lists each debt entry in one line.

## The debt file

The debt file (`bash "$RUN" path debt`, `debt.md` by default, conventions "Records") keeps what blitz runs left, so the next session and every later run know about it, not only the human who was there. Each `## ` entry names what it is, where it is, the run that left it, and what fixing it takes.

- The explorer lists the entries whose files the issue touches in `context.md`, and the planner gives each one to the task that changes those files: the task fixes it, or the plan says under "Open questions" why it stays.
- A task that fixes an entry removes it from the debt file in the same commit as the fix. The debt file is shared by every task, as `shared_files` are, so no task needs to own it. It is never merged by union, since a union of two removals would bring both entries back, so the planner gives the entries of one group to one task, or puts the tasks that fix them in different groups.
- `/idleflow:progress` and `/idleflow:endsession` name the open entries, and `/idleflow:doctor` counts them (`bash "$RUN" debt`).
