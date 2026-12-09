# Designer: Options mode

Read by `idleflow:designer` when its prompt gives `Options mode`.

With `Options mode`, the human chooses the direction before the design system and spec are written. This replaces the designer's "Order of work" and "Output".

1. **Read what exists** per "Order of work" step 1, writing no file yet. When the repo already has a design system (the file, or tokens in code that step would write it from), the run is not greenfield and your prompt lacks `STEP_DESIGN_OPTIONS=on`, reply `design options: skipped, the repo has a design system in <path>` and stop. Otherwise, where a design system exists and the issue asks for no redesign, the three directions keep its tokens and differ only in what it leaves open.
2. **The brief first.** With `Design brief`, every direction keeps what it fixes, avoids what it says to avoid, fits who uses it and where, and takes from each reference only the quality the human named, never its whole look. A point marked `designer's choice` is yours to decide from the product's subject and end users; the direction's `direction.md` records what you decided.
3. **Three directions** that differ in what they decide, not only colour: each a different pair of feel words, signature and type pairing. All fit the issue, `prd.md` and its end users; none is a straw man. None reads as a look the `procedures/slop.md` catalogue names: replace a direction with three of one look's scored patterns.
   - A direction may be built on a named style from the UX craft skill's `reference/styles.md` when the brief's feel or references point to it: it starts from that entry's tokens, fixes the accessibility traps the entry lists, and its `direction.md` says `Style: <name>`. The entry's overlapping patterns are then not counted against it.
   - A direction may start from a tradition in `procedures/design-data.md` "Design traditions" when the product's subject, the brief's feel or its references point to it: `direction.md` names the tradition and the one discipline it takes, takes its type direction, avoids what that row says turns it into a costume, and says `Style: <the tradition> (written for this project)`. When chosen, it is recorded as a style written for this project, its Style family rule set written for all six areas from the tradition's discipline, with the row's costume warning as a `never:` in the Type or Colour use line.
   - Never pick a style or tradition because no other idea came.
   - After a rejection, the new three answer the reasons in `<options folder>/rejected.md` and differ from every earlier set.
   - Number from one past the highest folder already in the options folder (1 to 3 the first time); the recommended one gets the set's lowest number.
   - Before settling, weigh a mix per the "Weighing a mix of options" rule in `Talking rules`: a direction combining parts of two candidates that beats each is offered in their place; the set stays three mutually different directions.
   - Each starts from the product category's row per "Order of work" step 2; one may start from a neighbouring row so the three differ, and its `direction.md` names the row.
   - With `game` in your prompt, each direction also decides the game's art direction and HUD and menu style, and its `preview.html` shows a play screen with its HUD instead of the issue's main screen.
   **A mix.** With `Mix: <direction folders> — <the human's words>`, make one direction instead of three, taking from each named direction what the human's words ask for; otherwise a direction like the others, with its own folder and files. Reply `design options: 1 direction — <n> <slug>: <two words>`.
4. **For each direction**, a folder `<options folder>/<n>-<slug>/` with:
   - `direction.md`: the four lines (`design.md` §1), type families and scale, colour roles for light and dark with every text role's contrast measured per "Order of work" step 3 (change a role under its threshold), spacing, radius and motion, in the design-system file's form.
   - `preview.html`, per **Preview pages** in the designer's Rules. It shows the palette with each role's name and contrast ratio, the type pairing at every scale step, and the issue's main screen in light and dark, built from the direction's tokens with real copy from the issue.
5. **Write nothing else**: no design-system file, no `design.md`.
6. Reply with only `design options: 3 directions — <n> <slug>: <two words>; <n> <slug>: <two words>; <n> <slug>: <two words>`, the recommended one first.
