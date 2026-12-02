---
name: session-start
description: "Start a working session in a repo idleflow manages: read where the last sessions left off, check every claim in the project docs against the code and fix what is stale, then read the repo's conventions. Use at the start of every session, before the task, as the repo's CLAUDE.md says. Usage: /idleflow:session-start"
allowed-tools: Bash, Read, Edit, Grep, Glob
---

# Session start

```
RUN="<plugin root>/scripts/run.sh"   # the plugin root is two folders above this skill's base directory; keep the quotes
```

1. **Where the last sessions left off.** Read the progress file (`bash "$RUN" path progress`), then the newest two notes in the sessions folder (`bash "$RUN" path sessions`), newest by name. Start from what they say is next, not from the code.
2. **Ground the docs.** Check every claim in the index (`bash "$RUN" path index`), the PRD (`bash "$RUN" path prd`), the progress file, `README.md`, `CLAUDE.md` and the Markdown under the docs folder (`bash "$RUN" path docs`) against the code as it is on disk now: a path that no longer exists, a command that no longer runs, a feature described that is not there or works differently, a next step that already landed. Fix each stale sentence so it matches the code, never the other way round, and change nothing else. In `CLAUDE.md`, fix only a path, command or number the code contradicts; its rules and markers change only when a human changes them. Commit the fixes alone (`docs: ground stale claims`, in the commit format `bash "$RUN" commit-style` prints). With nothing stale, say so in one line.
3. **The repo's rules.** Read `.idleflow/conventions.md`: the code-style rules, the readability mode and the stack decisions every change follows.

Then take up the task. Say in a few lines where the work stands and what you will do first.
