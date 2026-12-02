---
description: "Where the project stands, for one human or a whole team. Shows each milestone in progress.md with its boxes ticked and open, what landed recently and who landed it, the run in progress, what's next from the latest handoff, and what is waiting on a human. Read-only. Use when asked \"where are we\", \"project status\", \"what's left for the milestone\", \"what did the team do this week\", \"progress\". Usage: /idleflow:progress [milestone, human, or number of days]"
argument-hint: "[milestone, human, or number of days]"
allowed-tools: Bash, Read, Grep, Glob
---

How you talk to the human (plain language, `language:`, `tone:` and `explain:` from conventions): `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md`; read it now.

You report; you change nothing. Everything you state comes from a file or a git command you ran this turn; when a source is missing, say which and skip that part.

```
RUN="${CLAUDE_PLUGIN_ROOT}/scripts/run.sh"     # keep the quotes: the path may contain spaces
```

Record paths: where this file names `prd.md`, `progress.md`, `index.md`, the sessions folder, the lessons file or the time log, use the path `bash "$RUN" path prd|progress|index|sessions|lessons|time-log` prints; a repo can keep its records elsewhere (conventions "Records"), and agents get the resolved paths in their prompts.

Focus: $ARGUMENTS (a milestone `M<n>`, a human's name, or a number of days; default 14 days, everything)

## Gather

The committed files are the team's shared record; `.idleflow/runs/` holds only this clone's runs.

- **Milestones.** `progress.md` "Milestones": each `### M<n>` heading and its `- [x]` / `- [ ]` boxes. When milestones are still in `prd.md` (the layout before milestones moved), say so, point to `/idleflow:doctor` to move them, and report from `prd.md` as untracked.
- **Landed work, the whole team's.** `git log --since="<days> days ago" --format='%h|%an|%ad|%s' --date=short` on the current branch, and among them the merge commits idleflow wrote, which show each run and who merged it: `git log --merges --since="<days> days ago" --format='%h|%an|%ad|%s|%(trailers:key=Run,valueonly,separator=)' --date=short`, keeping those with a `Run` value (every commit format writes one), plus older ones whose subject is `idleflow: merge <task> (<run id>)`. The newest entries of `progress.md`.
- **In progress.** `.idleflow/runs/active/run.json` in this clone (id, `by`, status, tasks not yet approved). Teammates' active runs are not visible from here; say so once when the log shows more than one author.
- **Next.** The "Next" list of the newest note in `docs/sessions/` by name, and the latest "next" bullet in `progress.md`.
- **Debt.** The `## ` entries of the debt file (`bash "$RUN" path debt`), what blitz, MVP and quick runs skipped or let through: each heading and its `where:`.
- **Care.** The `care:` line of `.idleflow/conventions.md` (a missing line is `mvp`), and `bash "$RUN" care-record`, one line per run in this clone's runs log: `<run id> <care> <status> <files>`. Count the runs under each care, leaving out those whose care is `-`. The care line of `bash "$RUN" doctor` says whether runs built under a lower care than the conventions' are still to be brought up.
- **Next.** The "Next" list of the newest note in the sessions folder by name, and the latest "next" bullet in `progress.md`.
- **Debt.** The `## ` entries of the debt file (`bash "$RUN" path debt`), what blitz runs skipped or let through: each heading and its `where:`.
- **Waiting on a human.** Runs in `.idleflow/runs/log.jsonl` with status `needs-human` newer than the last `done`; the decisions made for a human not present in the runs this report covers (`bash "$RUN" decided --list <their run ids>`); the `fail`, `warn` and `suggest` lines of `bash "$RUN" doctor` (count them, name the `fail` ones); `bash "$RUN" behind` when it prints a number.

## Report

In this order, short, paths and names rather than prose:

1. **Milestones**: one line each, `M<n> <title>: <ticked>/<total> (<percent>%)`; under the first milestone that is not complete, its open boxes, one line each.
2. **Landed** in the window: one line per run or commit group, `<date> <who>: <what> (<run id or sha>)`; at most ten, newest first.
3. **In progress**: the active run in this clone, or `none here`.
4. **Next**: the first three items of the newest handoff, in its order.
5. **Debt**: `<n> open entries` and one line each, `<heading> — <where>`, or `none`.
6. **Care**: `<the care in force>; runs: <n> <care>, ...` in the ladder's order (`blitz`, `mvp`, `normal`, `strict`), and when the doctor's care line is a `suggest`, its detail and `/idleflow:feature promote <the care in force>` to bring those runs up.
7. **Waiting on a human**: needs-human runs with their reason and `/idleflow:feature resume <run id>` to go on with them, each decision made for a human not present with its reason and what it turned down, doctor problems, commits to pull.

When the focus names a milestone or a human, filter every section to it. End with one line: `Milestone <n>: <ticked>/<total>; <N> people active in <days> days.`
