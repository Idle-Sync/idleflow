---
name: session-start
description: "Start a session in an idleflow repo: read where the last sessions left off and the conventions. Use before the first task."
allowed-tools: Bash, Read, Grep, Glob
---

# Session start

```
RUN="<plugin root>/scripts/idleflow-run.sh"   # the plugin root is two folders above this skill's base directory; keep the quotes
```

1. **Where the last sessions left off.** Read the progress file (`bash "$RUN" path progress`), then the newest two notes by name in the sessions folder (`bash "$RUN" path sessions`). Start from what they say is next, not from the code.
2. **The repo's rules.** Read `.idleflow/conventions.md`: code style, readability mode and stack decisions.

It changes nothing: with project docs on, the doc-keeper grounds them at the start of a run. Then take up the task. Say in a few lines where the work stands and what you will do first.
