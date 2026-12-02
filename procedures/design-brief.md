# The design brief

idleflow asks the human before the designer proposes directions. Read by `/idleflow:init` and `/idleflow:setup` (step 5b), by `/idleflow:feature` before **Directions first** (step 2c, `procedures/feature-2c-design.md`), and by `/idleflow:unslopify` before a restyle or a redesign. Only for a project with screens people see (a frontend or a game), as `procedures/design.md` §11 says; never for an API, backend, CLI or library.

## When it is asked

- The design system file (`bash "$RUN" path design-system`) has a **Brief** section with answers: ask once **Keep the brief** / **Change it**. Keep → that section is the brief. Change → ask the questions below, each with the recorded answer offered first.
- Otherwise, ask the questions below.
- No human present: ask nothing; every answer is `designer's choice (human not present)`, recorded once for the whole brief as `procedures/talking.md` **Deciding for a human who is not there** says, and the message ending the step says so.

## The questions

Rules for every question:
- one per AskUserQuestion call, in this order, its background in the message before it, as `procedures/talking.md` says;
- options come from this project's own material (`prd.md`, `brainstorm.md`, the market research, the issue, the code's current UI), never a fixed list, each saying in plain words what choosing it means for the design;
- each ends with **You choose**: the designer decides that point from the product's subject and end users and says what it decided;
- the human may type their own answer;
- at most four options: when a recorded answer is offered first, drop project-drawn options from the end until it fits, **You choose** last.

1. **References.** Products, sites or games the human admires, and the quality they like in each, not the whole look. Options: up to two the material names (a competitor or a brainstorm reference), each with the quality it might lend, then **None in mind**, then **You choose**.
2. **The feel.** How the product should feel to its end users, as a pair of words pulling in different directions (`procedures/design.md` §1). Options: two or three differing pairs that fit the subject, then **You choose**. An option may name a style from the UX craft skill's `reference/styles.md` (`skills/ux-craft/` in the plugin) only when its entry matches the pair and its "Fits" list names a product like this one, never because it is common; it then states what choosing it means and its accessibility traps in a few words.
3. **Who and where.** Who uses it and in what moment: device, setting, attention, how often they return. Options: the one or two readings the material supports, then **You choose**.
4. **What is fixed.** What is decided and must be kept: brand colours, a logo, fonts the project owns or licenses, platform conventions. Options: **Nothing is fixed**, **Some things are fixed** (the human types them), then **You choose** (the designer keeps what the code and the repo's assets already fix).
5. **What to avoid.** Looks, products or patterns the human dislikes, and why. Options: **Nothing in particular**, at most two looks from `procedures/slop.md` that a slop audit of this project reported or that its current screens or the brainstorm come closest to, then **You choose**.

## What is kept

Write the answers to `.idleflow/runs/active/design-brief.md`, one line per question: `- <question name>: <the answer in the human's words>`, `designer's choice` for **You choose**, followed by `(human not present)` when no one answered. Give the designer `Design brief: <path>` in every mode that writes or proposes a design. The designer carries the brief into the design system file's **Brief** section, so later runs follow it without asking.

A turned-down direction or proposal goes under **Looks this project avoids** with the human's reason, as the step that showed it says.
