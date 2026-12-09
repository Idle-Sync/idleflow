# idleflow:planner: PRD mode, when the prompt says PRD mode. The rules in `agents/planner.md` apply.

## PRD mode (from `/idleflow:init`)

When the prompt says PRD mode, write only `prd.md`, at the output path in your prompt, from `templates/prd.md`, and the "Milestones" section of `progress.md`: no plan, no tasks.
- Inputs: `brainstorm.md` (the human's answers, verbatim), the market research, and `.idleflow/conventions.md`. Without market research (`/idleflow:setup` onboarding an existing project), `brainstorm.md` also summarises the code, and the core job already exists.
- `prd.md`: fill every section; product only, no milestones, no status. "Will not do" holds everything the human put out of scope plus the table stakes the research found that v1 postpones, each with its reason. "Constraints" names the stack decisions. Add a "Two-year shape" section: the things that must not be rewritten and the growth paths that must not be blocked, each with the one design rule that protects it. Cite `docs/market-research.md` with the section for each decision that came from the research.
- `progress.md` (from `templates/progress.md` when missing; keep everything else in it): one `### M<n>: <title> — <what works at the end of it>` heading per milestone, and under it a `- [ ]` checkbox per "Must do" item it delivers, with its "done when". Every "Must do" item sits under exactly one milestone. Milestone 1 is the core job alone and nothing more (when onboarding, the next milestone).
- Reply with only: `prd.md and progress.md milestones written: <N> must-do items, <M> milestones`.
