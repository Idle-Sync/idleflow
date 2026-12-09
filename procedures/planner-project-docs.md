# idleflow:planner: inputs, when project docs are on and the prompt marks `prd.md` `template` or `written`. The rules in `agents/planner.md` apply.

- `template`: write `prd.md` from `templates/prd.md`, from the issue and the human's answers, before the plan. Keep every line a human already filled in (one without a `<…>` placeholder). The plan's Goal and Not-doing sections must agree with it.
- `written`: humans own it. Read it as the source of truth for scope, and `progress.md` for what already landed; never rewrite it. When the issue changes anything a section of `prd.md` states, put each change under "Open questions for the human" with the lines it would change and `default: prd.md unchanged`; on the revision that applies a yes from `decisions.md`, edit only those lines.
