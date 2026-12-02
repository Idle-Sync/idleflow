---
description: "Prepare the launch of what this project shipped, from what idleflow recorded: a short launch video built on the app's real screens, a post for each channel written to that channel's rules, an Open Graph image, release notes, landing page copy, a store listing for a mobile app and a launch plan. Every claim is traced to what shipped. Nothing is posted or published; you publish. Usage: /idleflow:launch-video [what to launch]"
argument-hint: "[what to launch]"
allowed-tools: Bash, Read, Write, Edit, Grep, Glob, Agent, AskUserQuestion, Skill
---

How you talk to the human (plain language, `language:`, `tone:` and `explain:` from conventions): `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md`; read it now. What the kit holds and its rules: `${CLAUDE_PLUGIN_ROOT}/procedures/launch.md`; read it now.

You prepare; the human publishes. Never post, publish, upload, push, tag or send anything, and never install anything without the human's yes for that one action.

```bash
RUN="${CLAUDE_PLUGIN_ROOT}/scripts/run.sh"     # keep the quotes: the path may contain spaces
```

Agents are exposed as `idleflow:<name>`; spawn each as `commands/feature.md` **Spawning an agent** says (`bash "$RUN" agent <name>` first).

## 1. What there is to launch

When `.idleflow/conventions.md` is missing, run R1 of `${CLAUDE_PLUGIN_ROOT}/procedures/repo-setup.md` first, then commit what it wrote (`chore: idleflow conventions`). Read the PRD (`bash "$RUN" path prd`), the market research (`bash "$RUN" path market-research`, or the path the PRD names), the progress file (`bash "$RUN" path progress`) and the design system (`bash "$RUN" path design-system`), each when it exists. When the progress file and `.idleflow/runs/` show no finished run with merged tasks, tell the human there is nothing shipped to launch yet and stop. When the arguments name a part, the kit covers that part.

`bash "$RUN" new --audit launch` (an audit run builds nothing). `new` parks a run left active and says so: repeat that line, and that `/idleflow:feature resume <id>` brings it back. It refuses, changing nothing, while one of that run's jobs or previews still runs: show its message and stop. `mkdir -p .idleflow/runs/active/launch/video .idleflow/runs/active/launch/posts .idleflow/runs/active/launch/og`.

## 2. The angle and the tone

From the PRD and the market research, write two or three angles: the audience, the problem in their words, and why this product, each one line. Ask with AskUserQuestion: the angle, the recommended one first and marked so, with the human free to type another; then the tone, the recommended one first, picked from what the audience reads. Record both in `launch/story.md` under `angle:` and `tone:`.

## 3. The screens

