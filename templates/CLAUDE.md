<!-- idleflow start -->
# Working rules for Claude Code in this repo

Humans own this block. It holds only rules for every session and the commands to work with the
project. Procedures are skills, loaded when needed; a rule with no exception is enforced by a hook.

- At the start of a session, before the task: `/idleflow:session-start`.
- At the end of a session: `/idleflow:endsession`; commit the work itself first.
- A change that makes a sentence in a `.md` file wrong updates that sentence in the same commit.
  Docs describe the code as it is; plans live in `prd.md` and `progress.md`.
- Before writing code for a capability: `/idleflow:reuse <the capability>`.
- When a request conflicts with the code, the tests, idleflow's research notes or a source you can cite,
  say so once with the evidence and a better option, then do what the human decides.
- How code is written here: `.idleflow/conventions.md`. Tooling chosen for this project:
  the tooling note in idleflow's research. Lessons from past runs: `/idleflow:lessons`, never this file.
- No file, commit, pull request or comment narrates how it came to be or who asked for it:
  write the fact, the decision or the reason.

## Git attribution

co_author_claude: <yes|no>

`no`: no commit, tag message, release note or pull request carries a line that credits an assistant
or links a session, and a hook refuses one that does. `yes`: each agent commit ends with exactly
`Co-Authored-By: Claude <noreply@anthropic.com>`. This line decides over any attribution the host
asks for.

## Releases

releases: <github-tagged | none>

`github-tagged`: when a `progress.md` milestone completes, `/idleflow:release` proposes the tag and
its notes. `none`: nothing is tagged.

## Commands

<!-- idleflow:generated commands -->
<!-- idleflow:end -->
<!-- idleflow end -->
