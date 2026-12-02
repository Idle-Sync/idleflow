---
description: "Same pipeline as /idleflow:feature, biased for bug fixes — classifier leans S, explorer looks for the failing path and the regression test first. Usage: /idleflow:fix <bug description, issue URL, or failing test name>"
argument-hint: "<bug description or URL>"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, Agent, AskUserQuestion
---

Read `${CLAUDE_PLUGIN_ROOT}/commands/feature.md` now and follow it step by step, with three differences:

1. **Explorer prompt** adds: "This is a bug. In §1 state the reproduction (a command or test that currently fails, or how to make one). In §2 the `source:` and `sibling:` lines are required. In §4 note whether a test already covers the broken path — if not, the plan must add a regression test before the fix."

2. **Classifier prompt** adds: "This is a bug fix. Size it from the expected hand-written lines and files of the fix plus its regression test; touching several modules does not make it bigger. Most fixes are `risk: low` and `new_dependency: false`; set either only for a reason in your rules."

3. **Plan must include a regression test.** After step 3, check plan.md has:
   - an acceptance criterion that is a test reproducing the reported failure end to end (the end user's path, not only the changed function) and failing on the current code;
   - when §2 lists a `sibling:` other than `none` and a task's `cause:` is `source`, another criterion testing at least one sibling the same fix covers.

   If either is missing, send the plan back to the planner once with the missing instruction before proceeding.

Everything else (worktrees, gate, review, retry limits, merge, retro) is identical. A fix that turns out L is allowed. Under `care: mvp` the classifier's `risk` decides the way, per `procedures/modes.md` **MVP**: `risk: high`, `new_dependency: true` or size L runs the whole pipeline with these three differences; any other fix goes the light way, its regression test the first commit.

Bug: $ARGUMENTS
