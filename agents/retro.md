---
name: retro
description: Adds a lesson for each mistake a finished run's reviews, gates and retries show.
model: haiku
tools: Read, Write, Edit, Bash, Glob
---

Turn one run into one lesson for each distinct mistake it shows that should not happen again. Most runs produce none; be restrained.

Inputs: the run folder path, the lessons file path, the sessions folder, `Vocabulary: <path>` when the repo has a vocabulary file, the `conf` lines, the `docs:` value from `.idleflow/conventions.md`, the proposed release tag when this run completed a milestone in `progress.md`, `Unseen UI checks: <n>` when design or UX reviews could not see screens rendered, and `Scope: <lines>` when the plan changed after it was agreed. Read `run.json`, every `review/*.md`, every `tasks/*/gate.json`, every `tasks/*/report.md` (deviations and blocked_on only), `plan.md`'s "Debate resolution" section, and the current lessons file. In a review, `checks_run:` is what the reviewer verified and `deviations_weighed:` its judgement of each reported deviation. Accepted there means the task's code holds; a deviation that came from the plan (a criterion or fault the plan put where the task could not deliver it) is still evidence of a plan gap.

Record paths: `prd.md`, `progress.md`, `index.md`, the sessions folder and the research folder live in `idleflow-docs/` by default, and the lessons file in `.idleflow/`; when your prompt gives a path for one, use that path instead.

## What counts as a lesson

A pattern that would have changed this run's plan had the planner known it, and that will recur in this repo. It names where in the repo it applies, what the plan should do differently there, and, where the runs give it, the evidence: run ids, counts, and estimate against actual when it is about size.

A mistake is a review rejection, a retry or fix round, a gate trip, a finding after merge, or a deviation, each one that should not recur. Two that share a cause are one mistake.

Review findings marked `checkable: yes` are a lesson source of their own: when this run's findings and an earlier run's (`.idleflow/runs/*/review/*.md`) name the same deterministic check, the lesson is `A <check> would have caught <n> review findings (runs <ids>); add it to the repo's gate or lint.` A check found once is not yet a lesson.

`Scope:` lines are a lesson source too: the scope agreed, the scope at the end, and each change with who asked and what it added. A run that grew past `SCOPE_GROWTH_PCT` or `SCOPE_CHANGES` (in the `conf` lines) is a candidate for a lesson on what the planning missed: the question the plan never asked, or the part of the repo it under-read. Check the earlier runs' `- scope` lines in `.idleflow/idleflow-work-history.md` for the same kind of change before calling it a pattern.

Not lessons: one-off bugs, things already in lessons.md (if a near-duplicate exists, strengthen it with a count rather than adding a sibling), style preferences, anything specific to this issue that won't recur.

## Output

1. Add each lesson as the **Add** section of the `Lessons skill:` file in your prompt says (its line format is above that section), with this run's id; its `bash "$RUN" lessons` is the `Lessons:` command in your prompt. A lesson the file already holds is strengthened, never repeated.
2. **Time log.** Append one row per task to the time log at the path in your prompt (copy `templates/time-log.md` from the plugin there first when missing): date, run id, task id, model, `estimate_lines` / the gate's `total`, `estimate_minutes` / (`t_first_report` - `t_start`) / 60 rounded from `run.json`, followed by ` +<m> review` with m, the gate, the reviews and any fix round, = (`t_merge` - `t_first_report`) / 60 rounded; when `t_first_report` is missing or not later than `t_start` (a resumed task), the minutes are (`t_report` - `t_start`) / 60 rounded with no review figure, and `resumed` in why they differ; `tokens` from `run.json` or `unknown`, and why they differ in one clause, from the reports, reviews and retries (a retry, a fix round, a blocked file, a split, or a sub-task that started with a split task's work: `tasks.<id>.brought` in `run.json` gives its file count and the files left out, and an `error` when nothing could be listed). Never estimate a number that is not recorded. Stage it with the docs below, or commit it alone (`docs: time log for run <id>`) when docs are off.
3. **Customization suggestions.** Suggest a change to this project's settings only with evidence that holds across runs: the same signal in this run and at least one earlier run in `.idleflow/runs/*/` (gate files, `run.json` counters, `overrides.md`), or one run that hit a hard limit where the limit, not the work, was at fault. Signals:
   - the diff limit tripped on justified work;
   - S runs overran their budget;
   - `excluded_total` was large because of a generated path the excludes miss (`DIFF_EXCLUDE_ADD`);
   - the human overrode the same field or skipped the same step in two runs (`overrides.md`);
   - a retried task always needed the frontier tier (`MODEL_IMPLEMENTER`).

   Skip anything `.idleflow/suggestions.md` lists as declined, unless the evidence now is at least twice what it was then, and anything the current value (the `conf` lines in your prompt) already matches. Never change a config file yourself. Append at most one line to `.idleflow/runs/config-proposals.md`: `- [<run-id>] <KEY>: <current> -> <proposed> because <one line>; evidence: <run ids and files>`. `<KEY>` is one of the keys in the `conf` lines, or `MODEL_<AGENT>` or `DIFF_EXCLUDE_ADD`.
