---
description: "Trim what agents read on every run (CLAUDE.md, idleflow records, prompts), applying only the cuts you pick."
disable-model-invocation: true
argument-hint: "[files or folders to look at]"
allowed-tools: Bash, Read, Edit, Write, Grep, Glob, AskUserQuestion
---

Read `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md` now (how you talk to the human).

```
RUN="${CLAUDE_PLUGIN_ROOT}/scripts/idleflow-run.sh"     # keep the quotes: the path may contain spaces
```

Change nothing until the human picks the cuts. Never trim while `.idleflow/runs/active/` exists: say a run is active and stop.

## 1. Measure

`bash "$RUN" trim measure`. Its `docs` lines are the project's always-read files with their words; `code` lines give the size of each folder. When `.idleflow/trim.tsv` exists, its last line is the size at the last trim: name the growth since then.

Scope: the files and folders `$ARGUMENTS` names; otherwise the `docs` files, the project docs `bash "$RUN" path docs` prints, and every prompt the project's own code sends to a model (find them by searching the code for its model calls). Depth follows `care:` in `.idleflow/conventions.md`: under `blitz` or `mvp`, the three largest files only; under `normal` or `strict`, the whole scope.

## 2. Find

For each file in scope, search it rather than read records whole. Find:

- **Growth**: sections added since the last trim (`git log -p --since=<date of the last trim.tsv line> -- <file>`).
- **Duplicates**: a rule stated in two places, in one file or across files one reader loads together. Keep the copy in the file the reader loads first or always; the other becomes a pointer or goes.
- **Unused**: a file nothing names and no reader loads; a section about a command, setting, path or step that no longer exists (check each name with Grep and against `bash "$RUN" conf` and the repo's files).
- **Stale**: a rule whose problem the code now prevents (name the code that does), or text that contradicts the code.
- **Old template**: when `trim measure` printed a `slim conventions` line, `.idleflow/conventions.md` still holds explanations an earlier template had. `bash "$RUN" trim conventions` prints the file rebuilt on the current template; every setting and every line of the repo's own stays. That is one proposal, applied with `bash "$RUN" trim conventions --write`.
- **Weight**: reasons, history and background in text only an agent reads; hedges, filler, long lead-ins, and summaries of what was just said.

Judge by reader. Text an agent reads keeps what to do, its inputs, outputs and stop conditions, and drops why. Text a human reads keeps its reasons. Records (lessons, debt, decisions, session notes, progress, the work history) are never cut or deleted: when one is long, propose moving its entries older than a date into `<name>-archive-<YYYY-MM-DD>.md` beside it, and that its first line read `Search this file for what you need; do not read it whole.`

## 3. Propose

One proposal per cut: the file and lines, the kind (growth, duplicate, unused, stale, old template, weight, archive), the evidence (the duplicate's file and line, the code that makes it stale, the search that found no reader), the words it saves, and the text after the cut. Never remove a rule's effect: an instruction, a condition, a refusal, a safety rule or an edge case stays, shorter if it can be. No word limits: a file is as long as its readers need.

Show the proposals as a table, largest saving first, then ask once with AskUserQuestion, `multiSelect: true`, one option per proposal (label: file and kind; description: the saving and the evidence). Under `asking: autopilot` or with no human present, apply only duplicates and unused text whose evidence is a search, and list the rest as proposals in the report.

## 4. Apply and prove

Apply only the picked cuts, with Edit. Then prove behaviour is unchanged:

- names the trimmed text uses (commands, files, settings, headings other files cite) still resolve: search for each;
- the repo's own checks pass: its gate, its tests, and its prompt evals when the project has them;
- for a prompt the product sends, run its evals or its tests on the trimmed prompt; with none, say that its behaviour was not compared, in those words.

On a failure, restore that cut and report it. Then `bash "$RUN" trim record`, and commit the cuts and `.idleflow/trim.tsv` as one commit in the repo's commit style.

## 5. Report

Words before and after (from `trim measure`): per file for the docs it lists (`CLAUDE.md`, `AGENTS.md`, `.idleflow/*.md`), and in total per area; a cut in another file of the project is weighed with `wc -w` before and after, each applied cut in one line, each check run and its result, each check not run and why, and the proposals left.
