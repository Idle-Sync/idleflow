---
description: "Set idleflow up in a project that already has code: map it, ask the repo's rules once and write the project docs."
disable-model-invocation: true
argument-hint: "[one line on what the project is]"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, Agent, AskUserQuestion
---

Read `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md` now (plain language, `language:`, `tone:`, `explain:`).

You set the repo up; you write no application code and install nothing into the repo.

Plugin root: `${CLAUDE_PLUGIN_ROOT}`. Agents are `idleflow:<name>`. Templates: `${CLAUDE_PLUGIN_ROOT}/templates/`. Shared setup steps R1–R6: `${CLAUDE_PLUGIN_ROOT}/procedures/repo-setup.md` (read it now).

```
RUN="${CLAUDE_PLUGIN_ROOT}/scripts/idleflow-run.sh"     # keep the quotes: the path may contain spaces
```

Project: $ARGUMENTS

Record paths: for `prd.md`, `progress.md`, `index.md`, the sessions folder, the lessons file or the time log, use the path `bash "$RUN" path prd|progress|index|sessions|lessons|time-log` prints.

Pushback applies throughout, as in `procedures/repo-setup.md`.

## 0. Which case is this?

1. `git rev-parse --show-toplevel` must succeed; otherwise say `Not a git repo. Run git init first, or /idleflow:init for a new project.` and stop.
2. `bash "$RUN" migrate` (stop on a non-zero exit, showing its message) and `bash "$RUN" update-check` (repeat its line once).
3. If `.idleflow/runs/active/` exists, say a run is in progress and stop.
4. `bash "$RUN" loc`. At 0, say `No code here yet: /idleflow:init is for new projects.` and stop.
5. The purpose, as step 1 says; `oneoff` ends setup there.
6. `bash "$RUN" doctor`. The repo is **in place** when no line is `fail`, the `conventions`, `lessons` and `docs` lines are `ok`, the `design` line is `ok` or absent, and no line is `suggest fit`, `warn system-docs` or `warn project-docs`.
   - In place, and `explain:` (`novice`, `standard` or `expert`), `release:` (`unreleased` or `live`) and `care:` (`blitz`, `mvp`, `normal` or `strict`) all answered: say `idleflow is already set up here.`, then read `${CLAUDE_PLUGIN_ROOT}/commands/doctor.md` and follow it.
   - In place, and any of `explain:`, `release:`, `care:` unanswered: ask them as step 2b.1 says, write them, commit `.idleflow/conventions.md` and `.idleflow/purpose` alone (`chore: record idleflow settings`; nothing under `solo`), and treat the repo as set up.
   - Otherwise continue; each step below runs only for what is unanswered or missing.

## 1. The purpose

What idleflow is set up for here, kept in `.idleflow/purpose`. When `bash "$RUN" purpose` prints `unset`, ask with AskUserQuestion:

- **Just me on this repo** (`solo`) — incognito mode, for one human using idleflow on a repo others own: nothing of idleflow's is committed, no commit names it, and its records stay on this machine.
- **The whole team uses it** (`team`) — conventions, lessons and records are committed and shared.
- **My own project** (`own`) — the full setup, project docs on.
- **A few fixes for now** (`oneoff`) — no setup; nothing of idleflow's reaches the repo, and setup is left for later.

When it prints a purpose, ask **Keep it** / **Change it** (then the four options), naming the purpose. No human present: keep a set purpose; an unset one is `oneoff`. Run `bash "$RUN" purpose set <answer>` for a new or changed purpose.

- `oneoff`: say `Fixes here run the one-off way; /idleflow:setup sets the repo up later.` and stop.
- From `solo` or `oneoff` to `team` or `own`: show the `would be committed:` lines `purpose set` printed and ask **Commit them** / **Not now**. On commit, commit those paths alone (`chore: share idleflow's records`, in the format `bash "$RUN" commit-style` prints). On not now, set the earlier purpose back and stop. A block of rules in `CLAUDE.local.md` moves to `AGENTS.md` (`procedures/claude-md.md` **Write** step 1); the person's own lines there stay.
- From `team` or `own` to `solo` or `oneoff`: files of `.idleflow/` already committed stay in the repo until the human removes them (`git rm -r --cached .idleflow`); say so.

