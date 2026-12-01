# <Project name> — design system

The lasting record of how this product looks and behaves on screen. Every run that touches a screen reads it and follows it; the designer extends it, and a redesign is the only thing that replaces it. Keep it under 200 lines. A value written here is a choice the project made: a reviewer or a cleanup treats it as intended.

## Direction

The four lines from `procedures/design.md` §1: who it is for, the feeling, the one signature, what it is not. Then the platform it designs for (`procedures/design-data.md`, "Platforms other than the web": browser, native mobile, native desktop or cross-platform, and for cross-platform which components adapt per platform), and the product category it started from with each part of that category's starting system the direction changed and why. Then `Style: <name>` when the human chose a named style from the UX craft skill's `reference/styles.md`, with its tokens carried into the sections below; `Style: <family> (written for this project)` when the direction chose a style family that file does not name; or `Style: none`.

### Style family

Only when `Style:` is not `none`; remove this section otherwise. It is the one record of the style's rules: the reason the direction chose it, then its rule set, one line each, taken from the `Style:` entry in `reference/styles.md` when the line names one and written for this project otherwise. Every screen follows it as it follows the tokens:

- **Type:** <the faces, weights, cases and sizes the family uses, and what it never uses>
- **Colour use:** <how much colour, where it goes, how surfaces and accents relate>
- **Space:** <density, rhythm, alignment and grid>
- **Shape:** <corners, borders, lines and how elements are bounded>
- **Depth:** <the one depth technique the family uses, or flat>
- **Motion:** <how much moves, how and at what speed>

Source: `skills/ux-craft/reference/styles.md` <section> | written for this project. A screen that departs from a line here says why in its spec.

## Brief

The human's answers from `procedures/design-brief.md`: references and what they like in each, the feel, who uses it and where, what is fixed, what to avoid. `designer's choice` where the human left a point to the designer.

## Type

Families (display, body, mono when code is shown) with where each is used, the scale with its ratio, line heights, and the weights in use.

## Colour roles

One row per role, for light and dark, with the contrast ratio of every text role against its background.

| Role | Light | Dark | Contrast |
|---|---|---|---|

## Space and layout

The spacing scale, the grid and its breakpoints, the content widths.

## Shape and depth

Radius values and where each applies, borders, elevation levels.

## Motion

Durations and easing, what moves and why, and the reduced-motion behaviour. Then the feedback and transition tokens (`procedures/design-data.md` "Motion"): the feedback token for a change on the element an action concerns, the transition token for a move between screens, and what each becomes under reduced motion.

## Components

One line per component: its name, what it is for, the file that defines it. A component the human chose from side-by-side variants (`design-variants` in `procedures/design.md` §11) adds the version chosen and the human's reason.

## Libraries

The UI libraries in use and what each is for.

## Looks this project avoids

Looks the human has turned down, and generic patterns this project rules out, each with the reason.

## Game

Only for a game; remove this section otherwise. Art direction, palette use in play, HUD and menu style, in-game text, animation and feedback timing, and how the game reads at each screen size and aspect ratio.
