# AGENTS.md and CLAUDE.md: rules and commands only

Read by `/idleflow:setup` and `/idleflow:init` when they write a project's rules for coding agents, and by `/idleflow:doctor` when it audits them. `AGENTS.md` holds the rules, since every coding tool reads it; `CLAUDE.md` imports it with the line `@AGENTS.md` and adds only what Claude Code alone needs. What is said here of one holds for both. Source: https://code.claude.com/docs/en/memory.md and https://code.claude.com/docs/en/best-practices.md. Applies to the whole file and every nested `CLAUDE.md`, not only idleflow's block.

## What belongs, and where everything else goes

`CLAUDE.md` holds only what every session needs and cannot derive from the repo: build, test and lint commands, conventions and decisions written nowhere else, and checkable rules. Short and specific; aim for about 200 lines in the whole file.

| What a line holds | Where it goes |
|---|---|
| A multi-step procedure | a skill, loaded only when needed |
| A rule for one part of the codebase | `.claude/rules/<name>.md` with `paths:` for that part |
| A rule that allows no exception | a hook or a permission deny rule, with one line in `CLAUDE.md` saying it is enforced |
| What the repo already shows (its structure, what code does) | nowhere: delete it |
| A lesson from a past run | the lessons file (`/idleflow:lessons add`) |
| Emphasis in capital letters | the same rule in plain case, specific enough not to need it |

## Write

When a command writes a project's rules:
1. When neither file holds idleflow's block, append `templates/AGENTS.md` to `AGENTS.md` (created when missing), or to `CLAUDE.md` when git ignores `AGENTS.md`. A block already in `CLAUDE.md` stays there; the doctor offers the move. With the block in `AGENTS.md`, `CLAUDE.md` (created when missing) gets the line `@AGENTS.md` first, unless it has it or one file is a link to the other. The block has `co_author_claude:` and `releases:` answered and the commands `bash "$RUN" docs` fills in.
   Under the purpose `solo` the block goes into `CLAUDE.local.md` instead, added to what the human has there (`bash "$RUN" ignore /CLAUDE.local.md` first), and the two files above stay as they are. Write none when one of them already holds the block, or when git tracks `CLAUDE.local.md`. With that file there and no `CLAUDE.md` or `.claude/CLAUDE.md`, Claude Code stops reading the repo's `AGENTS.md` or `.claude/AGENTS.md` by itself, so import each one the repo has (`@<its path>`) on a line above the block's start marker. An `AGENTS.md` in a subfolder stops being read too; import none of those, and tell the human to set **Project instructions** to `claude-md-and-agents-md` in `/config`, a setting of their own that no step writes.
2. Outside the block, add only what the explorer's map, the conventions and the human's answers show every session needs and the repo does not already say, one or two lines each, under the rules above.
3. An existing file is fitted, not replaced: write or replace idleflow's block between its markers; propose each line outside it that breaks a rule above as an audit finding (**Audit**), never moved or rewritten without the human's yes.
4. **A second opinion from `/init`.** With no human present, skip. Otherwise ask once: **Also have Claude Code's `/init` look at the repo** / **Not now**. On a yes:
   - copy the drafted files into the run folder;
   - ask the human to run `/init` (built-in; no command or agent can run it) and say when done;
   - compare its file with the draft; keep only what the draft lacks and that belongs by the rules above, rewritten to them;
   - write the draft back plus those lines, and show what was taken from `/init`.

## Audit

For the root files and every nested one (`git ls-files '*CLAUDE.md' '*AGENTS.md'`); under the purpose `solo`, for `CLAUDE.local.md` alone:
1. For each line or section that breaks a rule above, a finding: file and line, what it holds, and where it belongs by the table. idleflow's block in an older shape is one finding: replace the block (**Replace the block**).
2. Show the findings grouped by destination and ask once: **Move them all** / **Choose which** (multiSelect, four per question) / **Not now**. Lines a human wrote move only on this yes and are never rewritten silently.
3. For each chosen finding: create the skill, the `.claude/rules/` file, or the lesson; for a hook or deny rule, propose the exact setting and add it only on the human's yes; delete what the repo already shows; then remove the lines from the file, leaving a one-line pointer where a session needs to know the item exists.
4. Commit the moved files and the audited ones together: `docs: keep agent instructions to rules and commands`, in the commit format `bash "$RUN" commit-style` prints.

## Replace the block

Replace everything between `<!-- idleflow start -->` and `<!-- idleflow end -->` with the plugin's `templates/AGENTS.md` block, in whichever file holds it, keeping the current `co_author_claude:` and `releases:` values and running `bash "$RUN" docs` to fill the commands. Nothing outside the markers changes. Show the diff, then commit it alone: `docs: update the idleflow block`.
