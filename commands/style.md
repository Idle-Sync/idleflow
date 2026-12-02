---
description: "Set or change this repo's readability mode (repo / balanced / explicit / idiomatic) in .idleflow/conventions.md. Asked automatically on the first /idleflow run; use this to change it later."
argument-hint: "[repo|balanced|explicit|idiomatic]"
allowed-tools: Read, Write, Edit, Bash, AskUserQuestion
---

Read `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md` now (plain language, `language:`, `tone:`, `explain:`).

Plugin root: `${CLAUDE_PLUGIN_ROOT}`.

0. `bash "${CLAUDE_PLUGIN_ROOT}/scripts/run.sh" migrate`. If it exits non-zero, show its message and stop.
1. If `.idleflow/conventions.md` does not exist, copy `${CLAUDE_PLUGIN_ROOT}/templates/conventions.md` there.
2. If `$ARGUMENTS` is `repo`, `balanced`, `explicit` or `idiomatic`, use it. Otherwise ask one AskUserQuestion. When the repo has code (`bash "${CLAUDE_PLUGIN_ROOT}/scripts/run.sh" loc` above 0; failing outside a git repo counts as no code), the first option is:
   - **Match this repo (Recommended)** — write code the way the surrounding code is written: naming, comment style and density, guard shape, call style and test structure copied from the files next to the change. Pros: changes read like the rest of the codebase. Cons: carries the repo's habits forward, bad ones too. Its `preview` quotes 8–15 lines exactly from one representative source file (the largest non-test, non-generated file of the main language), `path:line` on the first line.

   Then these three, in order; with no code yet Balanced is first and marked Recommended:
   - **Balanced** — an idiom only when it reads as one plain sentence; otherwise explicit. Pros: short where short is clear, explicit where not. Cons: a judgement call, so the reviewer will sometimes disagree with the implementer.
   - **Explicit** — loops, named intermediate values, one step per line; no comprehensions, chaining or one-liners. Pros: anyone can follow it, easy to step through in a debugger. Cons: more lines; experienced readers find it long.
   - **Idiomatic** — the language's native idioms wherever they fit (comprehensions, built-ins, chaining). Pros: shorter, what fluent readers expect. Cons: denser; nested idioms hide what happens and slow newcomers.
3. Replace the `mode: <old>` line under "## Readability mode" with `mode: <choice>`.
4. Reply with one line: `Readability mode: <choice> (saved in .idleflow/conventions.md)`.
