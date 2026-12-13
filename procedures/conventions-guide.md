# What `.idleflow/conventions.md` means

This file explains each section and setting of a repo's `.idleflow/conventions.md`, under the same headings. Agents act on that file; read this one only when a setting's meaning or options are needed, or to show them to the human.

## Code style (always on, every mode)

- **Simplest thing that is correct and robust.** No abstraction, option or layer the acceptance
  criteria do not need today. Three similar lines beat a helper used once.
- **Plain names, no jargon.** A function reads from its name and first five lines to someone who
  knows the language but not the codebase. `customers_without_orders` not `cust_filt`;
  `retry_after_seconds` not `rsec`. No abbreviations the codebase does not already use everywhere.
- **One idea per function.** If a docstring needs "and", split it.
- **Early return over nesting.** Handle the error or edge case first, then the main path flat.
- **Comments say why, not what.** Code that needs a "what" comment gets rewritten.
- **Boring over clever.** Standard library before a dependency; a loop before metaprogramming;
  a plain dict before a class, until there is behaviour to attach.
- **Handle failures where they happen.** No bare `except`/`catch`, no swallowed errors, no
  silent fallbacks. If something can be missing, say what happens then.
- **Match the repo.** Inside an existing module the surrounding code wins over this file; for new
  modules this file wins.

## Writing docs, commits and comments (always on)

- **No meta commentary.** Nothing narrates how the repo came to be: no "the user asked", <!-- vocab: allow -->
  "as requested", "per our discussion", "I'll now", "after review". State the fact, decision or
  reason. Applies to every `.md`, commit message, pull request, issue, session note, research file
  and code comment. The conformance reviewer rejects on it.
- **Docs describe the code as it is.** A change that makes a sentence wrong fixes it in the same
  commit. Plans live in `prd.md` and `progress.md` "Next", nowhere else.
- **Attribution and releases** follow the `co_author_claude:` and `releases:` lines in `AGENTS.md` or `CLAUDE.md`.

## Readability mode

**`mode`** (default `unset`)

Set by the first `/idleflow:feature` or `/idleflow:init` run (it asks), or by `/idleflow:style`.

| mode | what the implementer does | best for |
|---|---|---|
| `explicit` | Loops, named intermediate values, one step per line. No comprehensions, chained calls, ternaries or one-liners that do two things. | Mixed-experience teams, teaching codebases, code a non-programmer reviews. |
| `idiomatic` | The language's native idioms wherever they fit: comprehensions, built-ins, chaining, pattern matching. | Experienced teams who want less code. |
| `balanced` | An idiom only when it reads as one plain sentence (single clause, no nesting, one line); otherwise explicit. | New projects. The default for an empty repo when nobody answers. |
| `repo` | Write like the surrounding code. Before writing, read the file being changed and its nearest neighbours (same directory or layer, and their tests); match their naming, comment style and density, guard and early-return shape, call style and test structure. No pattern, helper or idiom they do not already use; a new file copies the closest existing file of its kind. Where neighbours and the code-style rules disagree on shape, neighbours win; failure handling still follows the rules. | Existing codebases. Offered first on any repo with code, and its default when nobody answers. |

In every mode, a construct that takes two readings to understand is wrong.

## Project docs

**`docs`** (default `unset`)

`yes`: the repo keeps `prd.md`, `progress.md`, `index.md` and `vocabulary.md` in `idleflow-docs/`
(`idleflow-docs/research/` for library and stack research, `idleflow-docs/sessions/` for
end-of-session notes) and a block in `AGENTS.md`; the doc-keeper grounds every doc against the code
at the start of each run and the retro updates them after every run. Set to `yes` automatically for
greenfield runs or when those files exist. `no` leaves them out. Either way idleflow's own records
(the conventions, lessons, time log, debt file) live in `.idleflow/`, the repo root keeps only
`README.md`, `AGENTS.md` and `CLAUDE.md` of what idleflow writes, and idleflow writes nothing into `docs/`.

