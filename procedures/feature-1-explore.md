# Steps 1, 2 and 2a of /idleflow:feature: explore, classify and set the repo up, ground the docs. The rules in `commands/feature.md` apply.

## 1. Explore (standard tier)

Spawn `idleflow:explorer` with: the issue path, the `$LESSONS` path, `Debt: <path>` when the debt file exists (`bash "$RUN" path debt`), the output path `.idleflow/runs/active/context.md`, the template path, and `System: <that folder>` when the folder `bash "$RUN" path system` prints exists. Wait.

## 2. Classify (fast tier), then set the repo up

Spawn `idleflow:classifier` with the context.md path and the `SIZE_*` values. Parse its JSON line. `bash "$RUN" set size '"<S|M|L>"'`, `bash "$RUN" set greenfield <true|false>`, `bash "$RUN" set risk '"<low|high>"'`, `bash "$RUN" set new_dependency <true|false>` and `bash "$RUN" set ui <true|false>`. If the line has a `plugin_gap`, append (`>>`) `plugin_gap: classifier — <text>` to `.idleflow/runs/active/gaps.md`.

Under `care: mvp` (`bash "$RUN" get care`), decide now as **MVP** in `procedures/modes.md` says: `risk: low`, `new_dependency: false` and size S or M → the light way, nothing below runs; `risk: high`, `new_dependency: true` or size L → `bash "$RUN" modes --care normal` (with the run's `--asking`) and go on as `normal`. Tell the human which way in one line, with the deciding fields.

On the one-off way (`procedures/feature-0-start.md` **The one-off way**), decide now as it says, in place of the paragraph above, and tell the human the same way; nothing of the setup below runs (R2–R6, step 2a, the preview question).

The diff limit applies to each task's diff alone, raised to a task's `estimate_lines` when that is larger; there is no run-wide total. Greenfield: `DIFF_LIMIT * 3`; under `care: strict`, half of what it would be otherwise. Pass it as the second argument to every later `gate` call and to the auditor. Implementers per group: 1 for S, `SIZE_M_IMPLEMENTERS` for M, `MAX_IMPLEMENTERS` for L.

Which steps run: the debate (step 4) for size L or `risk: high`; stack and library research (R3, R4) on greenfield or `new_dependency: true`; tooling (R5) on greenfield or size L; implementers and reviewers follow the size. `STEP_*` values from `conf` override these: `on` always, `off` never, `auto` as stated (`STEP_DEBATE` step 4, `STEP_STACK` R3, `STEP_LIBRARIES` R4, `STEP_TOOLING` R5, `STEP_DOC_KEEPER` step 2a, `STEP_DESIGN_OPTIONS` the directions in step 2c, only when step 2c runs). Tell the human in one line: size, risk, whether it adds a dependency, whether the debate and setup research run, which reviewers run, and any step a setting forced. If the human corrects a field, set it, append `- <field>: <classifier value> -> <human value>` to `.idleflow/runs/active/overrides.md` (a step the human declines or skips as a whole, R3, R4, R5 or the debate, is logged there as `- skipped: <step>`), and record the correction in plan.md "Open questions" once the plan exists.

Then, in this order: **R2** (project docs) from `procedures/repo-setup.md`; step **2a**; step **2c** (design) when `ui: true` (or `STEP_DESIGN` says otherwise); **R3** (stack), **R4** (libraries, also when the designer listed "Libraries to propose"), **R5** (tooling) when their conditions hold; the component installer into conventions (step 0, "Repo commands"); always **R6** (snapshot; from here the run uses the conventions it committed, `shared_files` and the repo commands included); the approvals (step 0, "Repo commands"); last, when the run has a gate, its baseline (step 0, "The repo's gate").

**A preview for a UI run**, before R6, when `ui: true` and `.idleflow/conventions.md` "Repo fit" sets no `preview:`. Run `bash "$RUN" detect`, take its `suggest preview` line when there is one, and ask: **Set it up** (confirm the exact command, which the human may replace, and ask the address it serves; write `preview:` and `preview_url:` into "Repo fit" and ask `preview_in:` as `/idleflow:setup` step 3 does, so R6 commits them and the approvals ask for the command) / **Build without seeing it** (every check only a rendered screen can make stays unseen, and the final message says how many) / **Stop the run** (`bash "$RUN" finish needs-human`). Under `asking: autopilot`, or with no human present, take **Build without seeing it**.

### 2a. Ground the docs (standard tier) — when `docs: yes` and not greenfield (or `STEP_DOC_KEEPER` says otherwise)

Spawn `idleflow:doc-keeper` with the repo root and the absolute paths of `progress.md`, `index.md`, `prd.md`, `AGENTS.md`, `CLAUDE.md`, `README.md`, the docs folder (`bash "$RUN" path docs`), the sessions folder (`bash "$RUN" path sessions`), `.idleflow/conventions.md`, `Vocabulary: <path>` as **Vocabulary** says, `System: <the folder bash "$RUN" path system prints>` when the folder `bash "$RUN" path system` prints exists, and `Care: strict` under that mode. Nothing else starts until it replies. Repeat its reply to the human verbatim; carry any `unchecked:` items into the final message.
