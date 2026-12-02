---
name: vocab
description: "Keep one term per concept in a repo's Markdown. Use when writing or editing Markdown in a repo that has a vocabulary file (vocabulary_file: in .idleflow/conventions.md, or vocabulary.md in idleflow-docs/), when run.sh vocab reports hits, or when asked to check, fix, regularise or backfill the docs' terms, or to add or ban a term. Usage: /idleflow:vocab [check | fix | backfill | add <term>] [files]"
argument-hint: "[check | fix | backfill | add <term>] [files]"
allowed-tools: Bash, Read, Edit, Write, Grep, Glob, AskUserQuestion
---

# Vocabulary

One term per concept. The repo's vocabulary file names, per concept, the term to use and the spellings never to write. These steps are how idleflow checks and fixes that, inside a run or outside one.

```
RUN="<plugin root>/scripts/run.sh"   # the plugin root is two folders above this skill's base directory; keep the quotes
VOCAB="$(bash "$RUN" path vocabulary)"
```

The argument picks the step: `check`, `fix`, `backfill` or `add <term>`, with files after it for `check` and `fix`. With none, `check` the existing Markdown files `git status --porcelain` shows as changed or new, or `backfill` when the human asked about the whole repo. How you talk to the human: the plugin's `procedures/talking.md`.

## Check

`bash "$RUN" vocab <files>` (or `--all` for every tracked Markdown file). Exit 0: no hit. Exit 2: it could not check; show its message. Exit 1: each line is `<file>:<line>: <word> → <use>`; show them, then **Fix** when the human or the calling step asks.

## Fix

For each hit line, on that line of that file only:
1. Replace the word with the term to use, keeping the sentence grammatical (article, number and capitalisation follow the new term); nothing else on the line changes.
2. When the line must quote the banned word (a rule that bans it, a quoted name the repo does not own), leave it and end the line with `<!-- vocab: allow -->`.
3. Rerun the check on the same files until it exits 0.

Code is never reported, so never touched.

## Backfill

The whole-repo pass.
1. **No vocabulary file yet** (`test -f "$VOCAB"` fails): propose one from the plugin's `templates/vocabulary.md`, plus a row for each concept this repo's Markdown writes more than one way, the most used spelling as the term. Ask with AskUserQuestion, `multiSelect: true`, one option per proposed row, the term and its banned spellings in the description; write the file with the chosen rows and commit it alone: `docs: add a vocabulary file`.
2. `bash "$RUN" vocab --all`. With no hit, say so and stop.
3. Show the hits grouped by the term to use, with the count per file, and ask once: **Fix them all** / **Choose which terms** (multiSelect, one option per term) / **Not now**.
4. Apply **Fix** to the chosen hits, then commit only the files it changed: `docs: one term per concept`.

## Add a term

1. Ask for what the row is missing: the term to use, what it means here, the spellings never to write. Write each banned spelling in backticks.
2. Show the row and, on the human's yes, add it to the table in `$VOCAB`; commit it alone: `docs: vocabulary: <term>`.
3. Run `bash "$RUN" vocab --all`; on hits, offer **Backfill** for them.

## Rules

- Change only what a hit names; never reword a sentence beyond the term.
- Commit only the files the step changed, with the message the step names when `bash "<run.sh>" commit-style` prints `conventional`; for `plain`, the same words as a plain sentence with no prefix.
- No meta commentary in any file or commit.