**`docs_in_git`** (default `unset`)

`yes` commits `idleflow-docs/`. `no` keeps it out of git through the file `ignore_in:` names. Asked
once, the first time docs are turned on.

**`lessons_in`** (default `unset`)

Where the lessons file lives: `idleflow` is `.idleflow/lessons.md`; `docs` is `docs/lessons.md`
(setup does not offer it; a repo that set it keeps it); a path uses a lessons file the repo already
keeps. Always committed. Unset means `.idleflow/`.

## Release

**`release`** and **`kept_data`** (default `unset`)

`unreleased`: no one outside the team uses the software (no public end users, no outside API
callers, no stored data anyone needs kept). Then no plan, task or review adds or asks for anything
whose only purpose is keeping something old working for end users or callers beside the new one;
a change replaces the old thing everywhere in one go, and no finding about breaking existing
end users or callers is raised. The code still works, tests pass, and teammates' setups
keep working: a change that needs their local data reset says so in its PR. `kept_data: yes`: the
team keeps a shared development or staging database whose data survives changes, so a schema change
still comes with a migration, without rollback or compatibility work; `no`: development data may be
reset. `live`: the software has end users or callers outside the team, and every rule that protects
them applies. `unset` reads as `live` until setup or init answers it. Stored data in a format other
programs read back keeps its compatibility rules either way.

## Structure

Where new code goes. Set by `/idleflow:init` and `/idleflow:setup` for a project with two or more
parts that deploy on their own, or accounts; `unset` leaves it to the code already there.

