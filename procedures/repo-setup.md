# Repo setup procedure

Shared by `commands/feature.md` and `commands/init.md`. Each section states when it applies; the caller runs those that apply, in order R1 → R6, then returns to its own steps. A run on the one-off way (`procedures/feature-0-start.md` **The one-off way**) runs none of them. `RUN` is `"${CLAUDE_PLUGIN_ROOT}/scripts/idleflow-run.sh"` (always quoted). Agents are `idleflow:<name>`.

Record paths: for `prd.md`, `progress.md`, `index.md`, the vocabulary file, the sessions folder, the research folder or the lessons file, use the path `bash "$RUN" path prd|progress|index|vocabulary|sessions|research|lessons` prints.

Every answer taken for a human who is not present, a default included, is said and recorded as `procedures/talking.md` **Deciding for a human who is not there** says.

Pushback throughout: when the human's answer conflicts with something you can cite, say so once before acting, with the evidence and a better option with its cost; then do what they decide and record the decision and its reason. Nothing without evidence.

## R1. Readability mode, ignore file, commit subjects, records and context hook — when `.idleflow/conventions.md` is missing, or its `mode:`, `ignore_in:`, `commit_format:`, `history_in:`, `run_records:` or `context_hook:` is `unset` or absent, or `commit_format:` is the retired `idleflow`

Ensure `.idleflow/conventions.md` exists (copy `templates/conventions.md` if not). Add what is missing: no `ignore_in:` line → the template's "Ignore rules" section; no `history_in:` or `run_records:` line → that line under "Records" as `unset`; no `context_hook:` line → the template's "Context hook" section. Ask the unanswered questions in one AskUserQuestion call; when more than four are unanswered, ask the records and context hook questions in a second.

**Readability mode.** When the repo has code (`bash "$RUN" loc` above 0), offer first:

- **Match this repo (Recommended)** — write code the way the surrounding code is written: implementers copy the naming, comment style and density, guard shape, call style and test structure of the files next to the change. Pros: changes read like the rest of the codebase. Cons: carries the repo's habits forward, bad ones too. Its `preview` quotes 8–15 lines exactly from one representative source file (the largest non-test, non-generated file in `git ls-files` of the main language), `path:line` on the first line.

Then these three in order; with no code yet Balanced is first and marked Recommended:

- **Balanced** — an idiom only when it reads as one plain sentence; otherwise explicit. Pros: short where short is clear, explicit where not. Cons: a judgement call, so the reviewer will sometimes disagree with the implementer.
- **Explicit** — loops, named intermediate values, one step per line; no comprehensions, chaining or one-liners. Pros: anyone can follow it, easy to step through in a debugger. Cons: more lines; experienced readers find it long.
- **Idiomatic** — the language's native idioms wherever they fit (comprehensions, built-ins, chaining). Pros: shorter, what fluent readers expect. Cons: denser; nested idioms hide what happens and slow newcomers.

Write `repo`, `balanced`, `explicit` or `idiomatic` into the `mode:` line. Human not present: `repo` when the repo has code, else `balanced`; record and say so. `/idleflow:style` changes it later.

**Ignore file.** Where idleflow writes its own ignore rules (`.idleflow/runs/`, a local `idleflow-docs/`):

- **Local only: .git/info/exclude (Recommended)** — rules live in this clone; nothing about idleflow in the committed `.gitignore`. Cons: another clone starts without them, and its first run adds them.
- **Shared: .gitignore** — rules are committed for every clone. Cons: everyone reading the repo sees idleflow's paths.

Write `exclude` or `gitignore` into `ignore_in:`, then run `bash "$RUN" ignore .idleflow/runs/`. An entry already in a committed `.gitignore` stays until the human removes it. Human not present: `exclude`, and say so.

**Commit subjects.** How a run's commit subjects read in `git log` and the pull request. Mark Recommended the one `bash "$RUN" commit-style` prints, with the evidence from `bash "$RUN" detect`'s `suggest commit_format:` line in its description when there is one:

