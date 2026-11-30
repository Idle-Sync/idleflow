---
name: ux-craft
description: "Working patterns for the details that make an interface feel crafted: visual details, space and colour, feedback, destructive actions, forms, navigation, animation, the laws of UX, Gestalt, flows and microcopy, and named visual styles with their tokens, to build from once the brief chooses one. Each practice has its numbers, when not to use it, a shadcn/ui example that works in Next.js, a plain HTML/CSS version where the technique is CSS-level, and the states to check. Use when designing, building or reviewing a screen, when a review finding names a practice, or when asked how to make an interaction feel right. Usage: /idleflow:ux-craft [practice or topic]"
argument-hint: "[practice or topic]"
allowed-tools: Read, Grep, Glob
---

# UX craft

A reference to build from, not a style to copy. Each practice says what it does, the numbers that make it work, when not to use it, a working example and the states it handles. The principles behind them, with their research, are in the design knowledge base, `docs/research/design-knowledge.md` in the plugin.

## How to use it

1. Find the practice in the index below and read only its topic file in `reference/`, beside this file. Each practice is a `## ` heading there, in the order the index lists it: search the file for its heading and read that section alone. Read a whole topic file only when the work spans the topic.
2. Adapt the example; never paste it unchanged:
   - **Tokens:** the project's design system and tokens replace the example's classes and values; the example's numbers are where to start when the system has none.
   - **Library:** in a project on another component library, or none, the technique carries over and the components do not. Build it with what the project uses, or the HTML/CSS version.
   - **Brand:** the examples fix no colours, fonts or layout; the project's own direction decides those.
3. Check every state the entry lists, in a browser when one is available, at phone and desktop width, and with reduced motion on.
4. In a spec, a review finding or a fix, name the practice (`ux-craft: <topic> — <practice>`) so the next reader can look it up.

## Expressive or restrained

The product's feel, from the design brief or the design system's Direction, decides how much expressive motion it gets. Games, consumer products and moments of achievement get more; tools people work in all day stay restrained, and celebrations stay rare in both. Motion that explains a change of state is always wanted.

## The component library

The examples are written with shadcn/ui because it is copied into a project and owned there, on accessible primitives. That is the examples' language, not a requirement. They are written against shadcn/ui's Radix variant (CLI 4.23, Tailwind CSS v4.3), React 19.3, Next.js 16.4 and Motion 14.14, as each file's first lines say. shadcn's own default is now its Base UI variant, and each file's opening notes what differs there, so check which variant the project's `components.json` uses before adapting. When a project needs a component library and has none, the human chooses: idleflow offers shadcn/ui first, as the default, with the alternatives the library step found; a run with no human present takes that default and says so.

## Named visual styles

`reference/styles.md` holds named visual styles, each with what defines it, a theme as CSS variables, a card and a button in it, where it fits and where it does not, its accessibility traps and fixes, and the slop-catalogue patterns it overlaps. A style is design only when the design brief or the design system's Direction chose it (`Style: <name>`); taken by default, its look is what the catalogue reports. Read it when the brief or the human names a style, or when a direction is being built on one; never pick a style from it for lack of an idea.

## Index

| Topic | File | Practices, in file order |
|---|---|---|
| Visual details | `reference/visual-details.md` | Tabular numbers; Optical centering; Concentric radius; Alpha borders; Layered shadows; Balanced headlines and pretty body text; Masked scroll edges |
| Space and colour | `reference/space-and-colour.md` | One spacing scale from a 4px base; About 8px between a label and its field; About 32px between sections; About three spacing values per screen; Grouping by proximity with consistent spacing; The 60:30:10 colour split; One dominant hue with tinted neutrals |
| Feedback | `reference/feedback.md` | Typing and progress indicators; Tactile press; Dimmed backdrop behind modals; Origin-aware popovers and menus; The strong ease-out curve; Optimistic updates; Skeletons shaped like the content; Designed empty states; Visible focus; Contextual help; Destructive actions, tier 1: reversible, with undo; Destructive actions, tier 2: confirm in an AlertDialog; Destructive actions, tier 3: type to confirm |
| Forms | `reference/forms.md` | Labels above fields; Placeholders hint, they never label; Help text for rules and instructions; Errors next to the field, input kept; The right input type, autocomplete and inputmode; Validate on blur, not on every keystroke; Required and optional marking |
| Navigation | `reference/navigation.md` | Frequency of use decides placement; On mobile, a top bar and a bottom tab bar together; The nav adapts by width; Priority+ overflow, one item at a time; Crowding check |
| Animation | `reference/animation.md` | Expressive or restrained; Shared rules for every animation; Squash and stretch; Anticipation; Staging; Straight ahead and pose to pose; Slow in and slow out; Arcs; Secondary action; Timing; Exaggeration; Solid drawing; Appeal; Fade in and fade out; Screen-to-screen continuity |
| Laws | `reference/laws.md` | Fitts's law; Hick's law; Miller's law; Doherty threshold; Postel's law; Jakob's law; Parkinson's law; Tesler's law; Von Restorff effect; Serial position effect; Peak-end rule; Zeigarnik effect; Goal-gradient effect; Aesthetic-usability effect; Occam's razor; Pareto principle; Frequency of use; Banner blindness |
| Gestalt | `reference/gestalt.md` | Closure; Proximity; Similarity; Common region; Uniform connectedness; Prägnanz |
| Flows and copy | `reference/flows-and-copy.md` | Flows before screens; Information architecture; Naming in the end user's words; Microcopy as part of the spec; Clear error messages; Onboarding to a first useful result; Response-time budgets per action |
| Styles | `reference/styles.md` | Claymorphism; Glassmorphism; Neumorphism; Neo-Brutalism; Cybercore; Cyberpunk; Synthwave; Y2K Aesthetic; Pixel Art; Scrapbook; Conceptual Sketch; Surrealism; Ethereal; Bento Grid; Editorial Design; Swiss Design; Minimalism; Maximalism; Luxury Typography; Bohemian; Victorian; Wabi-Sabi |
