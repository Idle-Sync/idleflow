---
name: unslopify-quick
description: "The light, fast form of /idleflow:unslopify, usable in any project with no idleflow setup, in a folder with no git, on a live site's address, or on rendered media (a video, an HTML composition, images or slides). In one pass it reads the UI, renders its main pages at phone and desktop width, finds what reads as generated against the slop catalogue, weighed against what the project chose, and builds the fixes (the look and the copy only) in a scratch copy. It shows current against proposed as an artifact before anything changes, then you keep the artifact, apply all, pick which, or apply none; chosen changes land on a new branch or stay uncommitted. Usage: /idleflow:unslopify-quick [pages, or a site's address]"
argument-hint: "[pages, a site's address, or rendered media]"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, AskUserQuestion, WebFetch
---

# Unslopify quick

One pass that finds what makes a UI read as generated and shows the fixes before anything in the project changes. `/idleflow:unslopify` is the careful path: an audit with levels and waivers, a reviewed fix run and a check after. This skill offers it at the end when one pass is not enough.

## What it reads

The skill works inside the idleflow plugin and installed on its own. `PLUGIN` is the folder two above this skill's base directory when it holds `procedures/slop.md`; otherwise the skill is on its own and `PLUGIN` is unset.

- **The catalogue**: `$PLUGIN/procedures/slop.md`. On its own, read it from `https://raw.githubusercontent.com/Idle-Sync/idleflow/main/procedures/slop.md`; when that cannot be read, say so and stop, since nothing can be weighed without it. Its tables, **Chosen or default**, **Fixing** and **Honest about the ceiling** rule every step below.
- **The practices**: `$PLUGIN/skills/ux-craft/SKILL.md` and the topic file each fix needs, and `$PLUGIN/docs/research/design-knowledge.md` for the principle behind a change. On its own, the fix names the catalogue pattern it removes and the principle in a sentence.
- **The scanners**, inside the plugin only: `$PLUGIN/scripts/slop-scan.sh` for the static tier (in a git repository its tracked files; in a plain folder its files, less dependencies, build output and caches), `$PLUGIN/scripts/slop-frames.sh` for a video's frames, as `commands/unslopify.md` **Rendered media** says, and `$PLUGIN/scripts/slop-page.js` for the rendered tier. On its own, with no plugin to run them from, read the UI source for the static patterns yourself, and judge the rendered ones from the screenshots. Never run or evaluate a script downloaded for this skill.
- **What the project chose**: its design system file and tokens, its brand assets, `.idleflow/slop-waivers.md` when it exists, and lines holding `slop-ignore`.
- **What a quick pass was told no**: `.idleflow/slop-declined.md` when it exists. A change listed there is not proposed again; a full audit still reports and scores it, since turning down one fix is not choosing the look.
- **The light skills' rules**: inside the plugin, read `$PLUGIN/procedures/quick.md` now; its rules apply where this file does not say otherwise. This skill's pass is itself a preview, so it never asks its first question. How you talk to the human: `$PLUGIN/procedures/talking.md`.

**Prototyping mode**: `.idleflow/conventions.md` holds `care: blitz`, or the human said the project is a prototype.

## 1. The pass

Make a scratch folder outside the project (`mktemp -d`); everything this skill writes before step 4 goes there.

1. **Read the UI**: its styles, tokens, components and main screens, or the pages the arguments name. With an address as the argument, the rendered pages are all there is, and a site whose code is not here cannot be changed: run steps 1.2 and 1.3 on those pages, then step 3 with each finding marked on the current page and no proposed side, then step 5. Steps 2 and 4 do not run. With rendered media as the argument, the same holds: inside the plugin, turn them into pages as `$PLUGIN/commands/unslopify.md` **Rendered media** says, with this skill's scratch folder as the slop folder, judge each page as step 1.3 says, and mark each finding with its page, so a video's finding carries its scene and time for the tool that made it; on its own, judge the images and frames the human gives.
2. **Render** the main pages, at most five, at 390 and 1440 pixels wide, when a browser tool is available and the pages can be reached: the site's address given as the argument, an address on this machine the human gives for the app, or the project's own dev command, run only with the human's yes. Inside the plugin, evaluate `slop-page.js` in each page. Screenshot each width into the scratch folder. Without a browser tool or an address, say so: the rendered patterns are judged from the source alone.
3. **Find** each catalogue pattern present, and decide each hit as **chosen** or **default**, as the catalogue's **Chosen or default** says; a chosen hit is reported and never touched. Keep the defaults that a fix at polish level removes: the change stays on the hit's own lines and uses only the project's own tokens and components. A default that needs a new token, face, palette or layout to fix is beyond one pass: note it for the closing offer, never prescribe it.

