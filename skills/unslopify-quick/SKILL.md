---
name: unslopify-quick
description: "The light, fast form of /idleflow:unslopify, usable in any project with no idleflow setup, in a folder with no git, on a live site's address, or on rendered media (a video, an HTML composition, images or slides). In one pass it reads the UI, renders its main pages at phone and desktop width, finds what reads as generated against the slop catalogue, weighed against what the project chose, and builds the fixes (the look and the copy only) in a scratch copy. It shows current against proposed as an artifact before anything changes, then you keep the artifact, apply all, pick which, or apply none; chosen changes land on a new branch or stay uncommitted. Usage: /idleflow:unslopify-quick [pages, or a site's address]"
argument-hint: "[pages, a site's address, or rendered media]"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, AskUserQuestion, WebFetch
---

# Unslopify quick

One pass: find what makes a UI read as generated, and show the fixes before anything in the project changes. `/idleflow:unslopify` is the careful path, offered at the end when one pass is not enough.

## What it reads

`PLUGIN` is the folder two above this skill's base directory when it holds `procedures/slop.md`; otherwise the skill runs on its own and `PLUGIN` is unset.

- **The catalogue**: `$PLUGIN/procedures/slop.md`. On its own, read `https://raw.githubusercontent.com/Idle-Sync/idleflow/main/procedures/slop.md`; when that fails, say so and stop. Its tables, **Chosen or default**, **Fixing** and **Honest about the ceiling** rule every step below.
- **The practices**: `$PLUGIN/skills/ux-craft/SKILL.md` and the topic file each fix needs, and `$PLUGIN/docs/research/design-knowledge.md` for the principle behind a change. On its own, a fix names the catalogue pattern it removes and the principle in a sentence.
- **The scanners**, inside the plugin only: `$PLUGIN/scripts/slop-scan.sh` for the static tier (in a git repository its tracked files; in a plain folder its files, less dependencies, build output and caches), `$PLUGIN/scripts/slop-frames.sh` for a video's frames as `commands/unslopify.md` **Rendered media** says, and `$PLUGIN/scripts/slop-page.js` for the rendered tier. On its own, read the UI source for static patterns yourself and judge rendered ones from the screenshots. Never run or evaluate a script downloaded for this skill.
- **What the project chose**: its design system file and tokens, brand assets, `.idleflow/slop-waivers.md` when present, and lines holding `slop-ignore`.
- **What a quick pass was told no**: `.idleflow/slop-declined.md` when present. A change listed there is not proposed again; a full audit still reports and scores it.
- **The light skills' rules**: inside the plugin, read `$PLUGIN/procedures/quick.md` now; its rules apply where this file does not say otherwise. This pass is itself a preview, so it never asks the first question. How you talk to the human: `$PLUGIN/procedures/talking.md`.

**Prototyping mode**: `.idleflow/conventions.md` holds `care: blitz`, or the human said the project is a prototype.

## 1. The pass

Make a scratch folder outside the project (`mktemp -d`); everything written before step 4 goes there.

1. **Read the UI**: styles, tokens, components and main screens, or the pages the arguments name. With an address as the argument, the code is not here and cannot be changed: run steps 1.2 and 1.3 on those pages, then step 3 with each finding marked on the current page and no proposed side, then step 5; steps 2 and 4 do not run. Rendered media as the argument: the same; inside the plugin, turn them into pages as `$PLUGIN/commands/unslopify.md` **Rendered media** says, with this skill's scratch folder as the slop folder, judge each page as step 1.3 says, and mark each finding with its page (a video's finding carries its scene and time); on its own, judge the images and frames the human gives.
2. **Render** the main pages, at most five, at 390 and 1440 pixels wide, when a browser tool is available and the pages can be reached: the address given as the argument, an address on this machine the human gives, or the project's own dev command, run only with the human's yes. Inside the plugin, evaluate `slop-page.js` in each page. Screenshot each width into the scratch folder. Without a browser tool or an address, say so: rendered patterns are judged from the source alone.
3. **Find** each catalogue pattern present, and decide each hit as **chosen** or **default** per the catalogue's **Chosen or default**; a chosen hit is reported and never touched. Keep the defaults a polish-level fix removes: the change stays on the hit's own lines and uses only the project's own tokens and components. A default needing a new token, face, palette or layout is beyond one pass: note it for the closing offer, never prescribe it.

