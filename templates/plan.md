# Plan: <issue title>

run: <run-id>
size: S | M | L
greenfield: false
issue: <link or one-line reference>

## Brief for the human
<The plan in plain English for someone who has not read the rest of it, rewritten from the plan as it stands on every write and revision. No task id on its own, no file list, no term the human would not use. Six parts, in this order, each a bold label followed by its lines; a part with nothing in it says `none`.>

**What will change:** <one line per task, the change as the human will notice it once it is built>

**What is not being done:** <each item of "Not doing" and each cut the debate accepted, with its reason>

**Decisions taken for you:** <each default the plan uses for an open question, each red-team point the plan adjudicated, and each point deferred to the human, with what the plan does until it is answered>

**Risks:** <each risk, and how the plan handles it>
**Invariants and budgets:** <track: system only: each invariant and budget the tasks name, by id with its rule or measure in plain words, and the change that touches it; `none` when no task names one>

**Size and time:** <the estimated lines and minutes for the whole plan, the reviewer runs and their minutes apart, the number of groups, and whether any work waits on outside evidence such as a CI job or a deploy>

**What happens next:** <the groups in order, the reviews each task gets, the merge, and when the human is next asked something>

## Goal
<Two sentences: the observable change, and what "done" means.>

## Not doing
<Bullet list of things deliberately out of scope, each with a one-clause reason. The cost critic attacks this section.>

## Stack & style constraints
<Copied from .idleflow/conventions.md so implementers and reviewers see one list: readability mode; every "Stack decisions" line that touches this change, including libraries chosen by the library scout (name + research file) and capabilities the human chose to hand-write. A task may not contradict these.>

## Interfaces (serial, land first — omit if none)
<Shared types, signatures, schema changes every parallel task depends on. This is task T0 if present.>

## Shared resources
<What the tasks' commands use that cannot be given to each task on its own and that `shared_resources` in conventions does not already name. One line each: `- <name> — <what uses it, and why it cannot be split per task>`, with a name of `[a-z0-9-]`, or `none`.>

## Tasks
<One section per task, headed `### T<n>: <title>`. The id names the task's worktree folder and branch, so it is `T` and a number, nothing else.>

### T1: <title: what the task delivers, in a few words; the merge commit's subject uses it, so it does not start with "merge">
group: 1                      # tasks in the same group run in parallel; groups run in order
depends_on: []                # task ids
blocked_until: none           # or: revision — <what it waits to learn, from which task>; or: ci <job> — <what it waits to learn from that CI job>; its section is final only after that task has run
model: standard | frontier     # a model tier (config/models.conf); the older names sonnet and opus mean these
tests_first: true | false     # true when context.md §4 shows no tests for the entry points
mutation: true | false        # the implementer proves the tests catch deliberate faults in the code this task changes, in files it owns (see STEP_MUTATION)
security: true | false        # security-relevant as procedures/security-review.md §1 defines; gets the security reviewer
risk: low | high — <class>    # high when a mistake costs money, weakens security, loses data, exposes other people's data, or cannot be undone
ui: true | false              # touches what an end user sees; gets the design spec and the design reviewer
api: true | false             # changes a surface other programs or developers call; gets the API reviewer
cause: none                   # for a bug: source <file>:<function> | with <task-id> | symptom — <why the source cannot be fixed>
from: none                    # for a sub-task of a split: the split task's id (T<n>)
uses: none                    # or [<name>, ...]: shared resources its commands use (the gate's included), from conventions' shared_resources or ## Shared resources
invariants: none              # track: system only: none or [INV-<n>, ...], the invariants this task's change could break (headings in the system invariants.md)
budgets: none                 # track: system only: none or [BUD-<n>, ...], the budgets this task's change could move (headings in the system budgets.md)
estimate_lines: <N>           # hand-written code lines, added+deleted
estimate_minutes: <N>         # from the time log's rows for similar tasks; say so in notes when there are none
owns:                         # globs; no overlap with other tasks in the same group; an existing test by its full path
  - src/path/**
  - tests/path/**
new_files: none               # or one line per file the task creates, tests and docs included:
  # - src/path/new.py — <its one job> — searched: <where you looked> → <why no existing file can take it>
entry_points:
  - src/path/file.py: <function/class>
acceptance:
  - A1: <observable behaviour>  → verify: <command or test name | ci <job name>, only for what needs a service the run cannot start>
  - A2: ...
notes: <anything the implementer must know that context.md doesn't say; max 5 lines>

### T2: ...

## Merge order
<T0 → T1, T2 (parallel) → T3. State it even if obvious.>

## Verification after merge
<The one command that runs the suite / smoke test. Required.>

## By hand after merge
<Changes to files git ignores (a local design-system copy, a config kept out of git): no task can make them, since no worktree has the file and no merge carries it. One line each: `- <path> — <the change>`, or `none`. The run's final message repeats them.>

## Open questions for the human
<Only things the plan cannot resolve. Empty is fine. One line each, numbered, with what the plan assumes until answered:>
- Q1: <question> (default: <the answer the plan is written for>)

## Debate resolution (filled in on revision)
- R1: accepted — <what changed> | rejected — <why> | deferred to human — <question>; a point the human decided ends with "(human decision)"
- C1: ...
