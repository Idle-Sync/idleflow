# Conventions for this repo

Read by the planner, every implementer and the conformance reviewer at the start of every
idleflow run. Commit this file. Edit it by hand whenever a decision changes, or run
`/idleflow:style` to re-answer the readability question.

## Code style (always on, every mode)

- **Simplest thing that is correct and robust.** No abstraction, option, or layer that the
  acceptance criteria do not need today. Three similar lines beat a helper used once.
- **Plain names, no jargon.** A reader who knows the language but not the codebase should
  understand a function from its name and its first five lines. `customers_without_orders`
  not `cust_filt`; `retry_after_seconds` not `rsec`. No abbreviations the codebase does not
  already use everywhere.
- **One idea per function.** If a docstring needs "and", split it.
- **Early return over nesting.** Handle the error or edge case first, then the main path flat.
- **Comments say why, not what.** Code that needs a "what" comment gets rewritten instead.
- **Boring over clever.** Standard library before a dependency; a loop before metaprogramming;
  a plain dict before a class, until there is behaviour to attach.
- **Handle failures where they happen.** No bare `except`/`catch`, no swallowed errors, no
  silent fallbacks. If something can be missing, say what happens then.
- **Match the repo.** When this file and the surrounding code disagree, the surrounding code
  wins inside an existing module; this file wins for new modules.

## Writing docs, commits and comments (always on)

- **No meta commentary.** Nothing in this repo narrates how it came to be: no "the user <!-- vocab: allow -->
  asked", "as requested", "per our discussion", "I'll now", "after review". State the fact,
  the decision, or the reason. Applies to every `.md`, commit message, pull request, issue,
  session note, research file and code comment. The conformance reviewer rejects on it.
- **Docs describe the code as it is.** A change that makes a sentence wrong fixes the
  sentence in the same commit. Plans live in `prd.md` and `progress.md` "Next", nowhere else.
- **Attribution and releases** follow the `co_author_claude:` and `releases:` lines in `CLAUDE.md`.

## Readability mode

mode: unset

Set to one of these by the first `/idleflow:feature` or `/idleflow:init` run (it asks), or by `/idleflow:style`.

| mode | what the implementer does | best for |
|---|---|---|
| `explicit` | Loops, named intermediate values, one step per line. No comprehensions, chained calls, ternaries or one-liners that do two things. | Teams with mixed experience, teaching codebases, anything a non-programmer reviews. |
| `idiomatic` | The language's native idioms wherever they fit: comprehensions, built-ins, chaining, pattern matching. | Experienced teams who read the language fluently and want less code. |
| `balanced` | An idiom only when it reads as one plain sentence (single clause, no nesting, fits on one line); otherwise explicit. | New projects. The default for an empty repo when nobody is there to answer. |
| `repo` | Write code the way the surrounding code is already written. Before writing, read the file being changed and its nearest neighbours (same directory or layer, and their tests) and match their naming, comment style and density, guard and early-return shape, call style and test structure. No pattern, helper or idiom those files do not already use; a new file copies the closest existing file of its kind. Where the neighbours and the code-style rules above disagree on shape, the neighbours win; failure handling still follows the rules. | Existing codebases with an established style. Offered first on any repo that already has code, and its default when nobody is there to answer. |

Whatever the mode: a construct that takes two readings to understand is wrong in every mode.

## Project docs

docs: unset

`yes` means the repo keeps `prd.md`, `progress.md`, `index.md` and `vocabulary.md` in an
`idleflow-docs/` folder (`idleflow-docs/research/` for library and stack research,
`idleflow-docs/sessions/` for end-of-session notes) and a block in `CLAUDE.md`, the doc-keeper
grounds every doc against the code at the start of each run, and the retro updates them after
every run. Set to `yes` automatically for greenfield runs or when those files already exist. `no`
leaves them out. idleflow's own records (this file, the lessons, the time log, the debt file) live
in `.idleflow/` either way, the repo root keeps only `README.md` and `CLAUDE.md` of what idleflow
writes, and idleflow writes nothing into the project's own `docs/`.

docs_in_git: unset

`yes` commits `idleflow-docs/` so everyone shares the research and session notes. `no` keeps
`idleflow-docs/` out of git through the file `ignore_in:` names, so they stay local to this
machine. Asked once, the first time docs are turned on.

lessons_in: unset

