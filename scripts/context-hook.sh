#!/usr/bin/env bash
# UserPromptSubmit and Stop hook: measures the session's context use. Reached only through the copy of
# templates/context-hook.sh that `run.sh context install` puts in a repo's .idleflow/hooks/, so it runs
# only where idleflow is set up. The work is in idleflow.py / idleflow.js (`contexthook`); a missing
# runtime or any failure says nothing and allows the prompt.

set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# a hook: on a bash older than 4, rt.sh exits 0 here and allows, instead of stopping
# shellcheck disable=SC2034  # read by rt.sh, sourced below
IDLEFLOW_HOOK=1
# shellcheck source=/dev/null
source "$HERE/rt.sh"

idleflow_rt contexthook "$HERE/../config/context.conf" 2>/dev/null
exit 0
