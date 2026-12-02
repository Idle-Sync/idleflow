---
name: quick
description: "The light, fast form of /idleflow:feature and /idleflow:fix, for prototypes and small changes. Asks first whether to preview the change, spike it or build it; a preview is an artifact of the surface the change touches, a spike is throwaway code outside the project, and a build is real code on a branch of its own with the repo's gate, one correctness check and a debt-file entry for each thing skipped. No explorer, planner, debate, worktrees, second reviewer or retro. Offers the full command when the change is too big or risky. Usage: /idleflow:quick <what to build or fix, or the path of a kept preview>"
argument-hint: "<what to build or fix, or a kept preview's path>"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, Agent, AskUserQuestion
---

# Quick

```
PLUGIN="<plugin root>"               # two folders above this skill's base directory; keep the quotes
RUN="$PLUGIN/scripts/run.sh"
```

Read `$PLUGIN/procedures/quick.md` now: the step-up check, the first question, the previews, the guard rails and the trail it defines apply at every step below. How you talk to the human: `$PLUGIN/procedures/talking.md`.

You build this change yourself, in the main checkout, on a branch of its own. That is the one place idleflow's orchestrator writes code; a `care: blitz` run of `/idleflow:feature` or `/idleflow:fix` runs these same steps (`procedures/modes.md` **Blitz**), and so does a `care: mvp` run whose classifier found low-risk work of size S or M with no new dependency (`procedures/modes.md` **MVP**), with the additions its steps below name.

The ask: the skill's arguments, or the issue a full command passed on. When it is a URL, fetch it as `commands/feature.md` says. When it is the path of a kept preview (a page a light skill made, with its notes beside it), the preview is the spec: once the run has started, go through step 2, then to **Build**.

## 1. Start

When a full command passed this run on, it has started already, `issue.md` holds the ask, and `CARE` is the `care:` line of `.idleflow/conventions.md` (`mvp` when it has none): skip to step 2. Otherwise:

```
bash "$RUN" migrate
ID=$(bash "$RUN" new "quick-<short-slug-from-the-ask>")
bash "$RUN" modes                    # add --asking <mode> when the human named one
```

`new` parks a run left active, and refuses while another session may still build it, as `commands/feature.md` step 0 says: show its message and stop. Note the care `modes` printed as `CARE`, and whether the project is prototyping: `CARE` is `blitz`, or the human said so. Then `bash "$RUN" modes --care blitz` (with the same `--asking`): this run builds in one pass. When it prints `care: normal` instead, `learning: shadow` is in force: tell the human in one line, write the ask to `.idleflow/runs/active/issue.md`, run the block of `$PLUGIN/commands/feature.md` step 0 without `new` and `modes` and the rest of that step that follows the block, then follow `commands/feature.md` (or `commands/fix.md` for a fix) from step 1 with this run, and nothing below. Otherwise write the ask to `.idleflow/runs/active/issue.md`. When `.idleflow/conventions.md` is missing, run R1 of `$PLUGIN/procedures/repo-setup.md` first and commit what it wrote, in the commit format `bash "$RUN" commit-style` prints.

## 2. Read, then step up

