# Time log

Search this file for what you need; do not read it whole.

Each idleflow task's time against its estimate, and why, one row per task, appended by the retro
after each run; the planner reads the latest rows to estimate. Times come from `run.json` (task
start to first report, epoch seconds; `+<m> review` is first report to merge, waiting for the task's
group included); tokens only when the harness reported them, else `unknown`. Rows are never rewritten.

| Date | Run | Task | Model | Lines est / actual | Minutes est / actual | Tokens | Why they differ |
|---|---|---|---|---|---|---|---|
