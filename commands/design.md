---
description: "Design passes on built screens, run on their own outside a feature run. critique reviews named screens against the design handbook, the design system and the UX craft practices and reports. polish proposes a final craft pass (spacing rhythm, alignment, type details, every state); type, colour and motion do the same for one concern. Each proposal is shown current against proposed, kept as an artifact or applied through an idleflow run. live changes a screen in a scratch copy, shows it rendered and repeats on your words until you stop, then keeps or applies it. Usage: /idleflow:design <critique | polish | type | colour | motion | live> <screens>"
argument-hint: "<critique | polish | type | colour | motion | live> <screens>"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, Agent, AskUserQuestion
---

How you talk to the human (plain language, `language:`, `tone:` and `explain:` from conventions): `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md`; read it now.

You review, propose and show; changes to the project are made by an idleflow run this command starts, never by you directly. The passes add no rules of their own: they apply the design handbook, `${CLAUDE_PLUGIN_ROOT}/procedures/design.md`, with its reference values in `procedures/design-data.md` beside it; the principles in the design knowledge base, `${CLAUDE_PLUGIN_ROOT}/docs/research/design-knowledge.md`; and the working patterns of the UX craft skill, `${CLAUDE_PLUGIN_ROOT}/skills/ux-craft/SKILL.md`. Read the handbook now.

```bash
RUN="${CLAUDE_PLUGIN_ROOT}/scripts/run.sh"     # keep the quotes: the path may contain spaces
```

Agents are exposed as `idleflow:<name>`; spawn each as `commands/feature.md` **Spawning an agent** says (`bash "$RUN" agent <name>` first).

## 1. Which pass, on which screens

1. Read the first word of the arguments as the pass: `critique`, `polish`, `type`, `colour`, `motion` or `live`; the rest names the screens (`live` takes one). With no pass named, ask: **Critique** / **Polish** / **One concern** (then **Type** / **Colour** / **Motion**) / **Live**. With no screens named, ask which screens, as typed text: a route, a screen's name or a file that builds it.
2. `bash "$RUN" ui`. On `no`, tell the human the repo has no screens these passes can look at and stop. When `.idleflow/conventions.md` is missing, run R1 of `${CLAUDE_PLUGIN_ROOT}/procedures/repo-setup.md` first, then commit what it wrote (`chore: idleflow conventions`).
3. **The design system.** `bash "$RUN" path design-system` gives its path. When no file is there, say that these passes measure screens against the project's design system and this repo has none yet, and ask: **Set it up first** (`/idleflow:setup` records the design system from the UI the code already has; stop here and name it) / **Go on with the handbook alone** (every finding that needs a token names the token to add, and the report says the system was missing).

## 2. What each pass covers

Each pass looks only at its own concern, and names, in every finding, the UX craft practice it builds from (`ux-craft: <topic> — <practice>`) and the knowledge base section it rests on (`§<n>.<m>`).

| Pass | Looks at | Handbook | Knowledge base | UX craft topics |
|---|---|---|---|---|
| `critique` | the whole screen: direction, type, colour, space, hierarchy, motion, every state, accessibility, the generic look | §1 to §9 | every section a finding touches | every topic a finding touches |
| `polish` | spacing rhythm, alignment, type details, every state | §2, §4, §5, §7 | §1.6, §3, §4 | `visual-details.md`, `space-and-colour.md`, `feedback.md` |
| `type` | families, the scale, line length, line height, tracking, typographic details | §2 | §1 | `visual-details.md` |
| `colour` | roles, contrast with its measured ratio, neutrals, signal colours, dark and high-contrast values, depth | §3, §8 | §2, §4 | `space-and-colour.md`, `visual-details.md` |
| `motion` | purpose, duration, easing, origin, interruption, reduced motion, feedback at the element, continuity between screens | §6 | §5, §6 | `animation.md`, `feedback.md` |
| `live` | what the human asks for, round by round | the sections the change touches | the sections the change touches | the topics the change touches |

## 3. The audit run and where the screens are served

1. `bash "$RUN" new --audit design-<pass>` (an audit run builds nothing). `new` parks a run left active and says so: repeat that line, and that `/idleflow:feature resume <id>` brings it back. It refuses, changing nothing, while one of that run's jobs or previews still runs: show its message and stop. Write everything below into `.idleflow/runs/active/design/` (create it).
2. **Where the app is served**, the way `/idleflow:unslopify` serves it. `bash "$RUN" commands`. When `preview` is listed and unapproved, ask as `commands/feature.md` **Repo commands** says. For `live`, stop here: section 6 serves the scratch copy. With an approved preview, `bash "$RUN" preview main start` and keep the address it prints. Without one, ask once: **Give the address of the app running on this machine** (the human starts the app) / **Work from the code** (every finding only a rendered screen could confirm is reported as unverified). Take only an `http` or `https` address on `localhost`, `127.0.0.1` or `[::1]`; ask again for any other, and never pass one on.