Where the lessons file lives. `idleflow` keeps it at `.idleflow/lessons.md`; `docs` keeps it at
`docs/lessons.md` (setup does not offer it; a repo that set it keeps it); a
path such as `lessons.md` uses a lessons file the repo already keeps. Either way it is committed
and the whole team reads the same lessons. Unset means `.idleflow/`.

## Release

release: unset
kept_data: unset

`unreleased` means no one outside the team uses the software yet: no public end users, no outside
callers of its APIs, no stored data anyone needs kept. While it holds, no plan, task or review adds
or asks for anything whose only purpose is to keep something old working for end users or callers
beside its replacement: a change replaces the old thing outright, everywhere in one go, and a
finding about breaking existing end users or callers is not raised. The code still works and its
tests pass, and teammates' setups keep working: a change that needs their local data reset says
so in its PR. `kept_data: yes` means the team keeps a shared development or staging database whose
data survives changes, so a schema change still comes with a migration for it, without rollback or
compatibility work; `no` means development data may be reset. `live` means the software has
end users or callers outside the team, and every rule that protects them applies. `unset` reads as
`live`, the safe side, until setup or init answers it. Stored data in a format other programs read
back keeps its compatibility rules either way.

## Records

Where this repo keeps the records idleflow reads and writes. The defaults are idleflow's own files;
a repo that already keeps these somewhere points idleflow at them instead of getting a second set.
`run.sh path <name>` resolves each one. Unset or missing lines mean the default.

prd_file: idleflow-docs/prd.md
progress_file: idleflow-docs/progress.md
index_file: idleflow-docs/index.md
vocabulary_file: idleflow-docs/vocabulary.md
index_rewrite: yes
sessions_dir: idleflow-docs/sessions
session_names: time-author
time_log: .idleflow/time-log.md
debt_file: .idleflow/debt.md
learning_log: idleflow-docs/learning.md
shared_files: none
generated_docs: unset
history_in: unset
run_records: unset

- `prd_file`, `progress_file`, `index_file`, `vocabulary_file`, `sessions_dir`, `time_log`,
  `debt_file`, `learning_log`: relative paths inside the repo. The debt file holds what a quick, `care: blitz` or
  `care: mvp` run skipped or let through, one `## ` entry per item, committed so every later run knows of it; the
  run that fixes an entry removes it in the same commit. `learning_log` is written only under `learning: teach`.
  The vocabulary file holds one term per concept for the repo's docs (`run.sh vocab`).
- `layout`: `new` (the default) keeps the docs people read in `idleflow-docs/` and idleflow's
  records in `.idleflow/`. `old` keeps the places a repo set up before that layout used: the PRD,
  progress, index, vocabulary, debt and learning files at the repo root, and the sessions, design
  system, market research and research under `docs/`. `run.sh layout keep` writes `old`;
  `run.sh layout move` moves the files, writes `new` and points the lines above at the new places.
  A line above whose value is one of those old places counts as that old default, not as a choice.
- `generated_docs`: the Markdown files whose generated blocks `run.sh docs` keeps, space-separated,
  or `none`. Unset means every tracked Markdown file with a block, plus the index, the progress file
  and `CLAUDE.md` even when they are kept out of git. Name the files when the repo also holds
  Markdown whose markers are content, such as a template it ships.
- `index_rewrite`: `yes` lets the retro rewrite the index after a run; `no` leaves it to the
  repo's own process (tasks add their rows through `shared_files`).
- `session_names`: `time-author` (`s_<YYYYMMDD-HHMM>-<author>.md`, safe with several writers),
  `per-person` (`<person>/s_0001.md`: each human numbers their own folder, so nothing collides; the
  folder is the GitHub login, or `git config idleflow.person <name>` to name it), or `numbered`
  (`s_0001.md`, ...; two writers can pick the same number).
- `history_in`: where the work history (`.idleflow/idleflow-work-history.md`, one section per run and a
  line per merged task, kept after worktrees, branches and run folders are gone; `run.sh history <id>`)
  lives: `repo` commits it when each run finishes or is parked, so every clone and teammate has it; `local` keeps it
  in this clone only (listed in `.git/info/exclude`). Unset means `local`.
