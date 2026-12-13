---
name: quick
description: "The light form of /idleflow:feature and /idleflow:fix for prototypes and small changes: preview, spike or build, with one correctness check."
argument-hint: "<what to build or fix, or a kept preview's path>"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, Agent, AskUserQuestion
---

# Quick

```
PLUGIN="<plugin root>"               # two folders above this skill's base directory; keep the quotes
RUN="$PLUGIN/scripts/idleflow-run.sh"
```

Read `$PLUGIN/procedures/quick.md` now: its step-up check, first question, previews, guard rails and trail apply at every step below. How you talk to the human: `$PLUGIN/procedures/talking.md`.

You build this change yourself, in the main checkout, on its own branch. The same steps run for a `care: blitz` run of `/idleflow:feature` or `/idleflow:fix` (`procedures/modes.md` **Blitz**), and for a `care: mvp` run whose classifier found low-risk work of size S or M with no new dependency (`procedures/modes.md` **MVP**), with the additions named below.

The ask: the skill's arguments, or the issue a full command passed on. A URL: fetch it as `commands/feature.md` says. The path of a kept preview (a page a light skill made, notes beside it): the preview is the spec; once the run has started, go through step 2, then to **Build**.

## 1. Start

When a full command passed this run on, it has started, `issue.md` holds the ask, and `CARE` is the `care:` line of `.idleflow/conventions.md` (`mvp` when missing): skip to step 2. Otherwise:

```
bash "$RUN" migrate
bash "$RUN" trim conventions --check  # one line when the conventions file can be slimmed
```

When `migrate` moved something, repeat its lines to the human. When `trim conventions --check` printed a line, ask as **Slim conventions** in `procedures/feature-0-start.md` says, before `new`.

```
ID=$(bash "$RUN" new "quick-<short-slug-from-the-ask>")
bash "$RUN" modes                    # add --asking <mode> when the human named one
```

`new` parks a run left active, and refuses while another session may still build it (`commands/feature.md` step 0, `procedures/feature-0-start.md`): show its message and stop. Note the care `modes` printed as `CARE`, and whether the project is prototyping (`CARE` is `blitz`, or the human said so). Then `bash "$RUN" modes --care blitz` (same `--asking`). When it prints `care: normal`, `learning: shadow` is in force: tell the human in one line, write the ask to `.idleflow/runs/active/issue.md`, run the block of `$PLUGIN/procedures/feature-0-start.md` without `new` and `modes`, plus the rest of that file after the block, then follow `commands/feature.md` (or `commands/fix.md` for a fix) from step 1 with this run, and nothing below. Otherwise write the ask to `.idleflow/runs/active/issue.md`. When `.idleflow/conventions.md` is missing and `bash "$RUN" purpose` prints `unset`, ask the question of **A repo with no setup** (`$PLUGIN/procedures/feature-0-start.md`) first. On the purpose `oneoff` follow that file's **The one-off way**: no R1, nothing of idleflow's committed. Otherwise, when `.idleflow/conventions.md` is missing, run R1 of `$PLUGIN/procedures/repo-setup.md` first and commit what it wrote, in the format `bash "$RUN" commit-style` prints; under the purpose `solo` nothing is committed (`.idleflow/` stays out of git).

## 2. Read, then step up