## 4. The review: every pass but live

Spawn `idleflow:review-design` with a standalone review prompt. It gives: the repo root; the line `Standalone pass: <pass> — no task, spec or diff`; the screens; the design-system path (or `none`); the handbook, `design-data.md`, knowledge base and UX craft skill paths; the row of section 2's table for this pass, as the scope; the address, or `Screenshots: not taken (no preview and no address given)`; the output path `.idleflow/runs/active/design/<pass>.md` and the screenshots folder `.idleflow/runs/active/design/<pass>/`. It also says, in these words or plainer:

- The screens as built are what you review. There is no run spec: check 1 is against the design system's components and the handbook. Find the files that build each named screen from its route, and run checks 2 to 8, and the craft check (3b) when the reviewer has it, on those files instead of a diff, each pass keeping to its row's scope; every pattern on them counts, not only one a diff brings in. Check 7's scan runs on those files, and every row it prints is reported.
- Review only the scope given. A finding outside it is left out.
- When the prompt gives an address, the app is served already: start and stop nothing. When it gives preview start and stop commands, start and stop the app only with those, as check 5 says. Open each screen at the address, at 390 px and 1440 px wide, in each state the screen has, and save every image into the screenshots folder as `<screen>-<state>-<width>.png`, naming it in the finding's `where:`.
- Each finding's `fix:` names the token or component, the current value and the proposed one, the UX craft practice (`ux-craft: <topic> — <practice>`) and the knowledge base section (`§<n>.<m>`) it rests on.
- Write the review in your output format with `task: design-<pass>`; the verdict line is kept, and this command reads only the findings and the `unverified:` entries. Change nothing in the repo.

Then `bash "$RUN" preview main stop` when step 3 started it.

## 5. The report and the human's choice

Read the review. When it has no findings, say so with what it checked and anything unverified, `bash "$RUN" finish done`, and stop.

**critique.** Show the screenshots with their findings as `procedures/talking.md` **Showing something visual** says. Tell the human each finding in one line: the screen and width, what an end user sees, its severity, and the practice and section behind it; then what is unverified and why. Give the review's path as it will be once the run finishes (`.idleflow/runs/<the id step 3's new printed>/design/critique.md`). A critique fixes nothing: `bash "$RUN" finish done`, and say that `/idleflow:design polish <screens>` or a focused pass proposes the changes.

**polish, type, colour, motion.**

1. Write `.idleflow/runs/active/design/compare.html`, current against proposed: for each finding, the screenshot of the screen as it is beside a sketch of the changed part built from the design system's tokens with the proposed values, the change in one line, its token, practice and section. It works opened from disk, as **Showing something visual** says. Show it that way, and tell the human each finding in one line.
2. Ask: **Keep it as an artifact** (nothing in the project changes; the page and the review stay in the run folder) / **Apply it** (slower: an idleflow run makes the changes, with its own review). On keep, `bash "$RUN" finish done` and give the page's path as it will be once the run finishes.
3. On apply, when there is more than one finding, ask which to apply (multiSelect, four per question). Write `.idleflow/runs/active/design/fix-issue.md`, the issue for the fix run, titled `Design <pass>: <the screens>`. It lists each chosen finding with its screen, the token or component, the current and proposed values, its practice and section, and its screenshot's path as it will be once the run finishes. Its acceptance: each listed change is on its screen at both widths with the design system's tokens; nothing else on those screens changes; links, ids, test hooks, handlers and routes in the changed files are unchanged; every state the screen had still holds.
4. `bash "$RUN" finish done`. The fix issue is now `.idleflow/runs/<the id step 3's new printed>/design/fix-issue.md`.
5. Read `${CLAUDE_PLUGIN_ROOT}/commands/feature.md` and follow it with the fix issue's path as the issue. Its UI tasks get the design reviewer as that file says. Come back here when it ends with the tasks merged; when it ends otherwise, report that and stop.
6. **Checked again.** After the merges, with no run active: `bash "$RUN" new --audit design-<pass>-check`, then steps 3.2 and 4 on the same screens with the output `.idleflow/runs/active/design/check.md` (screenshots in `.idleflow/runs/active/design/check/`). Show each screen before and after (the first review's screenshots beside the check's) as **Showing something visual** says, and tell the human which findings are gone, any that remain and any new one. A new finding is never left unreported: offer to apply it as in step 2. Then `bash "$RUN" finish done`.

## 6. Live

Nothing in the project changes until the human chooses **Apply it**: every change is made in a scratch copy and shown from there.