- **Conventional Commits** — a type and what changed (`feat: ...`, `fix: ...`), at most 72 characters; merges read `chore: merge <task title>`. Pros: what most tools and CI subject checks expect. Cons: the prefix reads oddly in a repo of plain sentences.
- **Plain sentences** — what changed, capitalised, no prefix; merges read `Merge <task title>`. Pros: matches a history of sentences. Cons: nothing a changelog or CI check can parse.

Task and run ids go in the commit body (`Task:`, `Run:`), never the subject. Write `conventional` or `plain` into `commit_format:` (replacing a retired `idleflow`). Human not present: what `commit-style` printed, and say so.

**Work history.** Where the record of every run and task (`.idleflow/idleflow-work-history.md`) is kept:

- **On this machine only (Recommended)** — kept in this clone, listed in `.git/info/exclude`. Pros: nothing about idleflow reaches the repo. Cons: teammates and other clones do not see it.
- **In the repo** — committed when each run finishes or is parked. Pros: every clone and teammate can look up past work. Cons: the repo carries idleflow's record of each run.

Write `local` or `repo` into `history_in:`. Human not present: `local`, and say so.

**Finished runs.** What happens to a finished run's folder (plan, reviews, gate results, decisions, reports):

- **Keep it as the run's archive (Recommended)** — stays under `.idleflow/runs/`; the work history names it with the commit the run ran up to. Pros: everything a run decided can be read again. Cons: folders add up on disk.
- **Remove it** — deleted when the next run starts after the session that ran it was handed off (`/idleflow:endsession` reads its findings first); work history lines stay, git keeps the code; a run that stopped unfinished is kept for resuming. Pros: nothing piles up. Cons: plans and reviews cannot be read again, and the retro loses earlier runs to compare, so it stops suggesting settings changes and lessons that need the same signal in two runs.

Write `keep` or `remove` into `run_records:`. Human not present: `keep`, and say so.

**Context hook.** A hook measuring how full a session's context window is, from its own transcript, so hand-off decisions use a measured number (`/idleflow:context-check`). Set up in this repo only:

- **In my local settings (Recommended)** — registered in `.claude/settings.local.json`; the hook's copy in `.idleflow/hooks/` stays out of git. Pros: nothing reaches the repo. Cons: each clone installs it on its first run.
- **In the shared settings** — registered in the committed `.claude/settings.json`, the hook's copy committed. Pros: every teammate's session measures it. Cons: the repo carries idleflow's hook.
- **Off** — nothing is measured.

Write `local`, `repo` or `off` into `context_hook:`; unless `off`, run `bash "$RUN" context install`. Measurements (`.idleflow/context/`) never leave this clone. Human not present: `local`, install it, and say so.

## R2. Project docs

When `docs:` in `.idleflow/conventions.md` is `unset`: set `yes` when the run is greenfield, or a file exists at `bash "$RUN" path prd` or `bash "$RUN" path progress`, or `CLAUDE.md` contains `<!-- idleflow start -->`; otherwise `docs: no`. When `docs: no`, skip the rest of R2 except step 6.

Docs for people go in `idleflow-docs/`, records in `.idleflow/`; the repo root gets only `README.md` and `CLAUDE.md`; the project's own `docs/` gets nothing. When `docs: yes` (a caller may name only some sub-steps; steps 5 and 6 run whenever their condition holds):

