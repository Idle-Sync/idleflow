#!/usr/bin/env bash
# PreToolUse hook on Bash.
#
# Under `co_author_claude: no` in the repo's AGENTS.md, CLAUDE.md or CLAUDE.local.md, refuses any command in the line that publishes
# text (a git commit, merge, tag or note; a gh pull request, issue, release or api call) whose message,
# body, notes or the file they are read from carries a line that credits an assistant or links a session. CLAUDE.md is guidance a session may judge not to apply; this makes the rule hold.
# Outside such a repo, and for every other command, it allows everything.
#
# Exit 0 -> allow. Exit 2 -> block; stderr goes back to the agent as the reason. A missing runtime
# allows everything: the guard must never brick a session. The check lives in idleflow.py
# (`attribution` subcommand).

set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# a hook: on a bash older than 4, rt.sh exits 0 here and allows, instead of stopping
# shellcheck disable=SC2034  # read by rt.sh, sourced below
IDLEFLOW_HOOK=1
# shellcheck source=/dev/null
source "$HERE/rt.sh"

idleflow_rt attribution
rc=$?
[ "$rc" -eq 2 ] && exit 2
exit 0
