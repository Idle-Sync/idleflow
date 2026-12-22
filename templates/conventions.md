# Conventions for this repo

Read by idleflow's agents at the start of every run. Commit this file; edit it by hand, or re-answer the readability question with `/idleflow:style`. What each setting means and its options: the plugin's `procedures/conventions-guide.md`, under the same heading, read only when needed.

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
- **A new file only when needed.** Extend the file that already does the job. A new file has one
  job, a reason no existing file can take it, and the folder its neighbours of the same kind use.

## Writing docs, commits and comments (always on)

- **No meta commentary.** Nothing narrates how the repo came to be: no "the user asked", <!-- vocab: allow -->
  "as requested", "per our discussion", "I'll now", "after review". State the fact, decision or
  reason. Applies to every `.md`, commit message, pull request, issue, session note, research file
  and code comment. The conformance reviewer rejects on it.
- **Docs describe the code as it is.** A change that makes a sentence wrong fixes it in the same
  commit. Plans live in `prd.md` and `progress.md` "Next", nowhere else.
- **Edit docs, never copy them.** A committed doc is changed in place; git keeps its history. No
  `-v2`, `-new`, `-final` or dated copy, and no second doc on a subject one already covers.
- **Attribution and releases** follow the `co_author_claude:` and `releases:` lines in `AGENTS.md` or `CLAUDE.md`.

## Readability mode

mode: unset

The implementer writes in this mode; options: procedures/conventions-guide.md §Readability mode.
- `explicit`: loops, named intermediate values, one step per line; no comprehensions, chained calls, ternaries or one-liners that do two things.
- `idiomatic`: the language's native idioms wherever they fit.
- `balanced`: an idiom only when it reads as one plain sentence (single clause, no nesting, one line); otherwise explicit.
- `repo`: read the changed file and its nearest neighbours and their tests first; match their naming, comments, guard shape, call style and test structure; add no pattern, helper or idiom they do not use; a new file copies the closest file of its kind; neighbours win on shape, the code-style rules on failure handling.

In every mode, a construct that takes two readings to understand is wrong.

## Project docs

docs: unset

With `yes`, the project docs live in `idleflow-docs/`; idleflow's own records live in `.idleflow/` and idleflow writes nothing into `docs/`. Options: procedures/conventions-guide.md §Project docs.

docs_in_git: unset

lessons_in: unset

## Release

release: unset
kept_data: unset

Options: procedures/conventions-guide.md §Release.
- `unreleased`: add or ask for nothing whose only purpose is keeping something old working for end users or callers; replace the old thing everywhere in one go; raise no finding about breaking existing end users or callers. Code still works, tests pass, teammates' setups keep working; a change that needs their local data reset says so in its PR.
- `kept_data: yes`: a schema change still comes with a migration, without rollback or compatibility work; `no`: development data may be reset.
- `live`, or `unset`: every rule that protects end users and callers applies.
- Stored data in a format other programs read back keeps its compatibility rules either way.

## Structure

topology: unset
grouping: unset
shared_dir: unset
tests_in: unset

A set line decides where new code goes, after the framework's own folders. Under `grouping: feature`, code in `shared_dir` imports no feature. Options: procedures/conventions-guide.md §Structure.

## Records

Where this repo keeps idleflow's records; `idleflow-run.sh path <name>` resolves each; unset or missing lines mean the default. Options: procedures/conventions-guide.md §Records.

prd_file: idleflow-docs/prd.md
progress_file: idleflow-docs/progress.md
index_file: idleflow-docs/index.md
vocabulary_file: idleflow-docs/vocabulary.md
index_rewrite: yes
sessions_dir: idleflow-docs/sessions
system_dir: unset
session_names: time-author
time_log: .idleflow/time-log.md
debt_file: .idleflow/debt.md
learning_log: idleflow-docs/learning.md
shared_files: none
generated_docs: unset
history_in: unset
run_records: unset

- The debt file holds what a quick, `care: blitz` or `care: mvp` run skipped or let through, one `## ` entry per item, committed; the run that fixes an entry removes it in the same commit.
- `shared_files`: every task may add its own lines to them; no task owns them; a task changes only the lines it adds.

## Talking to the human

