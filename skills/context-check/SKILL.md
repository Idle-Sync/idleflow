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

The number comes from idleflow's context hook, which this repo runs on every prompt and every turn end. It takes the latest assistant turn's input, cache-read and cache-written tokens from the session's transcript, divides by the window of the model the session runs (`config/context.conf`, changed per project by `.idleflow/context.conf`), and writes one line to `.idleflow/context/<session id>.log`. The hook is set up per repo, only where idleflow is (`context_hook:` in `.idleflow/conventions.md`), never for every project on the machine.

## 1. Read it

Run `bash "$RUN" context`.

- **A line** (`<pct>% used (<pct>% remaining), <tokens> of <window> tokens, model <model>, measured <time>`): go to step 2. When it says it is the newest measurement in the repo rather than this session's, say so: it may be another session's.
- **`the context hook is not installed in this repo`**: when `.idleflow/conventions.md` does not exist, idleflow is not set up here; say that `/idleflow:setup` sets it up, and stop. Otherwise, when `context_hook:` is `off`, say the hook is off and stop. Else ask **Install it here (Recommended)** / **Not now**; on install run `bash "$RUN" context install` and say the first measurement comes at the next prompt or turn end. Give no number for this moment.
- **`nothing measured for this session yet`**: the hook writes its first line at the next prompt or turn end. Say so and give no number.

## 2. Report and advise

Repeat the line as it is: the percent used and remaining, the tokens against the window, the model and when it was measured. A measurement from well before now reflects that moment, not this one; say so.

- **Below the warn share** (`warn` in `config/context.conf`, 70 unless the project changed it): there is room; no reason on context grounds to stop.
- **At or above it**: finish the step in progress, then hand off: `/idleflow:endsession` writes the handoff the next session starts from.

Keep the two reasons to start a fresh session apart: context pressure (this number) and a clean point between two large pieces of work (a fresh session is cheap whatever the number). Never cite context pressure when the reason is the other.
