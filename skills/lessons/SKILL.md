---
name: lessons
description: "Find and apply the lessons for the files at hand, or add a lesson without duplicating one. Use before changing files in a repo with an idleflow lessons file, when adding a lesson, and when doctor reports lessons with no scope or stale paths."
argument-hint: "[find <files or words> | add <lesson> | backfill]"
allowed-tools: Bash, Read, Edit, Grep, Glob, AskUserQuestion
---

# Lessons

A lesson is a recurring pattern that changed, or would have changed, how work in this repo is done. The lessons file keeps one per line, each scoped to the part of the repo it applies to.

```
RUN="<plugin root>/scripts/idleflow-run.sh"   # the plugin root is two folders above this skill's base directory; keep the quotes
LESSONS="$(bash "$RUN" path lessons)"
```

Line format: `- [<run-id>] (<scope>) <lesson>  (seen Nx)`. The scope is a comma-separated list of path globs, matched as the ownership guard matches them (`*` and `?` cross folders, a trailing `/**` covers a folder), and area words for a concern no path names. No scope: applies everywhere. `(seen Nx)` is left out until a second run sees the lesson.

The argument picks the step: `find`, `add` or `backfill`. With none, `find` the files `git status --porcelain` shows as changed or new. How you talk to the human: the plugin's `procedures/talking.md`.

## Find

`bash "$RUN" lessons <paths> [--words <words>]` prints the lessons whose scope globs match a path, whose area words or text hold a word (whole word in the text), and every unscoped lesson, most seen first, each as `<line>: <lesson line>`. Give it the files you are about to change, and words for the concern when no path says it. Apply each line it prints to the change; report a lesson that does not fit as set aside, with its line number.

## Add

1. Look for a lesson that says the same thing: `bash "$RUN" lessons <the paths it applies to> --words <its key words>`. If one does, rewrite that line in place: add the new run id beside the old (outside a run, the date), raise `(seen Nx)` by one, and widen its scope when the new case reaches further. Never add a second line for the same lesson.
2. Otherwise append one line at the end in the format above, with the narrowest scope that covers it: paths for code there, area words for a concern no path names, no scope only when it applies to every change.
3. Then `bash "$RUN" lessons --index`, which rewrites the file's index of scopes; never edit the index by hand.
4. Outside a run, commit the lessons file alone: `docs: lesson: <the lesson in a few words>`, in the commit format `bash "$RUN" commit-style` prints.

## Backfill

For the lines `/idleflow:doctor` reports (`bash "$RUN" lessons --check`: `old <line>` for an unscoped lesson, `stale <line> <glob>` for a scope glob no tracked file matches, `dup <line> <line>` for one lesson on two lines, `index` for an index out of step, which `bash "$RUN" lessons --index` rewrites):
1. Each old line: propose a scope from what the lesson names and where that is in the code (search for it). Each stale glob: find where the code moved, or propose removing the lesson when its code is gone. Each dup: propose one line in place of both, with both run ids, the higher `(seen Nx)` raised by one, and the scopes joined.
2. Show the proposed lines, before and after, and ask once: **Apply them all** / **Choose which** (multiSelect, four per question) / **Not now**.
3. Write the chosen lines in place, run `bash "$RUN" lessons --index`, then commit the lessons file alone: `docs: scope the lessons`, in the commit format `bash "$RUN" commit-style` prints.

## Rules

- Lessons live in the lessons file, never in `AGENTS.md` or `CLAUDE.md`.
- Remove a lesson whose code is gone or that a later change made wrong; do not keep it for history.
- One lesson per line; nothing else in the file uses a line that starts `- [`.
- No meta commentary in the file or the commit.
