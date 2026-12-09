#!/usr/bin/env bash
# The route of one message the human sends, for the routing mod (hooks/route.mjs).
#
# Reads {"prompt", "cwd"} as JSON on stdin. Under ROUTING=on in the repo's .idleflow/idleflow.conf,
# a local classifier names the kind of work and its risk, and the routing map gives that kind's
# model and effort; it prints them as one JSON line. Anywhere else, and on any error, it prints
# nothing. The work lives in idleflow.py (`routehint` subcommand).

set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# a hook: on a bash older than 4, rt.sh exits 0 here and allows, instead of stopping
# shellcheck disable=SC2034  # read by rt.sh, sourced below
IDLEFLOW_HOOK=1
# its stdout is a route: the old-bash notice is left to the hooks whose output Claude Code shows
# shellcheck disable=SC2034  # read by rt.sh, sourced below
IDLEFLOW_HOOK_QUIET=1
# shellcheck source=/dev/null
source "$HERE/rt.sh"

idleflow_rt routehint "$HERE/.." 2>/dev/null
exit 0
