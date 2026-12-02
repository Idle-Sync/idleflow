---
description: "End a working session with a handoff and an honest report. Writes a session note whose \"Next\" lists, in order, what the next session does first (unpushed commits, CI, deploy and release steps, restarts, open deviations, uncommitted work), summarises the whole session (runs and the work around them), updates progress.md, and commits the notes, then reports what happened, what broke (Claude's own mistakes first, with evidence), what went right and what waits on the human. Refuses while a run is active or worktrees exist. Use when the human says they are stopping (\"done for today\", \"wrap up\", \"end the session\", \"that's it for now\", \"hand off\"); when Claude starts it on its own, it asks the human first and runs only on a yes. Usage: /idleflow:endsession [anything the next session must know]"
argument-hint: "[anything the next session must know]"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, AskUserQuestion
---

How you talk to the human (plain language, `language:`, `tone:` and `explain:` from conventions): `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md`; read it now.

You write the handoff for the next session. Never change code, start a run, push, tag or deploy; record what is left.

Plugin root: `${CLAUDE_PLUGIN_ROOT}`.

```
RUN="${CLAUDE_PLUGIN_ROOT}/scripts/run.sh"     # keep the quotes: the path may contain spaces
```

Record paths: where this file names `prd.md`, `progress.md`, `index.md`, the sessions folder, the lessons file or the time log, use the path `bash "$RUN" path prd|progress|index|sessions|lessons|time-log` prints.

Notes from the human: $ARGUMENTS

## 0. Only with a yes

If the human did not type `/idleflow:endsession` in this turn, ask first with AskUserQuestion: **Write the handoff and commit it** / **Not now**. On "Not now", stop and write nothing.

## 1. Refuse while anything is still running

First `bash "$RUN" migrate`; if it exits non-zero, show its message and stop.

Stop, write nothing, and say what is still running when any of these holds:

- `.idleflow/runs/active/` exists: print its run id and status (`bash "$RUN" get id`, `bash "$RUN" get status`) and every task whose status is not `approved`. A handoff is written only after the run reached `finish`.
- `bash "$RUN" wt list` prints anything: list those worktrees, each with its state from `bash "$RUN" wt audit`.
- An agent you spawned this session has not replied yet.

## 2. Gather, read-only

- **Git.** Current branch. Unpushed commits: `git rev-list --count @{u}..HEAD`; with no upstream, say `no upstream for <branch>` and the commit count since the default branch. Uncommitted changes: `git status --porcelain` (paths only; never commit them).
- **CI.** When the unpushed commits touch `.github/workflows/`, CI has not run on the new workflow yet. When the branch is pushed and `gh` works, the newest run: `gh run list --branch <branch> --limit 1`; a failed or pending run is a next step.
- **Runs this session.** Lines of `.idleflow/runs/log.jsonl` whose `finished` is later than the commit time (`git log -1 --format=%cI -- <note>`) of the newest note in the sessions folder (by name) with `by: Claude Code session`; with no such note, the runs finished today. For each: id, status, size, and from `.idleflow/runs/<id>/tasks/*/report.md` every `deviations:`, `blocked_on:` and `unfixed:` that is not `none`. Next steps from each run:
  - every entry of `.idleflow/runs/<id>/after-merge.md`, with its `/idleflow:fix` command, ahead of any push;
  - each line of `.idleflow/runs/<id>/plan.md` "By hand after merge" that is not `none`: the change to make by hand in the main checkout;
  - a run that finished `needs-human`: its reason and, once that is dealt with, `/idleflow:feature resume <run id>`.