language: auto
tone: plain
explain: unset
asking: normal
plan_review: ask
scope_warning: flag
report: builder
learning: off

How idleflow talks to the human: `procedures/talking.md` in the plugin; options: procedures/conventions-guide.md §Talking to the human.
Internal ids (T2, R3, C1) are never shown on their own in any tone.
- `scope_warning`: once the plan is agreed, every change to it is recorded against the agreed scope; `flag` stops and asks when it grows past the project's threshold, `quiet` only reports it, `off` keeps nothing.

## Repo fit

A command here (`worktree_setup`, `gate`, `gate_quick`, `coverage`, `mutation`, `preview`, `services`, `services_start`, `code_map_query`, `code_map_status`, `component_add`) runs only as committed and approved on this clone (`idleflow-run.sh approve <key>`). `unset`: undecided; `none`: the repo goes without. Options: procedures/conventions-guide.md §Repo fit.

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

- `gate`: the definition of done; run on the base before building, by each implementer after its last change, by the correctness reviewer, and after the merge. Under `gate_runs: once`, tasks run `gate_quick` and the full gate runs once after the merge.
- `coverage` and `mutation`: when set, each implementer measures its changed lines with them and the correctness reviewer checks the result; unset, the implementer's hand-made mutation sweep stands in.
- `preview`: started only through `idleflow-run.sh preview`. Under `preview_in: main`, screens are checked once from the main checkout after the last merge, and the plan writes a browser criterion as `verify: browser after merge`.
- `shared_resources`: `<name> — <what uses it>` parts separated by `;`. A task whose plan section names one under `uses:` holds it while each of its commands runs through `idleflow-run.sh exec`. Declare one only when it cannot be split per task.
- `worktree_setup`: never link the main checkout's `node_modules`, `.venv` or `venv` into a worktree.
- `commit_format`: the subject says what changed and reads on its own in `git log`; run and task ids go in the body (`Run:`, `Task:`), never the subject; `idleflow-run.sh commit-style` prints the format in force.
- `care`: how careful a run is; `procedures/modes.md` has the steps. Missing or `unset` means `mvp`.
- `code_map`: query it to find where to look, confirm every hit with a text search or by reading the file, and search without it when it fails.
- `api_docs`: every run keeps the reference in that folder true to the code.
- `component_add`: adds one component through the component library's own installer, `<name>` where its name goes; runs in a task's worktree.

## System track

track: app
bench: unset
licence: unset

Options: procedures/conventions-guide.md §System track.
- `track: system`: the system docs in the folder `idleflow-run.sh path system` prints bind every plan and review; `app`: none of this applies.
- `bench`: runs the committed benchmark suite and prints one `BUD-<n> <number> <unit>` line per budget it measures; approved like `gate`.
- `licence`: the SPDX id chosen at init, or `none` for proprietary; `LICENSE` matches it.

## Ignore rules

ignore_in: unset

Where idleflow writes its own ignore rules: `exclude` (this clone only) or `gitignore` (every clone); unset means `exclude`. A stack's own entries (`node_modules/`, `.venv/`, `dist/`, `.env`) always go in `.gitignore`. Options: procedures/conventions-guide.md §Ignore rules.

## Context hook

context_hook: unset

Whether a hook measures how full a session's context window is (`idleflow-run.sh context`): `local`, `repo` or `off`; unset means `local`. Options: procedures/conventions-guide.md §Context hook.

## Pushback

Question a decision when the evidence says it is wrong: the conflict in one sentence, the evidence with its path or URL, a better option with its cost. Once; then the human's call stands and the reason is recorded. No pushback without evidence; no agreement without checking.

## Tooling

Skills, plugins and workflows accepted from the tooling advisor, one line each, with the job they cover; detail in `tooling.md` in the research folder (`idleflow-run.sh path research`). Request missing skills with `/idleflow:skills-feedback`; report idleflow problems with `/idleflow:plugin-feedback`.

<!-- tooling start -->

## Stack decisions

Accepted stack advisor proposals and chosen libraries, one line each. They are constraints: no plan, tool or hand-written replacement may contradict them. Declined items are listed so they are not proposed again.

<!-- stack decisions start -->
