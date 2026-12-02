---
description: "Request a skill from the IdleSync skills catalogue (github.com/Idle-Sync/skills). Drafts an issue describing the job the skill should do, shows it, and opens it with gh after you confirm. Usage: /idleflow:skills-feedback <what you need the skill to do>"
argument-hint: "<what you need the skill to do>"
allowed-tools: Bash, Read, Glob, Edit, AskUserQuestion
---

Read `${CLAUDE_PLUGIN_ROOT}/procedures/talking.md` now (plain language, `language:`, `tone:`, `explain:`).

Need: $ARGUMENTS

1. `gh auth status` must succeed. If `gh` is missing or logged out, say so, print the step 3 draft to paste at https://github.com/Idle-Sync/skills/issues/new, and stop.
2. Check for duplicates: `gh api repos/Idle-Sync/skills/contents --jq '.[] | select(.type=="dir") | .name'` and `gh issue list --repo Idle-Sync/skills --search "<three key words from the need>" --state all --limit 10`. If a skill or open issue covers the need, say which and stop; offer to comment with this project's example (`gh issue comment`), only on the human's yes.
3. Draft the issue. Title: `Skill request: <the job in six words>`. Body:

```
## Job
<the need, one paragraph, as the human stated it, cleaned up>

## When it comes up
<how often, and in which step of the work; from prd.md / progress.md / context.md if they exist, else from the need>

## Example tasks
- <a concrete task the skill would handle, 1 to 3 of them>

## Project context
- Stack: <from .idleflow/conventions.md "Stack decisions", or "not recorded">
- Tools in use: <from the research folder's tooling.md "Already have", or "not recorded">

## What exists today
<what the tooling advisor or the human found that almost fits, and why it does not>
```

No meta commentary narrating how the request came to be. No secrets, private paths or customer names.

4. Show the draft; AskUserQuestion: **Open the issue** / **Edit first** (free text, apply, show again) / **Cancel**.
5. `gh issue create --repo Idle-Sync/skills --title "<title>" --body-file <tmpfile>`, then `gh issue edit <url> --add-label skill-request`, ignoring an error if the label does not exist.
6. Reply with one line: the issue URL, or `cancelled`. If `tooling.md` exists in the research folder (`bash "${CLAUDE_PLUGIN_ROOT}/scripts/run.sh" path research`), append `- requested: <title> — <url>` under "Skills that do not exist yet".
