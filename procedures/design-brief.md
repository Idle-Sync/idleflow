# The design brief

People still choose a design direction better than an agent does, so idleflow asks the human before the designer proposes directions, instead of inventing one. Read by `/idleflow:init` and `/idleflow:setup` (step 5b), by `/idleflow:feature` before **Directions first** (step 2c), and by `/idleflow:unslopify` before a restyle or a redesign. Only for a project with screens people see, a frontend or a game, as `procedures/design.md` §11 says; an API, a backend, a CLI or a library is never asked.

## When it is asked

- The design system file (`bash "$RUN" path design-system`) has a **Brief** section with answers: ask once **Keep the brief** / **Change it**. Keep → that section is the brief. Change → ask the questions below, each with the recorded answer offered first.
- Otherwise, ask the questions below.
- With no human present, ask nothing: every answer is `designer's choice (human not present)`, recorded once for the whole brief as `procedures/talking.md` **Deciding for a human who is not there** says, and the message that ends the step says so.

## The questions

One question per AskUserQuestion call, in this order, each with its background in the message before it, as `procedures/talking.md` says. The options are drawn from this project's own material (`prd.md`, `brainstorm.md`, the market research, the issue, the code's current UI), never from a fixed list, and each says in plain words what choosing it means for the design. Every question ends with **You choose**: the designer decides that point from the product's subject and end users, and says what it decided. The human may always type their own answer instead. A question holds at most four options in all: when a recorded answer is offered first, drop project-drawn options from the end until it fits, and keep **You choose** last.

1. **References.** Products, sites or games the human admires, and what they like in each one: the quality, not the whole look. Options: up to two the project's material names (a competitor or a reference from the brainstorm), each with the quality it might lend, then **None in mind**, then **You choose**.
2. **The feel.** How the product should feel to its end users, as a pair of words that pull in different directions (`procedures/design.md` §1). Options: two or three pairs that fit the subject and differ from each other, then **You choose**. When a named style's entry in the UX craft skill's `reference/styles.md` (`skills/ux-craft/` in the plugin) matches a pair and its "Fits" list names a product like this one, the option may name that style, with what choosing it means and its accessibility traps in a few words. A style is never offered because it is common, only because its entry matches.
3. **Who and where.** Who uses it and in what moment: the device, the setting, how much attention they have, how often they come back. Options: the one or two readings the material supports, then **You choose**.
4. **What is fixed.** What is already decided and must be kept: brand colours, a logo, fonts the project owns or licenses, platform conventions it must follow. Options: **Nothing is fixed**, **Some things are fixed** (the human types them), then **You choose** (the designer keeps what the code and the repo's assets already fix).
5. **What to avoid.** Looks, products or patterns the human dislikes, and why. Options: **Nothing in particular**, the looks of `procedures/slop.md` a slop audit of this project reported or its current screens or the brainstorm come closest to, at most two, then **You choose**.

## What is kept

Write the answers to `.idleflow/runs/active/design-brief.md`, one line per question: `- <question name>: <the answer in the human's words>`, `designer's choice` for **You choose**, and `(human not present)` after it when no one answered. Give its path to the designer as `Design brief: <path>` in every mode that writes or proposes a design. The designer carries the brief into the design system file's **Brief** section, so later runs follow it without asking again.

A turned-down direction or proposal goes under **Looks this project avoids** with the human's reason, as the step that showed it says.
