# System track

Read by `/idleflow:init` and `/idleflow:setup` once `track:` is written, and by `procedures/repo-setup.md` R3 for the CI pieces. `RUN` is `"${CLAUDE_PLUGIN_ROOT}/scripts/idleflow-run.sh"`. Under `track: app` only S1 and S6 apply.

## S1. The project docs

`SYSTEM` is the folder `bash "$RUN" path system` prints (create it). Templates: `${CLAUDE_PLUGIN_ROOT}/templates/system/<name>.md`. Write them in this order, one doc at a time, each from its template: every project gets 1. `architecture.md` 2. `design/<subsystem>.md` (template `design.md`) 3. `decisions.md`, and under `track: system` also 4. `invariants.md` 5. `budgets.md` 6. `stability.md` 7. `threat-model.md`.

- `architecture.md` comes from the brainstorm, the stack research and `prd.md` on a new project, from the code on one that has it; the answer to what should still be true in two years goes in its last section.
- `design/` gets one file per subsystem the code already has, none on a new project: each later run adds the file of what it builds.
- When a `design.md` there still has the old system-track headings (`## Thesis`) and no `architecture.md` exists, run `bash "$RUN" system-docs split` first: it moves that file to `architecture.md`, whose sections it covers.

**Docs only some projects need.** `bash "$RUN" system-docs wanted` prints `<doc>: <what shows it>` for each the code calls for and the project lacks. Ask once, `multiSelect: true`, one option per line: label = what the doc is, description = what it holds and what shows it (a single line: **Write it** / **Leave it out**). Write each chosen one; for every other, append `- declined: project-docs -> <doc> (<date>)` to `.idleflow/suggestions.md`, which keeps it off until the human asks for it. No human present: write none and decline none.

For each doc:
- Fill first what the code (`context.md`), `brainstorm.md` and `prd.md` already answer; cite nothing you did not read.
- Ask the human only what they cannot answer, in one AskUserQuestion call per doc, at most four questions, each with concrete options drawn from the project and the free-text "Other". "skip" leaves that section as its template line.
- Show the doc's filled sections in a few lines and ask **Looks right** / **Change something** (free text, apply, show again). Then the next doc.
- Keep each heading and field shape of the template exactly, but for a section it says to leave out: scripts read `## INV-<n>:`, `## BUD-<n>:` and `limit:` lines. Number from 1. Never invent an invariant or a budget the human or the code did not give.
- `invariants.md`: `test:` names an existing test only after reading it; otherwise `none yet`.
- `budgets.md`: one unit per budget; `limit:` is `<= <number> <unit>`, or `>= <number> <unit>` for throughput; `measured by:` names a benchmark, existing or to be built.
- `decisions.md`: one entry per decision taken in this session that shapes the system (the track, the licence, the stack, each seam and each tension resolved in `architecture.md`), dated, `human` as its source.

Care (`care:` in conventions) decides depth:
- `blitz` and `mvp`: `architecture.md`, the `design/` files, `invariants.md` and `budgets.md` as short checklists: one line per item in each section, and in the last two each entry's heading and fields with nothing more; `stability.md` and `decisions.md` as under `normal`; no `threat-model.md`.
- `normal`: all of them in full.
- `strict`: all of them in full, and every invariant has its enforcing test before the first feature run: each `test: none yet` becomes a task of the first run, and doc-keeper lists them until each has one.

With no human present: fill from the code and the PRD only, leave every unanswered section as its template line, and record it as `procedures/talking.md` **Deciding for a human who is not there** says.

## S2. Licence

When `licence:` is `unset`, ask once, the brainstorm's licence answer marked Recommended when it gave one:

