# Repo setup procedure

Shared by `commands/feature.md` and `commands/init.md`. Each section states when it applies; the caller runs the ones that apply, in order R1 → R6, then returns to its own steps. `RUN` is `"${CLAUDE_PLUGIN_ROOT}/scripts/run.sh"` (always quoted; the path may contain spaces). Agent names are the ones the plugin exposes: `idleflow:<name>`.

Record paths, throughout: where this file names `progress.md`, `index.md`, the vocabulary file, `docs/sessions/` or the lessons file, use the path `bash "$RUN" path progress|index|vocabulary|sessions|lessons` prints; a repo can keep its records elsewhere (conventions "Records").

Every answer a section takes for a human who is not present, a default included, is recorded as `procedures/talking.md` **Deciding for a human who is not there** says, besides being said.

Pushback applies throughout: when the human's answer conflicts with something you can cite, say so once before acting, with the evidence and a better option with its cost; then do what they decide and record the decision and its reason. Nothing without evidence.

## R1. Readability mode, ignore file, commit subjects and records — when `.idleflow/conventions.md` is missing, or its `mode:`, `ignore_in:`, `commit_format:`, `history_in:` or `run_records:` is `unset` or absent, or `commit_format:` is the retired `idleflow`

Ensure `.idleflow/conventions.md` exists (copy `templates/conventions.md` if not; if it has no `ignore_in:` line, add the template's "Ignore rules" section; if it has no `history_in:` or `run_records:` line, add it under "Records" as `unset`). Ask the unanswered questions in one AskUserQuestion call, and the two records questions in a second when more than four are unanswered.

**Readability mode.** When the repo already has code (`bash "$RUN" loc` is above 0), offer this first:

- **Match this repo (Recommended)** — write code the way the surrounding code is already written: implementers copy the naming, comment style and density, guard shape, call style and test structure of the files next to the change. Pros: changes read like the rest of the codebase. Cons: carries the repo's habits forward, the bad ones too. Show the style being chosen in the option's `preview`: 8–15 lines quoted exactly from one representative source file (the largest non-test, non-generated file in `git ls-files` of the main language), its `path:line` on the first line.

Then these three in this order; on a repo with no code yet Balanced is first and marked Recommended:

- **Balanced** — an idiom only when it reads as one plain sentence; otherwise explicit. Pros: short where short is clear, explicit where it is not. Cons: the line is a judgement call, so the reviewer will sometimes disagree with the implementer.
- **Explicit** — loops, named intermediate values, one step per line; no comprehensions, chaining or one-liners. Pros: anyone can follow it, easy to step through in a debugger. Cons: more lines per feature; experienced readers will find it long.
- **Idiomatic** — the language's native idioms wherever they fit (comprehensions, built-ins, chaining). Pros: shorter, what fluent readers expect. Cons: denser; a nested idiom hides what happens, and newcomers slow down.

Write the answer into the `mode:` line (`repo`, `balanced`, `explicit` or `idiomatic`). If the human is not present, write `repo` when the repo has code and `balanced` otherwise, record it as `procedures/talking.md` **Deciding for a human who is not there** says, and say so. `/idleflow:style` changes it later.

**Ignore file.** Where idleflow writes its own ignore rules (`.idleflow/runs/`, a local `docs/`):

- **Local only: .git/info/exclude (Recommended)** — the rules live in this clone; nothing about idleflow appears in the committed `.gitignore`. Cons: another clone starts without them, and its first run adds them there.
- **Shared: .gitignore** — the rules are committed and apply to every clone. Cons: everyone who reads the repo sees idleflow's paths.

Write `exclude` or `gitignore` into the `ignore_in:` line, then run `bash "$RUN" ignore .idleflow/runs/` so the entry is in the chosen file (`run.sh new` put it in `.git/info/exclude` before the question was asked; that copy is harmless). An entry already in a committed `.gitignore` stays until the human removes it. If the human is not present, write `exclude` and say so.

**Commit subjects.** How the subjects of the commits a run writes read in `git log` and the pull request. Mark Recommended the one `bash "$RUN" commit-style` prints, and put the evidence from `bash "$RUN" detect`'s `suggest commit_format:` line in its description when there is one:

- **Conventional Commits** — a type and what changed (`feat: ...`, `fix: ...`), at most 72 characters; merges read `chore: merge <task title>`. Pros: what most tools and CI subject checks expect. Cons: the type prefix reads oddly in a repo that writes plain sentences.
- **Plain sentences** — what changed, capitalised, no prefix; merges read `Merge <task title>`. Pros: matches a history written as sentences. Cons: nothing a changelog or CI check can parse.

Either way the task and run ids go in the commit body (`Task:`, `Run:`), never the subject. Write `conventional` or `plain` into the `commit_format:` line (replacing a retired `idleflow`). If the human is not present, write what `commit-style` printed and say so.

**Work history.** Where the record of every run and task (`.idleflow/idleflow-work-history.md`) is kept, so what a run or task id did can be looked up after its worktree, branch and run folder are gone:

- **On this machine only (Recommended)** — kept in this clone, listed in `.git/info/exclude`. Pros: nothing about idleflow reaches the repo. Cons: teammates and other clones do not see it.
- **In the repo** — committed when each run finishes or is parked. Pros: every clone and teammate can look up past work. Cons: the repo carries idleflow's record of each run.

Write `local` or `repo` into the `history_in:` line. If the human is not present, write `local` and say so.

**Finished runs.** What happens to a finished run's folder (its plan, reviews, gate results, decisions and reports):

- **Keep it as the run's archive (Recommended)** — it stays under `.idleflow/runs/`, and the work history names it with the commit the run ran up to. Pros: everything a run decided can be read again. Cons: the folders add up on disk.
- **Remove it** — deleted when the next run starts after the session that ran it was handed off (`/idleflow:endsession` reads each run's findings first); the work history's lines stay, and git keeps the code. A run that stopped before it finished is kept, so it can be resumed. Pros: nothing piles up. Cons: a run's plan and reviews cannot be read again, and the retro loses the earlier runs it compares against, so it stops suggesting settings changes and lessons that need the same signal in two runs.

Write `keep` or `remove` into the `run_records:` line. If the human is not present, write `keep` and say so.

## R2. Project docs

When `docs:` in `.idleflow/conventions.md` is `unset`: set it to `yes` when the run is greenfield, or when `prd.md` or `progress.md` exists at the repo root, or when `CLAUDE.md` contains `<!-- idleflow start -->`; otherwise set `docs: no`. When `docs: no`, skip the rest of R2.

When `docs: yes` (a caller may name only some of these sub-steps; step 5 runs whenever its condition holds):

1. Copy `templates/prd.md` to `prd.md`, `templates/progress.md` to the progress file, `templates/index.md` to the index file and `templates/vocabulary.md` to the vocabulary file (`bash "$RUN" path progress|index|vocabulary`), each only when its target does not exist. Create `docs/research/` and the sessions folder (`bash "$RUN" path sessions`); copy `templates/session.md` to `TEMPLATE.md` in it if missing.
2. `CLAUDE.md`: write it as `procedures/claude-md.md` **Write** steps 1 to 3 say: if absent, copy `templates/CLAUDE.md`; if present without the `<!-- idleflow start -->` marker, append the template's block. Never overwrite a human's content. The block names no record path: the skills it points to read them with `bash "$RUN" path`, so a repo that keeps its records elsewhere needs no change to it. Its "Commands" section is a generated block that `run.sh docs` fills from the repo; only a `CLAUDE.md` with hand-written Install/Test/Run lines (an older template) gets them filled from `context.md` §5 when known; leave `co_author_claude:` and `releases:` as they are unless R2 is running from `/idleflow:init`, which fills them.
3. If `docs_in_git:` is `unset`, ask once: **Keep docs/ in the repo (Recommended)** — research, market research and session notes are shared with everyone who clones; cons: more files in review. **Keep docs/ local** — notes stay on this machine; cons: the next human starts without the research or the session history. Write the answer. On `no`, run `bash "$RUN" ignore docs/` (it writes to the file `ignore_in:` names). If the human is not present, choose `yes` and say so.
4. If `lessons_in:` is `unset` and `docs_in_git: yes`, ask once: **.idleflow/lessons.md (Recommended)** — next to the conventions every agent already reads; cons: a dot-folder people rarely open. **docs/lessons.md** — next to the research and session notes the team reads; cons: one more file in `docs/`. Write `idleflow` or `docs`. On `docs`, move an existing file with `git mv .idleflow/lessons.md docs/lessons.md`. With `docs_in_git: no`, write `idleflow` without asking: lessons are shared, and a local `docs/` would hide them. If the human is not present, write `idleflow`.
5. **Milestones still in `prd.md`** (projects set up before milestones moved; `bash "$RUN" doctor` reports `warn milestones`): `prd.md` keeps the product, `progress.md` keeps the delivery plan. Propose the move: a `## Milestones` section in `progress.md` above the log (add `## Log` above `<!-- progress start -->` if it is missing), one `### M<n>: <title> — <what works at the end of it>` per milestone from `prd.md`, and under each a `- [ ]` box for every "Must do" item it delivers, judged from the milestone's text. Tick a box (`- [x] … (<run id or sha>)`) only when a `progress.md` entry or the code shows it landed, citing it. An item that fits no milestone goes under the last one and is named to the human. Remove the "Milestones" section, and any checkbox or milestone tag, from `prd.md`; leave every capability and its "done when". Show the diff and ask **Commit it** / **Change something** (free text, apply, show again) / **Not now**. On commit: `docs: move milestones from prd.md to progress.md`, these two files only. Nothing else in a run waits on this; "Not now" leaves both files as they are and the doctor keeps reporting it.

Who writes these later: the planner fills `prd.md` while it is still this template copy, and after that only lines the human approves; the retro writes the session note and updates `progress.md` and `index.md` after every run; the doc-keeper grounds all of them before every run. The vocabulary file is the human's: the doc-keeper and the retro leave it as it is, and a run only checks the docs it changes against it. No task may own any of these files.

## R3. Stack conventions — when nothing is under "Stack decisions" yet, on a greenfield run or when the classifier reports `new_dependency: true`

1. `LOC=$(bash "$RUN" loc)`. Spawn `idleflow:stack-advisor` in mode `scan` with: repo root, `greenfield`, the conventions path, `LARGE_REPO_LOC` from `bash "$RUN" conf`, `LOC`, the project description path (`context.md`, or `brainstorm.md` from init) and `Curated suggestions: ${CLAUDE_PLUGIN_ROOT}/docs/research/curated-suggestions.md`. It writes `.idleflow/runs/active/stack-scan.md` and replies with a JSON line. If `gaps` is 0, tell the human `Stack: already current.` and continue to R4.
2. Split the scan reply's `research_units` into chunks of at most 5, in order. With one chunk, spawn `idleflow:stack-researcher` with the chunk, the scan path, `${CLAUDE_PLUGIN_ROOT}/procedures/research-sources.md`, `Curated suggestions: ${CLAUDE_PLUGIN_ROOT}/docs/research/curated-suggestions.md` and output path `.idleflow/runs/active/stack-research.md`, and wait. With more than one, spawn it once per chunk with that chunk, the scan path, the same sources and curated files and output path `.idleflow/runs/active/stack-research-<n>.md` (`<n>` counts from 1), wait for each, then `cat` them in order into `.idleflow/runs/active/stack-research.md` before step 3. It checks several internet sources per unit and cites every claim. Add up the units and unverified counts of the replies and tell the human `Stack research: <N> units, <K> unverified`.
3. Spawn `idleflow:stack-advisor` in mode `propose` with the scan, research and conventions paths and `Curated suggestions: ${CLAUDE_PLUGIN_ROOT}/docs/research/curated-suggestions.md`. It writes `.idleflow/runs/active/stack.md`.
4. Read `stack.md`. Ask once with AskUserQuestion, `multiSelect: true`, one option per proposal: label = title, description = `proposal` + one pro + one con + `needs_install`, and for a `curated: yes` proposal its `check first:` lines in the message before the question. Defaults first. If the human is not present, take the defaults and say so; a curated proposal is never adopted without the human's yes.
5. Append one line per accepted proposal under "Stack decisions": `- [<ID>] <title>: <proposal>  (why: <one pro>; evidence: <one URL>)`. Declined: `- [<ID>] declined: <title>`. An accepted code map also gets its `code_map`, `code_map_query` and `code_map_status` lines under "Repo fit", taken from the proposal; the human's yes to the proposal is the approval of those two commands, given with `bash "$RUN" approve <key>` once a commit holds them.
6. Copy `stack-research.md` to `docs/research/stack-<YYYY-MM-DD>.md` when `docs: yes`.

On a greenfield run the advisor must include a **Quality tooling** proposal per language (formatter, linter, type checker, test runner, pre-commit hook); its agent file carries the per-language table.

Tell the human: `Stack: <N> accepted, <M> declined.` An accepted proposal that changes the repo becomes a task in the plan; nothing is installed into the repo here.

## R4. Libraries before code — when greenfield, or when the classifier reports `new_dependency: true`

Spawn `idleflow:library-scout` with: the issue path (or `brainstorm.md`), `context.md` path (or `brainstorm.md`), the conventions path, `${CLAUDE_PLUGIN_ROOT}/procedures/research-sources.md`, `docs/research/` (create it; research lives there even when `docs: no`), output path `.idleflow/runs/active/libraries.md`, and `Curated suggestions: ${CLAUDE_PLUGIN_ROOT}/docs/research/curated-suggestions.md`. It names the generic capabilities the change needs, checks what the repo already depends on, researches established libraries across several sources with a URL on every claim, and writes one `docs/research/<capability>.md` per capability. Wait.

Read `libraries.md`. If every capability is `reused` or there are none, tell the human `Libraries: nothing new needed.` and continue. Otherwise ask once with AskUserQuestion (at most four questions per call; a second call if needed), one question per capability: options = each library (label = name; description = one pro, one con, install present/absent; a `curated` option's `check first:` lines go in the message before the question) plus **Write it by hand** with the scout's line-and-upkeep cost. For a component library in a React project, shadcn/ui is the first option, labelled the default, whether or not the scout ranked it first; the human's answer decides, and with no human present that default is taken, recorded as `procedures/talking.md` **Deciding for a human who is not there** says, and said so. Write every answer under "Stack decisions" as `- [<ID>] <capability>: <library> (<why>; research: docs/research/<file>)` or `- [<ID>] <capability>: hand-written (<why>)`, and set `status: decided: <choice>` at the top of the research file. If the human is not present, take the labelled default for a React component library, and for any other capability choose the option with the most recent maintained release, never a `curated` option, which only the human's yes adopts; say so either way.

Tell the human: `Libraries: <N> chosen, <M> hand-written, <K> reused.`

## R5. Tooling — when nothing is under "Tooling" yet and the run is greenfield or size L

Spawn `idleflow:tooling-advisor` with the project description path, the conventions path, and output paths `.idleflow/runs/active/tooling.md` and `docs/research/tooling.md`. It inventories installed plugins and skills, checks the Idle-Sync/skills catalogue against what is installed, and proposes the skills, marketplace plugins and workflows this project will use often, plus the skills that do not exist yet. Wait.

Read `tooling.md`. Ask once with AskUserQuestion, `multiSelect: true`, one option per proposal (label = name and kind; description = job, one con, the exact install command or "installed"). Defaults first.

For each accepted item, show the `install:` command and run it exactly as quoted. These commands change only the human's Claude Code setup (`claude plugin install …`, a skill folder under `~/.claude/skills/`), never the repo; that is why this is allowed while installing into the repo is not. If a command fails, show the error and move on. When anything was installed, `bash "$RUN" set tooling_installed <N>` (the session handoff names the restart) and tell the human that agents in this session cannot use it until Claude Code restarts, and that a restart (not `/reload-plugins` mid-run) is the safe way to pick it up. Append accepted items under "Tooling" in conventions: `- <name> (<kind>): <job>`. List any "Skills that do not exist yet" and say each can be requested with `/idleflow:skills-feedback "<line>"`; do not open issues unasked.

Tell the human: `Tooling: <N> installed, <M> declined, <K> skills to request.`

## R6. Snapshot — always, after R1–R5 and before any worktree is created

`bash "$RUN" snapshot` commits `.idleflow/` (everything in it but `runs/`, which is ignored), `CLAUDE.md`, `prd.md`, `progress.md`, `index.md`, the vocabulary file, `README.md`, `.gitignore`, `.gitattributes` and `docs/` if any changed. Worktrees branch from HEAD, so without this step implementers would not see the conventions they are told to read. Before committing it adds a `merge=union` rule for each tracked record (lessons, progress, suggestions, time log, learning log, `shared_files`) to the file `ignore_in:` picks: `.gitattributes` under `gitignore`, `.git/info/attributes` under `exclude`, so a repo that keeps idleflow out of committed files gets no `.gitattributes` change. It also refreshes the active run's copy of the conventions (`shared_files` in `ownership.json`, the repo commands in `run.json`) while no task exists, so what setup decided applies to this run. A path the repo ignores (`.gitignore` or `.git/info/exclude`) is skipped with one stderr line and never committed: a `docs/` the human chose to keep local in R2 stays local, no exceptions. If the skipped path is `.idleflow/` or the lessons file (someone ignored them), tell the human in one line, because the implementers then cannot read them.