`bash "$RUN" ui`. On `yes`: `bash "$RUN" commands`. When `preview` is listed and unapproved, ask as `commands/feature.md` **Repo commands** says. With an approved preview, `bash "$RUN" preview main start` and keep the address it prints. Without one, ask once: **Give the address of the app running on this machine** (the human starts the app) / **Go on without screens** (the video is built from text cards in the design system's look, and the Open Graph image holds no screen) / **Stop**. Take only an `http` or `https` address on `localhost`, `127.0.0.1` or `[::1]`; ask again for any other, and never pass one on.

With a browser tool in this session (any tool that opens a page, acts in it as an end user does and takes a screenshot), walk the main journeys the PRD and the progress file name, as an end user would, at 1440 px wide and again at 390 px: save a screenshot of each screen that matters to the angle, and a short clip of each main journey when the tool can record one, into `launch/video/` with names in the order they are met. Write one line per file on what it shows. Then `bash "$RUN" preview main stop` when you started it. Without a browser tool, say so, and that `og.png` will not be rendered (the kit keeps `og.html`); the human may give screenshots or clips by path, which you copy into `launch/video/`. With no screens (`no`, or **Go on without screens**), the video is built from text cards: the writer writes each card as a page in `launch/video/cards/`, and step 6 renders them.

## 4. The renderer and the music

Ask the renderer with AskUserQuestion, offering only what is available, the recommended one first: **The brag skill** (`brag`, when this session lists a `brag` skill) / **ffmpeg** (`lean`, when `command -v ffmpeg` finds it) / **Find a renderer** / **Kit without the video** (`none`). Then the music: **No music** / **A track I give** (its path and its licence; copy it into `launch/video/` and add its `licences.md` line) / **Find a licensed source**.

On **Find a renderer** or **Find a licensed source**, spawn `idleflow:library-scout` once, for what was asked: rendering a short captioned video from screenshots and clips, and music whose licence allows commercial use in a video, with `${CLAUDE_PLUGIN_ROOT}/procedures/research-sources.md`, `Curated suggestions: ${CLAUDE_PLUGIN_ROOT}/docs/research/curated-suggestions.md` and the output path `.idleflow/runs/active/launch/renderers.md`. Show its candidates, the recommended one first, and ask which to use; show the exact install or download command and run it only on a yes. A renderer installed this way is used as the lean route uses ffmpeg; a track found this way is copied into `launch/video/` with its `licences.md` line. With no pick, the route is `none`, or the video has no music.

## 5. The kit

Spawn `idleflow:launch-writer` with: the repo root, the launch folder `.idleflow/runs/active/launch/`, `${CLAUDE_PLUGIN_ROOT}/procedures/launch.md`, the angle and tone, the paths of the PRD, the market research, the progress file and the design system that exist, `.idleflow/runs/`, the list of files in `launch/video/` with their lines (or `Screens: none`, so the brief's shots are text cards), whether the app is a mobile app (from the PRD and the repo's platform folders and manifests), the route, `Vocabulary: <path>` when the repo has a vocabulary file (`test -f "$(bash "$RUN" path vocabulary)"`), and `Check with: bash "<absolute path of run.sh>" launch-check .idleflow/runs/active/launch`. Wait. Run the check yourself: exit 1 → send its lines back to the writer once; a second exit 1 → tell the human which claims have no source, in the final message.

## 6. The visuals

1. **The Open Graph image.** With a browser tool (without one, `og.png` is not made and the final message says so), open `launch/og/og.html` at 1200 × 630 px and save the screenshot as `launch/og/og.png`.
2. **The video**, by the route. When the shots are text cards, first open each page of `launch/video/cards/` with a browser tool at 1920 × 1080 and save it as `<n>.png` beside the page (the square shape is cut from its middle); without a browser tool the cards cannot be rendered, so the route is `none`. Then: `brag` → invoke the `brag` skill with `launch/video-brief.md` and the `launch/video/` folder, and have it write the render into `launch/video/`; `lean` → render it as `procedures/launch.md` **The video** says, with `ffmpeg` given the Bash tool's longest timeout, into `launch/video/launch-1920x1080.mp4` and `launch/video/launch-1080x1080.mp4` with their captions files; `none` → no render.
3. **Licences.** Any music or font the render used is in the launch folder with its line in `launch/licences.md`; `bash "$RUN" launch-check .idleflow/runs/active/launch` again, and any `no licence` line it prints is removed from the kit (re-render without that file) before the human sees it.

## 7. Review with the human

Show the human, as `procedures/talking.md` **Showing something visual** says, one page with: the video (or the brief and its screens when nothing rendered), the OG image, and each channel's post with what to attach. Ask: **Keep it all** / **Change something** (the human says what; send it to the writer as a revision, re-run the check, render again only what changed, and show again) / **Drop a piece**. Repeat until the human keeps it.

Then `bash "$RUN" finish done`, and tell the human: where the kit is (`.idleflow/runs/<the id step 1's new printed>/launch/`), each file in one line, the claims checked and any left without a source, the licences, and what is not done (a video not rendered, a channel left out and why). End with the launch plan's first three steps, each one the human takes: nothing was posted.