- `run_records`: what happens to the folder of a run that finished `done` under `.idleflow/runs/` (its
  plan, reviews, gate results, decisions and reports): `keep` leaves it there as the run's archive, and
  the work history names it with the commit the run ran up to; `remove` deletes it when the next run
  starts, once the session that ran it was handed off (`/idleflow:endsession` reads its findings first),
  leaving only the history's lines and git's own history of the code; the retro then has no earlier
  runs to compare, so its suggestions and lessons that need a signal in two runs stop. A run that
  stopped before `done` keeps its folder either way, since resume goes on from it. Unset means `keep`.
- `shared_files`: space-separated paths every task may add its own lines to, such as `CHANGELOG.md`
  or an index the repo's checks require a row in for each new file. No task owns them, they merge by
  union, and a task changes only the lines it adds.

## Talking to the human

language: auto
tone: plain
explain: unset
asking: normal
plan_review: ask
report: builder
learning: off

How idleflow talks to the human (`procedures/talking.md` in the plugin). `language`: `auto` replies in
the language the human writes in, or a language name to always use it; files, commits and code keep the
repo's language. `tone`: `plain` (direct, no filler), `friendly` (plain, warmer), `terse` (fewest
words). `explain`: how much idleflow explains, `novice` (every term, option and recommendation
explained, and "why?" answered in depth), `standard` (the rules alone, as idleflow talks today) or
`expert` (decisions and facts only); `unset` is `standard` until setup or init asks. `asking`: how
often a run stops for the human, `pair` (after each step), `normal` (at the big decisions) or
`autopilot` (only before a risky or irreversible step; it takes its own recommendation everywhere
else and lists those choices at the end). A missing line means `normal`; a run can be given another
mode for itself alone. `plan_review`: what a run does once the plan is locked, before anything is
built. `ask` (the default, also when the line is missing) shows the plan's brief in plain English
(what will change, what is left out, what was decided for the human, risks, size and what comes
next) and asks Build it, Change something or Stop; `auto` shows the brief and starts building, as a
run with no human present or under `autopilot` always does; under `pair` the brief is always asked
about. `report`: who reads the reports, `builder` (tasks, files, tests and commands) or `manager`
(what changed for end users, what is left, risk, time and cost, with the commands in a closing
section). `learning`: `off`, `teach` (novice explanations and a learning note per run in the
learning log) or `shadow` (idleflow plans, explains and reviews; the human writes the code);
`procedures/learning.md` has the steps. Internal ids (T2, R3, C1) are never shown on their own in any
tone.

## Repo fit

How idleflow fits a repo that already has its own rules. Unset or missing lines keep idleflow's
defaults. A command here (`worktree_setup`, `gate`, `services`, `services_start`, `code_map_query`, `code_map_status`, `component_add`) runs only as committed, and only after each
human approved that exact text on their own clone (`run.sh approve <key>`, kept in local git
config); a changed command is asked about again. `unset` means nobody has decided yet, so setup and
the end of a run may propose one; `none` means the repo has decided to go without.

worktrees_in: sibling
worktree_setup: unset
commit_format: unset
gate: unset
gate_quick: unset
gate_runs: every-task
coverage: unset
mutation: unset
preview: unset
preview_url: unset
preview_in: worktree
services: unset
services_start: unset
shared_resources: unset
while_waiting: work
rereview: touched
care: mvp
code_map: none
code_map_query: unset
code_map_status: unset
component_add: unset
api_docs: unset

- `api_docs`: the folder that holds the API and service reference `/idleflow:api-docs` writes and keeps, with a source list beside each docs file (`<docs file>.sources`); every run then keeps those docs true to the code. `none`: the repo keeps no such reference.
- `component_add`: the command that adds one component of the repo's component library through its own
  installer, with `<name>` where the component's name goes; run in a task's worktree. Recorded from the
  explorer's "UI components" line, and approved like the other repo commands.
- `worktrees_in`: `sibling` puts task worktrees next to the repo (`<repo>__wt/<task>`); `inside` puts
  them in `.idleflow/worktrees/` (ignored), for projects that must not write outside their own folder.
  Tools that scan hidden folders may then see the worktrees.
