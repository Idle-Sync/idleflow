# idleflow

A Claude Code plugin for the whole life of a project, from an empty folder to a launch: it starts the project, builds each change through a bounded pipeline of planning, debate, parallel worktrees and review, designs and checks what end users see, hunts the bugs that only show over time, keeps the docs and records true to the code, and keeps what agents read small.

| Stage | Commands |
|---|---|
| Start | `/idleflow:init` (empty folder: brainstorm, market and stack research, PRD), `/idleflow:setup` (a project with code) |
| Build | `/idleflow:feature`, `/idleflow:fix` (the pipeline below), `/idleflow:quick` (preview, spike or a light build) |
| Design and UX | `/idleflow:design`, `/idleflow:ux`, `/idleflow:unslopify`, `/idleflow:ux-craft` |
| Quality | `/idleflow:lifecycle` (bugs over time), `/idleflow:api-docs`, `/idleflow:reuse`, `/idleflow:vocab` |
| Ship | `/idleflow:release`, `/idleflow:launch-video`, `/idleflow:blueprint` |
| Keep it healthy | `/idleflow:doctor`, `/idleflow:progress`, `/idleflow:endsession`, `/idleflow:rollover`, `/idleflow:session-start`, `/idleflow:trim`, `/idleflow:customize`, `/idleflow:style`, `/idleflow:lessons` |
| Report back | `/idleflow:plugin-feedback`, `/idleflow:skills-feedback` |

Which design or UX entry point to use:

| You want | Use |
|---|---|
| One new screen designed and seen before it is built | `/idleflow:design-quick`; inside a feature run, the designer does this |
| A built screen critiqued, polished, or changed live | `/idleflow:design critique`, `polish`, `type`, `colour`, `motion` or `live` |
| Where end users get stuck in the running app | `/idleflow:ux` (every journey, fixes through a run), `/idleflow:ux-quick` (one page or journey) |
| What makes a UI read as AI-generated | `/idleflow:unslopify` (the whole project, fixed at the level you pick), `/idleflow:unslopify-quick` (one pass, any folder or site) |
| The numbers, states and code for one practice | `/idleflow:ux-craft` |

### The pipeline: `/idleflow:feature` and `/idleflow:fix`

```
issue ─► explore (standard) ─► classify size, risk, new dependency (fast) ─► plan (planner)
      ─► debate, size L or high risk: red team ⇄ cost critic, 2 rounds (frontier ×2) ─► plan revised (planner)
      ─► the plan explained in plain English; the human says build it, change it or stop (plan_review)
      ─► build: ≤4 implementers, one git worktree each, file ownership enforced by hook and at merge (standard / frontier)
      ─► diff gate: >1500 hand-written lines ⇒ auditor decides split / accept / reject (standard)
      ─► review per task: correctness (frontier), and conformance (standard) at size M and L or under care: strict
      ─► merge in plan order, run suite ─► retro writes a lesson per mistake (fast)
```

That is the whole pipeline, which `care: normal` and `strict` run. Under the default `care: mvp`, low-risk work of size S or M with no new dependency goes the light way after the classifier: `/idleflow:quick` on one branch, with tests for each feature's main flows and a required correctness review, plus the design review for a screen (`procedures/modes.md`).

For an empty folder, `/idleflow:init` runs the first session instead: a four-round brainstorm, a **market-research** agent (competitors, what their end users complain about, table stakes, a viability verdict, every claim with a URL) into `idleflow-docs/market-research.md`, the repo's rules (readability mode, whether Claude is co-authored on commits, tagged GitHub releases or not, docs in git or not), stack and library research, a PRD written by the planner and approved by the human, the project docs, the first commit and optionally the GitHub repo. It hands off to `/idleflow:feature "Milestone 1"`. For a project that already has code, `/idleflow:setup` does the onboarding part: it asks first what idleflow is for here (just me on a repo others own, the whole team, my own project, or a few fixes for now), and the answer decides how much of the rest it asks and what reaches the repo; it maps the code, asks the repo's rules once, records the stack the project already uses rather than proposing a new one, offers tooling, and commits the setup for the team. `/idleflow:doctor` checks a repo's setup and whether a newer idleflow is out at any time.

Around the pipeline, five things that keep a repo honest:

- **Not a yes machine.** When a request or an answer conflicts with the code, the tests, a research file or a source an agent can cite, it says so once, with the evidence and a better option, then does what the human decides and records why. Pushback without evidence is left out; agreement without checking is rejected in review.