- **Permissive** (`MIT`, `Apache-2.0`): anyone may use, change and ship it, closed products included. Pros: widest adoption, no friction for companies. Cons: others may sell closed forks; `Apache-2.0` adds a patent grant and a notice file, `MIT` does neither.
- **Copyleft** (`MPL-2.0`, `GPL-3.0-only`, `AGPL-3.0-only`): changes must be shared under the same licence; `MPL-2.0` per file, `GPL-3.0-only` for the whole program shipped, `AGPL-3.0-only` also when offered over a network. Pros: improvements come back. Cons: many companies will not adopt it; `AGPL-3.0-only` the fewest.
- **Source-available** (`BUSL-1.1`, `Elastic-2.0`): code is public, but competing hosted use is not allowed. Pros: protects a hosted business. Cons: not open source; contributors and distributions avoid it.
- **Proprietary** (`none`): all rights reserved. Pros: full control. Cons: nobody else may use or contribute.

Write the SPDX id, or `none`, into `licence:`. Then write `LICENSE` at the repo root: for an SPDX id, the licence text from the SPDX license list (`https://raw.githubusercontent.com/spdx/license-list-data/main/text/<id>.txt`), with the year and the copyright holder the human gives filled in; never from memory. For `none`: `Copyright <year> <holder>. All rights reserved.` An existing `LICENSE` stays; record its licence's SPDX id instead and ask nothing. Add the choice to `decisions.md`.

## S3. CI pieces

Proposed in `procedures/repo-setup.md` R3 under `track: system`, each with its pros and cons, accepted by name; an accepted one is a task of the first feature run, never installed here.

- **Change record per PR**: each PR adds a change file in the format `stability.md` "Change record" names, declaring its version bump; a CI check fails a PR without one, and the release script builds the changelog and version from them. Pros: every release says what changed and how it breaks. Cons: one more file per PR.
- **Docs check**: CI fails when a generated reference (CLI help, config schema, API, package graph) drifts from its committed copy, when a code sample in the docs fails to run, or when a docs link is broken. Pros: docs cannot rot silently. Cons: slower CI; generators to keep.
- **End-to-end across real backends**: the same suite runs against every implementation of each interface in `architecture.md`, each backend a real instance started in CI. A backend that cannot be split per task is a `shared_resources` entry. Pros: catches what mocks hide. Cons: slow, needs services in CI.
- **Packaging test**: CI packs the package exactly as it is published, installs it into a clean folder on each runtime `architecture.md` lists, and imports or runs it. Pros: catches missing files, wrong entry points and undeclared dependencies before end users do. Cons: one more job per runtime.
- **Benchmark suite**: the committed suite that measures every budget in `budgets.md`, run by the `bench:` command, printing one `BUD-<n> <number> <unit>` line per budget. Pros: budgets are checked in review and README numbers can be reproduced. Cons: noisy on shared runners; pin the machine in `on:`.

## S4. Docs as a product

The product's own docs are built by feature runs; here they are only proposed, as items under the first milestone in `progress.md` on the human's yes; with `docs: no`, say them in the final message instead.

- Docs for end users typed by kind, each page one kind: tutorial (learning by doing one guided path), how-to (one task, steps only), explanation (why it works this way), reference (every element, generated from the code where it can be).
- A contributor guide written from `architecture.md`: the parts, the interfaces and how to add an implementation, how to run the tests and the benchmarks.
- `llms.txt` at the docs root, listing the pages an agent reads first.

## S5. Agent experience, for a developer tool

When the product's end users include developers who work with coding agents (a CLI, an SDK, a framework, a dev server), propose each item; each accepted item becomes an invariant in `invariants.md` with `test: none yet`:

- The product's own `init` writes an `AGENTS.md` block telling an agent how to use it.
- Every CLI command takes `--json` and prints machine-readable output with it.
- Every error names its cause and the fix.
- An MCP server exposes the system's state to agents.

## S6. Commit

The docs, `LICENSE` and the conventions lines go in the caller's commit (init step 7, setup R6). Under `track: system` the folder is always committed (its reviewers read it in task worktrees); under `track: app` it follows the docs folder's choice. Under `track: system`, when `git check-ignore -q <the system folder>/` says it is ignored (a docs folder kept local), replace the docs folder's ignore line with `<folder>/*` and run `bash "$RUN" ignore '!<the folder bash "$RUN" path --relative system prints>/'` before the commit. Tell the human one line: the docs written, the licence, and the CI pieces accepted.