Read `.idleflow/conventions.md`, the lessons that apply to the files the change touches (`bash "$RUN" lessons <paths>`, once you have found them) and the entries of the debt file (`bash "$RUN" path debt`) whose `where:` the ask touches. Find the code the change touches yourself, with Grep and Read; no explorer runs. Then the step-up check of `procedures/quick.md`. On **The full command**, `bash "$RUN" modes --care <CARE, or normal when CARE is below normal>` (with the run's `--asking`). When this skill started the run itself, run the block of `$PLUGIN/commands/feature.md` step 0 without `new` and `modes`, and the rest of that step that follows the block, as its **Resuming** bullet does. Then follow `commands/feature.md` (or `commands/fix.md` for a fix) from step 1, with this run and `issue.md`; an MVP run passed on after its classifier already has `context.md` and its classification, so it goes on from step 2 after the classifier instead.

## 3. The first question

As `procedures/quick.md` says. **Preview it first** goes to step 4, **Spike it** to step 5, **Build it** to step 6.

## 4. Preview

Make the preview for the kind of change, as `procedures/quick.md` **The preview by kind of change** says, in `.idleflow/runs/active/preview/`; for a screen, follow `$PLUGIN/skills/design-quick/SKILL.md` steps 2 and 3 for the mock. Show it, change it as the human asks, then ask **Keep it as an artifact** / **Build it in the code** as **Artifacts first** says.

- **Keep it as an artifact**: write `.idleflow/runs/active/preview/notes.md`: the ask, what the human approved and every change they asked for. `bash "$RUN" finish done`; the preview is now under `.idleflow/runs/<ID>/preview/`. The trail names that folder and the command that builds it later: `/idleflow:quick <the folder's path>`.
- **Build it in the code**: the approved preview is the spec. Go to step 6.

## 5. Spike

As `procedures/quick.md` **Spike it** says. On **Build it**, go to step 6 with `spike.md` beside the ask. On **Stop here**, `bash "$RUN" finish done`; the trail names `spike.md` under `.idleflow/runs/<ID>/`.

## 6. Build

1. **Commands and services.** `bash "$RUN" commands`: for each `unapproved` line, ask as `commands/feature.md` step 0 **Repo commands** says. When `bash "$RUN" get services` is not empty, the services check of that step. When the run has a gate (`bash "$RUN" get gate`, approved), its baseline: `bash "$RUN" repo-gate base`, so a failure the checkout already had is never this change's.
2. **A branch of its own.** `bash "$RUN" blitz` creates `idleflow/<run id>/blitz` from the checkout and switches to it; it refuses while tracked files have uncommitted changes (show its message and stop). Note `BASE=$(git rev-parse HEAD)` before it.
3. **Build.** Write the change as the ask says; with a preview, until the change does what the preview shows. Commit as you go, in the format `bash "$RUN" commit-style` prints and with the repo's attribution rule (`co_author_claude` in `CLAUDE.md`). Keep a list of everything you skip or let through: a path with no test, a shortcut, missing error handling, a structure that will need refactoring, any bug you know of, each with where it is. When the run is a fix (`/idleflow:fix` passed it on, or the ask reports a bug), the first commit is a regression test that reproduces the failure and fails before the change, as `commands/fix.md` says. Under `care: mvp` (`bash "$RUN" get care`), the build also adds tests for each feature the change adds or changes, covering its main flows: the happy path and the obvious failure, as `procedures/quick.md` **MVP mode** says; a flow the build cannot test goes on the list as an untested path. After each commit, `bash "$RUN" quick-check`: when it exits 1 the change has outgrown the light way, so step up as `procedures/quick.md` **Step up** says, with its `quick-check:` lines as the evidence, once per run (after **Keep it quick**, a later exit 1 goes into the trail and is not asked again); when it exits 2 nothing could measure the change, so the trail says so and the step-up is judged from the code.
4. **Check that it runs.** `bash "$RUN" repo-gate main --quick` when the run has an approved `gate_quick`, else `bash "$RUN" repo-gate main`. A failure the baseline did not have and you can fix is fixed and checked again; one you cannot is a known bug on the list. A failure whose output shows a cause outside the change is no bug of the change: say so in the trail and leave it off the list. With no gate, or one not approved, nothing checks that it runs: the trail says so, and the list gets an untested path for the whole change. With a preview, each thing it shows that can be run is checked by running it and comparing.
5. **Seen in the browser**, when the change has a screen: with a preview of a screen or a `ux-quick.md` findings file as the spec, serve the app (an approved `preview` through `bash "$RUN" preview main start`, or the address of the app the human runs on this machine, as `commands/ux.md` step 2.1 says) and walk the changed screen with the browser tool at phone and desktop width, against the mock or each finding's step. Fix each difference and walk it again; one you cannot fix goes on the list. `bash "$RUN" preview main stop` once done. With no browser tool or no address, nothing saw the screen: the trail says so, and the list gets an untested path for it.
6. **One correctness check.** Spawn `idleflow:review-correct`, as `commands/feature.md` **Spawning an agent** says, in quick mode, with `Quick check: <the main checkout's path> <BASE>`, the `issue.md` path, the preview folder or `spike.md` when there is one, the gate command or `Repo gate: none`, and the output path `.idleflow/runs/active/review/quick-correct.md`. Fix each `blocking` finding once and run steps 4 and 5 again; every other finding, and a blocking one the fix did not clear, goes on the list. There is no second round. Under `care: mvp` this check is required, and a blocking finding the fix did not clear never goes on the list: the change steps up to the full command as `procedures/quick.md` **Step up** says, with that finding as the evidence and no **Keep it quick**. Under `care: mvp`, a change to a screen (the classifier's `ui: true`, or a screen the change touches) also gets `idleflow:review-design` in quick mode, spawned the same way and beside the correctness check, with the design system path (`bash "$RUN" path design-system`), the `procedures/design.md` path, the two commands `bash "<absolute path of run.sh>" preview main start` and `... preview main stop` when the repo has an approved preview, and the output path `.idleflow/runs/active/review/quick-design.md`; its blocking findings are fixed and stepped up the same way. Under `asking: pair`, this is the run's one checkpoint, before the debt is written.
7. **Write the debt.** For each item on the list, add an entry to the debt file (copy `$PLUGIN/templates/debt.md` first when it does not exist) in the template's form, with this run's id. Commit it alone: `docs: record what the quick run skipped`, in the commit format in force.
8. **Finish.** The **Plugin gaps** question of `commands/feature.md` step 9 comes first, as before every `finish` of this run; then `bash "$RUN" finish done`, leaving the checkout on the branch so the human can try the change at once. A run that stops before this (a refusal, a stop the human chose) finishes `needs-human` the same way, and is started again rather than resumed: it has no plan to resume from.

## 7. The trail

As `procedures/quick.md` **The trail** says. First every choice made for a human who was not there (`bash "$RUN" decided --list <run id>`, which reads the run wherever it is), each with its reason and the options it turned down. For a build: the branch and how to bring it in (`git switch <the branch the run started from> && git merge idleflow/<run id>/blitz`), one line saying correctness and structure come later (under `care: mvp`, that the main flows are tested and reviewed and the rest is in the debt file), each debt entry in one line, and `/idleflow:feature <the ask>` as the command that gives the change the full pipeline.