The purpose answers part of the setup; setup asks only what it leaves open, each remaining question with the purpose's default marked Recommended. For a new or changed purpose, write these lines into `.idleflow/conventions.md` (copy `templates/conventions.md` first when missing) before R1, so R1 and R2 ask only the rest:

- `solo`: `ignore_in: exclude`, `history_in: local`, `context_hook: local` and `docs_in_git: no`, then `bash "$RUN" ignore <folder>/` with the folder `bash "$RUN" path --relative docs` prints. The rules go into `CLAUDE.local.md`, out of git, and there is no **Team** question (step 6); project docs Recommended **No**.
- `team`: `history_in: repo` and `docs_in_git: yes`; project docs Recommended **Yes**, and the **Team** question's first option.
- `own`: `docs: yes`, then the full setup.

## 1b. Map the code (standard tier)

`ID=$(bash "$RUN" new setup)`. When it refuses because a run left active may still be built by another session, show its message and stop; run `new --park` only when the human says that run is over. `LESSONS=$(bash "$RUN" path lessons)`. Tell the human: `Setting up idleflow in <repo name>. Mapping the code first.`

Write `.idleflow/runs/active/issue.md`: `Set this repository up for idleflow. Map it for the project docs: what it does, its entry points, how to install, test and run it, its conventions, which parts deploy on their own, whether it has accounts.` plus `$ARGUMENTS` when given. Spawn `idleflow:explorer` with that issue path, the `$LESSONS` path, `Lessons: bash "<absolute path of idleflow-run.sh>" lessons`, the output path `.idleflow/runs/active/context.md` and the template path. Wait.

## 2. Repo rules

Run **R1** (readability mode, ignore file, commit subjects) for whatever is unanswered.

**Project docs**, when `docs:` is `unset` in `.idleflow/conventions.md` (ask; do not infer it as R2 does for a feature run), the purpose's default marked Recommended (step 1): **Yes** — `prd.md`, `progress.md`, `index.md`, the research and the session notes in `idleflow-docs/` and a block of rules in `AGENTS.md` (not offered as part of this under `solo`, which has its own in `CLAUDE.local.md` either way) keep every session and teammate on the same page, and the doc-keeper keeps them true; cons: more files to keep current. **No** — idleflow runs without project docs; cons: no shared progress or handoff. Write the answer, then run **R2**. After R2, re-resolve `bash "$RUN" path lessons` and copy `templates/lessons.md` there if missing; copy `templates/time-log.md` to `bash "$RUN" path time-log` if missing.

## 2b. Fit the repo's own rules

A repo with its own process keeps it; idleflow adapts.

1. Add any of the sections "Structure", "Talking to the human", "Records", "Repo fit" and "System track" that `.idleflow/conventions.md` lacks, copied from `templates/conventions.md` with their defaults. Existing lines stay.
   - When `explain:` is `unset` or missing, ask with AskUserQuestion: **How much should idleflow explain?** **Novice**: everyday words, every term and option explained, a reason with each recommendation, and a deeper answer whenever you ask why; for learning while you build. **Standard (Recommended)**: plain language, as idleflow talks today, without extra explanation. **Expert**: decisions and facts only. Write `novice`, `standard` or `expert` into the `explain:` line under "Talking to the human" (after the `tone:` line when there is none); `/idleflow:customize` changes it later.
   - When `release:` is `unset` or missing, ask: **It has end users or outside callers** (`release: live`: idleflow keeps old links, callers and stored data working across a change) / **Nobody outside the team uses it yet** (`release: unreleased`: changes replace the old thing outright, with no compatibility work). On the second, ask once more: **The team keeps a shared development or staging database** (`kept_data: yes`: schema changes still come with a migration for it) / **Development data can be reset** (`kept_data: no`). Write each answer into its line, adding the template's "Release" section when missing.
   - When `care:` was `unset` or missing before this step copied the template's lines in, ask in one AskUserQuestion which care mode the work runs in (`procedures/modes.md`), as `/idleflow:init` step 5 asks it: **Prototype** (`blitz`), **MVP (Recommended)** (`mvp`), **Methodical** (`normal`) and **Strict** (`strict`), each with its pros, cons and a time estimate. Scale the estimates from `bash "$RUN" loc` and the open work: open issues (`gh issue list --state open --limit 500 --json number` when `gh` is installed and the repo is on GitHub) and open boxes under "Milestones" in `progress.md` when it exists. Write the answer into the `care:` line under "Repo fit". No human present: `mvp`.
     The purpose marks the Recommended care: `normal` for `team` and `solo` (code others own and review), `mvp` for `own`.
   - When `track:` was missing before this step copied the template's lines in: when `context.md` settles it, take that track, saying it in one line only when it is `system`; otherwise ask once: **App (Recommended)**: a product whose end users are people, built feature by feature. **System**: an engine, library, runtime, database layer, protocol or infrastructure whose end users are programs and developers; adds a system design, invariants, performance budgets, a stability policy, a threat model, a decision log and a licence. Mark **System** Recommended instead when `context.md` leans to one of those. On system, replace the `track:` line with `track: system`; on app, change nothing. No human present: `app`.
   - When `topology:` is `unset` and `context.md` shows two or more parts that deploy on their own, or accounts: read `${CLAUDE_PLUGIN_ROOT}/procedures/structure.md` and follow it.
