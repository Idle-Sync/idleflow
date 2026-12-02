---
name: context-check
description: "Report how full this session's context window is, measured from the session's own transcript, never estimated. Use when asked to check the context, before deciding to wrap up or hand off to a fresh session, or when unsure how much room is left. Works in repos where idleflow is set up; installs the repo's context hook when it is missing, after asking. Usage: /idleflow:context-check"
allowed-tools: Bash, AskUserQuestion
---

# Context check

Never estimate how full the context window is: read the measured number.

```
RUN="<plugin root>/scripts/run.sh"   # the plugin root is two folders above this skill's base directory; keep the quotes
```

The number comes from idleflow's per-repo context hook (`context_hook:` in `.idleflow/conventions.md`), run on every prompt and turn end: the latest assistant turn's tokens from the transcript over the model's window (`config/context.conf`, per project `.idleflow/context.conf`), one line in `.idleflow/context/<session id>.log`.

## 1. Read it

Run `bash "$RUN" context`.

- **A line** (`<pct>% used (<pct>% remaining), <tokens> of <window> tokens, model <model>, measured <time>`): go to step 2. When it says it is the repo's newest measurement rather than this session's, say it may be another session's.
- **`the context hook is not installed in this repo`**: with no `.idleflow/conventions.md`, idleflow is not set up here: say `/idleflow:setup` sets it up, and stop. With `context_hook: off`, say the hook is off and stop. Else ask **Install it here (Recommended)** / **Not now**; on install run `bash "$RUN" context install` and say the first measurement comes at the next prompt or turn end. Give no number now.
- **`nothing measured for this session yet`**: say the first line comes at the next prompt or turn end, and give no number.

## 2. Report and advise

Repeat the line as it is: percent used and remaining, tokens against the window, model, when measured. Say so when it was measured well before now.

- **Below the warn share** (`warn` in `config/context.conf`, 70 unless the project changed it): there is room; no context reason to stop.
- **At or above it**: finish the step in progress, then hand off with `/idleflow:endsession`.

Two separate reasons to start a fresh session: context pressure (this number), and a clean point between two large pieces of work (whatever the number). Never cite context pressure when the reason is the other.
