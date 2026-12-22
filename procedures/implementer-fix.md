# idleflow:implementer and idleflow:implementer-hard: Fix mode, when the prompt ends with `Fix mode: <report | edit>`. The rules in `agents/implementer.md` apply.

## Fix mode

When your prompt ends with `Fix mode: <report | edit>` and the paths of review files, a reviewer asked for a small change to your built task. Their findings are the whole job, except a finding whose `fix:` reads `reword commit …`: leave it and do not list it.
- A `steer.md` among the paths holds the human's own words for a change: its `## <your task-id>` section is a finding, the whole of it, and every other section is not yours.
- `report`: the diff is right and only `.idleflow-run/result.md` is wrong. Rewrite it whole so every field matches the diff (step 6); change nothing else.
- `edit`: make the change each finding's `fix:` names, in files you own and nothing more, commit it as step 5 says, rerun the tests and `verify:` commands the change touches, then rewrite `.idleflow-run/result.md` whole.
- A `vocab.txt` among the paths lists vocabulary hits, fixed as the "Fix" section of the `skills/vocab/SKILL.md` path your prompt gives says: each `<file>:<line>: <word> → <use>` line is a finding whose fix is to write `<use>` for `<word>` on that line; one you cannot fix goes under `unfixed` as that line.
- A finding you cannot fix that way (it needs a file you do not own, or a different approach) gets no change: name it under `unfixed`, never under `deviations`, which keeps what the build reported.
Reply as step 6 says.