Read `.idleflow/conventions.md`, the lessons for the files the change touches (`bash "$RUN" lessons <paths>`, once found) and the debt file entries (`bash "$RUN" path debt`) whose `where:` the ask touches. Find the code yourself with Grep and Read; no explorer runs. Then the step-up check of `procedures/quick.md`. On **The full command**: `bash "$RUN" modes --care <CARE, or normal when CARE is below normal>` (the run's `--asking`). When this skill started the run, run the block of `$PLUGIN/procedures/feature-0-start.md` without `new` and `modes`, plus the rest of that file after the block, as `$PLUGIN/procedures/feature-0-resume.md` does. Then follow `commands/feature.md` (or `commands/fix.md` for a fix) from step 1 with this run and `issue.md`; an MVP run passed on after its classifier already has `context.md` and its classification, so it goes on from step 2 after the classifier.

## 3. The first question

As `procedures/quick.md` says. **Preview it first** → step 4, **Spike it** → step 5, **Build it** → step 6.

## 4. Preview

Make the preview for the kind of change as `procedures/quick.md` **The preview by kind of change** says, in `.idleflow/runs/active/preview/`; for a screen, follow `$PLUGIN/skills/design-quick/SKILL.md` steps 2 and 3 for the mock. Show it, change it as the human asks, then ask **Keep it as an artifact** / **Build it in the code** as **Artifacts first** says.

- **Keep it as an artifact**: write `.idleflow/runs/active/preview/notes.md`: the ask, what the human approved, every change they asked for. `bash "$RUN" finish done`; the preview is now under `.idleflow/runs/<ID>/preview/`. The trail names that folder and the command to build it later: `/idleflow:quick <the folder's path>`.
- **Build it in the code**: the approved preview is the spec. Go to step 6.

## 5. Spike

As `procedures/quick.md` **Spike it** says. On **Build it**, go to step 6 with `spike.md` beside the ask. On **Stop here**, `bash "$RUN" finish done`; the trail names `spike.md` under `.idleflow/runs/<ID>/`.

## 6. Build

1. **Commands and services.** `bash "$RUN" commands`: ask about each `unapproved` line as `commands/feature.md` step 0 **Repo commands** says (`procedures/feature-0-start.md`). When `bash "$RUN" get services` is not empty, run that step's services check (**The services the tests need** there). With an approved gate (`bash "$RUN" get gate`), take its baseline: `bash "$RUN" repo-gate base`.
2. **A branch of its own.** Note `BASE=$(git rev-parse HEAD)`, then `bash "$RUN" blitz` creates `idleflow/<run id>/blitz` from the checkout and switches to it; it refuses while tracked files have uncommitted changes (show its message and stop).
3. **Build.** Write the change as the ask says; with a preview, until the change does what it shows. Commit as you go, in the format `bash "$RUN" commit-style` prints, with the repo's attribution rule (`co_author_claude` in `AGENTS.md` or `CLAUDE.md`).
   - Keep a list of everything you skip or let through, each with where it is: a path with no test, a shortcut, missing error handling, a structure that will need refactoring, any known bug.
   - **Inconsistent results.** A result that differs between settings that should give the same one, or any failure you fix, is traced to its cause in the code first; never rerun it until it passes, skip it or loosen the check. Fix it at the cause and name the cause in the fix's commit message. Only under `care: blitz` or `mvp` may you work around it instead, and the workaround goes on the list as a shortcut naming the cause it skips and the lasting fix.
   - For a fix (`/idleflow:fix` passed it on, or the ask reports a bug), the first commit is a regression test that fails before the change, as `commands/fix.md` says.
   - Under `care: mvp` (`bash "$RUN" get care`), also add tests for each feature the change adds or changes, covering its main flows (happy path and obvious failure) as `procedures/quick.md` **MVP mode** says; a flow you cannot test goes on the list as an untested path.
   - After each commit, `bash "$RUN" quick-check`: exit 1 means the change outgrew the light way: step up as `procedures/quick.md` **Step up** says, its `quick-check:` lines as evidence, once per run (after **Keep it quick**, a later exit 1 goes into the trail, not asked again); exit 2 means nothing could measure it: the trail says so and the step-up is judged from the code.
4. **Check that it runs.** `bash "$RUN" repo-gate main --quick` with an approved `gate_quick`, else `bash "$RUN" repo-gate main`. A new failure you can fix: fix and check again; one you cannot: a known bug on the list. A failure whose output shows a cause outside the change: say so in the trail, leave it off the list. With no approved gate: the trail says nothing checked it runs, and the list gets an untested path for the whole change. With a preview, check each runnable thing it shows by running it and comparing.
5. **Seen in the browser**, when the change has a screen: with a screen preview or a `ux-quick.md` findings file as the spec, serve the app (an approved `preview` through `bash "$RUN" preview main start`, or the address of the app the human runs on this machine, as `commands/ux.md` step 2.1 says) and walk the changed screen with the browser tool at phone and desktop width, against the mock or each finding's step. Fix each difference and walk again; one you cannot fix goes on the list. `bash "$RUN" preview main stop` when done. With no browser tool or no address: the trail says nothing saw the screen, and the list gets an untested path for it.
6. **One correctness check.** Spawn `idleflow:review-correct` as `commands/feature.md` **Spawning an agent** says, in quick mode, with `Quick check: <the main checkout's path> <BASE>`, the `issue.md` path, the preview folder or `spike.md` when there is one, the gate command or `Repo gate: none`, and the output path `.idleflow/runs/active/review/quick-correct.md`.
   - Fix each `blocking` finding once and rerun steps 4 and 5; every other finding, and a blocking one the fix did not clear, goes on the list. No second round.
   - Under `care: mvp` this check is required, and an uncleared blocking finding never goes on the list: step up to the full command as `procedures/quick.md` **Step up** says, that finding as evidence, with no **Keep it quick**.
   - Under `care: mvp`, a change to a screen (the classifier's `ui: true`, or a screen the change touches) also gets `idleflow:review-design` in quick mode, spawned the same way beside the correctness check, with the design system path (`bash "$RUN" path design-system`), the `procedures/design.md` path, the commands `bash "<absolute path of idleflow-run.sh>" preview main start` and `... preview main stop` when the repo has an approved preview, and the output path `.idleflow/runs/active/review/quick-design.md`; its blocking findings are fixed and stepped up the same way.
   - Under `asking: pair`, this is the run's one checkpoint, before the debt is written.
7. **Write the debt.** For each list item, add an entry to the debt file (copy `$PLUGIN/templates/debt.md` first when missing) in the template's form, with this run's id. Commit it alone: `docs: record what the quick run skipped`, in the commit format in force.
8. **Finish.** Under a purpose `solo` or `oneoff`, first rename the branch the way the repo's own are named, since a merge puts its name in the history: `git branch -m <new name>`, then `bash "$RUN" set blitz_branch '"<new name>"'`. Then the **Plugin gaps** question of `commands/feature.md`, as before every `finish` of this run; then `bash "$RUN" finish done`, leaving the checkout on the branch so the human can try the change. A run that stops earlier (a refusal, the human's stop) finishes `needs-human` the same way and is started again, not resumed: it has no plan.

## 7. The trail

As `procedures/quick.md` **The trail** says. First every choice made for an absent human (`bash "$RUN" decided --list <run id>`, which finds the run wherever it is), each with its reason and the options it turned down. For a build: the branch and how to bring it in (`git switch <the branch the run started from> && git merge <the branch>`), one line saying correctness and structure come later (under `care: mvp`: the main flows are tested and reviewed, the rest is in the debt file), each debt entry in one line, and `/idleflow:feature <the ask>` as the command that gives the change the full pipeline.
