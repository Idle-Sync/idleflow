---
description: "Find what makes a project's UI read as AI-generated, and fix it at the level you choose. Scans the code and the rendered pages against a cited catalogue of patterns, weighs each against the project's design system so a chosen look is never treated as a default, scores pages on combinations of patterns rather than single hits, and reports. On your choice of polish, restyle or redesign it fixes through an idleflow run with the project's own tokens, then checks the fixed pages again so one generic look is not traded for another. Usage: /idleflow:unslopify [pages or screens to audit]"
argument-hint: "[pages or screens to audit]"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, Agent, AskUserQuestion
---

How you talk to the human (plain language, `language:`, `tone:` and `explain:` from conventions): `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md`; read it now.

You audit and report; fixes are made by an idleflow run that this command starts, never by you directly. The catalogue, the chosen-or-default rule, the scoring and the fix levels are in `${CLAUDE_PLUGIN_ROOT}/procedures/slop.md`; read it now.

```bash
RUN="${CLAUDE_PLUGIN_ROOT}/scripts/run.sh"     # keep the quotes: the path may contain spaces
SCAN="${CLAUDE_PLUGIN_ROOT}/scripts/slop-scan.sh"
FRAMES="${CLAUDE_PLUGIN_ROOT}/scripts/slop-frames.sh"
```

