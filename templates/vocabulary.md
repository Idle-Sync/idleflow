# Vocabulary

One term per concept in this repo's docs. Each row names the term to use, what it means here, and
the spellings never to write for it, in backticks (the check skips code, so this file never flags
itself).

`idleflow-run.sh vocab` checks every Markdown file a run changes against this table: whole words, any case,
code skipped.

The first rows are idleflow's own terms. Under them, add a row for each project term with more than
one spelling in use. A word inside a term to use is that term, so one row can use `end user` while
another bans `user`. A line that has to quote a banned word ends with `<!-- vocab: allow -->`.

| use | means | never write |
|---|---|---|
| main checkout | the repo's own working tree, outside the task worktrees | `main repo`, `main repository` |
| worktree | the git worktree a task is built in, apart from the main checkout | `work tree` |
| run folder | a run's folder, `.idleflow/runs/active/` or `.idleflow/runs/<run id>/` | `run directory`, `run dir` |
| base sha | the commit a task's worktree starts from | `base commit` |