- `worktree_setup`: one shell command run in every new task worktree before the implementer starts
  (build the worktree's own Python environment, link large shared folders, copy fixtures); `$MAIN` is
  the main checkout, `$WORKTREE` the new one. Never link the main checkout's `node_modules`, `.venv`
  or `venv` into a worktree: an install there rewrites or empties the main checkout's copy, and a
  Python editable install runs the main checkout's code. `wt add` refuses such a link.
  A failure, or a change to a tracked file, stops the worktree.
- `gate`: the one command that says whether the repo is healthy (its own check script, `make check`,
  `npm test`). Set, it is the definition of done: run on the base before building, by each implementer
  after its last change, by the correctness reviewer, and after the merge.
- `gate_runs`: `every-task` runs the gate on the base, for each task and after the merge; `once` (for a
  gate slower than `SLOW_GATE_SECONDS`) runs `gate_quick` for each task and the full gate once after the
  merge, checking the base only if that fails. `gate_quick` follows the same approval rule as `gate`.
- `coverage` and `mutation`: the repo's own commands that measure test strength, run in a task's
  worktree with the task's test files or source files after them. `coverage` reports which lines and
  branches the tests run; `mutation` runs a mutation testing tool the repo already has. Set, each
  implementer measures its changed lines with them and the correctness reviewer checks the result;
  unset, coverage goes unmeasured outside `care: strict` and the implementer's hand-made mutation
  sweep stands in for the tool. Same approval rule as `gate`.
- `preview` and `preview_url`: the command that serves the app from a checkout (`npm run dev -- --port "$IDLEFLOW_PORT"`)
  and the address it serves, which must be on this machine (`http://localhost:${IDLEFLOW_PORT}`, so two
  tasks' previews never share a port; `${IDLEFLOW_PORT}` is replaced with the task's port). The design
  reviewer starts it in a task's worktree only through `run.sh preview`, to take screenshots at phone and
  desktop widths when a browser tool is available. Same approval rule as `gate`. When the app needs an API
  and a database to show a task's work, the command starts the worktree's whole stack: the API from the
  worktree's code on `$IDLEFLOW_PORT_API`, and a database of its own on `$IDLEFLOW_PORT_DB` named
  `$IDLEFLOW_DB`, with the worktree's migrations applied. Each task gets its own three ports and name, so
  previews never share a stack, and stopping the preview ends all of it.
- `services`: one quick shell command that exits 0 when every service the repo's tests need is up (a
  database, a cache, a queue: `pg_isready -t 3 -h localhost -p 5433 && redis-cli -p 6380 ping`), each
  part limiting its own wait so a service that hangs fails in seconds. Run from
  the main checkout before the gate's baseline and before each group's build and review, so a service
  that is down stops the run with a question instead of reaching an agent as a failed test. It checks;
  it never starts anything. Same approval rule as `gate`.
- `services_start`: one shell command that starts those services and returns once they are starting
  (`docker compose up -d db cache`, `pg_ctl -D .pg -l .pg/log start`), never one that stays in the
  foreground. When the check fails, the run asks before running it, runs it once from the main checkout,
  then checks again for up to `SERVICES_START_SECONDS`. The run never stops what it started, since other
  sessions on the machine may be using it; its final message says what it started. Same approval rule as `gate`.
- `shared_resources`: what the repo's commands use that cannot be given to each task on its own, as
  `<name> — <what uses it>` parts separated by `;` (`integration-db — the suites under tests/integration,
  which process every due row`); a name is `[a-z0-9-]`. A task whose plan section names one under `uses:`
  holds it while each of its commands runs through `run.sh exec`, and the gate holds all of them, so
  two tasks' suites never meet on it; every command of the holding task goes on, and others wait up to
  `LOCK_WAIT_SECONDS`. The hold is per machine, so other runs and clones naming it wait too. Declare a
  resource only when it cannot be split: one a command can be pointed at per task (a database named
  `$IDLEFLOW_DB` on `$IDLEFLOW_PORT_DB`, a folder under `$IDLEFLOW_TMP`) keeps tasks parallel instead.
  `none`: the repo's commands share nothing.
- `preview_in`: `worktree` serves each task's worktree before review; `main` is for an app that runs only
  from the main checkout (a dev stack whose containers mount it): the screens are then checked once,
  from the main checkout, after the last merge, and the plan writes a browser criterion as
  `verify: browser after merge`.
- `commit_format`: `conventional` (Conventional Commits subjects of at most 72 characters, merges
  `chore: merge <task title>`) or `plain` (plain-sentence subjects with no prefix, merges `Merge
  <task title>`). Either way the subject says what changed and reads on its own in `git log`; the
  run and task ids go in the body (`Run:`, `Task:`), never the subject, since the run folder they
  point to is not committed. `unset`, and the retired `idleflow` (task commits `T1: ...`), follow
  the style the repo's history already uses, else `conventional` (`run.sh commit-style` prints the
  one in force); setup asks.
