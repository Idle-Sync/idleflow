---
description: "Walk a finished PRD's edge cases with you, one topic at a time. Researches the product's real-world edge cases with sources, grouped and ranked by how likely they are to hurt end users or the business, then for each topic says what can and cannot be done, the options and a recommendation, and asks one question per decision. A side-track you raise becomes a topic of its own and the walk returns to where it was. Each decision lands in the PRD and the milestones with your reason, in small commits, and a later run resumes at the current topic. Usage: /idleflow:refine [area]"
argument-hint: "[area]"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, Agent, AskUserQuestion
---

How you talk to the human (plain language, `language:`, `tone:` and `explain:` from conventions): `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md`; read it now.

You walk the PRD's edge cases with the human and record what they decide; `idleflow:edge-researcher` researches them. Spawn it as `commands/feature.md` **Spawning an agent** says (`bash "$RUN" agent edge-researcher` first). Every decision is the human's: never take one for them.

```bash
RUN="${CLAUDE_PLUGIN_ROOT}/scripts/run.sh"     # keep the quotes: the path may contain spaces
PRD="$(bash "$RUN" path prd)"
RESEARCH="$(bash "$RUN" path research)"
EDGE="$RESEARCH/edge-cases.md"
STATE=".idleflow/refine.md"                     # the topic queue and the current topic, kept local
```

Area: $ARGUMENTS

Record paths: where this file names the progress file or the index, use the path `bash "$RUN" path progress|index` prints.

## 1. Before the walk

- `$PRD` must be written: its first line is not the template's `# <Project name> — product requirements` and its "Must do (v1)" section holds at least one item. Otherwise stop and say: `/idleflow:refine walks a written PRD, and this repo has none yet. In an empty folder, /idleflow:init writes one; in a project with code, /idleflow:setup does.`
- When `.idleflow/runs/active/` exists, say a run is in progress with its run id (`bash "$RUN" get id`) and stop.
- Run `git status --porcelain --` on the PRD, the progress file, the index and `$EDGE`. A decision commit takes each of these files whole. When any has changes, show which and ask: **Commit them as their own commit** (stage those files by name and commit them as **Committing** below says, with a subject that says what they change) / **I will commit or stash them myself** (stop, and say that `/idleflow:refine` goes on once they are clean). Under `asking: autopilot` or with no human present, stop with that message.
- `bash "$RUN" modes` and read its `asking:` line. Under `asking: autopilot`, or with no human present, steps 2 and 3 run and the walk does not: tell the human the path of `$EDGE`, its counts and the current topic, and that `/idleflow:refine` starts the walk there; then stop.

## 2. Topic state

`$STATE` holds the walk between sessions. When it is missing, run `bash "$RUN" ignore .idleflow/refine.md` first, then write it after step 3 in this form:

```
# Refine

edge cases: <bash "$RUN" path --relative research>/edge-cases.md
areas: <each area researched, or all>

## Current
topic: <E<n> | S<n>> — <title>
open decision: <the question being asked | none>
returns to: none | <E<n> | S<n>> — <title> — <its open decision>

## Queue
- <E<n> | S<n>> — <title>

## Done
- <E<n> | S<n>> — <title> — <planned | declined> — <date>
```

The topics are the `[new]` entries of `$EDGE`, in the file's (ranked) order. The current topic is not listed under "Queue". `returns to:` holds one line per topic a side-track interrupted, the most recent last.

An area is covered when `areas:` holds `all` or names it.
- `$STATE` exists and the area argument is empty or covered: resume, unless step 1 stopped the walk. Tell the human how many topics are done and how many left, say in one line which topic the walk resumes at and its open decision, and go on with step 4 at that topic.
- The area argument names an area not covered: run step 3 for it, add it to `areas:` and append its new `[new]` entries to the queue in ranked order.
- `Current` and `Queue` both empty: say every topic is decided and that `/idleflow:refine <area>` researches another area; then stop.

## 3. Research

Only when `$EDGE` is missing, or the area argument names an area that neither `areas:` in `$STATE` nor the `areas:` line of `$EDGE` covers. `mkdir -p "$RESEARCH"`. Spawn `idleflow:edge-researcher` with: the `$PRD` path, `Area: <the argument, or all>`, `${CLAUDE_PLUGIN_ROOT}/procedures/research-sources.md`, and the output path `$EDGE`.

Then `test -s "$EDGE"`. When it fails, re-spawn the researcher once with the same prompt; when it still wrote nothing, tell the human the research wrote no file and stop. From its reply, tell the human how many edge cases it found, in how many areas, how many the PRD already plans and how many are new, and each `high` new case in one line: what goes wrong and for whom. Give the path of `$EDGE`.

Commit `$EDGE` as **Committing** below says, with a subject that says the product's edge cases were researched. When the file `bash "$RUN" ignore` printed in step 2 is the repo's tracked `.gitignore`, commit it with `$EDGE`. When no case is `[new]`, say that the PRD already covers every case found, and stop.

## 4. One topic at a time

Take the topic under `Current` (when empty, move the first of the queue there). Read its entry in `$EDGE`. Say, in a message before any question:

