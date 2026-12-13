---
description: "Read-only project status: milestones, recent work and who did it, the active run, what's next and what waits on a human. Use when asked \"where are we\"."
argument-hint: "[milestone, human, or number of days]"
allowed-tools: Bash, Read, Grep, Glob
---

Read `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md` now (plain language, `language:`, `tone:`, `explain:`).

You report; you change nothing. State only what a file or a git command you ran this turn shows; when a source is missing, say which and skip that part.

```
RUN="${CLAUDE_PLUGIN_ROOT}/scripts/idleflow-run.sh"     # keep the quotes: the path may contain spaces
```

Record paths: for `prd.md`, `progress.md`, `index.md`, the sessions folder, the lessons file or the time log, use the path `bash "$RUN" path prd|progress|index|sessions|lessons|time-log` prints.

Focus: $ARGUMENTS (a milestone `M<n>`, a human's name, or a number of days; default 14 days, everything)

## Gather

Committed files are the team's shared record; `.idleflow/runs/` holds only this clone's runs.

- **Milestones.** `progress.md` "Milestones": each `### M<n>` heading and its `- [x]` / `- [ ]` boxes. When milestones are still in `prd.md`, say so, point to `/idleflow:doctor` to move them, and report from `prd.md` as untracked.
- **Scope growth**, unless `scope_warning:` in `.idleflow/conventions.md` is `off`. For each `### M<n>:` milestone, `bash "$RUN" scope milestone "M<n>:" --show` (it only reads; one that is not frozen yet has no growth to show). The last runs' growth after their plans were agreed: `bash "$RUN" scope history 5`.
- **Landed work, the whole team's.**
  - `git log --since="<days> days ago" --format='%h|%an|%ad|%s' --date=short` on the current branch;
  - idleflow's merge commits (each run and who merged it): `git log --merges --notes=idleflow --since="<days> days ago" --format='%h|%an|%ad|%s|%(trailers:key=Run,valueonly,separator=)%N' --date=short 2>/dev/null`, keeping those with a run id last, plus older ones whose subject is `idleflow: merge <task> (<run id>)`;
  - the newest entries of `progress.md`.
- **In progress.** `.idleflow/runs/active/run.json` in this clone (id, `by`, status, tasks not yet approved). Teammates' active runs are not visible here; say so once when the log shows more than one author.
- **Next.** The "Next" list of the newest note in the sessions folder by name, and the latest "next" bullet in `progress.md`.
- **Debt.** The `## ` entries of the debt file (`bash "$RUN" path debt`), what blitz, MVP and quick runs skipped or let through: each heading and its `where:`.
- **Care.** The `care:` line of `.idleflow/conventions.md` (missing is `mvp`), and `bash "$RUN" care-record`, one line per run in this clone's runs log: `<run id> <care> <status> <files>`. Count runs per care, leaving out care `-`. The care line of `bash "$RUN" doctor` says whether runs built under a lower care than the conventions' are still to be brought up.
- **Waiting on a human.** Runs in `.idleflow/runs/log.jsonl` with status `needs-human` newer than the last `done`; decisions made for a human not present in the covered runs (`bash "$RUN" decided --list <their run ids>`); the `fail`, `warn` and `suggest` lines of `bash "$RUN" doctor` (count them, name the `fail` ones); `bash "$RUN" behind` when it prints a number.

## Report

In this order, short, paths and names rather than prose:

1. **Milestones**: one line each, `M<n> <title>: <ticked>/<total> (<percent>%)`; under the first incomplete milestone, its open boxes, one line each. A milestone with a frozen line adds `; <the boxes when frozen> boxes when agreed, <k> changes`.
2. **Landed** in the window: one line per run or commit group, `<date> <who>: <what> (<run id or sha>)`; at most ten, newest first.
3. **In progress**: the active run in this clone, or `none here`.
4. **Next**: the first three items of the newest handoff, in its order.
5. **Debt**: `<n> open entries` and one line each, `<heading> — <where>`, or `none`.
6. **Care**: `<the care in force>; runs: <n> <care>, ...` in ladder order (`blitz`, `mvp`, `normal`, `strict`); when the doctor's care line is a `suggest`, its detail and `/idleflow:feature promote <the care in force>` to bring those runs up.
7. **Scope**: the `scope history 5` lines, one per run, or `no run recorded a scope`.
8. **Waiting on a human**: needs-human runs with their reason and `/idleflow:feature resume <run id>`, each decision made for a human not present with its reason and what it turned down, doctor problems, commits to pull.

When the focus names a milestone or a human, filter every section to it. End with one line: `Milestone <n>: <ticked>/<total>; <N> people active in <days> days.`
