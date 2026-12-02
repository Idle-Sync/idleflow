---
description: "Report a bug, a bad decision, or an idea about idleflow itself to github.com/Idle-Sync/idleflow. Collects the run's evidence (run id, config, gate and review results), shows the draft, and opens the issue with gh after you confirm. Usage: /idleflow:plugin-feedback <what went wrong or what you want>"
argument-hint: "<what went wrong or what you want>"
allowed-tools: Bash, Read, Glob, Grep, AskUserQuestion
---

Read `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md` now (plain language, `language:`, `tone:`, `explain:`).

Feedback: $ARGUMENTS

**Batch mode.** At the end of a run the orchestrator follows this file with a list of `plugin_gap:` lines the human already agreed to report. Then:
- step 1 once;
- step 2 per line, only skipping duplicates, asking nothing;
- each line becomes its own issue of kind `workflow` (or `idea`); evidence = the run id, the agent named in the line, and the run's own `run.json` under `.idleflow/runs/active/` (`log.jsonl`'s last line is the previous run);
- skip step 4: show all drafts together once and open them without asking again;
- step 5 per issue;
- step 6 lists every URL and every line skipped as a duplicate.

1. `gh auth status` must succeed. If `gh` is missing or logged out, say so, print the step 3 draft to paste at https://github.com/Idle-Sync/idleflow/issues/new, and stop.
2. Check for duplicates: `gh issue list --repo Idle-Sync/idleflow --search "<three key words>" --state all --limit 10`. If one matches, say which and offer to comment there instead (only on the human's yes).
3. Gather evidence, read-only, from this repo if present: the plugin version (`cat "${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json"`), `bash "${CLAUDE_PLUGIN_ROOT}/scripts/run.sh" conf`, the last line of `.idleflow/runs/log.jsonl`, and for the most recent run folder under `.idleflow/runs/` its `run.json` size, retries, gate_trips and review_findings and the one-line `verdict:` of each `review/*.md`. Nothing from `plan.md`, `context.md` or the code.

   Read `${CLAUDE_PLUGIN_ROOT}/ISSUES.md` now and draft the issue exactly as it describes: its kinds (`bug`, `workflow`, `idea`, `pushback`), its title (the form its "Title" table gives for the kind: the problem, not the fix, for `bug` and `workflow`) and its four body headings in order. Put the evidence under its Evidence heading.

No meta commentary, secrets, private paths, or code or plan contents from the project.

4. Show the draft; AskUserQuestion: **Open the issue** / **Edit first** (free text, apply, show again) / **Cancel**.
5. `gh issue create --repo Idle-Sync/idleflow --title "<title>" --body-file <tmpfile>`. Add no labels (ISSUES.md, Labels).
6. Reply with one line: the issue URL, or `cancelled`.
