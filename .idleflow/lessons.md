# Lessons for this repo

One line per lesson, written by the idleflow retro or with `/idleflow:lessons add`. No agent reads the
whole file: each looks up the lessons for the files it works on (`idleflow-run.sh lessons <paths>`), so the file
can grow. Prune what stopped being true, and strengthen a lesson that recurs rather than adding a
near-duplicate.

Format: `- [<run-id>] (<scope>) <lesson>  (seen Nx)`. The scope is a comma-separated list of path globs
(`*` and `?` cross folders; a trailing `/**` covers a folder) and area words for a concern no path names.
A line with no scope applies to every change.

<!-- lessons start -->
