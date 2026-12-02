---
description: "Set idleflow up in a project that already has code, before the first /idleflow:feature run. Maps the code, asks the repo's rules once (readability mode, ignore file, project docs, lessons location), records the stack the project already uses, offers tooling, writes the project docs and commits them for the team. On a repo already set up (by /idleflow:init or an earlier setup) it fills only what is missing, or runs /idleflow:doctor when nothing is. Optional: /idleflow:feature asks the same questions on its first run. Use when moving an existing project to idleflow, or when asked to \"set up idleflow here\", \"onboard this repo\". Not the plugin install; that is setup.md in the plugin. Usage: /idleflow:setup [one line on what the project is]"
argument-hint: "[one line on what the project is]"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, Agent, AskUserQuestion
---

How you talk to the human (plain language, `language:`, `tone:` and `explain:` from conventions): `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md`; read it now.

You set the repo up; you do not write application code, and you do not install anything into the repo. Every answer you collect here is one question the first feature run does not have to ask.

Plugin root: `${CLAUDE_PLUGIN_ROOT}`. Agents are exposed as `idleflow:<name>`. Templates: `${CLAUDE_PLUGIN_ROOT}/templates/`. Shared setup steps R1–R6: `${CLAUDE_PLUGIN_ROOT}/procedures/repo-setup.md` (read it now).

```
RUN="${CLAUDE_PLUGIN_ROOT}/scripts/run.sh"     # keep the quotes: the path may contain spaces
```

Project: $ARGUMENTS

Record paths: where this file names `prd.md`, `progress.md`, `index.md`, the sessions folder, the lessons file or the time log, use the path `bash "$RUN" path prd|progress|index|sessions|lessons|time-log` prints; a repo can keep its records elsewhere (conventions "Records"), and agents get the resolved paths in their prompts.

Pushback applies throughout, as in `procedures/repo-setup.md`.

## 0. Which case is this?

1. `git rev-parse --show-toplevel` must succeed; otherwise say `Not a git repo. Run git init first, or /idleflow:init for a new project.` and stop.
2. `bash "$RUN" migrate` (stop on a non-zero exit, showing its message) and `bash "$RUN" update-check` (repeat its line once).
3. If `.idleflow/runs/active/` exists, say a run is in progress and stop: setup changes the files that run reads.
4. `bash "$RUN" loc`. At 0 the folder has no code: say `No code here yet: /idleflow:init is for new projects.` and stop.
5. `bash "$RUN" doctor`. When `explain:`, `release:` or `care:` in conventions is all that is left unanswered (no line is `fail`, the `conventions`, `lessons` and `docs` lines are `ok`, the `design` line is `ok` or absent and no line is `suggest fit`), ask what is unanswered as step 2b.1 says, write it, commit `.idleflow/conventions.md` alone (`chore: record idleflow settings`), and treat the repo as set up. If no line is `fail`, the `conventions`, `lessons` and `docs` lines are `ok`, the `design` line is `ok` or absent, `explain:` in conventions is answered (`novice`, `standard` or `expert`), `release:` is answered (`unreleased` or `live`), `care:` is answered (`blitz`, `mvp`, `normal` or `strict`) and no line is `suggest fit`, the repo is already set up: say `idleflow is already set up here.`, then read `${CLAUDE_PLUGIN_ROOT}/commands/doctor.md` and follow it. Otherwise continue; each step below runs only for what is still unanswered or missing, so a repo `/idleflow:init` set up gets only its gaps filled.

`ID=$(bash "$RUN" new setup)`. When it refuses because a run left active may still be built by another session, show its message and stop; run `new --park` only when the human says that run is over. `LESSONS=$(bash "$RUN" path lessons)`. Tell the human: `Setting up idleflow in <repo name>. Mapping the code first.`

## 1. Map the code (standard tier)

Write `.idleflow/runs/active/issue.md`: `Set this repository up for idleflow. Map it for the project docs: what it does, its entry points, how to install, test and run it, its conventions.` plus `$ARGUMENTS` when given. Spawn `idleflow:explorer` with that issue path, the `$LESSONS` path, `Lessons: bash "<absolute path of run.sh>" lessons`, the output path `.idleflow/runs/active/context.md` and the template path. Wait.

## 2. Repo rules

Run **R1** (readability mode, ignore file, commit subjects) for whatever is unanswered.

