#!/usr/bin/env bash
# Prompt-submit hook: under PROMPT_CLEANUP=on in the repo's .idleflow/idleflow.conf, the fast tier
# restates the message the human typed, and the main model gets that beside the human's own words.
# Anywhere else, and on any error, it prints nothing and the message goes through as it is. The work
# lives in idleflow.py (`cleanuphook` subcommand).

set -u
# it runs on every message in every project: where the repo has not turned it on, it ends before Python
# starts (idleflow.py reads the setting exactly)
if ! top="$(git rev-parse --show-toplevel 2>/dev/null)" \
  || ! grep -Eq '^[[:space:]]*(export[[:space:]]+)?PROMPT_CLEANUP[[:space:]]*=' "$top/.idleflow/idleflow.conf" 2>/dev/null; then
  cat > /dev/null; exit 0
fi
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# a hook: on a bash older than 4, rt.sh exits 0 here and the message goes through
# shellcheck disable=SC2034  # read by rt.sh, sourced below
IDLEFLOW_HOOK=1
# shellcheck source=/dev/null
source "$HERE/rt.sh"

idleflow_rt cleanuphook "$HERE/.." 2>/dev/null
exit 0
