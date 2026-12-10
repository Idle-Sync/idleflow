---
description: "Set or change this repo's readability mode: repo, balanced, explicit or idiomatic."
disable-model-invocation: true
argument-hint: "[repo|balanced|explicit|idiomatic]"
allowed-tools: Read, Write, Edit, Bash, AskUserQuestion
---

Read `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md` now (plain language, `language:`, `tone:`, `explain:`).

Plugin root: `${CLAUDE_PLUGIN_ROOT}`.

0. `bash "${CLAUDE_PLUGIN_ROOT}/scripts/idleflow-run.sh" migrate`. If it exits non-zero, show its message and stop.
1. If `.idleflow/conventions.md` does not exist, copy `${CLAUDE_PLUGIN_ROOT}/templates/conventions.md` there.
2. If `$ARGUMENTS` is `repo`, `balanced`, `explicit` or `idiomatic`, use it. Otherwise ask one AskUserQuestion with the options, their order and the `preview` that **Readability mode** in `${CLAUDE_PLUGIN_ROOT}/procedures/repo-setup.md` gives (search the file for that heading; read only that part). `idleflow-run.sh loc` failing outside a git repo counts as no code.
3. Replace the `mode: <old>` line under "## Readability mode" with `mode: <choice>`.
4. Reply with one line: `Readability mode: <choice> (saved in .idleflow/conventions.md)`.