## 2. The proposal, without touching the project

1. **A scratch copy** of the working tree as the human sees it, uncommitted edits and new files included, in `<scratch>/proposal`: in a git repository, copy every file `git ls-files --cached --others --exclude-standard` lists that still exists, and link (never copy) the ignored files the dev server needs to start; otherwise copy the project folder without its dependency and build output folders. A plain copy: no git hook runs, nothing is registered in the project's repository. Never install dependencies for the copy: link the project's own dependency folder when serving needs it, and say so (a dev server may write its cache through the link).
2. **The fixes**, in the copy only, each one change: the look and the copy only, removal before replacement, per the catalogue's **Fixing**. Never change logic, links, routes, ids, handlers or test hooks: record them in each changed file before the change, compare after, and drop any change that moved one. Keep every changed line of copy before and after. Invent nothing: a missing fact stays a visible empty slot.
3. **Render the proposal** as in step 1.2, from the copy, on its own port; stop what this step started once the screenshots are taken. When it cannot be served, show each change as code beside the current screenshot, marked unrendered.

## 3. Current against proposed, as an artifact

One page in the scratch folder that works opened from disk (inline CSS and images, no script, no request to another host): each screen as it is beside the proposal, at phone and desktop width. Each change numbered, with the pattern it removes, the line before and after, and the principle it rests on (`ux-craft: <topic> — <practice>`, or the knowledge base's principle). Below them: patterns left as chosen, defaults beyond one pass, and what no tool could check.

Publish it as a private artifact when this session can, and give the link; otherwise give the page's path. Tell the human in a few lines how the pages read now and what the proposal changes.

## 4. The choice

Ask, with the artifact as the result so far: **Keep it as an artifact** / **Apply all** / **Pick which** / **Apply none**. Recommend **Keep it as an artifact** in prototyping mode, otherwise **Apply all**. Applying is slower: it changes the project's files and renders the pages again.

- **Pick which**: one question per change (multiSelect, four changes per question), each named with what it removes.
- **Where the changes go**, before any is written: **A new branch (Recommended)**, created from the current one, or **Leave them uncommitted** in the working tree. In a repository with no commit yet, or no git repository, they are left uncommitted, after the human's yes. Never commit to the current branch; never push.
- **Apply**: write each chosen change to the project exactly as in the copy. Render the changed pages again and compare with the proposal: links, ids, handlers, routes and test hooks are as they were, and no pattern appears that the pass did not find. A change that fails either is taken back and reported. On a new branch, stage only the files the applied changes touched and the declined file (`git add -- <files>`), and commit them in one commit whose subject says what was removed, in the repo's commit format. A file that held the human's own uncommitted edits before step 4 stays out of the commit, its change written but uncommitted, and the close says which.
- **Turned down**: append each change the human did not choose to `.idleflow/slop-declined.md` (create it with the heading `# Fixes a quick pass was told no`) as `- <pattern id> at <where>: <the change in a few words> (<date>)`. Write it beside the applied changes, in their commit or uncommitted with them; after **Keep it as an artifact** or **Apply none**, ask once before writing it.

Stopping at any step leaves the project as it was. At the close, remove `<scratch>/proposal` (its links go, not what they point to); the artifact's page and screenshots stay, and the closing message gives their path.

## 5. The close

What changed (each change in one line, with the branch or "uncommitted"), what was left as chosen, what no tool could check, and the artifact. When the pass noted defaults beyond one pass (a palette, a type scale or a composition that reads as generated), offer `/idleflow:unslopify <the pages>` for a restyle or a redesign, with that reason. Never call the result designed or slop-free.

## Rules

- Nothing in the project changes before the human's answer in step 4, and nothing outside the chosen changes and the declined file changes at all, apart from what a dev server the human said yes to writes through the linked dependency folder.
- No dependency is added, nothing is installed, and no repo command or dev server runs without the human's yes.
- The project's own brand, and anything its design system records as chosen, stay as they are.
