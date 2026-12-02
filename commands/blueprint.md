---
description: "Save a blueprint of one reusable part of this project, a feature or mechanism worth having again later: what it does and for whom, its flows, rules, states over time, edge cases, what it keeps, the outside services it needs by role, the lessons learned building it, and plain-language test cases, with no code and no stack. Kept in your personal library for any project, and in the repo on your yes. Build from one later with /idleflow:feature <the blueprint's path>. Usage: /idleflow:blueprint <the part to save>"
argument-hint: "<the part to save>"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, Agent, AskUserQuestion
---

Read `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md` now (plain language, `language:`, `tone:`, `explain:`).

You set up and save the blueprint; `idleflow:blueprinter` writes it. Spawn it as `commands/feature.md` **Spawning an agent** says (`bash "$RUN" agent blueprinter` first).

```bash
RUN="${CLAUDE_PLUGIN_ROOT}/scripts/run.sh"     # keep the quotes: the path may contain spaces
LIBRARY="$(bash "$RUN" path blueprints)"     # the human's own library, outside every repo, in this OS's form
```

## 1. Which part

The argument names the part; without one, ask the human which part to save. Name the file from what the part does: lowercase words joined by hyphens. When `$LIBRARY/<name>.md` exists, show its first lines and ask: **Replace it** / **Save as a new name** (ask for the name) / **Stop**.

## 2. Write it

`mkdir -p "$LIBRARY"`. Spawn `idleflow:blueprinter` with: the repo root, the part as the human named it, `${CLAUDE_PLUGIN_ROOT}/templates/blueprint.md`, the output path `$LIBRARY/<name>.md`, the lessons file (`bash "$RUN" path lessons`) and `progress.md` (`bash "$RUN" path progress`) when they exist, and `Check with: bash "<absolute path of run.sh>" blueprint-check <the output path>`.

Then run `bash "$RUN" blueprint-check "$LIBRARY/<name>.md"` yourself:
- exit 2 (no file): re-spawn once with the same prompt; still none, tell the human and stop;
- exit 1: send its lines back to the blueprinter once to rewrite; lines still listed after that go to the human, who decides whether they stay.

## 3. Save it

Tell the human the path, the counts from the reply, and the open questions. Ask: **Also keep a copy in this repo** (`idleflow-docs/blueprints/<name>.md`, committed for the team) / **Library only**. For the copy: `mkdir -p "$(bash "$RUN" path docs)/blueprints"`, copy the file there, stage it by name, commit `docs: blueprint of <the part>`.

Then say how to build from it later, here or in another project: `/idleflow:feature <the blueprint's path>`.
