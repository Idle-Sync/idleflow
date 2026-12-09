# Steps 5 and 6 of /idleflow:feature, for a task whose `blocked_until:` is a `ci <job> — …` field (step 5) or that has a `verify: ci <job name>` criterion (step 6): CI evidence. The rules in `commands/feature.md` apply.

## Step 5: CI evidence

**CI evidence.** A field `ci <job> — …` waits for that CI job's result on what earlier groups merged. The job's file in `.idleflow/runs/active/ci/` is that evidence when its `commit:` line names the run's branch as it is now (`git rev-parse HEAD`). Otherwise run `bash "$RUN" ci plan "<job>"` and ask once: **Push and wait** / **I'll paste the evidence** / **Stop the run**. The question names the job and the branch `idleflow/<run id>/ci`, and says what a yes does:
- it pushes the commit `ci plan` printed there (here the run's branch at HEAD), with any of the human's unpushed commits, and nowhere else: never the default branch or one of the human's;
- when the push starts no workflow, the run starts by hand the workflow files `ci plan` lists, each named, and no other.

On **Push and wait**, run `bash "$RUN" ci push "<job>" <commit>` with the `commit:` line `ci plan` printed (it refuses a short sha or a commit on no branch of the run: run `ci plan` and ask again). Then `bash "$RUN" ci wait "<job>"`, with a Bash timeout of at least 120 seconds, again while it exits 75.
- Exit 0 prints the path of the job's file; that file is the evidence, whether the job passed or failed.
- Exit 3 (the job ran nothing) or 124 (no result within `CI_EVIDENCE_MINUTES`): ask **Try again** (`ci push` once more with the same commit, then wait) / **Stop the run**. `ci push` exits 2 once `CI_EVIDENCE_TRIES` are used up: stop.
- Exit 1: show its message and ask **I'll paste the evidence** / **Stop the run**. When the message says the CI branch on the remote is gone or holds another commit than the one recorded, run `ci plan` again and ask **Push and wait** again instead.

A stop here is `needs-human` with the job and what the task waited to learn from it. With no human present, nothing is pushed.

## Step 6: CI evidence for a task

**CI evidence for a task**, after the gate, before the review, for a task with a `verify: ci <job name>` criterion when the human is present (with none, the criterion stays an `unverified: ci` entry):
- Red is the commit the report names under `ci_red:` for that criterion. Green is the task's head (`git rev-parse idleflow/<run id>/<task-id>`). A criterion with no `ci_red:` line gets green only.
- A red file this step already wrote for the same `ci_red:` commit stays that commit's evidence: push green only.
- Run `bash "$RUN" ci plan "<job>" <commit>` for each commit to push, and ask once: **Push and wait** / **Leave it to CI before shipping** (the criterion stays `unverified: ci`) / **Stop the run**. The question names the job, the branch `idleflow/<run id>/ci`, each commit, the workflow files each `ci plan` lists, and the files under `.github/` a commit changes from the run's branch.
- On **Push and wait**: `bash "$RUN" ci push "<job>" <red>`, then `ci wait` until done, as in step 5's **CI evidence**; then the same for green. Copy each evidence file to `.idleflow/runs/active/ci/<task-id>-<A-id>-red.md` or `…-green.md`, adding a first line `- red: <sha>` or `- green: <sha>`. Other exits: as step 5 says.
- Give the reviewers `CI evidence: <the two paths>`. A green `failure` is a failing check: take the retry path (step 5's retry rule) with the green file, and run this step again on the new head.
