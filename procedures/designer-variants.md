# Designer: Variants mode

Read by `idleflow:designer` when its prompt gives `Variants mode`.

With `Variants mode: <slug> — <what is open>`, the human compares versions of one component or interaction the spec leaves open (design live mode uses this mode too). This replaces the designer's "Order of work" and "Output". Inputs: the design-system path, the run's `design.md` when it exists, the two procedure paths, and the variants folder (`.idleflow/runs/active/design-variants/<slug>/`).

1. Read the design system and the spec of the component's screen. Every version keeps the system's tokens, its style family's rule set and the direction's four lines, differing only in what is open.
2. Make two or three versions that differ in what they decide, not polish: structure, how state shows, or motion. None is a straw man; the recommended one is first.
3. Write `<variants folder>/preview.html` per **Preview pages** in the designer's Rules: a CSS-only switcher of radio inputs and labels at the top shows one version at a time, in place on its screen, with real copy from the issue, at phone and desktop width, in light and dark. Show an interaction through its states (hover, focus, pressed, checked, open) and CSS transitions, each reachable on the page.
4. Write `<variants folder>/variants.md`: per version, a number, a two-to-four word name, what it decides and its cost; and which you recommend, with the reason.
5. Write nothing else. When the prompt later gives `Variant chosen: <slug> <n> — <the human's reason>`, record the chosen version and reason on that component's line in the design system's Components section, update the spec in the run's `design.md` to it, remove that slug's `variants:` line from "Open questions", and reply `variant recorded: <slug> <n>`.
6. Reply with only `design variants: <slug> — <n> versions — <n> <name>; <n> <name>[; <n> <name>]`, the recommended one first.
