# Step 0 of /idleflow:feature: start the run. The rules in `commands/feature.md` apply.

```
bash "$RUN" migrate                  # moves files an older idleflow kept under .claude/; a no-op otherwise
bash "$RUN" update-check             # one line when a newer idleflow is out, nothing otherwise
bash "$RUN" behind                   # commits teammates pushed that this branch lacks; empty when current or offline
bash "$RUN" trim conventions --check # one line when the conventions file can be slimmed; nothing otherwise
```

If `migrate` exits non-zero, show its message and stop; never move files by hand. When it moved something, repeat its lines to the human. Repeat an `update-check` line once as it is; never update the plugin during the run. When `behind` prints a number, ask before anything else: **Pull first (Recommended)** (`git pull --ff-only`) / **Run on this base**; on a failed pull, show the error and stop.

**Slim conventions.** When `trim conventions --check` printed a line, say in one sentence that the conventions file still holds an earlier template's explanations, with its words now and after, and ask: **Slim it now (Recommended)** (every setting and every line of the repo's own stay; the file is committed alone on the current branch: `bash "$RUN" trim conventions --commit`, then repeat its line) / **Not now** (asked again at the next run) / **Never for this repo** (append `- declined: conventions -> slim (run, <date>)` to `.idleflow/suggestions.md` and commit that file alone: `chore: decline idleflow suggestion conventions`). Under `asking: autopilot` in the conventions, or with no human present, change nothing and say the slim waits for the human. This comes before `new`: the slim never changes the file while a run is active.

```
bash "$RUN" conf                     # note every value; you pass them to agents
ID=$(bash "$RUN" new "<short-slug-from-issue>")
bash "$RUN" set learning '"<mode>"'  # only when $ARGUMENTS starts with a line learning: <mode>
bash "$RUN" modes                    # add --asking <mode> and --care <mode> when the human named one for this run
LESSONS=$(bash "$RUN" path lessons)  # .idleflow/lessons.md, or docs/lessons.md under lessons_in: docs
```

When `conf` printed `ROUTING=on`, read `${CLAUDE_PLUGIN_ROOT}/procedures/feature-routing.md` now, before any spawn.

`new` parks a run left active, and refuses, changing nothing, while another session may still be building it: show its message and stop. Run `new --park` only when the human says that run is over.

**The track.** After `new`, read `track:` from `.idleflow/conventions.md` "System track" (missing or `unset` means `app`). Under `track: app` nothing in this paragraph applies. Under `track: system`, `SYSTEM=$(bash "$RUN" path system)`; every spawn of the planner, the test designer, the doc-keeper, `review-correct`, `review-api`, `review-security` and the retro gets `System: <SYSTEM>`. `bench` is one of the repo commands below; once they are approved, `review-correct` gets `Bench: <the bench command>` when `bash "$RUN" commands` shows it approved, else `Bench: none`.

**Repo commands**, asked right after R6 in step 2; none runs before that. Before R6, when `context.md` §5's "UI components" line names an installer and `component_add:` in conventions "Repo fit" is `unset` or missing (then append the line under "Repo fit"), write that command there with `<name>` where the component's name goes. `bash "$RUN" commands` lists the repo's commands (`worktree_setup`, `gate`, `gate_quick`, `preview`, `services`, `services_start`, `code_map_query`, `code_map_status`, `coverage`, `mutation`, `component_add`, and `bench` under `track: system`). For each `unapproved` line, show the exact command and ask: **Approve it** (`bash "$RUN" approve <key>`; stored for this human, asked again whenever the command changes) / **Run without it this time** (`bash "$RUN" skip <key>`). Never approve on the human's behalf.