1. Copy `templates/prd.md`, `templates/progress.md`, `templates/index.md` and `templates/vocabulary.md` to the PRD, progress, index and vocabulary files (`bash "$RUN" path prd|progress|index|vocabulary`), each only when its target does not exist. In a new index, each link resolves from the index's own folder, and the lessons link points at the file `bash "$RUN" path lessons` prints. Create the research folder (`bash "$RUN" path research`) and the sessions folder (`bash "$RUN" path sessions`); copy `templates/session.md` to `TEMPLATE.md` in the sessions folder if missing.
2. `CLAUDE.md`, unless the purpose is `solo` (`bash "$RUN" purpose`): write it as `procedures/claude-md.md` **Write** steps 1 to 3 say: if absent, copy `templates/CLAUDE.md`; if present without the `<!-- idleflow start -->` marker, append the template's block. Never overwrite a human's content. The block names no record path. Its "Commands" section is a generated block `idleflow-run.sh docs` fills; only a `CLAUDE.md` with hand-written Install/Test/Run lines (an older template) gets them filled from `context.md` §5 when known. Leave `co_author_claude:` and `releases:` as they are unless R2 runs from `/idleflow:init`, which fills them.
3. If `docs_in_git:` is `unset`, ask once: **Keep the docs folder (`bash "$RUN" path --relative docs`) in the repo (Recommended)** — the PRD, progress, research, market research and session notes are shared with everyone who clones; cons: more files in review. **Keep the docs folder local** — the docs stay on this machine; cons: the next human starts without the research or session history. Write the answer. On `no`, run `bash "$RUN" ignore <folder>/` with the folder `bash "$RUN" path --relative docs` prints; under `track: system`, `bash "$RUN" ignore '<folder>/*'` then `bash "$RUN" ignore '!<folder>/system/'` instead (the system docs stay committed). Human not present: `yes`, and say so.
4. If `lessons_in:` is `unset`, write `idleflow` without asking. A `lessons_in:` a human set holds.
5. **Milestones still in `prd.md`** (`bash "$RUN" doctor` reports `warn milestones`): `prd.md` keeps the product, `progress.md` the delivery plan. Propose the move:
   - a `## Milestones` section in `progress.md` above the log (add `## Log` above `<!-- progress start -->` if missing);
   - one `### M<n>: <title> — <what works at the end of it>` per milestone from `prd.md`, and under each a `- [ ]` box for every "Must do" item it delivers, judged from the milestone's text;
   - tick a box (`- [x] … (<run id or sha>)`) only when a `progress.md` entry or the code shows it landed, citing it;
   - an item fitting no milestone goes under the last one and is named to the human;
   - remove the "Milestones" section and any checkbox or milestone tag from `prd.md`; keep every capability and its "done when".

   Show the diff and ask **Commit it** / **Change something** (free text, apply, show again) / **Not now**. On commit: `docs: move milestones from prd.md to progress.md`, these two files only. Nothing in a run waits on this; "Not now" leaves both files as they are.
5b. **Technical content in `prd.md`** (`bash "$RUN" doctor` reports `warn prd-tech`): `prd.md` keeps the product, the folder `bash "$RUN" path system` prints keeps how it is built. Propose moving each section of `prd.md` that describes the architecture, the stack, an API, a data model or what should still be true in two years: to `architecture.md` for parts, boundaries, stack, data ownership and the two-year shape, to the subsystem's section of `design.md` for flows, contracts and data models, each from its template when missing; the product text stays in `prd.md`. Show the diff and ask **Move it** / **Not now**; on **Move it**, commit those files only: `docs: move the technical sections of prd.md to the project docs`.
6. **Files in the places idleflow used before**, whatever `docs:` is: when `bash "$RUN" layout` prints lines (`<old place> -> <new place>`), show them and ask once: **Move them (Recommended)** (`bash "$RUN" layout move`: moves each file, rewrites links to it in idleflow's docs, `README.md` and `CLAUDE.md`, points the conventions at the new places and commits the move alone; cons: a commit every teammate sees, and their open branches meet the renames) / **Keep them where they are** (`bash "$RUN" layout keep`: writes `layout: old`, idleflow keeps the old places and does not ask again; cons: idleflow's files stay mixed with the project's at the root and in `docs/`; the doctor's `docs-place` fix moves them later). Run the choice now, before any worktree exists (the move refuses once idleflow worktrees exist), and show its output; the run then reads every file from its new place. Human not present: keep them when the repo has commits by more than one author (`git log --format=%an | sort -u`), otherwise move them.

