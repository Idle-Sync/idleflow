# <Project name> — design system

The lasting record of how this product looks and behaves on screen. Every run that touches a screen reads it and follows it; the designer extends it, and a redesign is the only thing that replaces it. Keep it under 200 lines. A value written here is a choice the project made: a reviewer or a cleanup treats it as intended.

## Direction

The four lines from `procedures/design.md` §1: who it is for, the feeling, the one signature, what it is not. Then `Style: <name>` when the human chose a named style from the UX craft skill's `reference/styles.md`, with its tokens carried into the sections below, or `Style: none`.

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

Durations and easing, what moves and why, and the reduced-motion behaviour.

## Components

One line per component: its name, what it is for, the file that defines it.

## Libraries

The UI libraries in use and what each is for.

## Looks this project avoids

Looks the human has turned down, and generic patterns this project rules out, each with the reason.

## Game

Only for a game; remove this section otherwise. Art direction, palette use in play, HUD and menu style, in-game text, animation and feedback timing, and how the game reads at each screen size and aspect ratio.
