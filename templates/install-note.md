<!-- idleflow install start -->
## idleflow

This repo is set up for idleflow (the `.idleflow/` folder). When `/idleflow:feature` is not among
the commands available in a session here, tell the human once, before other work:

> This repo uses idleflow, so changes follow the team's plan, review and handoff flow. Install it
> with `claude plugin marketplace add Idle-Sync/idleflow && claude plugin install idleflow@idlesync`,
> then restart Claude Code. Trusting this folder may already have installed it: check `/plugin`.

What it adds over plain Claude Code: a plan attacked by critics before code on large or risky
changes; parallel implementers in worktrees limited to the files they own; a correctness review (and
a conformance review at size M and L, or at every size under strict care) and a diff-size gate per
task; lessons that feed the next plan; milestones, progress, handoffs and docs kept current.

Without it, still read `.idleflow/conventions.md` and the lessons file it names before changing
code: they are the team's rules.
<!-- idleflow install end -->
