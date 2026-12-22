# <Project name> — design system

How this product looks and behaves on screen. Every run that touches a screen follows it; the designer extends it; only a redesign replaces it. Aim for about 200 lines. A value here is a deliberate choice: reviewers and cleanups treat it as intended.

## Direction

The four lines from `procedures/design.md` §1: who it is for, the feeling, the one signature, what it is not. Then the platform (`procedures/design-data.md`, "Platforms other than the web": browser, native mobile, native desktop or cross-platform, and for cross-platform which components adapt per platform), and the product category it started from, with each part of that category's starting system the direction changed and why. Then `Style: <name>` when the human chose a named style from the UX craft skill's `reference/styles.md`, its tokens carried into the sections below; `Style: <family> (written for this project)` for a style family that file does not name; or `Style: none`.

### Style family

Only when `Style:` is not `none`; remove it otherwise. The one record of the style's rules: why the direction chose it, then its rule set, one line each, from the `Style:` entry in `reference/styles.md` when the line names one, else written for this project. Every screen follows it like the tokens:

- **Type:** <the faces, weights, cases and sizes the family uses, and what it never uses>
- **Colour use:** <how much colour, where it goes, how surfaces and accents relate>
- **Space:** <density, rhythm, alignment and grid>
- **Shape:** <corners, borders, lines and how elements are bounded>
- **Depth:** <the one depth technique the family uses, or flat>
- **Motion:** <how much moves, how and at what speed>

Source: `skills/ux-craft/reference/styles.md` <section> | written for this project. A screen that departs from a line here says why in its spec.

## Brief

The human's answers from `procedures/design-brief.md`: references and what they like in each, the feel, who uses it and where, what is fixed, what to avoid. `designer's choice` where the human left a point open.

## Type

Families (display, body, mono when code is shown) and where each is used, the scale and its ratio, line heights, weights in use.

## Colour roles

One row per role, for light and dark, with the contrast ratio of every text role against its background.

| Role | Light | Dark | Contrast |
|---|---|---|---|

## Space and layout

The spacing scale, the grid and its breakpoints, the content widths.

## Shape and depth

Radius values and where each applies, borders, elevation levels.

## Motion

Durations and easing, what moves and why, reduced-motion behaviour. Then the tokens from `procedures/design-data.md` "Motion": feedback (a change on the element an action concerns), transition (a move between screens), and what each becomes under reduced motion.

## Components

One line per component: name, purpose, defining file. A component the human chose from side-by-side variants (`design-variants` in `procedures/design.md` §11) adds the version chosen and the human's reason.

## Libraries

The UI libraries in use and what each is for.

## Looks this project avoids

Looks the human turned down and generic patterns this project rules out, each with the reason.

## Game

Only for a game; remove it otherwise. Art direction, palette use in play, HUD and menu style, in-game text, animation and feedback timing, how it reads at each screen size and aspect ratio.