## 2. The proposal, without touching the project

1. **A scratch copy** of the working tree as the human sees it, uncommitted edits and new files included: in a git repository, copy every file `git ls-files --cached --others --exclude-standard` lists that still exists, and link (never copy) the ignored files the dev server needs to start into `<scratch>/proposal`; otherwise copy the project folder without its dependency and build output folders. It is a plain copy, so no git hook runs and nothing is registered in the project's repository. Dependencies are never installed for the copy: link the project's own dependency folder into it when serving needs it, and say so, since a dev server may write its cache through the link.
2. **The fixes**, in the copy only, each one change: the look and the copy only, removal before replacement, as the catalogue's **Fixing** says. Never change logic, links, routes, ids, handlers or test hooks; record them in each changed file before the change and compare after, and drop any change that moved one. Every changed line of copy is kept before and after. Nothing is invented: a missing fact stays a visible empty slot.
3. **Render the proposal** the same way as step 1.2, from the copy, on a port of its own, and stop what this step started once the screenshots are taken. When it cannot be served, the proposal shows each change as code beside the current screenshot, marked unrendered.

## 3. Current against proposed, as an artifact

One page in the scratch folder that works opened from disk (inline CSS and images, no script, no request to another host): each screen as it is beside the proposal, at phone and desktop width. Each change is numbered on the page, with the pattern it removes, the line before and after, and the principle it rests on (the ux-craft practice by name, `ux-craft: <topic> — <practice>`, or the knowledge base's principle). Below them: the patterns left as chosen, the defaults beyond one pass, and what no tool could check.

Publish it as a private artifact when this session can publish one, and give the link; otherwise give the page's path. Tell the human in a few lines how the pages read now, and what the proposal changes.

## 4. The choice

Ask, with the artifact as the result so far: **Keep it as an artifact** / **Apply all** / **Pick which** / **Apply none**. In prototyping mode, **Keep it as an artifact** is recommended; otherwise **Apply all**. Applying is slower: it changes the project's files and renders the pages again to check them.

- **Pick which**: one question per change (multiSelect, four changes per question), each named with what it removes.
- **Where the changes go**, before any is written: **A new branch (Recommended)**, created from the current one, or **Leave them uncommitted** in the working tree. In a repository with no commit yet, or a project that is not a git repository, they are left uncommitted, after the human's yes. Never commit to the current branch, and never push.
- **Apply**: write each chosen change to the project, exactly as it was in the copy. Then render the changed pages again and compare with the proposal: the links, ids, handlers, routes and test hooks are as they were, and no pattern appears that the pass did not find. A change that fails either is taken back and reported. On a new branch, stage only the files the applied changes touched and the declined file (`git add -- <files>`), and commit them in one commit whose subject says what was removed, in the repo's commit format. A file that held the human's own uncommitted edits before step 4 is left out of the commit, with its change written but uncommitted, and the close says which.
- **Turned down**: each change the human did not choose is appended to `.idleflow/slop-declined.md` (create it with the heading `# Fixes a quick pass was told no`) as `- <pattern id> at <where>: <the change in a few words> (<date>)`, so a later pass does not propose it again. It is written beside the applied changes, in their commit or uncommitted with them; after **Keep it as an artifact** or **Apply none**, ask once before writing it.

The scratch folder holds only copies and links and is never registered anywhere, so stopping at any step leaves the project as it was. At the close, remove `<scratch>/proposal` (its links go with it, not what they point to); the artifact's page and screenshots stay, and the closing message gives their path.

## 5. The close

What changed (each change in one line, with the branch or "uncommitted"), what was left as chosen, what no tool could check, and the artifact. When the pass noted defaults beyond one pass (a palette, a type scale or a composition that reads as generated), offer `/idleflow:unslopify <the pages>`, the careful path, for a restyle or a redesign, with that reason. Never call the result designed or slop-free.

## Rules

- Nothing in the project changes before the human's answer in step 4, and nothing outside the chosen changes and the declined file changes at all, apart from what a dev server the human said yes to writes through the linked dependency folder.
- No dependency is added, nothing is installed, and no repo command or dev server runs without the human's yes.
- The project's own brand, and anything its design system records as chosen, stay as they are.