**What is audited.** The arguments name the target: pages or screens of this project (the default), or rendered media, a video, a standalone HTML composition, images or slides, or a folder or a site's address. Only the fix needs a git repository: the audit reads and renders, and changes nothing it audits.
- **Inside a git repository**, when git tracks the target (`git -C <the target's folder> ls-files -- <the target>` lists something; the project's pages always are): steps 1 to 5 below, with **Rendered media** in place of step 2.2 for media.
- **Otherwise**, outside a repository, in a folder git tracks nothing in, or on a site whose code is not here: the **Audit outside a repository** section at the end, in place of steps 1 to 5.

Agents are exposed as `idleflow:<name>`; spawn each as `commands/feature.md` **Spawning an agent** says (`bash "$RUN" agent <name>` first).

## 1. Is there a UI

`bash "$RUN" ui`. On `no`, when the arguments name no rendered media, tell the human the repo has no screens this command can audit and stop. When `.idleflow/conventions.md` is missing, run R1 of `${CLAUDE_PLUGIN_ROOT}/procedures/repo-setup.md` first, then commit what it wrote (`chore: idleflow conventions`).

## 2. The audit run

`bash "$RUN" new --audit unslopify` (an audit run builds nothing). `new` parks a run left active and says so: repeat that line, and that `/idleflow:feature resume <id>` brings it back. It refuses, changing nothing, while one of that run's jobs or previews still runs: show its message and stop. Its folder is `.idleflow/runs/active/`; write everything below into `.idleflow/runs/active/slop/`.

`bash "$RUN" modes`. In prototyping mode (`care: blitz`, or the human said so), offer the light version first, as `${CLAUDE_PLUGIN_ROOT}/procedures/quick.md` **Prototyping mode** says: **The light version: /idleflow:unslopify-quick (Recommended)** / **The full command**. The light version runs `bash "$RUN" finish done` on this audit run, which has done nothing yet, then follows `${CLAUDE_PLUGIN_ROOT}/skills/unslopify-quick/SKILL.md` with the arguments, and nothing below runs.

1. **Static tier.** `bash "$SCAN" --repo "$(git rev-parse --show-toplevel)" > .idleflow/runs/active/slop/static.tsv`.
2. **Where the app is served.** `bash "$RUN" commands`. When `preview` is listed and unapproved, ask as `commands/feature.md` **Repo commands** says. With an approved preview, `bash "$RUN" preview main start` and keep the address it prints. Without one, ask once: **Give the address of the app running on this machine** (the human starts the app) / **Audit without rendering** (the rendered patterns are reported as unverified). Take only an `http` or `https` address on `localhost`, `127.0.0.1` or `[::1]`; ask again for any other, and never pass one on.
3. **Spawn `idleflow:slop-auditor`** in Audit mode, with `Media pages: <path of media.tsv>` for rendered media, and with: the repo root, `${CLAUDE_PLUGIN_ROOT}/procedures/slop.md`, `${CLAUDE_PLUGIN_ROOT}/docs/research/human-made.md`, the path of `static.tsv`, `${CLAUDE_PLUGIN_ROOT}/scripts/slop-page.js`, the design-system path (`bash "$RUN" path design-system`, or `none` when no file is there), `.idleflow/slop-waivers.md` (or `none`), the address (or `Pages: none (<reason>)`), the pages the human named in the arguments (or `none`), the output path `.idleflow/runs/active/slop/audit.md` and `Talking rules: ${CLAUDE_PLUGIN_ROOT}/procedures/talking.md`.

## 3. The report and the human's choices

Read `audit.md`. Tell the human how the pages feel (made by people, mixed or generated, and how sure the auditor is: the line between them is a judgement, not a rule), the repo's score and the looks it reads as, each page's verdict and score in one line, the notes (palette patterns, which are not scored) in one line, what was left as chosen, and what is unverified; when the report's `catalogue:` line says `due a refresh`, say that the catalogue is older than six months, so newer patterns may be missing. Give the report's path.

1. **Ask** each item under "Ask" (four per AskUserQuestion call): **Chosen on purpose** / **A default**. Append each chosen one to `.idleflow/slop-waivers.md` (create it with the heading `# Looks this project chose`): `- <pattern id> at <where>: <the human's reason, or "chosen"> (<date>)`. A default stays a default. When any answer changed a page's score, spawn the auditor again in Audit mode with the same inputs, so the report and its fixes match the answers. When the same pattern has been waived three times or more, suggest writing the choice into the design-system file, where every run reads it.
2. `bash "$RUN" preview main stop` when step 2 started it, now that no re-audit is left. When the report has notes, ask once whether to include them in the fix (**Leave the notes**, recommended / **Fix the notes too**). **The level**: ask **Report only**, **Polish**, **Restyle** and **Redesign**, the auditor's recommendation first, each with what it would change from the report's "Fixes". When the report recommends a mix (`polish + redesign of <screens>` or `restyle + redesign of <screens>`), it is an option of its own in place of the weakest of **Polish**, **Restyle** and **Redesign** (**Report only** always stays), as the talking rules' "Weighing a mix of options" says, and from here on it is both of its levels: the steps and fix-issue lines for each part apply, and the light way below is not offered. When the human chooses **Polish**, ask once how to make it: **The light way (Recommended)**, where the fixes are shown as current against proposed and applied on the human's pick with no fix run (`/idleflow:unslopify-quick`), or **A reviewed fix run**, which goes on below. The light way commits the waivers file when it changed and runs `bash "$RUN" finish done`, then reads `${CLAUDE_PLUGIN_ROOT}/skills/unslopify-quick/SKILL.md` and follows it from its step 1, with the report's pages as the pages to read and the report's polish fixes (and its notes, when the human chose to fix the notes) as the defaults its step 1.3 keeps, and nothing below runs. On report only, commit the waivers file when it changed (`chore: record the looks this project chose`), `bash "$RUN" finish done`, and stop.
3. **Restyle**, **Redesign** or a mix: first the design brief, `${CLAUDE_PLUGIN_ROOT}/procedures/design-brief.md`; read it and follow it, and keep its path for the fix issue.
4. **Restyle**, alone or in a mix: leave out each proposed token change that alters what the brief fixes or moves toward what it says to avoid, and say which and why; then ask about each remaining one (multiSelect, four per question). A token with `source: the human's choice` needs the value from the human: ask for it, or for a reference to take it from; without an answer, that token is left out. Only the approved changes go ahead.

## 4. The fix

1. Write `.idleflow/runs/active/slop/fix-issue.md`, the issue for the fix run:
   - the title `Unslopify: <level, or the mix as the report names it> on <the pages>`;
   - what to change: for polish, every fix under "polish", and the fixes under "notes" when the human chose to fix the notes; for restyle, those plus each approved token change with its value; for redesign, the screens under "redesign" and the line `directions: yes` on its own; for a mix, the lines of each of its levels, with redesign only on the screens the mix names;
   - the rules from `procedures/slop.md` **Fixing**, copied in full, and the `ux-craft:` practice each fix builds from, as the audit names it;
   - for restyle and redesign, the line `Design brief: <its path as it will be once this run finishes>` on its own;
   - the absolute path of the audit's `static.tsv`, the baseline the acceptance compares with;
   - the acceptance: every listed pattern is gone from its place; `bash "<absolute path of slop-scan.sh>"` run in the task's own worktree (through `run.sh exec`) prints, for the files the task changed, none of the patterns listed for them and no pattern and file the audit's `static.tsv` lacks (compared by pattern and file, since a fix moves line numbers); links, ids, test hooks, handlers and routes in the changed files are unchanged; every changed line of copy is listed before and after in the task's report.
2. Commit the waivers file when it changed (`chore: record the looks this project chose`). `bash "$RUN" finish done`. The audit run's folder is now `.idleflow/runs/<the id step 2's new printed>/`: the fix issue is `<that folder>/slop/fix-issue.md` and the baseline below is `<that folder>/slop/audit.md`.
3. Read `${CLAUDE_PLUGIN_ROOT}/commands/feature.md` and follow it with the fix issue's new path as the issue. Its human questions, gate, reviews and merges apply as for any run. Come back here when it ends with the tasks merged; when it ends otherwise, report that and stop.

## 5. Checked again

After the fix run's merges, with no run active:

1. `bash "$RUN" new --audit unslopify-check`. Scan again as step 2.1, serve as step 2.2, and spawn the auditor in Check mode with step 2.3's inputs plus `Baseline: <the audit report>` and the fixed pages; output `.idleflow/runs/active/slop/check.md`. Stop the preview once the auditor has replied.
2. Read `check.md`. Show each fixed page before and after (the audit's and the check's screenshots side by side) as `procedures/talking.md` **Showing something visual** says. On `verdict: pass`, tell the human the new verdict and score per page, what was removed (`cleared:`), what was left as chosen, and the report's "Ceiling" in its own words.
3. On `verdict: fail`, show the new patterns and where they are, and ask: **Fix them now** (go to step 4 with polish, the fixes for the new patterns only, and this check as the baseline) / **Keep the result as it is**. A new pattern is never left unreported.
4. `bash "$RUN" finish done`.

## Rendered media

The slop folder is `.idleflow/runs/active/slop/` in a repository, and `$AUD` outside one. Each rendered artifact becomes pages the auditor judges like screens, written one per line to `<the slop folder>/media.tsv`, tab-separated: `<page name>`, `<the absolute path of the file to look at>`, `<its scene as <start>-<end> seconds, or ->`.
- **A video**: `bash "$FRAMES" <the video> "<the slop folder>/frames/<the video's name>"`. It writes a frame at each scene cut and one at the middle of each scene, and `frames.tsv` beside them, one line per frame: `<scene>`, `<cut|mid>`, `<time>`, `<scene start>`, `<scene end>`, `<frame file, relative to that folder>`. Each becomes a line of `media.tsv`: `scene <scene> <cut|mid> at <time>s of <the video's name>`, the frame file's absolute path, `<scene start>-<scene end>`. Exit 3: ffmpeg is not installed; exit 2: the file is not a video or no frame could be taken. Either way say so, with its message, and the video's rendered patterns are reported as unverified (`tool: ffmpeg`, or `environment: <the message>`).
- **A standalone HTML composition**: each file is a page, opened by the auditor at its file path.
- **Images or slides**: each image is a page. Slides given as a deck file are judged from images of its slides: ask the human to export them, or to point at the rendered slides, and take each as a page.

The report names each finding's page, so a video's findings carry its scene and time and the tool that made it can fix them at their source. Show the frames and pages with their findings on one page, as `procedures/talking.md` **Showing something visual** says.

## Audit outside a repository

No run is made and nothing is written into the target. Everything the steps above write into `.idleflow/runs/active/slop/` goes into `AUD="$HOME/.idleflow/audits/<the target's folder, file or host name>-$(date +%Y%m%d-%H%M%S)"` instead (`mkdir -p "$AUD"`), and `run.sh` is not used.
1. **Static tier**, for a folder: `bash "$SCAN" --repo "<the folder>" > "$AUD/static.tsv"`; repeat its stderr line on what it left out. A site's address or media alone have no source to scan: an empty `static.tsv`.
2. **The pages**: a site's address the human gave, the folder's HTML pages at their file paths, and **Rendered media** with `$AUD` as the slop folder. Pages served by the folder's own dev server are reached only at an address on this machine the human gives.
3. **The auditor**: spawn `idleflow:slop-auditor` directly (a project's agent customizations live in its repository, so there are none to read) in Audit mode with step 2.3's inputs, except: the folder as the repo root (or `none` for an address), the design-system file when the folder has one (`none` otherwise), `none` for the waivers, `Gaps: $AUD/gaps.md`, and `$AUD/audit.md` as the output.
4. **The report**: tell the human what step 3's first paragraph says, and put each "Ask" item to the human, writing the answers to `$AUD/answers.md`, never into the target; when an answer changes a page's score, spawn the auditor once more with the same inputs. Nothing else of steps 3 to 5 applies. Then the audit ends: a fix needs the project in a git repository, so say that, and for media made by a tool, that the report's scenes and times are what to give that tool. Give the paths of `audit.md` and the frames.

## Rules

- Never call the result designed or slop-free; report what changed, what was kept as chosen, and what needs a human's taste.
- Nothing in the repo changes outside the fix run, except `.idleflow/slop-waivers.md`, which this command writes only with the human's answers.