- **Releases.** When `CLAUDE.md` says `releases: github-tagged` and a run this session proposed a tag (or every box of a `progress.md` milestone is ticked and it has no tag yet: `git tag --list`), the next step is the two commands of `${CLAUDE_PLUGIN_ROOT}/skills/release/SKILL.md` step 4, with the version filled in. Deploy steps named in `CLAUDE.md` or `progress.md` that have not run are next steps too.
- **Restarts.** Tooling installed this session (`tooling_installed` above 0 in a run's `run.json`, or an install you ran) and plugin updates mean the next session starts with a Claude Code restart.
- **Worktrees.** `bash "$RUN" wt audit`: every worktree but the main checkout, one line each, `<state> <branch> <path>`.
  - `merged` (clean, work in the default branch and on a remote) and `ignored` (merged, holding files git ignores, which go with them): removable; step 5 offers it.
  - `dirty` (uncommitted or hidden changes, or an operation in progress), `history` (commits only the worktree's own history holds), `unpushed` (commits on no remote branch) and `moved` (folder missing or moved): each is a next step in the handoff, by its path, never removed.
  - `new`, `open`, `locked` and `active`: listed and left as they are.
- **Debt.** The `## ` entries of the debt file (`bash "$RUN" path debt`). Each open entry is a next step, after the ones that unblock the work, with its `where:` and its `to fix:`.
- **The rest of the session.** Work done outside runs in this conversation: everything made, found or decided, with the reason for each decision, the human's mid-run decisions included. Write what happened, not what was said.

## 3. Write

First `bash "$RUN" docs`; commit any files it names with the note below.

Read `docs:` in `.idleflow/conventions.md`. When it is `no` (or the file is missing), print the note from the shape below in your reply, write nothing, and stop.

When `docs: yes`:

1. The note at `$(bash "$RUN" session-name)`, from `TEMPLATE.md` in the sessions folder, `by: Claude Code session, <git user.name>`.
   - "Done" covers the whole session: each run (id, title, what merged, with paths) and the work outside runs.
   - "Next" is the handoff: a numbered list in the order the next session should do it, one line each, with the exact command where there is one. Order: uncommitted changes and unpushed commits, CI, restarts, release and deploy steps, `needs-human` runs and open deviations, then the first open box of the first unfinished milestone in `progress.md`. Put the human's notes from `$ARGUMENTS` where they belong.
   - "Open questions" holds what the human still has to decide.
2. `progress.md`: one entry at the top, under `<!-- progress start -->`: `## <date> — session end`, at most four bullets: what landed this session, and the first two items of the handoff. Skip it when a run's retro already wrote an entry today and nothing landed since.
3. Stage only those two files, plus any `run.sh docs` regenerated, and commit: `docs: session handoff`. Follow `CLAUDE.md` for the `Co-Authored-By` trailer. `git add` refuses an ignored path: skip it, never `git add -f`, and say the note stays local.

No meta commentary in the note or the commit.

## 4. Report

Print the session report, then go to step 5. Every number and claim comes from a record read this turn (the session's commits, the runs' `run.json`, task reports, review files, gate and repo-gate logs, the time log, what the session added to the lessons file) or from the conversation. Leave out any claim with no source.

1. **Handoff**: `Handoff: <note path> (<committed <sha> | local>)`.
2. **What happened**: each run and each piece of work outside runs, one line: what it does, estimate against actual where the time log has both, review rounds and what each found.
3. **What broke**: everything that went wrong, Claude's own mistakes first (anything Claude got wrong or had to redo), then retries, gate trips, review rejections, blocked tasks and failed gates. Each with its evidence (commit, `file:line`, review file, log) and what was done about it. Nothing softened or left out because it was fixed.
4. **What went right**: what worked and the evidence.
5. **Lessons**: each lesson the session recorded, one line; then any lesson the session showed that nothing records yet, marked `not recorded`.
6. **Waiting on the human**: open decisions and questions, each with a recommendation, and the decisions the session's runs made for an absent human (`bash "$RUN" decided --list <their run ids>`), each with its reason and what it turned down. Also any part the session built that is worth a blueprint by the rule in `agents/retro.md` (step 5), that no run's retro already named and that is not in `$HOME/.idleflow/blueprints/`: save it with `/idleflow:blueprint <the part>`.
7. **Next**: the first three items of the handoff, in order.

## 5. Worktrees

Only after the report. When step 2 listed `merged` or `ignored` worktrees, ask once with AskUserQuestion, naming each by path and, for an `ignored` one, the ignored files `wt clean` reports:
- **Remove the merged ones**: `bash "$RUN" wt clean`, then show its lines; their branches stay;
- **Remove them, ignored files too**: `bash "$RUN" wt clean --with-ignored`; offered only when an `ignored` one is listed;
- **Keep them**.

Removal through `wt clean` and the space cleanups below are the only changes this step makes; never remove a worktree any other way.

Then `bash "$RUN" space` (Bash timeout 600 seconds). When it prints a `warn space drive` line or `suggest space` lines, show them and ask once with AskUserQuestion, `multiSelect: true`, one option per `suggest` line (its detail as the description), and run the fix of each chosen one (`run.sh <args>` as `bash "$RUN" <args>`). A chosen `custom set` changes `.idleflow/idleflow.conf` after the note was committed: commit that file alone (`chore: <the setting and its new value>`). A `warn space drive` line with no cleanup to offer is said once, as the last line of the session. With no worktree to offer and no such line, the session ends at the report.