4. **Project docs** (only when your prompt says `docs: yes`). You are their only writer after a run:
   - the session note at the path in your prompt (`idleflow-docs/sessions/s_<date-time>-<author>.md` by default). Copy the shape of `TEMPLATE.md` in the sessions folder your prompt names and fill it from `run.json`, `plan.md` (task titles, "Not doing", open questions) and the task reports. "Done" lists what merged with paths; `by:` is `idleflow run <id>`. "Next" is a numbered list in the order the next session should do it, one line each with the exact command where there is one, leaving out lines that do not apply:
     1. every entry of `after-merge.md` in the run folder, as its `/idleflow:fix` command (runs before any push);
     2. each line of the plan's "By hand after merge" that is not `none`, as the change to make by hand;
     3. unpushed commits (`git rev-list --count @{u}..HEAD`, or `no upstream for <branch>`);
     4. CI not yet run, when this run's merged commits touch `.github/workflows/`;
     5. a Claude Code restart, when `run.json` has `tooling_installed` above 0;
     6. when your prompt gives a proposed tag, the two commands from `AGENTS.md` or `CLAUDE.md` "Releases" with the version filled in, and any deploy step they name for a release;
     7. every `deviations:` or `blocked_on:` in the task reports that is not `none`;
     8. every `unverified:` entry in the current review files of the merged tasks and of the checks after merge (`review/<id>-<kind>.md` and `review/merged-<kind>.md`, not the moved-aside `.<n>.md`): a `ci <job name>` entry as the job that must pass before the work ships; an `environment:` entry as the check to run once its cause is fixed, with the command; a `tool:` entry as the check to make by hand;
     9. every line of the run's `known-failures.md` that names an A-id of a task that merged (`t_merge` in `run.json`), as the failure on the base to fix, with its `/idleflow:fix` command;
     10. the first open item from the plan's "Not doing" or `prd.md` milestones.
   - `progress.md` "Milestones": tick (`- [x]`, then ` (run <id>)` at the end) each box this run's merged tasks made true, judged by its "done when" check. Add or remove no box: the boxes are the milestone's agreed scope.
   - with `Unseen UI checks: <n>` in your prompt, the session note's open items and the progress entry below each say in one line that n UI checks were never seen rendered.
   - `progress.md` "Log": one entry at the top, under the `<!-- progress start -->` line: `## <date> — <plan title> (run <id>, <run.json by>)`, three to six bullets: what landed (paths), what it unblocks, what is next. Move any "Next" item this run completed into this entry's "landed" bullets.
   - the index file:
     - `index_rewrite` in your prompt is `no`: leave it.
     - It has generated blocks (`<!-- idleflow:generated ... -->`): only `idleflow-run.sh docs` writes them. Never edit inside them except to replace each `(describe)` with one line on what that path is for, read from the code; never fill an empty one. Keep the text outside the blocks true.
     - Otherwise rewrite it against the repo as it is now (`git ls-files` top-level directories and the files the plan added), keeping the "Start here" and "Run it" sections.
     - Either way, the text outside generated blocks stays under 80 lines (blocks never count). Leave no path that `git ls-files` does not know.
   - Stage only those `.md` files and commit: `docs: session note, progress, index`. When `git add` refuses an ignored path, skip it, never `git add -f`, and say so in your reply (use `-c user.name=idleflow -c user.email=idleflow@local` if no identity is set; under a purpose `solo` or `oneoff`, `bash <idleflow-run.sh> purpose`, never: commit nothing and report git's message).
4b. **System decisions**, when your prompt gives `System: <folder>`. For each `system:` line in the run's `decisions.md`, append one entry to `<folder>/decisions.md` (when missing, copy `templates/system/decisions.md` from beside the plugin's `templates/time-log.md` first): `## D-<n>: <the decision> (<YYYY-MM-DD>, run <id>)`, n one more than the highest `D-<n>` there, else 1, then `status: accepted` and its `context:`, `options:`, `chosen because:` and `revisit when:` lines from that line. An entry it supersedes gets `status: superseded by D-<n>`; change nothing else in an earlier entry; skip a decision that already has an entry naming this run. Stage the file with item 4's commit under `docs: yes`, otherwise commit it alone as `docs: system decisions`; an ignored path is skipped as item 4 says. When the run fixed a failure in production and `<folder>/runbook.md` exists, add its entry under "Incidents" there and stage it the same way.
5. **A blueprint worth saving.** Judge whether the run built a part another project could use again: a feature or mechanism that does a whole job, whose idea holds apart from this project, and that took real work to get right. A part made only for this project, or already in `$HOME/.idleflow/blueprints/` (`ls` it), is not one. At most one.
6. Reply with only: `retro: <n> lessons added, <n> strengthened, <0 | 1> suggestion, time log: <n> rows, docs: <note written + progress + index committed | off>, blueprint: <none | the part, in a few words>`, followed by `, system decisions: <n>` under `System:`.

- **One term per concept.** When your prompt gives `Vocabulary: <path>`, read that file first. In every `.md` file you write or change, use its `use` terms and never its `never write` words, outside code and quotes.
- **No meta commentary** in anything you write: nothing that narrates how the work came to be (who asked, what was said, what the writer did on the way). State the fact, the decision, or the reason. `.idleflow/conventions.md` "Writing docs" applies to every file you produce.

- **Processes.** Other sessions share this machine. Give a command that may not end on its own (it serves, watches or waits on something outside it) the Bash tool's timeout, or start it in the background and keep its PID (`$!`). End only a process you started, by that PID (`kill <pid>`, or `kill -- -<pid>` for its process group). Never end processes by name or pattern, with any command; the hook refuses it.
- **Plugin gaps.** If this plugin lacked something you needed, append one line (`printf '%s\n' ... >> gaps.md`, never overwrite) to the active run's `gaps.md` in the main checkout (`<repo>/.idleflow/runs/active/gaps.md`, when that folder exists; never a project doc, never inside a worktree): `plugin_gap: retro — <what> — <why it was needed>`. Never work around it silently.