- **Code style is a contract, not advice.** `.idleflow/conventions.md` (committed) holds the KISS rules — simplest correct thing, plain names a newcomer can read, one idea per function, failures handled where they happen — and a **readability mode** (`repo` / `balanced` / `explicit` / `idiomatic`) that decides whether a list comprehension or a loop is the right shape. On a repo that already has code, `repo` is offered first with a snippet from the repo itself: implementers copy the style of the files next to the change. The first run asks once, with pros and cons; `/idleflow:style` changes it later. Implementers write to it and the conformance reviewer rejects on it.
- **Research before code.** On greenfield runs and changes that add a dependency, a **stack advisor** scans the repo and the machine (pyproject vs requirements.txt, venv, Docker present, lockfiles, linters, CI), a **researcher** checks several internet sources per candidate with a URL on every claim, and the human accepts or declines each proposal. A **library scout** does the same for the capabilities the change needs (canvas animation → p5.js / three.js, not hand-rolled canvas code), writing `idleflow-docs/research/<capability>.md`. Repos at or above `LARGE_REPO_LOC` hand-written code lines get a proposal for a code map (Graphify, Serena MCP, Sourcegraph, ctags).
- **No meta commentary, ever.** The generated `AGENTS.md` and `.idleflow/conventions.md` ban process narration ("the user asked", "as requested", "I'll now") from every doc, commit, PR, comment and note in the repo, and record whether commits carry a `Co-Authored-By: Claude` trailer (`co_author_claude: yes|no`; footers never). The conformance reviewer rejects on both. <!-- vocab: allow -->
- **The right tooling, not hand-rolled.** A tooling advisor inventories installed plugins and skills, checks the [Idle-Sync/skills](https://github.com/Idle-Sync/skills) catalogue against what is installed, and proposes the skills, marketplace plugins and workflows the project will use often; accepted items are installed, missing ones become `/idleflow:skills-feedback` requests. `/idleflow:plugin-feedback` reports idleflow's own bugs with the run's evidence attached, written to the same blueprint as every other issue ([ISSUES.md](ISSUES.md)).
- **It reports its own gaps.** Any agent that finds the plugin lacks an input, step, tool or config knob it needed appends a `plugin_gap:` line to `.idleflow/runs/active/gaps.md` instead of working around it. At the end of a run the orchestrator lists them and asks once whether to open them as issues on Idle-Sync/idleflow from the human's GitHub account; nothing is filed without that yes. On greenfield runs the stack advisor always proposes quality tooling per language (ruff, mypy or pyright, pytest and pre-commit for Python; biome or eslint plus prettier, strict tsc and vitest for TypeScript; gofmt and golangci-lint for Go; rustfmt and clippy for Rust, and so on), grounded by the researcher like every other proposal.
- **No doc goes stale.** With project docs on (automatic for greenfield), the repo gets, in `idleflow-docs/`, `prd.md` (the product), `progress.md` (milestones as checkboxes the retro ticks, plus the log), `index.md`, `vocabulary.md` (one term per concept, which every run checks the docs it changes against) and `sessions/`, plus a block of rules in `AGENTS.md`, which every coding tool reads and `CLAUDE.md` imports. Every project also keeps `system/architecture.md` (its parts, boundaries, stack and who owns which data; changed only by the human's decision), `system/design/` (a file per subsystem, so tasks on different ones run in parallel: its flows, contracts and data model, updated by the run that changes it and checked against the schema) and `system/decisions.md` (each lasting decision, which a plan never goes against without asking; every other decision is a line in `.idleflow/decisions.md`). Under `care: normal` or `strict` it also proposes, when the code calls for them, end-user journeys, a threat model, a runbook with incidents, and end-user help. A **doc-keeper** runs before every run, checks each claim in those docs against the code, fixes what is stale and commits. The retro writes a session note and updates progress and index after every run. The generated block holds only rules and commands, as Anthropic's guidance for it says: plain Claude Code sessions start with `/idleflow:session-start` (the same reading, changing nothing), reuse before building with `/idleflow:reuse`, propose releases with `/idleflow:release`, and a hook refuses a commit, tag, release or pull request that credits an assistant under `co_author_claude: no`. Setup and init draft the whole file to that guidance and offer Claude Code's `/init` as a second opinion; the doctor audits every `AGENTS.md` and `CLAUDE.md` and, on a yes, moves procedures to skills, rules for one area to `.claude/rules/`, rules with no exception to hooks and lessons to the lessons file (`procedures/claude-md.md`); and `/idleflow:endsession` closes a working session with a note whose "Next" lists, in order, what the next session does first: push, CI, release, restarts, open deviations.

## Frontend design, built in

For work an end user sees (the classifier reports `ui: true`, or `STEP_DESIGN=on`), the run designs before it plans:

- **`idleflow:designer`** reads idleflow's own design handbook (`procedures/design.md`) and reference data
  (`procedures/design-data.md`: type pairings, scales, colour recipes, contrast formula, motion values,
  checklists by screen type) and the design knowledge base (`docs/research/design-knowledge.md`: each
  principle with sourced examples and when it does not apply). The human first answers a short brief
  (`procedures/design-brief.md`), kept in the design system. It writes or extends the repo's lasting design system (`idleflow-docs/design-system.md`,
  or `.idleflow/design-system.md` without docs), in the sections of `templates/design-system.md`: a direction,
  tokens with measured contrast for light and dark, components, the looks the project avoids. Only a project
  with screens people see, a frontend or a game, keeps one: `/idleflow:init` has the human pick its direction,
  `/idleflow:setup` records it from the UI the code already has (`idleflow-run.sh ui` says whether there is one) and
  offers a streamlined version of the same design to keep or take, and
  the doctor reports a UI repo without it. For this run it writes `design.md`: a spec per screen with layout, hierarchy, every state,
  motion and accessibility, plus the issue's requirements that no screen shows (an API payload, CLI output),
  which the plan gives to the tasks that build those surfaces. Token work becomes the plan's first task.
- **Directions to choose from.** On a greenfield run, or in a repo with no design system yet, the designer first
  writes three distinct directions, each with its tokens and one self-contained HTML page showing the palette,
  the type pairing and one screen. The human picks one, or rejects them all and says why, and the design system
  is written from the pick. `STEP_DESIGN_OPTIONS` turns this on or off whenever the design step runs.
- **Libraries** it would use (an animation library such as GSAP, a component set such as shadcn/ui) go to the
  library step for research and the human's yes; it never installs anything.
- **`idleflow:review-design`** reviews every `ui` task against the spec and tokens, checks accessibility and the
  patterns of a generic look from the researched catalogue `/idleflow:unslopify` uses
  (`procedures/slop.md`), and, when a browser tool is available and the repo has an approved `preview:`
  command, renders the changed screens at 390 and 1440 px and reviews the images. For an app that runs
  only from the main checkout (`preview_in: main`), it checks the merged screens, and each
  `verify: browser after merge` criterion, once after the last merge (`idleflow-run.sh preview main`).
- **`idleflow:review-api`** reviews every `api` task (an HTTP, GraphQL or RPC operation, a library's public
  symbol, a CLI used from scripts, or an event or webhook payload) for the developers who call it, against the API's own
  conventions first and the principles the published guides agree on (`procedures/api-design.md`); the
  compatibility checks run only when the API already has outside callers.
- **`idleflow:review-security`** reviews every `security` task against the repo's own security controls and
  the practice the published guidance agrees on (`procedures/security-review.md`): each finding traces where
  outside data enters and where it is used, is rated with the OWASP Risk Rating and carries its CWE id, and
  only what the diff introduced counts.
- **`/idleflow:lifecycle`** hunts the bugs that appear only over time (**`idleflow:lifecycle-hunter`**,
  `procedures/lifecycle-hunt.md`): it maps every lifecycle that depends on time or on a sequence of states, plays
  each out over long simulated use with a controlled clock in the project's own tests, checks its rules after
  every step, and probes time and order boundaries, interrupted and repeated steps and failing outside services.
  Each bug comes back as a scenario with a test that fails on it, fixed through `/idleflow:fix` on a yes. A plan that
  changes a lifecycle gives the task a played-out test in its acceptance, and the red team, when the plan is
  debated, checks the plan against the same procedure.
- **`/idleflow:blueprint <part>`** saves a reusable part of a project, a feature or mechanism worth having again,
  as ideas with no code and no stack (**`idleflow:blueprinter`**, `templates/blueprint.md`): its flows, rules,
  states, edge cases, what it keeps, outside services by role, lessons and plain-language test cases.
  `idleflow-run.sh blueprint-check` lists every line with code, a file name or an identifier, and fails until none is left. It is kept in
  `~/.idleflow/blueprints/` for any project, and in `idleflow-docs/blueprints/` on a yes. `/idleflow:feature <blueprint>`
  builds it in another project, its test cases as the acceptance. The retro and `/idleflow:endsession` suggest
  one when a run or a session built something worth keeping.
- **`/idleflow:refine [area]`** walks a written PRD's edge cases with the human, one topic at a time, before the first
  feature run. **`idleflow:edge-researcher`** researches the product's real-world edge cases across several sources
  with a URL on every claim, grouped by area and ranked by how likely they are to hurt end users or the business,
  each marked `[planned]` when the PRD covers it or `[new]`, into `docs/research/edge-cases.md` (`idleflow-run.sh path research`).
  For each topic the human hears what can and cannot be done, the options and a recommendation, and answers one
  question per decision; a request the research contradicts gets one pushback with the evidence. Each decision becomes
  a "Must do" or "Will not do" item in the PRD with the human's reason, a box under its milestone in the progress file,
  the index counts and the case's mark, committed alone. A side-track the human raises is researched and walked as a
  topic of its own, then the walk returns to the topic it left. The queue and the current topic live in
  `.idleflow/refine.md`, kept local, so a later `/idleflow:refine` resumes there. Under `asking: autopilot` it only
  researches and saves the queue.
- **`/idleflow:launch-video`** prepares the launch of what shipped, from what idleflow recorded (**`idleflow:launch-writer`**,
  `procedures/launch.md`): the human picks the angle and the tone, the app's real screens are captured through the preview,
  and the kit holds a short launch video (rendered by the `brag` skill when installed, else with ffmpeg), a post for each
  channel written to that channel's own rules, an Open Graph image, release notes, landing page copy, a store listing for
  a mobile app and a launch plan. Every claim is traced to the progress file or a finished run and every outside asset to
  its licence (`idleflow-run.sh launch-check`); nothing is posted or published, the human does that.
- **`/idleflow:unslopify`** audits any project's UI for what makes it read as AI-generated, against a cited
  catalogue (`procedures/slop.md`; the research is `docs/research/ui-slop.md`). `scripts/slop-scan.sh` finds the
  patterns in the source (a plain folder's files too, with no git), `scripts/slop-page.js` measures them in the
  rendered page, `scripts/slop-frames.sh` turns a video into frames at each scene so rendered media (videos, HTML
  compositions, images, slides) is audited like pages, each finding with its scene and time, and the
  **`idleflow:slop-auditor`** judges the rest from screenshots. The audit runs in any folder or on a site's
  address, with no git and no setup, its files kept outside the target; only a fix needs a git repository. A
  pattern the project's design system or a recorded waiver chose is reported as chosen and never fixed; pages are
  scored on how many patterns occur together, not on any single one, and a palette is only a note. The verdict on
  each page, made by people, mixed or generated, is a judgement of craft (choices that follow from the page's own
  subject) calibrated against researched human-made sites (`docs/research/human-made.md`), never of taste. The
  human picks report, polish, restyle or redesign; the fix runs as an idleflow run with the project's own tokens,
  and the fixed pages are checked again so one generic look is not traded for another.
- **`idleflow:review-ux`** uses the app the way its end users would, journey by journey, at phone and desktop
  widths, asking at each step whether an end user would know what to do, find it, connect it with their goal and
  see that it worked (`procedures/ux-review.md`). Each place an end user gets stuck, confused or misled is a
  finding with a screenshot, the step, the cause and the smallest change that removes it. It runs after the
  design reviewer on `ui` tasks when the repo has an approved preview (`STEP_UX`), after the merge when the app
  runs only from the main checkout, and on its own as `/idleflow:ux`, which can fix the findings through a run
  and walk the journeys again.
- **`/idleflow:design`** runs design passes on built screens without starting a feature: `critique` reviews
  named screens against the handbook, the design system and the UX craft practices and fixes nothing;
  `polish` proposes a final craft pass (spacing rhythm, alignment, type details, every state), and `type`,
  `colour` and `motion` do the same for one concern. Each proposal is shown as a page of current against
  proposed, then kept as an artifact or applied through a run. `live` changes one screen in a scratch copy,
  shows it rendered and repeats on the human's words until they stop; nothing in the project changes until
  they apply it. Every finding names its UX craft practice and knowledge base section. On a `ui` run the
  polish pass is offered after the merged design check, and what it would change is reported as findings
  after merge.
- **`/idleflow:api-docs`** writes a project's API and service reference from its code in one step
  (**`idleflow:api-docs`**): every element callers use, its inputs, outputs, errors and authentication, and an
  example run against the service where one is served, in the repo's own docs format. A source list beside each
  docs file records the files each element depends on; `idleflow-run.sh api-docs check` lists the elements whose source changed since their docs were
  written, every run checks a task's changes with it before review, and `/idleflow:api-docs check` reports
  drift at any time.

## What it adds over plain Claude Code

| Plain Claude Code | With idleflow |
|---|---|
| One session plans, codes and checks its own work | The standard tier explores, the planner tier plans, two frontier-tier critics attack large or risky plans, implementers build, a correctness reviewer gates each task, joined by a conformance reviewer at size M and L, and at every size under strict care |
| One working tree; parallel work collides | One git worktree per task; a hook blocks edits outside the files a task owns |
| Worktrees pile up after their branches merge | `/idleflow:doctor` and `/idleflow:endsession` list every worktree of the repo with its state (`idleflow-run.sh wt audit`) and offer to remove the merged, clean ones (`idleflow-run.sh wt clean`), asking apart when removal would delete files git ignores; one with uncommitted changes or commits on no remote branch is named and never removed |
| Size of a change is unchecked | A diff gate sends oversized tasks to an auditor that accepts, splits or rejects |
| Each session starts fresh | Lessons from every run feed the next plan; conventions and settings are committed for the team |
| Status lives in people's heads | Milestones as checkboxes in `progress.md`, `/idleflow:progress`, session handoffs, docs grounded against the code |
| Disk fills up with build output and caches; parallel builds run out of memory | `/idleflow:doctor` and `/idleflow:endsession` report each checkout's size and how much of it git ignores, its largest ignored folders, free disk space, the package and build caches the repo's tools share, and memory per parallel task (`idleflow-run.sh space`). They offer to delete only folders a tool marks as rebuilt (a cache with `CACHEDIR.TAG`, a Python environment, an installed `node_modules`), each with what it frees and what the next build costs, and to lower `MAX_IMPLEMENTERS` when the machine's memory gives each task under 1 GB; nothing is deleted without a yes |
| Prompts, `CLAUDE.md` and records grow until agents read more than they use | `idleflow-run.sh trim measure` weighs what agents read; doctor shows the growth since the last trim; `/idleflow:trim` proposes cuts with evidence, applies the ones picked and checks that the names they use still resolve and the repo's checks pass |
| Settings differ from human to human | `/idleflow:customize` per repo, shared through git; `/idleflow:doctor` checks setup and updates |
| A message typed in a hurry gets misread | With `PROMPT_CLEANUP=on`, the fast tier restates each message you type as a clear prompt, sent beside your own words, which stay the request; commands, short replies and text a program sends are left alone (Claude Code and Codex; Grok Build and Antigravity hooks cannot add it) |
| Every request runs at one model and effort | With `ROUTING=on`, each agent and each of your messages runs at the model and effort its kind of work and its risk need, from a committed map that learns from the project's own evidence (Claude Code 2.1.332 or later for your messages) |

## Decisions baked in (and where to change them)

| Decision | Value | Where |
|---|---|---|
| Purpose | asked first by setup, and by the first `/idleflow:fix` or `/idleflow:feature` in a repo with no setup (**Just this fix** or **Set idleflow up here**): `solo` (incognito mode: one human on a repo others own; nothing of idleflow's committed, no commit names idleflow, a run or a task, records local, its rules for coding agents in `CLAUDE.local.md`, and the doctor fails while a commit on no remote breaks that), `team` (conventions, lessons and records committed), `own` (the full setup, project docs on) or `oneoff` (no setup; each run takes the repo's own rules, commits only the change and its tests on a branch, and goes the light way or the full pipeline by size); `solo` and `oneoff` keep `.idleflow/` in the clone's exclude file | `.idleflow/purpose`, `idleflow-run.sh purpose`, `/idleflow:setup` |
| Plan context | The standard tier explores, the planner tier plans from `context.md` | `agents/explorer.md`, `agents/planner.md` |
| Model tiers | idleflow asks for a tier (`fast`, `standard`, `frontier`, `planner`), never a model; each harness resolves it when idleflow runs, through its own alias for its newest model, the newest model its provider lists that matches a pattern, or the session's model, with a fixed id only as a last fallback; the older names haiku, sonnet, opus and fable still mean their tiers | `config/models.conf`, `.idleflow/models.conf`, `idleflow-run.sh models` |
| Routing | Off; when on, each kind of work runs at its route, raised for risky work, moved one step at a time by evidence, pinned kinds never | `ROUTING` and `ROUTE_*` in `config/idleflow.conf`, the map in `config/routing.conf` or `.idleflow/routing.conf`, each run's evidence and every move in `.idleflow/routing-log.md` |
| Debate | asymmetric roles, hard cap 2 rounds; the human picks which cuts and contested points to accept, the planner adjudicates the rest | `agents/red-team.md`, `agents/cost-critic.md`, `DEBATE_ROUNDS` |
| Plan review | once the plan is locked, before any worktree, the human reads the planner's plain-English brief: what will change, what is not being done, what was decided for them, risks, size and time, and what happens next. `ask` offers Build it, Change something (up to two revisions, the brief shown again after each) or Stop; `auto` shows it and builds, as every run with no human present or under `autopilot` does; under `pair` it is the plan's checkpoint | `plan_review:` in conventions, "Brief for the human" in `templates/plan.md`, step 4 of `commands/feature.md` |
| Scope | A run's tasks, estimated lines and minutes are frozen when its plan is agreed, a milestone's boxes when they are agreed; every later change is recorded in the work history with who asked and what it added. Past 25% growth in minutes or tasks, or 3 changes, `flag` shows the evidence and asks: accept, move the new parts to a later run, or cut back (cut back and split off with no human present); `quiet` only reports it; past runs' growth widens the planner's estimates | `scope_warning:` in conventions, `SCOPE_GROWTH_PCT`, `SCOPE_CHANGES`, `idleflow-run.sh scope`, step 3 of `commands/feature.md` (`procedures/feature-3-plan.md`) |
| Sizing | The fast tier reports size, risk and new dependency; size sets implementers and reviewers, risk (or size L) the debate, a new dependency the stack and library research; an S overrun adds the conformance reviewer | `agents/classifier.md`, `SIZE_*` in conf |
| Fan-out | ≤4 implementers, partitioned by file globs, standard tier by default / frontier when the plan says | `MAX_IMPLEMENTERS`, `model:` per task in plan |
| Diff gate | 1500 code lines per task (+300 slack); `.md`, `.txt`, lockfiles, generated excluded | `DIFF_LIMIT`, `DIFF_SLACK`, `DIFF_EXCLUDE` |
| Retry | one per task, on the frontier tier, then stop and ask; a reject whose findings need only a reworded message, a report fix or a small edit takes a cheaper round instead (up to two per task), and a widened ownership map is never a retry | `MAX_RETRIES`, steps 5 and 7 of `commands/feature.md` (`procedures/feature-5-build.md`, `procedures/feature-7-review.md`) |
| Findings on approved tasks | counted in `review_findings`, and listed in the run's final message so the human can fix them or file a follow-up | reviewers, `idleflow-run.sh findings` |
| Tests | `tests_first: true` forced wherever entry points have no tests | planner §3, conformance reviewer §4 |
| Mutation sweep | implementers break their own change on purpose; a fault no test catches needs a test or a reason | `STEP_MUTATION`, plan `mutation:`, `procedures/implementer-mutation.md`, correctness reviewer |
| UX craft | `/idleflow:ux-craft`: working patterns for feedback, destructive actions, forms, navigation, motion, the laws of UX and Gestalt, each with numbers, states and a shadcn/ui example, plus named visual styles with their tokens, chosen through the brief and never by default; specs name the practices, implementers build from them, reviewers check their states | `skills/ux-craft/`, `procedures/design.md` §10 |
| Design | designer before planning and a design reviewer on `ui` tasks; a lasting design system per repo; a brief before any direction; visuals shown as artifacts | `STEP_DESIGN`, `STEP_DESIGN_OPTIONS`, `agents/designer.md`, `agents/review-design.md`, `procedures/design.md` |
| API review | an API reviewer on `api` tasks: the API's own conventions first, compatibility only once it has callers | plan `api:`, `agents/review-api.md`, `procedures/api-design.md` |
| Security review | a security reviewer on `security` tasks: the repo's own controls first, a traced source and use for every finding, OWASP risk rating with CWE ids | plan `security:`, `agents/review-security.md`, `procedures/security-review.md` |
| AI-looking UI | `/idleflow:unslopify`: a cited catalogue, static and rendered checks, chosen looks kept, pages scored on combinations of patterns, fixes at the level the human picks and checked again | `procedures/slop.md`, `agents/slop-auditor.md`, `scripts/slop-scan.sh`, `scripts/slop-page.js` |
| UX review | a reviewer walks the app's journeys as an end user on `ui` tasks with a preview, and on its own; each place an end user gets stuck is a finding with its screenshot | `STEP_UX`, `agents/review-ux.md`, `procedures/ux-review.md`, `commands/ux.md` |
| Design passes | `/idleflow:design`: critique, polish, type, colour, motion and live passes on built screens outside a run, shown current against proposed and kept or applied through a run; a polish pass after the merged design check on `ui` runs, on a yes | `commands/design.md`, `agents/review-design.md`, `procedures/design.md`, step 8 of `commands/feature.md` (`procedures/feature-8-ui-after-merge.md`) |
| API docs | written from the code by one step, each element's source recorded; a task that changes a source updates its docs before review | `api_docs:` in conventions, `agents/api-docs.md`, `commands/api-docs.md`, `idleflow-run.sh api-docs` |
| Launch kit | `/idleflow:launch-video`: a launch video on the app's real screens, a post per channel, an Open Graph image, release notes, landing copy, a launch plan; every claim traced to what shipped, every outside asset licensed, nothing published | `commands/launch-video.md`, `agents/launch-writer.md`, `procedures/launch.md`, `idleflow-run.sh launch-check` |
| Blueprints | a reusable part saved as ideas with no code, in `~/.idleflow/blueprints/` and the repo on a yes; built from as an issue; suggested by the retro when worth keeping | `agents/blueprinter.md`, `commands/blueprint.md`, `templates/blueprint.md`, `idleflow-run.sh blueprint-check` |
| Placeholders | code that cannot do its job yet fails loudly; a plausible default is a blocking finding | implementer, correctness reviewer |
| Checkable findings | each review finding says whether a deterministic check would have caught it; repeats become a lesson | reviewers, `agents/retro.md` |
| Known base failures | a failure already on the commit a task started from is shown there with `idleflow-run.sh exec --base`, never argued; the gate's baseline and every task's proven ones go into the run's `known-failures.md`, which later implementers and the correctness reviewer get, with or without a gate | step 5 of `commands/feature.md` (`procedures/feature-5-build.md`), `agents/implementer.md` |
| Unverified checks | a check that cannot decide for a cause outside the task is listed, never passed and never retried; an environment cause asks the human, a CI job still owed goes into the run's reports | `agents/review-correct.md`, `agents/review-design.md`, plan `verify: ci <job name>`, `commands/feature.md` §5 and §7 (`procedures/feature-5-build.md`, `procedures/feature-7-review.md`) |
| CI evidence | a task that needs what only a CI job shows (`blocked_until: ci <job>`) waits for it; a `verify: ci <job>` criterion is shown failing on the task's test alone (`ci_red:`) and passing on its head, and the reviewers get both logs. Once the human agrees, the run pushes the commit to a branch of its own (`idleflow/<run id>/ci`, or `ci-check-<hash>` in incognito mode), never the default branch, reads the job with `gh`, and deletes the branch at `finish` | `CI_EVIDENCE_MINUTES`, `CI_EVIDENCE_TRIES`, `idleflow-run.sh ci`, steps 5 and 6 of `commands/feature.md` (`procedures/feature-5-ci.md`) |
| Context use | measured, never guessed: a hook in this repo only (never other projects) logs each session's share of its model's context window from its transcript at every prompt and turn end, and from `warn` on tells the session to hand off with `/idleflow:rollover`, which waits for everything the session started, writes the handoff and restarts it in its tmux pane or `systemd --user` unit (with neither, it names the command that starts fresh); a run checks it before each group; installed into the repo's local or shared Claude Code settings as the human chose at setup | `config/context.conf`, `.idleflow/context.conf`, `context_hook` in conventions, `idleflow-run.sh context`, `/idleflow:context-check` |
| Lessons | per repo, `.idleflow/lessons.md` or `docs/lessons.md` (`lessons_in:`), one per mistake a run shows, each line scoped to the paths or areas it applies to; agents look up what applies to their files (`idleflow-run.sh lessons`), so the file has no length cap; `/idleflow:lessons` finds, adds without near-duplicates and backfills scopes, and the doctor reports unscoped lines, paths that no longer exist and an index of scopes out of step (`idleflow-run.sh lessons --index` rewrites it) | `agents/retro.md`, `skills/lessons/`, `idleflow-run.sh lessons` |
| Work history | every run and the tasks it merged, kept after worktrees, branches and run folders are gone: model, merge commit, files, review verdicts, care mode and the commit a run ran up to, and the work that went wrong: rejected review rounds, tasks left split, blocked, partial or failed, parked runs and findings after merge (`idleflow-run.sh history bad`), each with its task, model and commit; looked up by id; kept on this machine or committed for the team, and a finished run's folder kept as its archive or removed, as the human chose at setup | `.idleflow/idleflow-work-history.md`, `idleflow-run.sh history <id>`, `history_in` and `run_records` in conventions |
| Metrics | `.idleflow/runs/log.jsonl` per run; the time log (estimate against actual lines, minutes and reported tokens per task, with why) feeds the planner's estimates | `scripts/idleflow-run.sh finish`, `time_log`, `agents/retro.md` |
| Priority | quality > tokens > time | retry on the frontier tier; `frontier` allowed per task; critics on the frontier tier |
| Readability mode | asked once per repo; `repo` on existing code and `balanced` on an empty repo when nobody answers | `.idleflow/conventions.md`, `commands/style.md` |
| Ignore rules | idleflow's own paths go to `.git/info/exclude` or `.gitignore`, asked once; exclude until answered | `ignore_in:` in conventions.md, `idleflow-run.sh ignore` |
| Stack / library research | greenfield or a new dependency; ≥3 sources per candidate, URL on every claim | `agents/stack-advisor.md`, `agents/stack-researcher.md`, `agents/library-scout.md` |
| Large repo | ≥ 100 000 hand-written code lines → code-map proposal | `LARGE_REPO_LOC`, `idleflow-run.sh loc` |
| Attribution, releases, meta commentary | asked by `/idleflow:init`, recorded in `AGENTS.md` | `templates/AGENTS.md`, `agents/review-conform.md` §7 |
| Market research | `/idleflow:init` only; verdict viable / viable-if / crowded / weak | `agents/market-researcher.md` |
| Edge cases | `/idleflow:refine` on a written PRD; researched with a URL on every claim, ranked, walked one topic at a time with one question per decision; never decided for the human | `commands/refine.md`, `agents/edge-researcher.md` |
| Tooling | skills from Idle-Sync/skills, marketplace plugins, workflows; installed only when accepted by name | `agents/tooling-advisor.md`, "Tooling" in conventions.md |
| Pushback | once, with evidence, then the human's call stands | `templates/AGENTS.md`, planner, both orchestrators |
| Release | `unreleased`: no compatibility work for end users or callers who do not exist yet, a change replaces the old thing outright; `live` (and unset): every rule that protects them applies; the doctor suggests `live` once a release tag appears | `release:` and `kept_data:` in conventions.md, planner, red team, conformance reviewer, `procedures/api-design.md` |
| Asking | `pair` stops after the plan, each task's gate and review, and the verification for the human to steer; `normal` asks at the big decisions; `autopilot` takes its own recommendation and asks only before a risky or irreversible step, then lists its choices. Every decision made for a human who is not there, in any mode, is one entry tagged `[AUTOMATED DECISIONS TAKEN BY AGENT]` with its reason and the options it turned down (`idleflow-run.sh decided`), shown in the final message, `/idleflow:endsession` and `/idleflow:progress` | `asking:` in conventions, `procedures/modes.md` |
| Care | one ladder, lightest first. `blitz`: prototyping mode; runs go the light way of `/idleflow:quick` (offered first when the conventions set it), which builds in one pass on a branch of its own with no plan or worktrees, one correctness check, and what it skipped in the debt file; `mvp` (the default, also for a missing `care:` line): after the classifier, low-risk work of size S or M with no new dependency goes the light way with tests for each feature's main flows, a required correctness review whose blocking findings are fixed or step the change up, and the design review on screens, while the rest runs the whole `normal` pipeline; `normal` is the pipeline; `strict`: tests committed first and seen failing, a test per rule, mutation sweeps, coverage of the changed lines, both reviewers at every size, half the diff limit. `/idleflow:init` asks for it once the PRD is approved and `/idleflow:setup` on a repo with code, each option with its pros, cons and a time estimate. Moving down changes the line for new work; moving up is a promotion run (`/idleflow:feature promote <mode>`) that brings the code built under a lower care up to the new bar first. `idleflow-run.sh care-record` lists each run's care and the files its merges changed; progress counts runs per care and the doctor suggests a promotion while lower-care runs remain | `care:` in conventions, `procedures/modes.md`, `idleflow-run.sh promote`, `idleflow-run.sh care-record` |
| Test design | after the first plan (size M and L, or high risk), an agent designs each task's test cases from the acceptance, the lessons, earlier runs' findings and researched failures of the same class of feature, cited in `idleflow-docs/research/failures-*.md`; the planner writes them into the acceptance; with the repo's `coverage:` and `mutation:` commands, implementers measure the strength of their tests and the correctness reviewer checks it | `agents/test-designer.md`, `STEP_TEST_DESIGN`, `coverage:` and `mutation:` in conventions |
| Debt | what a quick, blitz or MVP run skipped, one entry per item in `.idleflow/debt.md`; read by the explorer and the planner, removed by the run that fixes it, shown by progress, endsession and the doctor | `debt_file:` in conventions, `idleflow-run.sh debt` |
| While waiting | `work`: while CI, the gate, a long job or an agent runs, the run goes on with what does not depend on its result; `wait`: it waits; a missing line waits | `while_waiting:` in conventions.md, `commands/feature.md` |
| Report and learning | `report: builder` reports tasks, files, tests and commands; `manager` reports what changed for end users, what is left, risk, time and cost, with the commands in a closing section. `learning: teach` explains as `novice` and adds a learning note per run to the learning log; `shadow` has idleflow plan, explain and review while the human writes the code | `report:`, `learning:` and `learning_log:` in conventions, `procedures/talking.md`, `procedures/learning.md` |
| Re-review | `touched`: after a fix round that changed code, the reviewers that rejected and those whose area the fix changed look again, unless the fix is large (`REREVIEW_ALL_LINES`) or reaches files no finding named; an approval that stands is recorded with the commit it saw. `all`: every reviewer again | `rereview:` in conventions, `idleflow-run.sh rereview`, `/idleflow:feature` step 7 (`procedures/feature-7-review.md`) |
| Code map | agents look up where a name is defined, who calls it and what it calls in a map of the code that idleflow keeps outside git: Python files anywhere, and 13 more languages once their parsers are installed (the doctor offers the ones the project uses); on a large repo, the stack advisor proposes code maps, semantic search with a local model among them; an accepted one is searched first by every agent that searches the repo, its hits confirmed by grep or a read | `code_map`, `code_map_query`, `code_map_status` in conventions.md, `LARGE_REPO_LOC`, `agents/stack-advisor.md` |
| UI preview of a task's own work | each task gets three ports (`IDLEFLOW_PORT`, `IDLEFLOW_PORT_API`, `IDLEFLOW_PORT_DB`) and a database name (`IDLEFLOW_DB`), so `preview:` can start the worktree's whole stack; without a worktree preview, browser criteria wait for the check after merge | `preview:` in conventions.md, `idleflow-run.sh preview`, planner §2 |
| UI seen rendered | a run with `ui` tasks and no `preview:` asks for one before it builds (detect proposes it from the repo's scripts); building without one is allowed, and the final message, the session note and progress say how many UI checks nobody saw rendered (`idleflow-run.sh unseen`) | `commands/feature.md` step 2 (`procedures/feature-1-explore.md`), `agents/review-design.md` |
| Light skills | `/idleflow:quick` (feature and fix), `/idleflow:design-quick` (one screen), `/idleflow:ux-quick` (one page or journey), `/idleflow:unslopify-quick` (one pass over a UI, current against proposed, in any project or on a site's address): each but the last, whose pass is a preview, asks first whether to preview, spike or build, shows a preview of the surface the change touches as an artifact before any code, offers the full command for a change too big or risky for it, and ends with what it skipped; a kept preview becomes the spec of a later build | `procedures/quick.md`, `skills/quick/`, `skills/design-quick/`, `skills/ux-quick/`, `skills/unslopify-quick/` |
| Small asks | `/idleflow:feature` and `/idleflow:fix` offer the light way of `/idleflow:quick` for an ask that fits in `QUICK_MAX_FILES` files and about `QUICK_MAX_LINES` lines with nothing risky in it; a light run steps up to the full run once `idleflow-run.sh quick-check` finds its change has outgrown those limits or touched dependencies or a migration. |
| System track | `app` (the default) adds nothing; `system`, for an engine, library, runtime, database layer, protocol or infrastructure, is chosen by `/idleflow:init` or `/idleflow:setup` when the code or the brainstorm does not settle it, and adds four docs to the architecture, design and decision docs every project has, written with the human at the depth care sets (invariants, performance budgets, stability policy, threat model), a licence, and proposed CI pieces (change record per PR, docs check, end-to-end across real backends, packaging test, benchmark suite). Each plan task names the invariants and budgets it could touch; tests, reviewers, doc-keeper and the retro check and keep them | `track:`, `bench:` and `licence:` in conventions.md, `procedures/system-track.md`, `templates/system/`, `idleflow-run.sh budget-check` |
| Structure | one repository or several, and folders by feature or by layer: asked by `/idleflow:init` and `/idleflow:setup` only for a project with several parts that deploy on their own, or accounts; the first planned run of a new project starts by laying the folders out with a boundary lint and one `check` command, every plan follows the answer, the conformance reviewer rejects a file or import that breaks it, and the doctor's structure score holds the code against it | "Structure" in conventions.md, `procedures/structure.md` |
| How code is built | the planner says where a new rule of the product lives, apart from the interface; the conformance reviewer (size M and L, or strict care) looks in added code for rules that cannot be tested alone, needless work and facts kept twice | planner §8, `agents/review-conform.md` §6b |
| Project docs | on for greenfield; doc-keeper before, retro after every run | `docs:` in conventions.md, `agents/doc-keeper.md`, `agents/retro.md`, `templates/AGENTS.md` |
| Where idleflow's files live | two folders: `idleflow-docs/` for the docs people read (PRD, progress, index, vocabulary, session notes, design system, research) and `.idleflow/` for idleflow's records (conventions, lessons, time log, debt, runs); the repo root keeps only `README.md`, `AGENTS.md` and `CLAUDE.md` of what idleflow writes, and the project's own `docs/` is never written to. A repo set up before has its files moved once, in a commit of their own, at the start of its next command (a team's repo is asked first); the doctor's `docs-place` check reports any file it could not tell was idleflow's | `layout:` in conventions, `idleflow-run.sh layout`, `idleflow-run.sh path` |

## Working as a team

`.idleflow/` (conventions, lessons, settings, declined suggestions) and `idleflow-docs/` (progress, the session notes)
are committed, so everyone who pulls plans with the same rules and lessons. What would otherwise collide:

- **Concurrent additions.** `snapshot` sets git's built-in `merge=union` for the lessons file, `progress.md`,
  `.idleflow/suggestions.md`, the time log and the learning log, so two people's new lines merge instead of conflicting. The rule is in the committed `.gitattributes` under purpose `team` or `ignore_in: gitignore`, so every clone has it; otherwise it stays in this clone's `.git/info/attributes`. The trade: when
  both edit the same lines (two people ticking neighbouring milestone boxes), union keeps both versions;
  the doctor reports a milestone item listed twice so one line can be kept.
- **Session notes.** Named `s_<YYYYMMDD-HHMM>-<author>.md` (`idleflow-run.sh session-name`), never by a running
  number two people could both pick.
- **A run that stopped.** `/idleflow:feature resume <run id>` goes on with a run that stopped before it
  finished (a `needs-human` stop, a time limit, a usage limit) from its locked plan, without exploring,
  planning or debating again. Merged tasks stay merged; a task whose branch holds work of its own goes on
  from where it stopped (merge, gate or build), rebased onto the branch when that moved on, and merges only
  when its approval names the commit its branch is still at; only a task with
  nothing of its own, one its reviews rejected or one whose commits no longer apply is built again.
  `idleflow-run.sh resume --save-work` keeps what a stop left uncommitted in a task's worktree as a commit.
- **A stale base.** `/idleflow:feature` checks `idleflow-run.sh behind` first and offers to pull, so a run plans with
  the team's latest lessons and settings.
- **Who did what.** `run.json` records `by`; merge commits carry the run id; `/idleflow:progress` shows the
  whole team's landed work from git history, plus the milestones in `progress.md`.
- **Teammates without idleflow.** `idleflow-run.sh team-install` adds idleflow to the committed `.claude/settings.json`
  (`extraKnownMarketplaces` and `enabledPlugins`); Claude Code loads it for each teammate once they trust
  the folder. The doctor warns when more than one human commits and it is not set.

## Docs kept by code

Anything a doc says that the repo itself can answer is written by code, not by an agent or by hand.
Blocks between `<!-- idleflow:generated NAME -->` and `<!-- idleflow:end -->` are regenerated by
`idleflow-run.sh docs` and checked by `idleflow-run.sh docs --check` (exit 1 when stale) in the files `generated_docs:`
in conventions names; unset, that is every tracked Markdown file with a block plus the index, the
progress file, `AGENTS.md` and `CLAUDE.md`, also when the repo keeps them out of git:

| Block | Written from |
|---|---|
| `files` | `git ls-files`: one row per top-level folder and file; descriptions people write are kept, new rows say `(describe)` |
| `commands` | `package.json` scripts (with the repo's package manager), Makefile and justfile targets, pyproject console scripts |
| `milestones` | ticked against total boxes per milestone in the progress file |
| `dependencies` | `package.json`, `requirements.txt`, `pyproject.toml`, `Cargo.toml`, `go.mod` |
| `runs` | idleflow merge commits in git history: who, when, how many tasks |
| `settings` | this repo's conventions and idleflow settings |

`commands` and `runs` read only committed files and git history, `files` reads git's index, and the others read the checkout; regenerate after committing, so every clone writes the same text. A run
regenerates after its last merge and commits only what changed; the retro then only replaces `(describe)`
with a line read from the code. The doctor warns about a stale block or an undescribed entry, and suggests
adding blocks to an index that has none; setup adds them after a yes.

## Fitting a repo that has its own rules

Conventions "Repo fit" and "Records" let idleflow work inside a repo's existing process instead of
beside it. Every key is optional and missing keys keep the defaults, so older repos change nothing.

| Key | What it does |
|---|---|
| `worktrees_in: inside` | Task worktrees in `.idleflow/worktrees/` (ignored) instead of a sibling folder |
| `worktree_setup: <command>` | Run in each new worktree before the implementer starts (`$MAIN`, `$WORKTREE` set). Runs only as committed and after each human approves that exact text (`idleflow-run.sh approve`, local git config); fails loudly; may not change tracked files |
| `prd_file`, `progress_file`, `index_file`, `vocabulary_file`, `sessions_dir`, `time_log`, `debt_file`, `lessons_in: <path>` | Use the records the repo already keeps |
| `index_rewrite: no` | The retro leaves the index to the repo's own process |
| `session_names: per-person` | Notes in a folder per human, `<github-login>/s_0001.md`, each numbered on its own, so a team never collides (`git config idleflow.person <name>` names the folder) |
| `session_names: numbered` | Keep a repo's `s_0001.md` numbering (two writers can collide) |
| `gate: <command>` | The repo's own check is the definition of done: run on the base first (old failures are not blamed on the run), by implementers and the correctness reviewer, on each group's tasks merged together before they merge (so one task's tests meet another's change before main does), and after merge. Same approval rule as `worktree_setup` |
| `services: <command>` | A quick check that the services the tests need are up (`pg_isready -t 3 -p 5433`): run before the baseline and before each group's build, review and the gate after merge, so a database that is down stops the run with a question, not as a failed test. Same approval rule as `gate` |
| `services_start: <command>` | Starts those services (`docker compose up -d db`) when the check fails and the human says **Start them**: run once from the main checkout, then the check again for up to `SERVICES_START_SECONDS`. The run never stops what it started, and says so at the end. Same approval rule as `gate` |
| `shared_resources: <name> — <what uses it>; ...` | What the repo's commands use that cannot be given to each task on its own (one database the integration suites process in full). A task whose plan section lists one under `uses:` holds it while each of its commands runs, the gate holds all of them, and every other command naming it, from any run on the machine, waits up to `LOCK_WAIT_SECONDS`. `idleflow-run.sh lock <name> -- <command>` holds it for a command run by hand. A run whose plan declares one that conventions do not name offers to record it there |
| `gate_runs: once` + `gate_quick: <command>` | For a slow gate (over `SLOW_GATE_SECONDS`, 120 by default): a quick check per task and per group before it merges, and the full gate once after merge, the base checked only if it fails. `repo-gate` times every run; `detect` suggests this and points out commit or push hooks that run the tests every time (idleflow never edits hooks) |
| `commit_format: conventional` | Task and merge commits as Conventional Commits (subject at most 72 characters, ids in the body). Unset, commits follow the style of the repo's history, else this one; setup asks |
| `commit_format: plain` | Task and merge commits as plain sentences with no prefix (merges `Merge <task title>`, ids in the body) |
| `shared_files: <paths>` | Files every task may add its own lines to (a changelog, an index the repo's checks need a row in), merged by union |

`/idleflow:setup` finds what a repo already has with `idleflow-run.sh detect` (the share of Conventional Commits
subjects, existing lessons, progress and numbered session files, an Unreleased changelog section, an
index idleflow did not write, a rule against writing outside the folder, check scripts and make, just
or npm targets) and asks about each setting the evidence points to; `/idleflow:doctor` lists the same
suggestions until they are answered. A repo already on idleflow changes nothing until someone says yes.

## Customizing one project

Every number in `config/idleflow.conf` is a default. `/idleflow:customize` overrides it for one repo in
`.idleflow/idleflow.conf`, turns a step on or off (`STEP_DEBATE`, `STEP_STACK`, `STEP_LIBRARIES`,
`STEP_TOOLING`, `STEP_DOC_KEEPER`, `STEP_TEST_DESIGN`, `STEP_MUTATION`, `STEP_DESIGN`, `STEP_DESIGN_OPTIONS`, `STEP_UX`), sets an agent's model tier (`MODEL_<AGENT>`), adds instructions to an
agent (`.idleflow/agents/<agent>.md`), or replaces an agent's prompt (`.claude/agents/idleflow-<agent>.md`,
with a base copy so `/idleflow:doctor` can merge later plugin updates into it). A replaced agent keeps the
built-in output contract. Everything is committed, so the team shares it. The project file is parsed, never
sourced: a key outside the list in `scripts/conf.sh`, or a value out of range, is skipped and reported.

Each customization can be reported as a comment on one issue per setting on Idle-Sync/idleflow
(`customization: DIFF_LIMIT`, `customization: prompt planner`, ...). The first time, the project answers
report / always / never; `always` and `never` are saved per human in the clone's git config
(`idleflow.reportCustomizations`), never committed, so one teammate's answer never posts from another's account. Instruction text and
prompt diffs are shown before every post.

## Layout

```
.claude-plugin/plugin.json      manifest
.claude-plugin/marketplace.json lets the repo itself be added as a marketplace
commands/feature.md             the orchestrator: the rules for the whole run and the step index
procedures/feature-*.md         one file per step of the run (feature-0-start … feature-9-retro), and the parts only some runs
                                reach (resume, routing, design, debate, CI evidence, group gate, UI checks after merge)
skills/ux-craft/                the UX craft skill: each practice with its numbers, states and a shadcn/ui and HTML/CSS example; named visual styles with their tokens
procedures/design.md            idleflow's design handbook; design-data.md beside it holds the reference values, and
                                docs/research/design-knowledge.md the principles with sourced examples
procedures/design-brief.md      the questions asked before any design direction, and where the answers are kept
procedures/api-design.md        the API reviewer's principles; the cited research is docs/research/api-dx.md
procedures/security-review.md   the security reviewer's rules; the cited research is docs/research/security-review.md
procedures/slop.md              the UI slop catalogue, scoring and fix rules; the cited research is docs/research/ui-slop.md
procedures/ux-review.md         how the UX reviewer walks journeys: the four questions per step, the paths beyond the expected one, severities
procedures/launch.md            what the launch kit holds and its rules: claims traced to what shipped, channels' own rules, licences, the video
procedures/lifecycle-hunt.md    how lifecycles are mapped, played out over time and probed, and what a lifecycle bug report holds
procedures/talking.md           how every command talks to the human: plain language, language, tone, explanation and report settings
procedures/learning.md          the learning modes: teach (a learning note per run) and shadow (the human writes the code)
procedures/repo-setup.md        setup steps R1–R6 shared by feature and init (mode, docs, stack, libraries, tooling, snapshot)
procedures/system-track.md      the project docs (architecture, design, decisions) and the system track's: written with the human, the licence, CI pieces, docs as a product, agent experience
procedures/structure.md         how a project's parts and folders are laid out: the questions, when each answer fits, the rules; the cited research is docs/research/repo-structure.md
procedures/conventions-guide.md what each section and setting of .idleflow/conventions.md means, read only when a setting's options are needed
commands/fix.md                 same, bug-biased
commands/init.md                first session for an empty folder: brainstorm, market research, rules, PRD, first commit
commands/style.md               set or change the readability mode
commands/skills-feedback.md     open a skill request on github.com/Idle-Sync/skills
commands/plugin-feedback.md     report a bug or idea about idleflow on github.com/Idle-Sync/idleflow
commands/endsession.md          end a working session: handoff note with ordered next steps, progress entry, commit
commands/rollover.md            hand a long session off to a fresh one: waits for its work, writes the handoff, restarts it in tmux or its systemd unit
commands/setup.md               set idleflow up in a project that already has code; fills only the gaps on one already set up
commands/progress.md            where the project stands: milestones ticked and open, who landed what, what is next, what waits on a human
commands/customize.md           per-project settings, step toggles, agent models, extra instructions, agent replacement; reports each change
commands/trim.md                measure what agents read and trim it: growth, duplicates, unused and stale text, cuts picked by the human
commands/doctor.md              check the repo's idleflow setup and for a newer release; offers the safe fixes
commands/lifecycle.md           hunt the bugs that appear over time; each comes back with a failing test, fixed on a yes
commands/launch-video.md        prepare the launch of what shipped: video, channel posts, OG image, notes, plan; publishes nothing
commands/blueprint.md           save a reusable part as a code-free blueprint, to build again later in any project
commands/refine.md              walk a written PRD's researched edge cases one topic at a time; each decision lands in the PRD and milestones
commands/unslopify.md           audit a UI for what reads as AI-generated, then fix it at the level the human picks
commands/ux.md                  use the app as its end users would, report where they get stuck, fix on a yes and walk again
commands/design.md              design passes on built screens: critique, polish, type, colour, motion, live; kept or applied through a run
commands/api-docs.md            write the API and service reference from the code; `check` reports docs that no longer match
skills/vocab/SKILL.md           one term per concept: check, fix, backfill and add a term; /idleflow:vocab, used inside and outside a run
skills/lessons/SKILL.md         the lessons that apply to the files at hand: find, add without near-duplicates, backfill scopes
skills/context-check/SKILL.md   how full this session's context window is, as the repo's context hook measured it; /idleflow:context-check
skills/quick/SKILL.md           the light form of feature and fix: preview, spike or build; one pass on a branch, one correctness check, debt
skills/design-quick/SKILL.md    one screen as a rendered mock at both widths, then kept as an artifact or built
skills/ux-quick/SKILL.md        one page or journey walked; the top findings with their fixes, kept as an artifact or built
skills/unslopify-quick/SKILL.md one pass over a UI in any project: fixes built in a scratch copy, shown against the current pages, applied on a pick
skills/session-start/SKILL.md   the start of a session: where the last ones left off, and the conventions; it changes nothing
skills/reuse/SKILL.md           before building a capability: research already settled, a dependency the project has, then researched libraries
skills/release/SKILL.md         the version, notes and commands for a completed milestone, proposed for the human to run
agents/                         one file per role; frontmatter sets the model
hooks/hooks.json                PreToolUse → ownership-guard, kill-guard, attribution-guard; UserPromptSubmit → prompt-cleanup; the routing mod
hooks/route.mjs                 the routing mod: under ROUTING=on, sends each of your turns at its route (Claude Code 2.1.332+)
scripts/idleflow-run.sh                  run lifecycle: new / wt / own / get / set / inc / report / keep / gate / merge / snapshot / finish / history / loc /
                                conf, plus path / migrate / doctor / update-check / detect / repo-gate / group-gate / commands / approve /
                                reword / findings / session-name / behind / team-install / context / custom / agent / route / models / vocab / ui / layout / modes / blitz /
                                debt / promote / care-record (`bash scripts/idleflow-run.sh` lists them)
scripts/diff-gate.sh            counts hand-written code lines vs base, emits JSON verdict
scripts/ownership-guard.sh      the hook; blocks edits outside a task's globs
scripts/attribution-guard.sh    the hook; under co_author_claude: no, refuses a commit, tag, release or pull request that credits an assistant
scripts/context-hook.sh         the context hook a repo's .idleflow/hooks/context.sh (from templates/context-hook.sh) runs: logs the session's context use
scripts/route-classify.sh       the route of one message, for the routing mod (local classifier + routing map)
scripts/prompt-cleanup.sh       the prompt hook: under PROMPT_CLEANUP=on, the fast tier's restatement of each typed message
scripts/route-mod-check.mjs     drives the routing mod through a stand-in for the mod API, for the selftest
scripts/rt.sh                   finds the Python (>= 3.8) the scripts run idleflow.py on
scripts/conf.sh                 loads config/idleflow.conf, then a project's .idleflow/idleflow.conf (parsed, never run)
scripts/idleflow.py             the JSON / gate / guard logic (Python)
scripts/codemap.py              the code map: definitions, calls and imports of a repo, in SQLite
scripts/structure.py            the structure score: how well a repo's folders hold its code (idleflow-run.sh structure)
scripts/port.py                 builds the Codex, Grok Build and Antigravity packages from this source
scripts/selftest.sh             end-to-end check of the scripts in a throwaway repo
scripts/slop-scan.sh            the static tier of /idleflow:unslopify: catalogue patterns found in UI source
scripts/slop-frames.sh          a video's frames for /idleflow:unslopify: one at each scene cut and one mid-scene, with their times
scripts/ui-rules-scan.sh        interface rules a screenshot cannot show, and motion rules, read from UI source
scripts/slop-page.js            the rendered tier: one expression a browser tool evaluates in the page; returns measures and flags
scripts/shellcheck-new.sh       fails only on shellcheck findings a change adds over a base commit
.github/workflows/checks.yml    CI: selftest on Linux and Windows, plugin validate, new shellcheck findings
config/idleflow.conf            every number the workflow uses
config/routing.conf             the default routing map: each kind of work's model tier and effort, plain and risky
config/models.conf              model tiers, weakest first, and what each is on each harness: selectors resolved when idleflow runs
config/context.conf             the context window of each model and the share from which the context hook says to hand off
templates/                      plan.md, context.md, lessons.md, conventions.md, prd.md, progress.md, install-note.md,
                                index.md, session.md, time-log.md, AGENTS.md, CLAUDE.md, vocabulary.md, design-system.md, blueprint.md,
                                context-hook.sh
templates/system/               the project docs: architecture.md, design.md (one per subsystem), decisions.md; when needed journeys.md, threat-model.md,
                                runbook.md, help.md; the system track's invariants.md, budgets.md, stability.md
setup.md                        global install, written for Claude Code to execute
PUBLISHING.md                   validate, push to GitHub, install elsewhere, release updates
ISSUES.md                       how every idleflow issue is written: kinds, title, four headings; the form and plugin-feedback use it
.github/ISSUE_TEMPLATE/         the GitHub issue forms (bug, workflow, idea, pushback), built from ISSUES.md
vocabulary.md                   one term per concept in idleflow's own Markdown; `idleflow-run.sh vocab --all` checks it, in the selftest
```

## Runtime

The bash scripts need **bash 4 or newer** (macOS ships 3.2 as `/bin/bash`: `brew install bash`; the scripts stop with that message on an older bash) and **Python ≥ 3.8** on `PATH`, the one runtime (#414); `scripts/rt.sh` tries
`python3`, then `python`, and `IDLEFLOW_RUNTIME=<a python or its full path>`
pins one. Without Python the scripts stop and say what to install; the hooks allow everything. `bash scripts/idleflow-run.sh conf` prints which one is in use. On Windows, bash comes from Git for
Windows; paths in every form (`D:\x`, `D:/x`, `/d/x`) are normalised before comparison.

```
bash scripts/selftest.sh                      # exercises every script against a scratch repo
```

`.github/workflows/checks.yml` runs the selftest on Linux and on Windows, `claude plugin validate --strict`
on `.`, `agents` and `commands`, and `shellcheck-new.sh` against the base on every pull request
(stacked ones too) and every push to `main`, and the first two nightly on `main`. Shellcheck runs
only there: on `idleflow-run.sh` it can take half an hour and over a gigabyte of memory, so locally
`shellcheck-new.sh` says it is skipped (`SHELLCHECK_LOCAL=1` runs it anyway).

## Per-repo state

```
.idleflow/lessons.md                 commit this
.idleflow/conventions.md             commit this: style rules, readability mode, stack decisions
.idleflow/time-log.md                estimates against actuals per task; commit this
.idleflow/debt.md                    what quick and blitz runs left, one entry per item; commit this
idleflow-docs/                       the docs idleflow writes for people; committed or ignored, asked once
idleflow-docs/prd.md  progress.md  index.md   when docs are on; humans and the retro both edit them
idleflow-docs/vocabulary.md          when docs are on; one term per concept, kept by humans
idleflow-docs/design-system.md       a repo with a UI only (.idleflow/design-system.md without docs); the designer keeps it
idleflow-docs/market-research.md     from /idleflow:init: competitors, complaints, a viability verdict
idleflow-docs/research/<capability>.md   library and stack research with sources
idleflow-docs/research/edge-cases.md     the product's researched edge cases, each marked new, planned or declined
.idleflow/refine.md                  ignored; the edge-case topic queue and the current topic of /idleflow:refine
idleflow-docs/sessions/s_<time>-<author>.md   one note per run or session, named so teammates never collide
idleflow-docs/learning.md            the learning notes, under learning: teach
README.md  AGENTS.md  CLAUDE.md      the only files idleflow writes at the repo root; AGENTS.md holds the idleflow block (purpose solo: only CLAUDE.local.md, out of git)
.idleflow/runs/active/               the run in progress (a plain directory; renamed to <id>/ on finish)
.idleflow/runs/active/gaps.md        plugin_gap lines agents append; asked about before every finish
.idleflow/runs/<id>/                 ignored (.git/info/exclude or .gitignore, asked once); issue, context, plan, debate/, tasks/, review/, run.json
.idleflow/runs/log.jsonl             one line per finished run — tokens aren't captured yet, but
                                   size, retries, fix rounds, gate trips and review findings are
.idleflow/runs/config-proposals.md   the retro's customization suggestions, with evidence; offered once at the end of a run
.idleflow/suggestions.md             suggestions the team declined, so they are not offered again; commit this
<repo>__wt/<task-id>               sibling directory holding task worktrees during a run
```

## Install

```
claude plugin install idleflow --marketplace Idle-Sync/idleflow
```

Older Claude Code: `claude plugin marketplace add Idle-Sync/idleflow` then `claude plugin install idleflow@idlesync`. For a local checkout, or to hand the whole setup to Claude Code (*"read setup.md and set this up globally"*), see `setup.md`. To publish a new version, see `PUBLISHING.md`.

### On Codex

Not yet tried on a real Codex: the package follows Codex's docs. From a checkout of idleflow:

```
python3 scripts/port.py codex ~/idleflow-codex
codex plugin marketplace add ~/idleflow-codex
mkdir -p ~/.codex/agents && cp ~/idleflow-codex/plugins/idleflow/codex-agents/*.toml ~/.codex/agents/
```

Install idleflow from that marketplace in Codex, then trust its hooks with `/hooks`. Start a command from `/skills`. To update, build into a new folder and install again.

What differs: agents run at the session's model unless the spawn takes one; Codex asks you before each commit, merge and worktree, since it keeps `.git` read-only; it says which agent made a call in no documented way, so the guards' rules for implementers alone may not hold; an agent is not limited to the tools idleflow gives it; an agent the project replaced does not run; and Codex's docs disagree on whether a plugin's hooks run outside the desktop app, so check that the guards do.

### On Grok Build and Antigravity

Not yet tried on either: the packages follow their docs, and Grok Build's do not say how a plugin names itself. From a checkout of idleflow:

```
python3 scripts/port.py grok ~/.grok/plugins/idleflow

python3 scripts/port.py antigravity ~/idleflow-antigravity
agy plugin install ~/idleflow-antigravity
```

A command is the skill of the same name. To update, move the old folder away, build again, and on Antigravity install again.

What differs: on Grok Build, agents run at the session's model. On Antigravity, agents run on `pro` or `flash` whatever `MODEL_<AGENT>` or `ROUTING` says; research may search the web but not open a page; its sandbox keeps commands off the network and may hide the plugin's own scripts from them, so expect to approve some outside it. On both, neither tool's docs say that a command only you may start stays so; the guards' rules for implementers alone may not hold; and an agent the project replaced does not run. Check that the guards run before you rely on them.

## Known gaps

- The guards stop an agent's mistakes, not a determined agent. The ownership hook sees Edit and Write; a file written through Bash is caught by `merge`, which refuses any change outside the task's globs. An implementer is refused `idleflow-run.sh`'s approving and state commands by the Bash hook (by its `agent_type`, which older Claude Code does not send) and inside its worktree, but a command that leaves the worktree and writes run files through Bash is not stopped.
- Token counts per phase aren't captured; `/cost` after a run is the stopgap. OTEL export is planned.
- `${CLAUDE_PLUGIN_ROOT}` in command files assumes plugin install; Option B in setup.md rewrites it.
- In ownership globs `*` and `?` are the only wildcards and both cross `/`; every other character is literal, so `src/pages/[slug].astro` names that file. `src/**` is the usual shape. A test file from before the task is covered only when a glob names its full path, so a task cannot loosen an older test the plan does not mention. The guard hook, both reviewers (through `idleflow-run.sh unowned`) and the plan check (`idleflow-run.sh plan-check`) use the same matcher. Diff-gate excludes use git pathspec globs and are all `**/`-prefixed so they match at any depth.
- `model: fable` in agent frontmatter depends on account access; setup.md step 3 checks and falls back.
- The orchestrator is a prompt, not code. It will occasionally drift. The "Rules you never break" block at the bottom of `commands/feature.md` is the first thing to tighten when it does.
