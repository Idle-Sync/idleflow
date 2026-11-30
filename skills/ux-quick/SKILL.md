---
name: ux-quick
description: "The light, fast form of /idleflow:ux, for one page or one journey. Walks it in the running app the way its end users would, at phone and desktop width, and shows the top findings as an artifact first, each with its screenshot, its fix and the ux-craft practice behind it; then you keep the findings or build the fixes on a branch of their own. No full journey audit and no fix run. Usage: /idleflow:ux-quick <the page or journey>"
argument-hint: "<the page or journey>"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, Agent, AskUserQuestion
---

# UX quick

```
PLUGIN="<plugin root>"               # two folders above this skill's base directory; keep the quotes
RUN="$PLUGIN/scripts/run.sh"
```

Read `$PLUGIN/procedures/quick.md` now: its rules apply at every step below. How you talk to the human: `$PLUGIN/procedures/talking.md`. How a page or journey is walked, what counts as a finding and how severe it is: `$PLUGIN/procedures/ux-review.md`; read it now. Nothing in the project's code changes before step 4.

## 1. Start

When `/idleflow:ux` passed this run on, it has started already, and `ID` is the id its `new` printed: go on from the next paragraph. Otherwise `bash "$RUN" ui`. On `no`, tell the human the repo has no screens an end user uses and stop. `ID=$(bash "$RUN" new --audit ux-quick)` (a run that builds nothing; `new` parks a run left active and refuses while another session may still build it, as `commands/feature.md` step 0 says), then `bash "$RUN" modes` and note whether the project is prototyping, as `procedures/quick.md` says.

Where the app is served: as `commands/ux.md` step 2.1 says (an approved `preview`, started with `bash "$RUN" preview main start`, or the address of the app the human runs on this machine, `localhost` only).

**Stopping early.** Wherever this skill stops after its run has started (its own `new`, or the run `/idleflow:ux` passed on) and before step 4, `bash "$RUN" preview main stop` when step 1 started it, then `bash "$RUN" finish needs-human`, so no run is left active and no preview keeps running.

## 2. The walk

One page or one journey, the one the arguments name; when they name none, ask which. Walk it yourself with the browser tool this session has, as `procedures/ux-review.md` says, at phone width (390px) and desktop width (1440px), as an end user who has never seen the product. Save each screenshot to `.idleflow/runs/active/review/ux-quick/`. With no browser tool, say so and stop: nothing can be walked.

Keep the top findings, at most five, worst first. For each: the step, what the end user meets, its severity, its cause in the code (the file), the fix, and the practice from `$PLUGIN/skills/ux-craft/SKILL.md` behind the fix, by name (`ux-craft: <topic> — <practice>`). `bash "$RUN" preview main stop` when step 1 started it.

## 3. The findings as an artifact

Write `.idleflow/runs/active/review/ux-quick.md` with the findings, and one page beside it that shows each finding with its screenshot, its fix and its practice. Show the page as **Showing something visual** says, and tell the human each finding in one line.

## 4. Keep or build

Ask **Keep it as an artifact** / **Build it in the code** as `procedures/quick.md` **Artifacts first** says.

- **Keep it as an artifact**: `bash "$RUN" finish done`. The trail names `.idleflow/runs/<ID>/review/` and `/idleflow:quick <the path of ux-quick.md there>` as the command that builds the fixes later.
- **Build it in the code**: `bash "$RUN" finish done`, then follow `$PLUGIN/skills/quick/SKILL.md` with `.idleflow/runs/<ID>/review/ux-quick.md` as the ask: each finding gone from its step at both widths is its acceptance.

The trail, as `procedures/quick.md` says, adds `/idleflow:ux <the journey>` as the full command that walks every journey and fixes through a full run.