**The repo's gate.** When `bash "$RUN" get gate` is not empty, its baseline runs at the end of step 2, after R6, on the commit the tasks branch from: `bash "$RUN" repo-gate base`.
- Exit 1 → show its tail and ask: **Proceed; these failures already exist** (`bash "$RUN" set baseline_red true`, and append `- the repo gate — fails on the base — <path of repo-gate-base.log>` to `.idleflow/runs/active/known-failures.md`; later gates judge only failures the base did not have) / **Stop** (`bash "$RUN" finish needs-human`).
- Exit 7 → not approved; ask as above.
- Exit 69 (`repo gate ...: not run, a shared resource stayed held`), from any `repo-gate` or `group-gate`: the gate never ran (a shared resource stayed held past `LOCK_WAIT_SECONDS`). Record nothing, count no retry; show the line and ask **Run it again** (after the holder has ended; stop a leftover job of this run with `bash "$RUN" stop <task-id> <job>`) / **Stop** (`bash "$RUN" finish needs-human`).
- Exit 2: a declared resource name is malformed; show the message and stop the same way.
- A `slow:` line on stderr (longer than `SLOW_GATE_SECONDS`): tell the human once and suggest `/idleflow:doctor` after the run; never change settings mid-run.

**The services the tests need.** When `bash "$RUN" get services` is not empty, run `bash "$RUN" services` before the gate's baseline, before each group's build (step 5), reviews (step 7) and gate (step 8), and before the gate and verification after the last merge (step 8), a base gate under `gate_runs: once` included.
- Exit 1, or a check the Bash tool stopped at its time limit: a service is down. Show its last lines and ask: **Started, check again** (run it again) / **Stop the run** (`bash "$RUN" finish needs-human`, naming the service). When `bash "$RUN" get services_start` is not empty, offer **Start them** first: `bash "$RUN" services start` with a Bash timeout of 600 seconds. Exit 0 → go on. Exit 1, or a start stopped at the time limit → show its last lines and stop with `needs-human`, naming the service. With no human present, start nothing: stop with `needs-human`, naming the service.
- Exit 7 → not approved; ask as above.
- Once `services start` has run, `bash "$RUN" get services_started` holds its command (read it before `finish`), and every message that ends the run says the run ran it and left whatever it started running.
- Never start or stop a service any other way, never stop what `services start` started, and never hand an agent a test run while the check fails.

**`gate_runs: once`** (conventions "Repo fit", for a slow gate): skip the baseline. Tasks use `gate_quick`: implementers and `review-correct` get `Repo gate (quick): <command>` (`bash "$RUN" get gate_quick`) in place of the `Repo gate` line, or `Repo gate: none (the full gate runs once, after the merge)` when it is empty; you run it with `bash "$RUN" repo-gate <task-id> --quick`. The group's gate (step 8) runs `gate_quick` too, and skips when it is empty. The full gate runs once, after the last merge (`repo-gate main`); only when that fails, run `bash "$RUN" repo-gate base` and count as the run's failures only those the base does not have.

Ensure `$LESSONS` exists (copy `templates/lessons.md` if not) and the time log at `bash "$RUN" path time-log` (copy `templates/time-log.md` if not). Run **R1** (readability mode, ignore file and commit subjects) from `procedures/repo-setup.md` if it applies. Tell the human: `Run <ID> started on idleflow <PLUGIN_VERSION> (mode: <mode>, asking: <asking>, care: <care>). Exploring.`

Under `care: blitz`, write `issue.md` now and decide as **Blitz** in `procedures/modes.md` says; a run that goes the light way runs nothing below.

**A small ask**, under `care: normal`, in a run that is not a promotion (`bash "$RUN" get promote` is empty or `null`) and with no learning mode in force (`bash "$RUN" get learning`, else the conventions' `learning:`, is `off`, unset or missing): write `issue.md` now, then look at the code the ask names (at most five Grep and Read calls). When the change fits in `QUICK_MAX_FILES` files and about `QUICK_MAX_LINES` changed lines (`bash "$RUN" conf`), adds no dependency, and touches nothing `procedures/quick.md` **Step up** names, say so in one sentence with the files you found, and ask **The light way: /idleflow:quick (Recommended)** / **The full run**. Under `asking: autopilot`, or with no human present, take the light way. The light way first commits what this step changed in tracked files (the conventions R1 wrote, an ignore file `new` added to), as `skills/quick/SKILL.md` step 1 does, then runs `bash "$RUN" modes --care blitz` (with the run's `--asking`) and goes on as **Blitz** in `procedures/modes.md` says for a run the human named quick; nothing below runs. **The full run** goes on with step 1. Under `care: strict` no ask goes the light way.
