# Debt

What a quick run (`/idleflow:quick`, a `care: blitz` run, or a `care: mvp` run that went the light
way) skipped or let through, kept until a run fixes it. Every run's explorer and planner read this
file, so a run that touches the code an entry names fixes it or says why not; that run removes the
entry in the same commit as the fix. One `## ` heading per open entry, nothing else uses that
heading level.

<!-- An entry:
  ## <what it is, in a few words>
  - kind: untested path | shortcut | missing error handling | needs refactoring | known bug
  - where: <file or files, with a line or function when it helps>
  - left by: run <run id>, <date>
  - to fix: <what fixing it takes>
-->
