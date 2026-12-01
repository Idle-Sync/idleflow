# CLAUDE.md: rules and commands only

Read by `/idleflow:setup` and `/idleflow:init` when they write a project's `CLAUDE.md`, and by `/idleflow:doctor` when it audits one. It follows Anthropic's guidance for the file: https://code.claude.com/docs/en/memory.md ("When to add to CLAUDE.md", "Write effective instructions") and https://code.claude.com/docs/en/best-practices.md ("Keep CLAUDE.md short", "Enforce the rules that can't have exceptions"). It applies to the whole file and to every nested `CLAUDE.md`, not only to idleflow's block.

## What belongs, and where everything else goes

`CLAUDE.md` is read into every session as guidance Claude weighs, so it holds only facts every session needs and cannot derive from the repo: the commands to build, test and lint, conventions and decisions that are written nowhere else, and rules that can be checked. Short and specific is followed more consistently; the whole file stays under 200 lines.

| What a line holds | Where it goes |
|---|---|
| A multi-step procedure | a skill, loaded only when needed |
| A rule for one part of the codebase | `.claude/rules/<name>.md` with `paths:` for that part |
| A rule that allows no exception | a hook or a permission deny rule, with one line in `CLAUDE.md` saying it is enforced |
| What the repo already shows (its structure, what code does) | nowhere: delete it |
| A lesson from a past run | the lessons file (`/idleflow:lessons add`) |
| Emphasis in capital letters | the same rule in plain case, specific enough not to need it |

## Write

When a command writes a project's `CLAUDE.md`:
1. Start from the plugin's `templates/CLAUDE.md` for idleflow's block, with `co_author_claude:` and `releases:` answered and the commands `bash "$RUN" docs` fills in.
2. Outside the block, add only what the explorer's map, the conventions and the human's answers show every session needs and the repo does not already say, one or two lines each, under the rules above.
3. A `CLAUDE.md` that already exists is fitted, not replaced: idleflow's block is written or replaced between its markers, and each line outside it that breaks a rule above is proposed as an audit finding (**Audit**), never moved or rewritten without the human's yes.
4. **A second opinion from `/init`.** With no human present, skip this step. Otherwise ask once: **Also have Claude Code's `/init` look at the repo** / **Not now**. On a yes:
   - copy the drafted `CLAUDE.md` aside, into the run folder;
   - ask the human to run `/init` (a built-in command no command or agent can run) and to say when it is done;
   - compare its file with the draft, and keep only what `/init` found that the draft lacks and that belongs in `CLAUDE.md` by the rules above, rewritten to them;
   - write the draft back plus those lines, and show what was taken from `/init`.

## Audit

For the root `CLAUDE.md` and every nested one (`git ls-files '*CLAUDE.md'`):
1. Read the file. For each line or section that breaks a rule above, a finding: the file and line, what it holds, and where it belongs by the table. A section idleflow's block held in an older shape is one finding: replace the block (**Replace the block**).
2. Show the findings grouped by where they go, and ask once: **Move them all** / **Choose which** (multiSelect, four per question) / **Not now**. Lines a human wrote move only with this yes, and are never rewritten silently.
3. For each chosen finding: create the skill, the `.claude/rules/` file, or the lesson; for a rule that needs a hook or deny rule, propose the exact setting and add it only on the human's yes, since it changes their Claude Code setup; delete what the repo already shows; then remove the lines from `CLAUDE.md`, leaving a one-line pointer where a session needs to know the item exists.
4. Commit the moved files and `CLAUDE.md` together: `docs: keep CLAUDE.md to rules and commands`, in the commit format `bash "$RUN" commit-style` prints.

## Replace the block

Replace everything between `<!-- idleflow start -->` and `<!-- idleflow end -->` with the plugin's `templates/CLAUDE.md` block, keeping the current values of `co_author_claude:` and `releases:` and running `bash "$RUN" docs` to fill the commands. Nothing outside the markers changes. Show the diff, then commit it alone: `docs: update the idleflow block in CLAUDE.md`.