- `topology`: `single` (the whole project is one part), `monorepo` (several parts deploy from this repo) or `split` (the
  project's other parts are in other repos).
- `grouping`: `feature` (a folder per thing the product does) or `layer` (a folder per kind of code).
- `shared_dir`: the folder for code more than one feature or part uses; `none` when nothing is shared.
- `tests_in`: `beside` (each test next to the file it tests), or the folder that holds the tests.

## Records

Where this repo keeps the records idleflow reads and writes. Point a line at a file the repo already
keeps instead of getting a second set. `idleflow-run.sh path <name>` resolves each one. Unset or missing lines
mean the default.

- `prd_file`, `progress_file`, `index_file`, `vocabulary_file`, `sessions_dir`, `time_log`,
  `debt_file`, `learning_log`: relative paths inside the repo. The debt file holds what a quick,
  `care: blitz` or `care: mvp` run skipped or let through, one `## ` entry per item, committed; the
  run that fixes an entry removes it in the same commit. `learning_log` is written only under
  `learning: teach`. The vocabulary file holds one term per concept for the repo's docs (`idleflow-run.sh vocab`).
- `system_dir`: the folder of the project docs (`architecture.md`, `design/`, `decisions.md`, and the
  system track's others), `idleflow-docs/system` when unset. A team repo may keep them beside the docs
  it publishes; setup asks once.
- `layout`: `new` (default) keeps the docs people read in `idleflow-docs/` and idleflow's records in
  `.idleflow/`. `old` keeps the pre-layout places: the PRD, progress, index, vocabulary, debt and
  learning files at the repo root, and sessions, design system, market research and research under
  `docs/`. A repo set up before the layout has its files moved once, at the start of its next
  command (a team's repo is asked first), which writes `new` and points the lines above at the new places; after that the root and `docs/` are the
  project's alone. `idleflow-run.sh layout keep` writes `new` without moving. A line above whose value is one of those old places
  counts as that old default, not as a choice.
- `generated_docs`: the Markdown files whose generated blocks `idleflow-run.sh docs` keeps, space-separated,
  or `none`. Unset means every tracked Markdown file with a block, plus the index, the progress file,
  `AGENTS.md` and `CLAUDE.md` even when kept out of git. Name the files when the repo holds Markdown whose
  markers are content (a template it ships).
- `index_rewrite`: `yes` lets the retro rewrite the index after a run; `no` leaves it to the repo's
  own process (tasks add their rows through `shared_files`).
- `session_names`: `time-author` (`s_<YYYYMMDD-HHMM>-<author>.md`, safe with several writers),
  `per-person` (`<person>/s_0001.md`: each human numbers their own folder; the folder is the GitHub
  login, or `git config idleflow.person <name>`), or `numbered` (`s_0001.md`, ...; two writers can
  pick the same number).
- `history_in`: where the work history (`.idleflow/idleflow-work-history.md`, one section per run
  and a line per merged task, kept after worktrees, branches and run folders are gone;
  `idleflow-run.sh history <id>`) lives: `repo` commits it when each run finishes or is parked; `local` keeps
  it in this clone only (listed in `.git/info/exclude`). Unset means `local`.
- `run_records`: what happens to a `done` run's folder under `.idleflow/runs/` (plan, reviews, gate
  results, decisions, reports): `keep` leaves it as the run's archive, and the work history names it
  with the commit the run ran up to; `remove` deletes it when the next run starts, once its session
  was handed off (`/idleflow:endsession` reads its findings first), leaving only the history's lines
  and git history; the retro then has no earlier runs to compare, so suggestions and lessons that
  need a signal in two runs stop. A run that stopped before `done` keeps its folder either way, for
  resume. Unset means `keep`.
- `shared_files`: space-separated paths every task may add its own lines to (a `CHANGELOG.md`, an
  index the repo's checks require a row in per new file). No task owns them, they merge by union, and
  a task changes only the lines it adds.

## Talking to the human

How idleflow talks to the human (`procedures/talking.md` in the plugin).
- `language`: `auto` replies in the language the human writes in, or a language name to always use
  it; files, commits and code keep the repo's language.
- `tone`: `plain` (direct, no filler), `friendly` (plain, warmer), `terse` (fewest words).
- `explain`: `novice` (every term, option and recommendation explained, "why?" answered in depth),
  `standard` (the rules alone) or `expert` (decisions and facts only); `unset` is `standard` until
  setup or init asks.
- `asking`: how often a run stops for the human: `pair` (after each step), `normal` (at the big
  decisions) or `autopilot` (only before a risky or irreversible step; takes its own recommendation
  everywhere else and lists those choices at the end). A missing line means `normal`; a run can be
  given another mode for itself alone.
- `plan_review`: what a run does once the plan is locked, before building. `ask` (default, also when
  missing) shows the plan's brief in plain English (what will change, what is left out, what was
  decided for the human, risks, size, what comes next) and asks Build it, Change something or Stop;
  `auto` shows the brief and starts building, as a run with no human present or under `autopilot`
  always does; under `pair` the brief is always asked about.
- `scope_warning`: what a run does when its agreed scope grows. A run's scope (its tasks, estimated
  lines and estimated minutes) is frozen when its plan is agreed, and a milestone's when its boxes in
  `progress.md` are agreed; each later change is recorded in the work history with who asked and
  what it added. `flag` (default, also when missing) stops once the estimated minutes or tasks grew
  past `SCOPE_GROWTH_PCT` (25%) or after `SCOPE_CHANGES` (3) changes, shows the agreed scope against
  the current one, and asks: accept the new scope, move the new parts to a later run, or cut back to
  the agreed scope; with no human present the run cuts back and keeps the new parts in the work
  history, with the command that builds them.
  `quiet` never stops, still records each change and states the growth in the final report. `off`
  keeps and reports nothing. The two thresholds live in `config/idleflow.conf` and are set with
  `/idleflow:customize`.
- `report`: `builder` (tasks, files, tests, commands) or `manager` (what changed for end users, what
  is left, risk, time and cost, with the commands in a closing section).
- `learning`: `off`, `teach` (novice explanations and a learning note per run in the learning log)
  or `shadow` (idleflow plans, explains and reviews; the human writes the code);
  `procedures/learning.md` has the steps.

Internal ids (T2, R3, C1) are never shown on their own in any tone.

## Repo fit

How idleflow fits a repo's own rules. Unset or missing lines keep idleflow's defaults. A command here
(`worktree_setup`, `gate`, `services`, `services_start`, `code_map_query`, `code_map_status`,
`component_add`) runs only as committed, and only after each human approved that exact text on their
own clone (`idleflow-run.sh approve <key>`, kept in local git config); a changed command is asked about again.
`unset`: nobody has decided, so setup and the end of a run may propose one; `none`: the repo goes
without.

- `api_docs`: the folder holding the API and service reference `/idleflow:api-docs` writes, with a
  source list beside each docs file (`<docs file>.sources`); every run keeps those docs true to the
  code. `none`: no such reference.
- `component_add`: the command that adds one component of the repo's component library through its
  own installer, `<name>` where the component's name goes; runs in a task's worktree. Recorded from
  the explorer's "UI components" line; approved like the other commands.
- `worktrees_in`: `sibling` puts task worktrees next to the repo (`<repo>__wt/<task>`); `inside` puts
  them in `.idleflow/worktrees/` (ignored), for projects that must not write outside their folder;
  tools that scan hidden folders may then see them.
- `worktree_setup`: one shell command run in every new task worktree before the implementer starts
  (build the worktree's own Python environment, link large shared folders, copy fixtures); `$MAIN` is
  the main checkout, `$WORKTREE` the new one. Never link the main checkout's `node_modules`, `.venv`
  or `venv` into a worktree; `wt add` refuses such a link. A failure, or a change to a tracked file,
  stops the worktree.
- `gate`: the one command that says whether the repo is healthy (its check script, `make check`,
  `npm test`). Set, it is the definition of done: run on the base before building, by each
  implementer after its last change, by the correctness reviewer, and after the merge.
- `gate_runs`: `every-task` runs the gate on the base, for each task and after the merge; `once` (for
  a gate slower than `SLOW_GATE_SECONDS`) runs `gate_quick` for each task and the full gate once after
  the merge, checking the base only if that fails. `gate_quick` follows the same approval rule as `gate`.
- `coverage` and `mutation`: the repo's own commands that measure test strength, run in a task's
  worktree with the task's test or source files appended. `coverage` reports which lines and branches
  the tests run; `mutation` runs a mutation testing tool the repo already has. Set, each implementer
  measures its changed lines with them and the correctness reviewer checks the result; unset,
  coverage goes unmeasured outside `care: strict` and the implementer's hand-made mutation sweep
  stands in for the tool. Same approval rule as `gate`.
- `preview` and `preview_url`: the command that serves the app from a checkout
  (`npm run dev -- --port "$IDLEFLOW_PORT"`) and its address, which must be on this machine
  (`http://localhost:${IDLEFLOW_PORT}`; `${IDLEFLOW_PORT}` is replaced with the task's port). The
  design reviewer starts it in a task's worktree only through `idleflow-run.sh preview`, to screenshot phone
  and desktop widths when a browser tool is available. Same approval rule as `gate`. When the app
  needs an API and a database to show a task's work, the command starts the worktree's whole stack:
  the API from the worktree's code on `$IDLEFLOW_PORT_API`, and its own database on
  `$IDLEFLOW_PORT_DB` named `$IDLEFLOW_DB`, with the worktree's migrations applied. Each task gets its
  own three ports and name; stopping the preview ends all of it.
- `services`: one quick shell command that exits 0 when every service the tests need is up
  (`pg_isready -t 3 -h localhost -p 5433 && redis-cli -p 6380 ping`), each part limiting its own wait
  so a hung service fails in seconds. Run from the main checkout before the gate's baseline and before
  each group's build and review; a failure stops the run with a question. It only checks, never
  starts. Same approval rule as `gate`.
- `services_start`: one shell command that starts those services and returns once they are starting
  (`docker compose up -d db cache`, `pg_ctl -D .pg -l .pg/log start`), never one that stays in the
  foreground. When the check fails, the run asks, runs it once from the main checkout, then checks
  again for up to `SERVICES_START_SECONDS`. The run never stops what it started; its final message
  says what it started. Same approval rule as `gate`.
- `shared_resources`: what the repo's commands use that cannot be given to each task on its own, as
  `<name> — <what uses it>` parts separated by `;` (`integration-db — the suites under
  tests/integration, which process every due row`); a name is `[a-z0-9-]`. A task whose plan section
  names one under `uses:` holds it while each of its commands runs through `idleflow-run.sh exec`, and the gate
  holds all of them; every command of the holding task goes on, others wait up to
  `LOCK_WAIT_SECONDS`. The hold is per machine, so other runs and clones naming it wait too. Declare
  a resource only when it cannot be split: one a command can point at per task (a database named
  `$IDLEFLOW_DB` on `$IDLEFLOW_PORT_DB`, a folder under `$IDLEFLOW_TMP`) keeps tasks parallel instead.
  `none`: the repo's commands share nothing.
- `preview_in`: `worktree` serves each task's worktree before review; `main` is for an app that runs
  only from the main checkout (a dev stack whose containers mount it): screens are checked once, from
  the main checkout, after the last merge, and the plan writes a browser criterion as
  `verify: browser after merge`.
- `commit_format`: `conventional` (Conventional Commits subjects of at most 72 characters, merges
  `chore: merge <task title>`) or `plain` (plain-sentence subjects, no prefix, merges `Merge
  <task title>`). Either way the subject says what changed and reads on its own in `git log`; run and
  task ids go in the body (`Run:`, `Task:`), never the subject, and nowhere under a purpose `solo` or `oneoff`. `unset`, and the retired `idleflow`
  (task commits `T1: ...`), follow the style the repo's history uses, else `conventional`
  (`idleflow-run.sh commit-style` prints the one in force); setup asks.
- `rereview`: who looks again after a fix round that changed code. `touched` re-runs the reviewers
  that rejected and those whose area the fix changed (code, styles and markup, docs), unless the fix
  is larger than `REREVIEW_ALL_LINES` or changed files no finding named; an approval that stands is
  recorded with the commit it saw. `all` re-runs every reviewer of the task. Missing means `touched`.
- `care`: how careful a run is, lightest first. `blitz` (prototyping): runs go the light way of
  `/idleflow:quick`, which previews first or builds in one pass with no plan or worktrees and one
  correctness check, for prototypes and small tools where bugs are acceptable; skips go to the debt
  file. `mvp` (for the first real end users): a low-risk task of size S or M with no new dependency
  goes the light way with tests for each feature's main flows, a correctness review whose blocking
  findings are fixed, and the design review on screens; any other task goes through the whole
  pipeline; skips go to the debt file. `normal`: the pipeline as it stands. `strict`: every task's
  tests written first and recorded failing, every rule tested, mutations swept, coverage of the
  changed lines required, both reviewers at every size, the diff limit halved. Missing or `unset`
  means `mvp` (it meant `normal` before, so `modes` and the doctor say so while the line is missing);
  any other value means `normal`, with a warning. `/idleflow:init` and `/idleflow:setup` ask once; a
  run can be given another mode for itself alone. Moving down is a change of this line, and only new
  work goes lighter; moving up is a promotion run, `/idleflow:feature promote <mode>`. Steps are in
  `procedures/modes.md`.
- `while_waiting`: what a run does while a slow step's result is pending. `work` goes on with
  whatever needs nothing that result decides and touches no file the slow step uses; `wait` waits for
  each result. A missing line means `wait`.
- `code_map`, `code_map_query` and `code_map_status`: the code map a large repo accepted (the tool's
  name, or `none`), the command that searches it (the query is its last argument; it only reads, as
  agents query in parallel) and the command that updates its index and says whether it is current.
  Agents use it to find where to look and confirm every hit with a text search or by reading the
  file; when it fails, they search without it. Its index stays out of git. With `none`, agents get the map
  idleflow keeps itself, `idleflow-run.sh code-map`.

## System track

How idleflow treats a project whose end users are programs and developers. Set by `/idleflow:init` and
`/idleflow:setup`; `procedures/system-track.md` says how the docs, licence and CI pieces are made.

- `track`: every project keeps `architecture.md`, `design/` and `decisions.md` in the folder
  `idleflow-run.sh path system` prints (from `templates/system/`); the planner reads them before each
  plan and asks before a plan changes a boundary, a data owner or the stack. `app` (the default; a
  missing line means `app`) adds nothing more. `system` is for an engine, library, backend runtime,
  database layer, protocol or other infrastructure: `invariants.md`, `budgets.md`, `stability.md` and
  `threat-model.md` there also bind every run. Under `care: normal` or `strict` any project may also
  keep `journeys.md`, `threat-model.md`, `runbook.md` and `help.md` there, each proposed when the code
  calls for it and kept off by a `- declined: project-docs -> <doc>` line in
  `.idleflow/suggestions.md`. Under `track: system` each plan task names
  the invariants (`INV-<n>`) and budgets (`BUD-<n>`) its change could touch, and `idleflow-run.sh plan-check`
  requires both fields; test design adds property, fuzz or simulation cases for named invariants
  and end-to-end and packaging cases for API tasks; the correctness reviewer blocks on a broken
  invariant or a budget over its limit; the API reviewer judges breaking changes by `stability.md`;
  the security reviewer checks against `threat-model.md`; doc-keeper keeps the docs true to the
  code; the retro appends the run's system decisions to `decisions.md`.
- `bench`: the command that runs the committed benchmark suite and prints one
  `BUD-<n> <number> <unit>` line per budget it measures. Asked and approved like `coverage` and
  `mutation`. Set and approved, the correctness reviewer runs it for a task that names budgets and
  checks the output with `idleflow-run.sh budget-check`; unset, those budgets are reported unverified.
- `licence`: the licence chosen at init, as its SPDX identifier, or `none` for proprietary code.
  `LICENSE` at the repo root matches it.

## Ignore rules

**`ignore_in`** (default `unset`)

Where idleflow writes its own ignore rules (`.idleflow/runs/`, a local `idleflow-docs/`) and the
`merge=union` rules for its records. `exclude`: `.git/info/exclude` and `.git/info/attributes`,
local to this clone. `gitignore`: `.gitignore` and `.gitattributes`, shared with every clone. Until
answered, rules go to `.git/info/exclude`. A stack's own entries (`node_modules/`, `.venv/`,
`dist/`, `.env`) always go in `.gitignore`.

## Context hook

**`context_hook`** (default `unset`)

Whether a hook measures how full a session's context window is, in this repo only (`idleflow-run.sh context`,
`/idleflow:context-check`). `local` registers it in `.claude/settings.local.json` and keeps its copy
in `.idleflow/hooks/` out of git; `repo` registers it in the committed `.claude/settings.json` for
every teammate; `off` installs nothing. Unset means `local`. Each model's window and the hand-off
share are in `config/context.conf`; a project's `.idleflow/context.conf` changes them.

## Pushback

Agents question a decision when the evidence says it is wrong: the conflict in one sentence, the
evidence with its path or URL, a better option with its cost. Once; then the human's call stands and
the reason is recorded. No pushback without evidence; no agreement without checking.

## Tooling

Skills, plugins and workflows accepted from the tooling advisor, one line each, with the job they
cover. Full detail in `tooling.md` in the research folder (`idleflow-run.sh path research`). Request missing
skills with `/idleflow:skills-feedback`; report idleflow problems with `/idleflow:plugin-feedback`.

## Stack decisions

Accepted stack advisor proposals and libraries chosen from the library scout's research, one line
each. The planner treats these as constraints; implementers may not introduce a tool or hand-written
replacement that contradicts them. Declined items are listed too so they are not proposed again.