**Project docs**, when `docs:` is `unset` in `.idleflow/conventions.md` (ask; do not infer it the way R2 does for a feature run): **Yes (Recommended for teams)** — `prd.md`, `progress.md`, `index.md`, the research and the session notes in `idleflow-docs/` and a `CLAUDE.md` block keep every session and every teammate on the same page, and the doc-keeper keeps them true; cons: more files to keep current. **No** — idleflow runs without project docs; cons: no shared progress or handoff. Write the answer, then run **R2** (it asks `docs_in_git` when it applies, and whether to move idleflow's files from the places an older setup used). Ensure `$LESSONS` exists after R2 (`bash "$RUN" path lessons` again: a `lessons_in:` R2 wrote decides it), copying `templates/lessons.md` if not, and the time log at `bash "$RUN" path time-log`, copying `templates/time-log.md` if not.

## 2b. Fit the repo's own rules

A repo that already has its own process keeps it; idleflow adapts.

1. Add any of the sections "Talking to the human", "Records" and "Repo fit" that `.idleflow/conventions.md` lacks, copied from `templates/conventions.md` with their defaults. Lines already there stay as they are. When `explain:` is then `unset` or missing, ask with AskUserQuestion, since every later message follows it: **How much should idleflow explain?** **Novice**: everyday words, every term and option explained, a reason with each recommendation, and a deeper answer whenever you ask why; for learning while you build. **Standard (Recommended)**: plain language, as idleflow talks today, without extra explanation. **Expert**: decisions and facts only. Replace the `explain:` line under "Talking to the human" in `.idleflow/conventions.md` with the answer, or add it after the `tone:` line when the section has none, (`novice`, `standard` or `expert`); it can be changed later with `/idleflow:customize`.
   When `release:` is `unset` or missing, ask with AskUserQuestion: **It has end users or outside callers** (`release: live`: idleflow keeps old links, callers and stored data working across a change) / **Nobody outside the team uses it yet** (`release: unreleased`: changes replace the old thing outright, with no compatibility work). On the second, ask once more: **The team keeps a shared development or staging database** (`kept_data: yes`: schema changes still come with a migration for it) / **Development data can be reset** (`kept_data: no`). Write each answer into its line, adding the "Release" section from the template when the file lacks it.
   When `care:` was `unset` or missing before this step copied the template's lines in, ask in one AskUserQuestion which care mode the work from here on runs in (`procedures/modes.md`), as `/idleflow:init` step 5 asks it: the same four options, **Prototype** (`blitz`), **MVP (Recommended)** (`mvp`), **Methodical** (`normal`) and **Strict** (`strict`), each with its pros, its cons and a time estimate. Scale the estimates from the code's size (`bash "$RUN" loc`) and the work still open: the open issues (`gh issue list --state open --limit 500 --json number` when `gh` is installed and the repo is on GitHub) and the open boxes under "Milestones" in `progress.md` when it exists. Write the answer into the `care:` line under "Repo fit". With no human present, take `mvp`.
2. `bash "$RUN" detect` prints `suggest <key>: <value> — <evidence>` for each setting the evidence says to change. Ask with AskUserQuestion, `multiSelect: true`, at most four per question (more calls when there are more): label = what the setting does in plain words with the key in parentheses; description = the value and the evidence. Selected means apply it. When `index_rewrite: no` was just chosen, run `detect` again: the index may now belong in `shared_files`.
3. For the commands: when a `gate` or `preview` was suggested, confirm its exact text in the question (the human may type a different one); for `preview`, also ask the address it serves (`preview_url`). Whenever a `preview` is set, suggested or already in conventions, ask where the app can run unless `preview_in:` already answers it: **From any checkout** (`preview_in: worktree`; each task's worktree is previewed) / **Only from the main checkout** (`preview_in: main`, for a stack whose running services use the main checkout's files; screens are checked after the merge). Ask about `worktree_setup` when a gate is set or `detect` suggested one: **A fresh checkout runs the gate as it is** / **It needs a setup command first** (free text: the command; `$MAIN` is the main checkout, `$WORKTREE` the new one), with the suggested command as the first option when there is one. A suggestion that builds an environment exists because a worktree has none of its own: implementers and reviewers must not borrow the main checkout's.
4. Write each answer into its line in conventions (replace the line; never add a second line for the same key). The `generated_docs` suggestion names a file to add blocks to; its answer is not written over the line: on a yes, add the file to the `generated_docs:` line only when that line lists files (unset already covers the index), and add the generated blocks to that file (a "Layout" section with `<!-- idleflow:generated files -->`, and "Run it", "Dependencies", "Milestones" sections with `commands`, `dependencies`, `milestones`, each closed by `<!-- idleflow:end -->`), moving any hand-kept list they replace into the descriptions, then `bash "$RUN" docs` and describe each `(describe)` entry in one line. For a key the human declined, append `- declined: <key> -> <value> (setup, <date>)` to `.idleflow/suggestions.md` so the doctor stops suggesting it.
5. After the snapshot in step 6 commits conventions, run `bash "$RUN" approve <key>` (`gate`, `gate_quick`, `worktree_setup`, `preview`, `services`, `services_start`, `code_map_query`, `code_map_status`, `component_add`) for each command the human chose or typed in this session: their answer is the approval of that exact text. Commands they did not see stay unapproved.

## 3. The stack it already has

When "Stack decisions" in conventions is empty: spawn `idleflow:stack-advisor` in mode `scan` as in **R3** step 1, with `greenfield` false and `context.md` as the project description. Read `stack-scan.md` and write what the project already uses under "Stack decisions", one line each: `- [in use] <tool>: <what for> (<file that shows it>)` (language and version pin, package manager and lockfile, test runner, formatter and linter, CI, containers). These record the project as it is; they are not proposals.

If the scan reports gaps, ask once: **Research the gaps now** (runs R3 steps 2–6: research, proposals, the human accepts or declines each) / **Not now** (list the gaps in `progress.md` "Next" when docs are on). An existing project never gets a new stack proposed in place of one it has; a proposal fills a gap or replaces a tool only when the scan cites a problem with it.

Skip **R4**: there is no feature yet to need a library.

## 4. Tooling

Run **R5** when nothing is under "Tooling" yet (setup counts as size L for its condition).

## 5. Project docs (when `docs: yes`)

1. **R2** steps 1 and 2 created what was missing. `CLAUDE.md` "Commands": when it is the generated block, `bash "$RUN" docs` fills it; when it still has hand-written Install/Test/Run lines (an older template), fill them from `context.md` §5. Leave `co_author_claude:` and `releases:` as they are; when they are still placeholders, ask both in one AskUserQuestion call with the options `/idleflow:init` step 3 gives them. Then `${CLAUDE_PLUGIN_ROOT}/procedures/claude-md.md` **Write** step 4 (`/init` as a second opinion), and its **Audit** for the lines outside idleflow's block.
2. `index.md`, when it is still the template: write it from the repo as it is (`git ls-files` top-level directories, the entry points in `context.md` §2, the commands), keeping "Start here" and "Run it"; the text outside its generated blocks stays under 80 lines (the blocks follow the repo's size and are written by `run.sh docs`). Nothing a path check would not confirm.
3. `prd.md`, when it is still the template: ask **Write it now** (three questions in one AskUserQuestion call: what the project is for and who uses it, what must be true by the next milestone, what is out of scope; then spawn `idleflow:planner` in PRD mode with `.idleflow/runs/active/brainstorm.md` holding the answers verbatim plus `context.md` §1–§2 as a summary, `.idleflow/conventions.md` and `templates/prd.md`; there is no market research for an existing project) / **Later** (the first feature run's planner reads it from the issue). The planner also writes the milestones into `progress.md`. Never write a PRD from the code alone: the code says what exists, not where the project is going.
4. **Vocabulary backfill.** When the vocabulary file exists (`bash "$RUN" path vocabulary`) and `bash "$RUN" vocab --all` exits 1, the repo's docs already use spellings it bans: ask **Regularise the vocabulary now** (follow the "Backfill" section of `${CLAUDE_PLUGIN_ROOT}/skills/vocab/SKILL.md`) / **Later** (`/idleflow:vocab backfill` does it any time; the doctor reports it until then).
5. `progress.md`: first "Log" entry under `<!-- progress start -->`: `## <date> — idleflow set up (run <ID>)`, three to five bullets: readability mode, docs and lessons location, stack recorded (N tools), tooling (N installed), next.

## 5b. Design system, for a repo with a UI

When `bash "$RUN" ui` prints `yes <file>` and no file exists at `bash "$RUN" path design-system`: the repo has screens and no record of how they look, so every run would design from defaults. A repo whose `ui` is `no` gets no design system file. The file records the UI the code already has, and the human then chooses between the design as it is and a cleaned-up version of it. Nothing in the code changes in this step. `game` below applies when `context.md` says the project is a game.

1. **The audit.** `mkdir -p .idleflow/runs/active/slop`, then items 1 and 3 of `${CLAUDE_PLUGIN_ROOT}/commands/unslopify.md` step 2 (the scan, and the slop auditor in Audit mode with `none` for the pages, so it picks the main ones), but not its `new`: this setup's run is the active one. For the address, ask only item 2's question, **Give the address of the app running on this machine** / **Audit without rendering**, with its rule for addresses: setup approves repo commands only after its snapshot, so it never starts a preview. Tell the human in plain words what the audit found: the generic patterns, the values the code uses in variants, and the contrast and state gaps.
2. **The brief.** Read `${CLAUDE_PLUGIN_ROOT}/procedures/design-brief.md` and follow it, with the code's UI as the current one and the audit's report for its last question.
3. **The file.** Spawn `idleflow:designer` in `System mode` with that path, `${CLAUDE_PLUGIN_ROOT}/templates/design-system.md`, `.idleflow/conventions.md`, `.idleflow/runs/active/context.md`, `prd.md` when it is written, the paths of `procedures/design.md` and `design-data.md`, `Design brief: <its path>`, and `game` when it applies. No `Chosen direction`: the file records the UI the code already has. Repeat its one-line reply.
4. **The proposal.** Spawn `idleflow:designer` in `Streamline mode` with the design-system path, `${CLAUDE_PLUGIN_ROOT}/templates/design-system.md`, `.idleflow/runs/active/context.md`, `.idleflow/runs/active/slop/audit.md`, `Design brief: <its path>`, the two procedure paths, the options folder `.idleflow/runs/active/design-options/`, and `game` when it applies. On `nothing to change`, say so and go on to step 6, "Commit and finish". Otherwise show `design-options/streamlined/compare.html` as `procedures/talking.md` **Showing something visual** says, and ask: **Keep the current design** / **Take the proposed one** / **Mix, section by section** (then one question per changed section: **Current** / **Proposed**).
5. **The choice.** Write each section taken from the proposal into the design-system file from `streamlined/direction.md`. A section turned down goes under **Looks this project avoids** as `- the streamlined <section> (<date>): <the human's reason>` (ask for the reason; with no answer, `no reason given`). When anything was taken, write `.idleflow/design-streamline.md`, the issue for the next run: the title `Streamline the UI to its design system`, each taken change with the value it replaces, and the acceptance that every screen uses the design system's values for them. Tell the human that file is the first task to run, with `/idleflow:feature .idleflow/design-streamline.md`.

R6 commits the design-system file and `.idleflow/design-streamline.md`.

## 6. Commit and finish

**Team.** Unless `.claude/settings.json` already names `idleflow@idlesync`, ask once: **Recommend idleflow to everyone who opens this repo (Recommended when others work here)** — `bash "$RUN" team-install` adds it to the committed `.claude/settings.json` (Claude Code then loads it for a teammate once they trust the folder) and adds an install note to `CLAUDE.md` for sessions that have not loaded it; cons: it changes the team's Claude Code settings file, so say that in review. **Just me for now** — nothing changes; `/idleflow:doctor` suggests it once a second human commits. On yes, commit those two files alone: `chore: recommend idleflow to the team`.

Run **R6** (snapshot): it commits `.idleflow/`, `CLAUDE.md` and the project docs in `idleflow-docs/`, so every teammate who pulls gets the same setup. Then the approvals from step 2b.5; each teammate approves the commands on their own clone the first time a run asks.

**Plugin gaps** as in `commands/feature.md` step 9, then `bash "$RUN" finish done`.

Final message, nothing more: one line each for readability mode, care mode, docs (and where lessons live), the design system file when step 5b wrote it and what the human chose (kept, proposed or mixed, and the `/idleflow:feature .idleflow/design-streamline.md` command when there is one), stack recorded, tooling installed (and the restart it needs, if any); the commit; `Next: /idleflow:feature "<the first item from prd.md or progress.md Next, or: describe the change>"`. Then ask: **Start a feature now** / **End the session** (read `${CLAUDE_PLUGIN_ROOT}/commands/endsession.md` and follow it; this answer is its yes) / **Stop here**.

## Rules you never break

- Never write application code, change a build file or install a dependency into the repo. Gaps become proposals; accepted proposals become tasks in a feature run.
- Never overwrite a human's content in `CLAUDE.md`, `README.md`, `prd.md` or `progress.md`: fill templates and add entries, nothing else.
- Never ask a question whose answer is already in `.idleflow/conventions.md` or `CLAUDE.md`.
- No meta commentary in any file or commit.