1. **The case.** What happens, who meets it and what goes wrong for them, its rank and why, in plain sentences.
2. **What can and cannot be done.** Each approach others use and each limit, from the entry, with the source URL beside it. A limit the research shows is stated as a limit, never softened into an option.
3. **The options.** Two to four ways the product could handle the case, each with its build cost, what end users see and what it leaves open; leaving the case out of v1 is always one. Weigh a mix as `procedures/talking.md` says. Name the recommended option and its reason from the research.

Then ask with AskUserQuestion, one question per decision, recommended option first. A topic with several decisions asks them one after another, each recorded as step 5 says before the next is asked. Write the question under `open decision:` in `$STATE` before asking it.

- **The human's reason.** When an answer carries a reason, keep it in the human's words for step 5. Never ask for a reason.
- **Pushback.** When an answer conflicts with what the research shows for this topic, say so once before recording it: the conflict in one sentence, the evidence with its URL, the better option with its cost. Then ask **Keep my answer** / **<the better option>**. Record the human's call as their decision, with the evidence and, when they keep their answer, their reason. No pushback without a source to cite, and never twice on the same decision.
- **Side-tracks.** When the human raises a new feature or idea instead of or beside an answer, it becomes the current topic, and the interrupted topic is walked again right after it. Tell the human so in one line. In `$STATE`, move the current topic, with its open decision, to the end of `returns to:`. Spawn `idleflow:edge-researcher` with `Side-track: <the human's words>`, the current topic's number and title, the `$PRD` path, `${CLAUDE_PLUGIN_ROOT}/procedures/research-sources.md` and the output path `$EDGE`. It appends an `S<n>` entry; make that the current topic and walk it as this step says, its own side-tracks included. When it is done, step 5 makes the topic it left current again; say in one line which topic the walk resumes at and its open decision, then ask that decision.
- **Stopping.** An answer that asks to stop ends the walk: `$STATE` keeps the current topic and its open decision, and the next `/idleflow:refine` resumes there. Tell the human so.

## 5. Recording a decision

As soon as each decision is answered:

1. **The PRD.** An option that builds something adds a "Must do (v1)" item in the template's form: `- <observable capability> — done when: <how a human checks it>`, followed by ` — why: <the human's reason>` when they gave one. Leaving the case out adds a "Will not do" item: `- <the thing> — <the human's reason, or else the case it answers and its rank>`. When the decision changes an existing item, edit that item instead. Change nothing else in the PRD.
2. **The milestone box.** For a "Must do" item, add `- [ ] <the capability> — done when: <how a human checks it>` to the "Milestones" section of the progress file, under the milestone whose result it belongs to, judged from its title and boxes; when none fits, under the last milestone with an open box, and name that milestone to the human. A "Will not do" item gets no box.
3. **The index.** Run `bash "$RUN" docs`, which recounts the index's milestones block from the progress file. Update by hand any counts the index carries outside its generated blocks. `docs` also regenerates generated blocks of other Markdown files; commit only the index from it, and name those other files once in the end message.
4. **The edge case.** In `$EDGE`, change the entry's mark from `[new]` to `[planned]` or `[declined]`, and add under it `- decision: <the option taken> — <date> — reason: <the human's words | none given>`, and, when there was pushback, `- pushback: <the conflict> — <URL> — kept: <the human's call>`. Update the counts in the header.
5. **The state.** Set `open decision:` to `none` in `$STATE`. When the topic's last decision is recorded, move it to "Done" with its mark and the date; then, when `returns to:` holds a line, the last one becomes the current topic with its open decision and is removed; otherwise the first topic of the queue becomes current and is removed from the queue. Until then, Current stays as it is.
6. **Commit** as below, with a subject that says what was decided.

Then tell the human in one line what was recorded and where, and go on with the next decision or topic.

## Committing

Right before each commit, run `git status --porcelain --` on the PRD, the progress file, the index, `$EDGE` and `.gitignore` again, and for each file listed read `git diff -- <file>` and compare it with the lines this command wrote since its last commit. When a file holds changes this command did not make, ask with step 1's two answers, or stop with step 1's message when no human is present; when such a change is in a file this command also changed, stop with step 1's message.

Commit the docs this command changed, alone: stage each by name, the PRD, the progress file, the index and `$EDGE` among them, skip any git ignores (`git check-ignore -q <path>`), and `git commit -m "<subject>" -- <those paths>`. The subject follows `bash "$RUN" commit-style`: `conventional` uses `docs: <what changed>`, `plain` a plain sentence in the repo's own style. Add the `Co-Authored-By` trailer only when `CLAUDE.md` says `co_author_claude: yes`; add no other line that credits an assistant or links a session. Never commit `$STATE`. When every path is ignored, commit nothing and say so once.

## 6. The end

When `Current` and `Queue` are both empty, tell the human: how many topics were decided, how many became "Must do" and how many "Will not do" items, the side-tracks added, the commits made, the milestones that gained boxes, and any other Markdown files whose generated blocks `bash "$RUN" docs` regenerated and this command left uncommitted. Then `Next: /idleflow:feature "Milestone <n>: <title from the progress file>"`, for the first milestone with an open box.

## Rules

- Never decide for the human: under `asking: autopilot` or with no human present, the walk does not run.
- One decision per question; background goes in the message before it.
- Every fact said about an edge case has its source URL beside it, from `$EDGE`.
- Never change a PRD line the human did not decide on in this walk.
- No meta commentary in any file: state the decision and its reason, never how a line came to be.
