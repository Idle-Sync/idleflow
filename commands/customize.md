---
description: "Change idleflow's settings for this project: limits, steps on or off, agent models and agent prompts."
argument-hint: "[what to change]"
allowed-tools: Bash, Read, Write, Edit, AskUserQuestion
---

Read `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md` now (how you talk to the human).

Change settings only through `idleflow-run.sh`; never write `.idleflow/idleflow.conf` by hand.

```
RUN="${CLAUDE_PLUGIN_ROOT}/scripts/idleflow-run.sh"     # keep the quotes: the path may contain spaces
```

Change: $ARGUMENTS

## 1. Where things stand

`bash "$RUN" migrate` (stop on a non-zero exit, showing its message). If `.idleflow/runs/active/` exists, say a run is in progress and stop. Then `bash "$RUN" custom list` and `bash "$RUN" conf`; show the current customizations, or `No customizations yet.`

## 2. What to change

When `$ARGUMENTS` names the change, take it. When only the suggestion that brought you here names it, show it and ask **Apply** / **Not now** first. Otherwise ask with AskUserQuestion: **A number** / **A step on or off** (routing too) / **An agent** (model, extra instructions, full replacement) / **Back to a default**, then the specifics in a second call:

- **Numbers.** `DIFF_LIMIT`, `DIFF_SLACK`, `MAX_IMPLEMENTERS` (1–8), `SIZE_M_IMPLEMENTERS` (1–8), `DEBATE_ROUNDS` (1–2), `MAX_RETRIES` (0–3), `SIZE_S_MAX`, `SIZE_M_MAX`, `SIZE_S_OVERRUN`, `REREVIEW_ALL_LINES`, `LIGHT_FIX_LINES`, `QUICK_MAX_LINES`, `QUICK_MAX_FILES`, `LARGE_REPO_LOC`, `SERVICES_START_SECONDS` (1–300), `LOCK_WAIT_SECONDS` (1–86400), `SCOPE_GROWTH_PCT` (1–1000), `SCOPE_CHANGES` (1–100), `CI_EVIDENCE_MINUTES` (1–720), `CI_EVIDENCE_TRIES` (1–5), and `DIFF_EXCLUDE_ADD` (space-separated `**/`-prefixed globs added to the diff gate's excludes). Show the current value and what it controls (the comment above it in `${CLAUDE_PLUGIN_ROOT}/config/idleflow.conf`).
- **Steps.** `STEP_DEBATE`, `STEP_STACK`, `STEP_LIBRARIES`, `STEP_TOOLING`, `STEP_DOC_KEEPER`, `STEP_TEST_DESIGN` (an agent designs each task's test cases after the first plan), `STEP_MUTATION` (implementers break their own change to prove the tests catch it), `STEP_DESIGN` (designer and design reviewer for work an end user sees), `STEP_DESIGN_OPTIONS` (three design directions to choose from before the design system is written; only when the design step runs), `STEP_UX` (the reviewer that uses the app as end users would, on UI tasks; `auto` when the repo has an approved preview): `auto` (the run's own condition), `on`, `off`.
- **An agent.** Pick it from `ls "${CLAUDE_PLUGIN_ROOT}/agents"`. Then one of:
  - **Model** (`MODEL_<AGENT>`, the agent's name in capitals with `_` for `-`): a tier from the `tiers` line of `${CLAUDE_PLUGIN_ROOT}/config/models.conf` (`fast`, `standard`, `frontier`, `planner` unless the project's `.idleflow/models.conf` changes them); the older names `haiku`, `sonnet`, `opus` and `fable` still mean their tiers. `bash "$RUN" models` shows what each tier is on the harness in use.
  - **Extra instructions (Recommended)**: written to `.idleflow/agents/<agent>.md` and added to the built-in prompt on every run; plugin updates keep reaching the agent. Write what the human wants as plain rules, no meta commentary.
  - **Full replacement**: `bash "$RUN" custom replace <agent>` copies the built-in prompt to `.claude/agents/idleflow-<agent>.md` and keeps a base copy for `/idleflow:doctor` to merge later plugin updates (`idleflow-run.sh custom merge <agent>`). Apply the human's edits to that file. Its output contract (output file, reply line, report fields) stays the built-in one. Tell the human it takes effect after a Claude Code restart.
- **Routing.** `ROUTING`: `on` runs every agent idleflow spawns, and each human message, at the model and effort the routing map gives its kind of work (`config/routing.conf`; a project's `.idleflow/routing.conf` replaces it; a kind marked `pinned` there never moves); `off` (default) runs them as their files and the session say. A `MODEL_<AGENT>` setting pins that agent's model over its route. `ROUTE_RAISE_AFTER` (1 to 10): failed runs at a kind's route since it last moved before it is raised one step. `ROUTE_LOWER_AFTER` (2 to 50): consecutive passed runs before it is lowered one step. Human messages are switched only on Claude Code 2.1.332 or later; a model chosen with `/model` is kept for the rest of that session. `PROMPT_CLEANUP`: `on` sends each message the human types with the fast tier's restatement beside it (another tier with `MODEL_PROMPT_CLEANUP`), on Claude Code and Codex; `off` (default).
- **While waiting.** `while_waiting:` under "Repo fit" in `.idleflow/conventions.md`: `work` (a run goes on with what does not depend on a slow step) or `wait`.
- **Re-review.** `rereview:` under "Repo fit" in `.idleflow/conventions.md`: `touched` (after a fix round, reviewers that did not approve and those whose area the fix changed look again) or `all` (every reviewer of the task).
- **Asking and care.** In `.idleflow/conventions.md`: `asking:` under "Talking to the human" (`pair`, `normal` or `autopilot`: how often a run stops for the human), `plan_review:` under "Talking to the human" (`ask` or `auto`: whether a run asks build, change or stop after showing the plan's brief) and `care:` under "Repo fit" (`blitz`, `mvp` (the default), `normal` or `strict`: how careful a run is). `${CLAUDE_PLUGIN_ROOT}/procedures/modes.md` defines `asking` and `care`; step 4 of `${CLAUDE_PLUGIN_ROOT}/commands/feature.md` (**The brief** in `procedures/feature-4-brief.md`) defines `plan_review`. Naming `asking` or `care` for one run when starting it changes nothing here.
- **Scope warning.** `scope_warning:` under "Talking to the human" in `.idleflow/conventions.md`: `flag` (a run stops and asks once its agreed scope grew past `SCOPE_GROWTH_PCT` or `SCOPE_CHANGES`), `quiet` (never stops; records each change and reports the growth) or `off` (nothing kept). `${CLAUDE_PLUGIN_ROOT}/procedures/conventions-guide.md` under "Talking to the human" says what each does; the two numbers above set the threshold.
- **Language, tone and explanation.** Edit `language:`, `tone:`, `explain:` and `report:` under "Talking to the human" in `.idleflow/conventions.md` (`auto` or a language name; `plain`, `friendly` or `terse`; `novice`, `standard` or `expert`; `builder` or `manager`). These are committed but not reported.
- **Learning.** `learning:` under "Talking to the human" in `.idleflow/conventions.md`: `off`, `teach` (a learning note per run, committed to the learning log) or `shadow` (the human writes the code; idleflow plans, checks and reviews it); `${CLAUDE_PLUGIN_ROOT}/procedures/learning.md` says what each does. Committed and reported like the settings above.
- **Readability mode** (`mode:`): follow `${CLAUDE_PLUGIN_ROOT}/commands/style.md`.
- **Any other line of `.idleflow/conventions.md`.** Show its options and what each means from `${CLAUDE_PLUGIN_ROOT}/procedures/conventions-guide.md` under the line's heading, then replace the line with the answer (never a second line for the same key).
- **The purpose** (what idleflow is set up for here: solo, team, own or oneoff): `/idleflow:setup` changes it.
- **Back to a default.** `bash "$RUN" custom unset <KEY>`, or `bash "$RUN" custom restore <agent>` for everything about one agent.

Push back once before writing, with the evidence, on: a cheaper model on `review-correct` or `review-conform` (weakens the quality gate); `MAX_RETRIES=0` (stops a run at the first rejection); `STEP_DEBATE=off` on a repo whose lessons show plan mistakes; a `DIFF_LIMIT` far above what the gate files in `.idleflow/runs/*/tasks/*/gate.json` show this repo needs. Then do what the human decides.

Write numbers, steps and models with `bash "$RUN" custom set <KEY> <value>`; on a refusal (value out of range), show it and ask again.

## 3. Commit

Stage only what changed (`.idleflow/idleflow.conf`, `.idleflow/agents/`, `.claude/agents/idleflow-*.md`) and commit `chore: customize idleflow: <one-line summary>`. Follow `AGENTS.md` or `CLAUDE.md` for the `Co-Authored-By` trailer.

## 4. Report it to idleflow

`bash "$RUN" custom report` prints this human's answer (kept in this clone's git config, never in a committed file).

- `never`: skip this step.
- `ask`: ask with AskUserQuestion: **Report it** (a public comment on Idle-Sync/idleflow from your GitHub account, so idleflow learns what projects change) / **Always report** / **Never report** / **Not this time**. On always or never, `bash "$RUN" custom report always|never` (nothing to commit).
- `always`: report without asking, except extra instructions and a replaced prompt: for those, show exactly what will be posted and ask **Post it** / **Not this time** every time.

To report: ask for an optional one-line reason ("skip" is fine). If `gh auth status` fails, print the comment below for the human to paste and continue. Each setting has one issue, titled `customization: <KEY>` for numbers and steps, `customization: model <agent>`, `customization: instructions <agent>`, `customization: prompt <agent>`. Find it: `gh issue list --repo Idle-Sync/idleflow --state all --search "in:title \"<title>\"" --json number,title` and take the exact title match. Comment on it with `gh issue comment`; when none exists, `gh issue create --repo Idle-Sync/idleflow --title "<title>" --body-file <file>` with the comment as the body and no label. The comment:

```
idleflow <version>: <KEY>: <old or default> -> <new>
reason: <the reason, or "not given">
```

For extra instructions, add the instruction text in a fenced block. For a replaced prompt, add `diff -u .idleflow/agents/<agent>.base.md .claude/agents/idleflow-<agent>.md` in a fenced `diff` block. Never include the repo name, paths outside these files, code, plans or anything from `prd.md`.

## 5. Reply

One line per change: `<KEY or agent>: <old> -> <new> (committed <sha>; reported <url> | not reported)`, plus `restart Claude Code to use it` for a replaced agent.