The planner fills `prd.md` while it is still the template copy, and after that only lines the human approves; the retro writes the session note and updates `progress.md` and `index.md`; the doc-keeper grounds them before every run. The vocabulary file is the human's: the doc-keeper and retro leave it as it is; a run only checks the docs it changes against it. No task may own any of these files.

## R3. Stack conventions — when nothing is under "Stack decisions" yet, on a greenfield run or when the classifier reports `new_dependency: true`; its **System track** part whenever `track: system`

1. `LOC=$(bash "$RUN" loc)`. Spawn `idleflow:stack-advisor` in mode `scan` with: repo root, `greenfield`, the conventions path, `LARGE_REPO_LOC` from `bash "$RUN" conf`, `LOC`, the project description path (`context.md`, or `brainstorm.md` from init) and `Curated suggestions: ${CLAUDE_PLUGIN_ROOT}/docs/research/curated-suggestions.md`. It writes `.idleflow/runs/active/stack-scan.md` and replies with a JSON line. If `gaps` is 0, tell the human `Stack: already current.` and continue to R4.
2. Split the scan reply's `research_units` into chunks of at most 5, in order. Spawn `idleflow:stack-researcher` once per chunk with the chunk, the scan path, `${CLAUDE_PLUGIN_ROOT}/procedures/research-sources.md`, `Curated suggestions: ${CLAUDE_PLUGIN_ROOT}/docs/research/curated-suggestions.md` and an output path: `.idleflow/runs/active/stack-research.md` for a single chunk; otherwise `.idleflow/runs/active/stack-research-<n>.md` (`<n>` from 1), then `cat` them in order into `.idleflow/runs/active/stack-research.md` before step 3. Wait for each. Sum the replies' units and unverified counts and tell the human `Stack research: <N> units, <K> unverified`.
3. Spawn `idleflow:stack-advisor` in mode `propose` with the scan, research and conventions paths and `Curated suggestions: ${CLAUDE_PLUGIN_ROOT}/docs/research/curated-suggestions.md`. It writes `.idleflow/runs/active/stack.md`.
4. Read `stack.md`. Ask once with AskUserQuestion, `multiSelect: true`, one option per proposal: label = title, description = `proposal` + one pro + one con + `needs_install`; for a `curated: yes` proposal, its `check first:` lines go in the message before the question. Defaults first. Human not present: take the defaults and say so; a curated proposal is never adopted without the human's yes.
5. Append one line per accepted proposal under "Stack decisions": `- [<ID>] <title>: <proposal>  (why: <one pro>; evidence: <one URL>)`. Declined: `- [<ID>] declined: <title>`. An accepted code map also gets its `code_map`, `code_map_query` and `code_map_status` lines under "Repo fit", from the proposal; the human's yes approves those two commands, given with `bash "$RUN" approve <key>` once a commit holds them.
6. When `docs: yes`, copy `stack-research.md` to `stack-<YYYY-MM-DD>.md` in the research folder (`bash "$RUN" path research`).

On a greenfield run the advisor must include a **Quality tooling** proposal per language (formatter, linter, type checker, test runner, pre-commit hook).

Tell the human: `Stack: <N> accepted, <M> declined.` An accepted proposal that changes the repo becomes a plan task; nothing is installed into the repo here.

**System track.** Only under `track: system` in conventions, for each piece of `procedures/system-track.md` S3 that "Stack decisions" names neither accepted nor declined, the CI or test setup already providing it excepted:

1. Ask once with AskUserQuestion, `multiSelect: true`, one option per piece: label = its name; description = one pro and one con from S3, and what the repo already has toward it. Human not present: none accepted, and say so.
2. Record each as step 5 does: `- [SYS-<name>] <piece>: <what it adds>  (why: <one pro>)` or `- [SYS-<name>] declined: <piece>`. An accepted piece becomes a task of the next feature run.
3. `bench:`, when `unset`, not yet asked this session, and the repo already has a benchmark suite: confirm the exact command that runs it and prints one `BUD-<n> <number> <unit>` line per budget (the human may type another), and write it into `bench:`. The human's yes approves it, given with `bash "$RUN" approve bench` once a commit holds it. Without a suite, `bench:` stays `unset` until the run that builds the accepted **Benchmark suite** sets it.