2. `bash "$RUN" detect` prints `suggest <key>: <value> — <evidence>` per setting to change. Ask with AskUserQuestion, `multiSelect: true`, at most four per question (more calls if needed): label = what the setting does in plain words (its meaning and options are in `${CLAUDE_PLUGIN_ROOT}/procedures/conventions-guide.md` under the setting's heading), key in parentheses; description = the value and the evidence. Selected means apply. When `index_rewrite: no` was just chosen, run `detect` again.
3. Commands:
   - a suggested `gate` or `preview`: confirm its exact text in the question (the human may type another); for `preview`, also ask its address (`preview_url`);
   - whenever a `preview` is set, suggested or in conventions, and `preview_in:` is unanswered, ask: **From any checkout** (`preview_in: worktree`; each task's worktree is previewed) / **Only from the main checkout** (`preview_in: main`, for a stack whose running services use the main checkout's files; screens are checked after the merge);
   - under `track: system`, when `bench:` is `unset` and the repo has a benchmark suite: confirm the exact command that runs it and prints one `BUD-<n> <number> <unit>` line per budget (the human may type another), or **No suite yet** (stays `unset`; the suite is proposed in step 3);
   - when a gate is set or suggested, ask about `worktree_setup`: **A fresh checkout runs the gate as it is** / **It needs a setup command first** (free text: the command; `$MAIN` is the main checkout, `$WORKTREE` the new one), the suggested command first when there is one. Implementers and reviewers must never borrow the main checkout's environment.
4. Write each answer into its line in conventions (replace the line; never a second line for the same key), except `generated_docs`, which names a file to add blocks to. For a yes to it:
   - add the file to the `generated_docs:` line only when that line lists files;
   - add to that file a "Layout" section with `<!-- idleflow:generated files -->`, and "Run it", "Dependencies", "Milestones" sections with `commands`, `dependencies`, `milestones`, each closed by `<!-- idleflow:end -->`, moving any hand-kept list they replace into the descriptions;
   - then `bash "$RUN" docs` and describe each `(describe)` entry in one line.

   For a declined key, append `- declined: <key> -> <value> (setup, <date>)` to `.idleflow/suggestions.md`.
5. After the step 6 snapshot commits conventions, run `bash "$RUN" approve <key>` (`gate`, `gate_quick`, `worktree_setup`, `preview`, `services`, `services_start`, `code_map_query`, `code_map_status`, `component_add`, `bench`) for each command the human chose or typed in this session. Commands they did not see stay unapproved.

## 3. The stack it already has

When "Stack decisions" in conventions is empty: spawn `idleflow:stack-advisor` in mode `scan` as in **R3** step 1, with `greenfield` false and `context.md` as the project description. From `stack-scan.md`, write what the project already uses under "Stack decisions", one line each: `- [in use] <tool>: <what for> (<file that shows it>)` (language and version pin, package manager and lockfile, test runner, formatter and linter, CI, containers). These record the project as it is, not proposals.

If the scan reports gaps, ask once: **Research the gaps now** (R3 steps 2–6) / **Not now** (list the gaps in `progress.md` "Next" when docs are on). Never propose a new stack in place of an existing one; a proposal fills a gap, or replaces a tool only when the scan cites a problem with it.

Under `track: system`, also R3's **System track** proposals, whatever "Stack decisions" holds.

Skip **R4**.

## 3b. Project docs

When `bash "$RUN" purpose` prints `team` and `system_dir:` is `unset`, ask once where the docs a team publishes (the architecture and the design) live: **With idleflow's docs, `idleflow-docs/system` (Recommended)** / **The team's own `docs/` folder** (`docs/architecture`), and write the answer into `system_dir:`. Then read `${CLAUDE_PLUGIN_ROOT}/procedures/system-track.md` and follow it: the architecture, design and decision docs, and under `track: system` its other docs, at the depth `care:` sets, written from `context.md` and the code first; under `track: system` also the licence and the docs and agent-experience proposals. Docs already in the folder (`bash "$RUN" path system`) are filled only where still the template. When `prd.md` holds architecture, design or data-model content, propose moving it as `procedures/repo-setup.md` R2 step 5b says.

## 4. Tooling

Run **R5** when nothing is under "Tooling" yet (setup counts as size L). When `bash "$RUN" doctor` prints `suggest code-map`, offer it as `commands/doctor.md` step 6 says.

## 5. Project docs (when `docs: yes`; step 1 also under the purpose `solo`)

1. The file that holds the block (`AGENTS.md`, `CLAUDE.md`, or `CLAUDE.local.md` under the purpose `solo`), "Commands": a generated block is filled by `bash "$RUN" docs`; hand-written Install/Test/Run lines (an older template) are filled from `context.md` §5. Leave `co_author_claude:` and `releases:` as they are; when still placeholders, ask both in one AskUserQuestion call with the options `/idleflow:init` step 3 gives. Then `${CLAUDE_PLUGIN_ROOT}/procedures/claude-md.md` **Write** step 4, and its **Audit** for the lines outside idleflow's block.
2. `index.md`, when still the template: write it from the repo (`git ls-files` top-level directories, the entry points in `context.md` §2, the commands), keeping "Start here" and "Run it"; text outside its generated blocks under 80 lines. Nothing a path check would not confirm.
3. `prd.md`, when still the template: ask **Write it now** / **Later** (the first feature run's planner reads it from the issue). On now: three questions in one AskUserQuestion call (what the project is for and who uses it, what must be true by the next milestone, what is out of scope); spawn `idleflow:planner` in PRD mode with `.idleflow/runs/active/brainstorm.md` holding the answers verbatim plus `context.md` §1–§2 as a summary, `.idleflow/conventions.md` and `${CLAUDE_PLUGIN_ROOT}/templates/prd.md` (no market research). The planner also writes the milestones into `progress.md`; then, for each `### M<n>:` heading there, `bash "$RUN" scope milestone "M<n>:" --freeze` agrees its boxes. Never write a PRD from the code alone.
4. **Vocabulary backfill.** When the vocabulary file exists (`bash "$RUN" path vocabulary`) and `bash "$RUN" vocab --all` exits 1, ask **Regularise the vocabulary now** (follow the "Backfill" section of `${CLAUDE_PLUGIN_ROOT}/skills/vocab/SKILL.md`) / **Later** (`/idleflow:vocab backfill` any time).
5. `progress.md`: first "Log" entry under `<!-- progress start -->`: `## <date> — idleflow set up (run <ID>)`, three to five bullets: readability mode, docs and lessons location, stack recorded (N tools), tooling (N installed), next.

## 5b. Design system, for a repo with a UI

When `bash "$RUN" ui` prints `yes <file>` and no file exists at `bash "$RUN" path design-system`. A repo whose `ui` is `no` gets no design system file. The file records the UI the code already has; the human then chooses between it and a cleaned-up version. No code changes in this step. `game` below applies when `context.md` says the project is a game.

1. **The audit.** `mkdir -p .idleflow/runs/active/slop`, then items 1 and 3 of `${CLAUDE_PLUGIN_ROOT}/commands/unslopify.md` step 2 (the scan, and the slop auditor in Audit mode with `none` for the pages), but not its `new`: this setup's run is the active one. For the address, ask only item 2's question, **Give the address of the app running on this machine** / **Audit without rendering**, with its rule for addresses; never start a preview. Tell the human in plain words what the audit found: the generic patterns, the values the code uses in variants, and the contrast and state gaps.
2. **The brief.** Read `${CLAUDE_PLUGIN_ROOT}/procedures/design-brief.md` and follow it, with the code's UI as the current one and the audit's report for its last question.
3. **The file.** Spawn `idleflow:designer` in `System mode` with that path, `${CLAUDE_PLUGIN_ROOT}/templates/design-system.md`, `.idleflow/conventions.md`, `.idleflow/runs/active/context.md`, `prd.md` when written, the paths of `procedures/design.md` and `design-data.md`, `Design brief: <its path>`, and `game` when it applies. No `Chosen direction`. Repeat its one-line reply.
4. **The proposal.** Spawn `idleflow:designer` in `Streamline mode` with the design-system path, `${CLAUDE_PLUGIN_ROOT}/templates/design-system.md`, `.idleflow/runs/active/context.md`, `.idleflow/runs/active/slop/audit.md`, `Design brief: <its path>`, the two procedure paths, the options folder `.idleflow/runs/active/design-options/`, and `game` when it applies. On `nothing to change`, say so and go to step 6, "Commit and finish". Otherwise show `design-options/streamlined/compare.html` as `procedures/talking.md` **Showing something visual** says, and ask: **Keep the current design** / **Take the proposed one** / **Mix, section by section** (then one question per changed section: **Current** / **Proposed**).
5. **The choice.** Write each section taken from the proposal into the design-system file from `streamlined/direction.md`. A section turned down goes under **Looks this project avoids** as `- the streamlined <section> (<date>): <the human's reason>` (ask for the reason; no answer: `no reason given`). When anything was taken, write `.idleflow/design-streamline.md`, the issue for the next run: title `Streamline the UI to its design system`, each taken change with the value it replaces, and the acceptance that every screen uses the design system's values for them. Tell the human it is the first task to run, with `/idleflow:feature .idleflow/design-streamline.md`.

R6 commits the design-system file and `.idleflow/design-streamline.md`.

## 6. Commit and finish

**Team.** Unless `.claude/settings.json` already names `idleflow@idlesync` or the purpose is `solo`, ask once: **Recommend idleflow to everyone who opens this repo (Recommended when others work here)** — `bash "$RUN" team-install` adds it to the committed `.claude/settings.json` (Claude Code loads it for a teammate once they trust the folder) and an install note to `CLAUDE.md`; cons: it changes the team's Claude Code settings file, so say that in review. **Just me for now** — nothing changes; `/idleflow:doctor` suggests it once a second human commits. On yes, commit those two files alone: `chore: recommend idleflow to the team`.

Run **R6** (snapshot). Then the approvals from step 2b.5.

**Plugin gaps** as `commands/feature.md` says, then `bash "$RUN" finish done`.

Final message, nothing more: one line each for the purpose, readability mode, care mode, the project docs written, under `track: system` the licence and the CI pieces accepted, docs (and where lessons live), the design system file when step 5b wrote it and what the human chose (kept, proposed or mixed, and the `/idleflow:feature .idleflow/design-streamline.md` command when there is one), stack recorded, tooling installed (and the restart it needs, if any); the commit; `Next: /idleflow:feature "<the first item from prd.md or progress.md Next, or: describe the change>"`. Then ask: **Start a feature now** / **End the session** (read `${CLAUDE_PLUGIN_ROOT}/commands/endsession.md` and follow it; this answer is its yes) / **Stop here**.

## Rules you never break

- Never write application code, change a build file or install a dependency into the repo. Gaps become proposals; accepted proposals become tasks in a feature run.
- Never overwrite a human's content in `AGENTS.md`, `CLAUDE.md`, `README.md`, `prd.md` or `progress.md`: fill templates and add entries only.
- Never ask a question whose answer is already in `.idleflow/conventions.md`, `AGENTS.md` or `CLAUDE.md`.
- No meta commentary in any file or commit.
