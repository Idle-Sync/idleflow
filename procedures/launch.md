# The launch kit

What `/idleflow:launch-video` prepares, and the rules every piece follows. The command prepares; the human publishes. The launch writer (`agents/launch-writer.md`) writes the words and the video brief; the command captures the screens, renders and shows.

## What it reads

- The PRD and the market research (`idleflow-run.sh path prd`, `idleflow-run.sh path market-research`): audience, problem, competition and gap, the channels the audience uses.
- The progress file (`idleflow-run.sh path progress`) and finished runs under `.idleflow/runs/`: what shipped. An unticked milestone box, or a PRD feature no merged run built, is planned, never shipped.
- The design system (`idleflow-run.sh path design-system`): colour, type, spacing and motion tokens and its Direction.
- The running app, through the approved preview: the real screens and main journeys.

## The launch folder

Everything goes in `launch/` of the command's run folder (`.idleflow/runs/<id>/launch/` once the run finishes):

| File | What it holds |
|---|---|
| `story.md` | the audience, the angle, the tone the human chose, the hook, and the moments the video shows, each a screen or journey step of the running app |
| `claims.md` | every claim the kit makes, one line each, with its source (below) |
| `video-brief.md` | the video, shot by shot: what is on screen, the caption, the length of the shot, the motion between shots, the music cue |
| `video/` | the captured screens and clips, and the rendered video with its captions file |
| `posts/<channel>.md` | one file per channel: the post as it is published, the title where the channel has one, and what to attach. The channels are X, LinkedIn, Hacker News, Product Hunt and Reddit, plus any other the market research names as where the audience is |
| `og/og.html`, `og/og.png`, `og/meta.html` | the Open Graph image as a page built from the design system's tokens, its 1200 × 630 px render, and the page meta tags that point at it |
| `release-notes.md`, `changelog.md` | what merged since the last release, written for end users, and the entry for the repo's changelog |
| `landing.md` | landing page copy: the hero (headline, one supporting line, the primary action) and one block per shipped feature |
| `store-listing.md` | only for a mobile app: the store's title, subtitle, description, keywords and screenshot captions, within the store's limits |
| `help.md` | end-user help and FAQ in the form of `templates/system/help.md`, only when `idleflow-run.sh system-docs wanted` prints a `help:` line; the command copies it to the folder `idleflow-run.sh path system` prints on the human's yes |
| `plan.md` | where to post, in what order and when, what to answer in the first hours, and what to watch afterwards and how to tell it worked |
| `licences.md` | every asset the kit uses that the project did not make, with its source and licence |

## Rules

1. **Every claim is true of what shipped.** A claim is any sentence saying the product does, has, supports or is something, and any number. Each one, in every file of the kit, is a line in `claims.md`, which holds nothing else but headings: `- <the claim> — source: progress: "<a ticked milestone box of the progress file, its text after the box quoted exactly>"` or `- <the claim> — source: run <run id>` (a run that finished `done` with merged tasks that built it). Cut or rewrite a claim until it has such a source. `idleflow-run.sh launch-check` checks each source: the quote is the whole text of a ticked box, and the run finished with a merge.
2. **Planned is never shipped.** Planned, in-progress or PRD-only work appears only as what comes next, said as such, or not at all.
3. **Nothing is posted, published, uploaded or sent** without the human's yes for that one action. The kit is files; the human publishes them.
4. **The human sets the angle and the tone** before anything is written: two or three angles from the PRD and market research, recommended first, and the tone, asked as `procedures/talking.md` says.
5. **Each channel is written for how it reads.** Before writing a channel's post, read that channel's current rules for posters (posting guidelines, self-promotion and link rules, length and title limits) from the channel itself and follow them; cite the page in the post file's last line. A channel whose rules forbid this kind of post gets no post, and `plan.md` says why.
6. **Visuals use the product's own look**: the design system's tokens and fonts, the real screens, no stock imagery of people, no screen that is not the running app.
7. **Licences.** Music, fonts and any other asset the project did not make come only from a source whose licence allows this use, including commercial use and redistribution in a video. Copy each into the launch folder before anything uses it, with a line in `licences.md`: `- <its path in the folder> — <source> — <licence> — <its URL>`. `idleflow-run.sh launch-check` lists any audio or font file in the folder whose line is missing or incomplete. The human chooses the music; with no licensed source, the video has no music.
8. **Every visual is shown to the human for review** before it is final, as `procedures/talking.md` **Showing something visual** says.

## The video

- 20 to 60 seconds. The hook comes in the first three seconds, stated as the audience's problem or the angle, never the product's name alone.
- Three to five moments, each a real screen or short clip of a main journey, in the order an end user meets them; then the close: the name, the one line, and where to get it.
- A caption on every shot, readable with sound off, at the size and contrast the design system's type scale gives body text on that background.
- Motion between shots follows the design system's motion tokens; nothing moves that the human would have to wait for.
- Two shapes: landscape 1920 × 1080 and square 1080 × 1080.

**Rendering.** The human picks the renderer from those available, recommended first: the `brag` skill when the session lists it (`video-brief.md` is then written in the brief form that skill asks for, and the skill renders it); the lean pipeline when `ffmpeg` is on the PATH (each shot from `video/` for its length, its caption drawn in, a cross-fade of the motion token's duration between shots, the licensed music under it when there is one, rendered in both shapes, a captions file beside each); another renderer the library scout finds, installed only on the human's yes; or no video, when the kit holds the brief and the screens and the final message says the video is not rendered. The human also picks the music: none, a track they give with its licence, or a source the library scout finds whose licence allows the use.
