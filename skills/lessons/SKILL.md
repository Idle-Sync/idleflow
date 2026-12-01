---
name: lessons
description: "Find and keep the lessons that apply to the files at hand, so the lessons file can grow without anyone reading all of it. Use before changing files in a repo that has an idleflow lessons file, inside a run or outside one: look up the lessons for those files and apply them. Use when a lesson is to be added, so it strengthens a lesson that says the same thing instead of adding a near-duplicate, and when /idleflow:doctor reports lessons with no scope or with paths that no longer exist. Usage: /idleflow:lessons [find <files or words> | add <lesson> | backfill]"
argument-hint: "[find <files or words> | add <lesson> | backfill]"
allowed-tools: Bash, Read, Edit, Grep, Glob, AskUserQuestion
---

# Lessons

A lesson is a pattern that changed, or would have changed, how work in this repo should be done, and that will recur. The lessons file keeps one per line, each with the part of the repo it applies to, so a lookup returns the few that matter for the work at hand.

```
RUN="<plugin root>/scripts/run.sh"   # the plugin root is two folders above this skill's base directory; keep the quotes
LESSONS="$(bash "$RUN" path lessons)"
```

The line format: `- [<run-id>] (<scope>) <lesson>  (seen Nx)`. The scope is a comma-separated list of path globs, matched as the ownership guard matches them (`*` and `?` cross folders, a trailing `/**` covers a folder), and area words for a concern no path names. A line with no scope applies everywhere. `(seen Nx)` is left out until a second run sees the lesson.

The argument picks the step: `find`, `add` or `backfill`. With none, `find` the files that `git status --porcelain` shows as changed or new. How you talk to the human follows the plugin's `procedures/talking.md`.

## Find

`bash "$RUN" lessons <paths> [--words <words>]`: the lessons whose scope globs match a path, whose area words or text hold a word (a whole word in the text), and every lesson with no scope, most seen first, each as `<line>: <lesson line>`. Give it the files you are about to change, and words for the concern when no path says it. Read each line it prints and apply it to the change; a lesson that does not fit the change is set aside, with its line number, in what you report.

## Add

1. Look for a lesson that says the same thing: `bash "$RUN" lessons <the paths it applies to> --words <its key words>`. When one does, rewrite that line in place: add the new run id beside the old (outside a run, the date in its place), raise `(seen Nx)` by one, and widen its scope when the new case reaches further. Never add a second line for the same lesson.
2. Otherwise append one line at the end of the file in the format above, with the narrowest scope that covers where it applies: the paths when the lesson is about code there, area words when it is about a concern no path names, and no scope only when it truly applies to every change.
3. Outside a run, commit the lessons file alone: `docs: lesson: <the lesson in a few words>`, in the commit format `bash "$RUN" commit-style` prints.

## Backfill

For the lines `/idleflow:doctor` reports (`bash "$RUN" lessons --check`: `old <line>` for a lesson with no scope, `stale <line> <glob>` for a scope glob no tracked file matches, `dup <line> <line>` for one lesson on two lines):
1. For each old line, propose a scope from what the lesson names and where that is in the code (search for it); for each stale glob, find where the code moved, or propose removing the lesson when the code it was about is gone; for each dup, propose one line in place of both, with both run ids, the higher `(seen Nx)` raised by one, and the scopes joined.
2. Show the proposed lines, before and after, and ask once: **Apply them all** / **Choose which** (multiSelect, four per question) / **Not now**.
3. Write the chosen lines in place, then commit the lessons file alone: `docs: scope the lessons`, in the commit format `bash "$RUN" commit-style` prints.

## Rules

- Lessons live in the lessons file, never in `CLAUDE.md`, which holds only rules for Claude and the commands to work with the project.
- Prune what stopped being true: a lesson whose code is gone, or one a later change made wrong, is removed, not kept for history.
- One lesson per line; nothing else in the file uses a line that starts `- [`.
- No meta commentary in the file or the commit.