1. **The scratch copy needs its own preview.** It is served with the repo's approved preview, from its own worktree. When there is no approved preview, or conventions say `preview_in: main` (the app runs only from the main checkout, so a copy cannot be served), say why live cannot run here and ask: **Polish this screen instead** (section 4 with `polish`) / **Stop**.
2. `bash "$RUN" wt add live` (exit 7: ask about `worktree_setup` as `commands/feature.md` **Repo commands** says; any other failure: show it and stop) gives the scratch copy's path. `bash "$RUN" own live '<JSON array of globs>'` with the files that build the screen and the style, token and component files it uses, so nothing else in the copy can change.
3. **Round 0.** `bash "$RUN" preview live start`, then spawn `idleflow:review-design` as section 4 says with `live` as the pass and the copy's address, the output `.idleflow/runs/active/design/live-0.md` and the screenshots folder `.idleflow/runs/active/design/live-0/`. Show the screen at both widths as **Showing something visual** says, and ask what to change (typed text), unless the arguments already said.
4. **Each round** `<n>`, on the human's words:
   - Write `.idleflow/runs/active/design/live-<n>-change.md`: the human's words, the screen, the tokens and components involved, and the practice and section the change follows. Spawn `idleflow:implementer` with: task id `live`, the copy's path, an extract with `owns:` the globs of step 2 and `ui: true`, the change as its acceptance and, beside it, that nothing else on the screen changes and every value comes from the design system's tokens; the design-system, handbook and UX craft skill paths; `.idleflow/conventions.md`; `Repo gate: none`; and the path of `run.sh`.
   - `bash "$RUN" preview live stop`, `bash "$RUN" preview live start`, then the review of round 0 with the outputs `live-<n>.md` and `live-<n>/`. Show the screen before this round and after it, side by side, with any finding the review raised, and ask what to change next, or whether to stop.
   - **Variants.** When the human wants to see several ways to make a change, or the change leaves open how a component or interaction should look or behave, spawn `idleflow:designer` with `Variants mode: <slug> — <what is open>`, the design-system path inside the scratch copy (so the pick it records stays in the copy until **Apply it**; add that file to the copy's globs with `own live` first), the handbook and `design-data.md` paths, and the variants folder `.idleflow/runs/active/design-variants/<slug>/`. Show its `preview.html` as **Showing something visual** says and ask which version, and why (one option per version from its `variants.md`, the recommended one first). Spawn the designer again with `Variant chosen: <slug> <n> — <the human's reason>`; the chosen version becomes the next round's change.
5. **Stop**, when the human says so. `bash "$RUN" preview live stop`. Write `.idleflow/runs/active/design/live.html`: the screen at round 0 beside the last round, at both widths, with each round's change in one line, and show it as **Showing something visual** says. `git -C <the copy's path> diff <its base sha> HEAD > .idleflow/runs/active/design/live.diff`, with the base sha from `bash "$RUN" get tasks.live.base_sha`. Ask: **Keep it as an artifact** / **Apply it**.
6. **Keep it as an artifact.** `bash "$RUN" wt rm live`, then `bash "$RUN" finish done`. Give the page's path as it will be once the run finishes, and say that the branch `idleflow/<the run id>/live` still holds the changes.
7. **Apply it.** Write `.idleflow/runs/active/design/fix-issue.md`, titled `Design live: <the screen>`: each round's change in order, the path of `live.diff` and of the last round's screenshots as they will be once the run finishes, as the reference the fix run builds to. Its acceptance: the screen at both widths shows each listed change with the design system's tokens and matches the last round's screenshots; nothing else changes; links, ids, test hooks, handlers and routes are unchanged; every state the screen had still holds. Then `bash "$RUN" wt rm live`, `bash "$RUN" finish done`, and follow section 5's steps 5 and 6 with that issue.

## 7. Inside a feature run

`commands/feature.md` step 8 runs `polish` here after the browser check after merge, inside its own run, on the screens its `ui: true` tasks changed. Then:

- Start no audit run, ask nothing about keeping or applying, and change nothing.
- Spawn `idleflow:review-design` as section 4 says, with `polish` as the pass, the preview commands the browser check after merge used (`bash "<absolute path of run.sh>" preview main start` and `... preview main stop`, for it to start and stop) in place of an address, or `Screenshots: not taken (<why>)` when that check had none, the output path `.idleflow/runs/active/review/merged-polish.md` and the screenshots folder `.idleflow/runs/active/review/merged-polish/`.
- Write `.idleflow/runs/active/review/merged-polish.html` as section 5 step 1 says, and show it.
- Each finding is a finding after merge, recorded as step 8 **Findings after merge** says, with its `/idleflow:fix` command. Its `unverified:` entries are reported with the merged tasks'.

## Rules

- Never call a screen polished or finished; report what was checked, what changed, what is unverified and what needs a human's taste.
- Nothing in the project changes outside the fix run, and in live mode outside the scratch copy, which only the implementer and the designer write.
- A pass proposes from the handbook, the design system, the knowledge base and the UX craft skill; it never brings in a look of its own.
