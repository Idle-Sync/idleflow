---
description: "Hand a long session off to a fresh conversation: wait for everything it started to end, write the handoff, then restart it in its tmux pane or `systemd --user` unit. Use when the context hook says the window is filling, or when asked to roll over."
argument-hint: "[anything the next session must know]"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, AskUserQuestion
---

How you talk to the human: `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md`; read it now.

A restart ends every process this session started. Going past the context threshold loses nothing; work a restart kills is lost.

```
RUN="${CLAUDE_PLUGIN_ROOT}/scripts/idleflow-run.sh"     # keep the quotes: the path may contain spaces
```

Notes from the human: $ARGUMENTS

1. **Only with a yes.** When the human did not type `/idleflow:rollover` in this turn, ask first with AskUserQuestion: **Roll over now (Recommended)** / **Not now**. A session no human watches, by its own rules, goes on without asking.
2. **Wait for the work.** Every background command, test suite, subagent and review agent this session started has ended and reported: wait for each, never stop one, and record its result where it belongs before going on. Then `bash "$RUN" rollover check`. Each `busy:` line is work still going: finish it or stop it as the line says, then check again. Never go past a `busy:` line.
3. **The handoff.** Write it as `${CLAUDE_PLUGIN_ROOT}/commands/endsession.md` says from its step 1, with this command as its yes and the notes above in its "Next". The fresh session starts from that note. When it stops without writing one, say why and stop here: there is no restart without a handoff.
4. **Restart.** `bash "$RUN" rollover restart`:
   - exit 0: say in one line that the session restarts in a few seconds and the new one starts with `/idleflow:session-start`, then end your turn;
   - exit 3: nothing can restart this session; show the human its line, the command that starts the fresh one;
   - exit 1: something is running again; back to step 2.

**What a restart needs**, said once when `bash "$RUN" rollover how` prints `none:`: a session started inside tmux restarts in its own pane; one a `systemd --user` unit runs restarts with that unit once `git config --local idleflow.rollover-unit <unit>` names it, and its start command must open a new conversation that runs `/idleflow:session-start`. `git config --local idleflow.rollover-command '<command>'` sets the command a tmux pane restarts with (default `claude "/idleflow:session-start"`).