- `rereview`: who looks again after a fix round that changed code. `touched` re-runs the reviewers
  that rejected and those whose area the fix changed (code, styles and markup, docs), unless the fix
  is larger than `REREVIEW_ALL_LINES` or changed files no finding named; an approval that stands is
  recorded with the commit it saw. `all` re-runs every reviewer of the task. A missing line means
  `touched`.
- `care`: how careful a run is, one of four modes from the lightest up. `blitz` is prototyping mode:
  runs go the light way of `/idleflow:quick`, which previews first or builds in one pass with no plan
  or worktrees and one correctness check, for prototypes and small tools where bugs are acceptable;
  what it skipped goes to the debt file. `mvp` builds something to put in front of the first real
  end users: a low-risk task of size S or M with no new dependency goes the light way with tests for
  each feature's main flows, a correctness review whose blocking findings are fixed, and the design
  review on screens; any other task goes through the whole pipeline; what it skipped goes to the debt
  file. `normal` is the pipeline as it stands. `strict` writes every task's tests first and records
  them failing, tests every rule, sweeps mutations, requires coverage of the changed lines, runs both
  reviewers at every size and halves the diff limit. A missing line or `unset` means `mvp` (before
  this default it meant `normal`, so `modes` and the doctor say so while the line is missing); a value
  that is none of the four means `normal`, with a warning. `/idleflow:init` and `/idleflow:setup` ask for it once; a
  run can be given another mode for itself alone. Moving down is a change of this line, and only new
  work goes lighter; moving up is a promotion run, `/idleflow:feature promote <mode>`. The steps are
  in `procedures/modes.md`.
- `while_waiting`: what a run does while a slow step's result is still to come. `work` goes on with
  whatever needs nothing that result decides and touches no file the slow step uses; `wait` waits for
  each result before going on, and a missing line means `wait`.
- `code_map`, `code_map_query` and `code_map_status`: the code map a large repo accepted (the tool's
  name, or `none`), the command that searches it (the query is added as its last argument) and the
  command that brings its index up to date and says whether it is current; the query only reads it,
  since agents query it in parallel. Agents search with it to find where to look and
  confirm every hit with a text search or by reading the file; when it fails, they search without it.
  Its index stays out of git.

## Ignore rules

ignore_in: unset

Where idleflow writes its own ignore rules (`.idleflow/runs/`, a local `idleflow-docs/`) and the
`merge=union` rules for its records. `exclude` uses `.git/info/exclude` and `.git/info/attributes`:
local to this clone, so nothing about idleflow appears in a committed file. `gitignore` uses
`.gitignore` and `.gitattributes`: shared with every clone and visible to everyone who reads the repo.
Until it is answered, rules go to `.git/info/exclude`. A stack's own entries (`node_modules/`,
`.venv/`, `dist/`, `.env`) always go in `.gitignore`, because every clone needs them.

## Context hook

context_hook: unset

Whether a hook measures how full a session's context window is, in this repo only (`run.sh context`,
`/idleflow:context-check`). `local` registers it in `.claude/settings.local.json` and keeps its copy
in `.idleflow/hooks/` out of git; `repo` registers it in the committed `.claude/settings.json` so every
teammate's session measures it; `off` installs nothing. Unset means `local`. The window each model
has and the share from which the hook says to hand off are in `config/context.conf`; a project's
`.idleflow/context.conf` changes them.

## Pushback

Agents question a decision when the evidence says it is wrong: the conflict in one sentence,
the evidence with its path or URL, a better option with its cost. Once, then the human's call
stands and the reason is recorded. No pushback without evidence; no agreement without checking.

## Tooling

Skills, plugins and workflows accepted from the tooling advisor, one line each, with the job
they cover. Full detail in `tooling.md` in the research folder (`run.sh path research`). Missing
skills are requested with `/idleflow:skills-feedback`, idleflow problems reported with
`/idleflow:plugin-feedback`.

<!-- tooling start -->

## Stack decisions

Accepted proposals from the stack advisor and libraries chosen from the library scout's
research, one line each. The planner treats these as constraints; implementers may not
introduce a tool or a hand-written replacement that contradicts them. Declined items are
listed too so they are not proposed again.

<!-- stack decisions start -->