## R4. Libraries before code — when greenfield, or when the classifier reports `new_dependency: true`

Spawn `idleflow:library-scout` with: the issue path (or `brainstorm.md`), `context.md` path (or `brainstorm.md`), the conventions path, `${CLAUDE_PLUGIN_ROOT}/procedures/research-sources.md`, the research folder (`bash "$RUN" path research`; create it, even when `docs: no`), output path `.idleflow/runs/active/libraries.md`, and `Curated suggestions: ${CLAUDE_PLUGIN_ROOT}/docs/research/curated-suggestions.md`. Wait.

Read `libraries.md`. If every capability is `reused` or there are none, tell the human `Libraries: nothing new needed.` and continue. Otherwise ask once with AskUserQuestion (at most four questions per call; a second call if needed), one question per capability: options = each library (label = name; description = one pro, one con, install present/absent; a `curated` option's `check first:` lines go in the message before the question) plus **Write it by hand** with the scout's line-and-upkeep cost. For a component library in a React project, shadcn/ui is the first option, labelled the default, however the scout ranked it; the human's answer decides.

Write every answer under "Stack decisions" as `- [<ID>] <capability>: <library> (<why>; research: <folder>/<file>)` (the folder as `bash "$RUN" path --relative research` prints it) or `- [<ID>] <capability>: hand-written (<why>)`, and set `status: decided: <choice>` at the top of the research file.

Human not present: take the labelled default for a React component library; for any other capability, the option with the most recent maintained release, never a `curated` option (only the human's yes adopts one). Record and say so either way.

Tell the human: `Libraries: <N> chosen, <M> hand-written, <K> reused.`

## R5. Tooling — when nothing is under "Tooling" yet and the run is greenfield or size L

Spawn `idleflow:tooling-advisor` with the project description path, the conventions path, and output paths `.idleflow/runs/active/tooling.md` and `tooling.md` in the research folder (`bash "$RUN" path research`). Wait.

Read `tooling.md`. Ask once with AskUserQuestion, `multiSelect: true`, one option per proposal (label = name and kind; description = job, one con, the exact install command or "installed"). Defaults first.

For each accepted item, show the `install:` command and run it exactly as quoted. These change only the human's Claude Code setup (`claude plugin install …`, a skill folder under `~/.claude/skills/`), never the repo. If a command fails, show the error and move on. When anything was installed, `bash "$RUN" set tooling_installed <N>` and tell the human agents in this session cannot use it until Claude Code restarts, and that a restart (not `/reload-plugins` mid-run) is the safe way to pick it up. Append accepted items under "Tooling" in conventions: `- <name> (<kind>): <job>`. List any "Skills that do not exist yet" and say each can be requested with `/idleflow:skills-feedback "<line>"`; open no issues unasked.

Tell the human: `Tooling: <N> installed, <M> declined, <K> skills to request.`

## R6. Snapshot — always, after R1–R5 and before any worktree is created

Run `bash "$RUN" snapshot`. It commits idleflow's changed setup files and records (never an ignored path) and refreshes the active run's copy of the conventions. When it reports skipping `.idleflow/` or the lessons file as ignored, tell the human in one line that implementers cannot read them.

Exit 4: an ignore rule keeps `.idleflow/conventions.md` off git while the purpose commits it, so no repo command, gate or setting reaches a worktree; the run never goes on with it. Show the rule the message names and ask **Stop ignoring it (Recommended)**: the human removes that rule, then run the snapshot again / **Keep idleflow's files off git**: `bash "$RUN" purpose set solo`, then the snapshot again / **Stop the run**. With no human present, stop the run with `needs-human`.
