---
name: design-quick
description: "The light, fast form of idleflow's design step, for one screen. Shows a rendered mock of the screen as an artifact first, at phone and desktop width, made from the design brief, the design system and the ux-craft practices, and changes it as you ask; then you keep it as an artifact or build it, and on your yes it writes a short spec for the screen naming the practices it uses. No directions, design system pass or full spec. Usage: /idleflow:design-quick <the screen>"
argument-hint: "<the screen>"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, AskUserQuestion
---

# Design quick

```
PLUGIN="<plugin root>"               # two folders above this skill's base directory; keep the quotes
RUN="$PLUGIN/scripts/run.sh"
```

Read `$PLUGIN/procedures/quick.md` now: its rules apply at every step below. How you talk to the human: `$PLUGIN/procedures/talking.md`. Nothing in the project's code changes in this skill.

## 1. Start

`bash "$RUN" ui`. On `no`, tell the human the repo has no screens people see and stop. `ID=$(bash "$RUN" new --audit design-quick)` (a run that builds nothing; `new` parks a run left active and refuses while another session may still build it, as `commands/feature.md` step 0 says), then `bash "$RUN" modes` and note whether the project is prototyping, as `procedures/quick.md` says. Write the mock into `.idleflow/runs/active/preview/`.

## 2. What the screen is made from

- **The brief.** When the design system file (`bash "$RUN" path design-system`) has a **Brief** section with answers, it is the brief. Otherwise ask the questions of `$PLUGIN/procedures/design-brief.md`, as it says.
- **The design system**, when the file exists: its tokens, type and components, used as they are. Without one, the mock picks a small set of tokens from the brief and the code's current UI and lists them on the page, marked as proposed.
- **The practices.** `$PLUGIN/skills/ux-craft/SKILL.md`: for each part of the screen, read the practice that covers it and use its numbers.
- **The code**, when the screen exists already: what it shows and does today, so the mock keeps its content and actions.

## 3. The mock

One page, as `procedures/quick.md` **The preview by kind of change** says for a screen: the screen at phone width (390px) and desktop width (1440px) side by side, each in a frame of that width, with the states that matter to the screen. Beside each part, a one-line note names the practice it uses (`ux-craft: <topic> — <practice>`). Its content is the screen's own when the screen exists; otherwise it is invented for the mock, reads like the product's own and is never placeholder text. The page works opened from disk: inline CSS, no script, no request to another host.

Show it as **Showing something visual** says. When the human asks for a change, change the page and show it again, until they are done.

## 4. Keep or build

Ask **Keep it as an artifact** / **Build it in the code** as `procedures/quick.md` **Artifacts first** says.

- **Keep it as an artifact**: write `.idleflow/runs/active/preview/notes.md` (the screen, the brief it used, every change the human asked for), then `bash "$RUN" finish done`. The trail names the folder under `.idleflow/runs/<ID>/preview/` and `/idleflow:quick <that folder>` as the command that builds it later.
- **Build it in the code**: write `.idleflow/runs/active/preview/spec.md`, the short spec: the screen's parts in order, each with the tokens and components it uses, the practices it follows by name, the states it handles, and what it does at each width. Then `bash "$RUN" finish done`, and follow `$PLUGIN/skills/quick/SKILL.md` with the preview folder's path (`.idleflow/runs/<ID>/preview/`) as the ask.

The trail, as `procedures/quick.md` says, adds `/idleflow:feature <the screen>` as the full command that runs the design step with directions and a spec for every screen.
