#!/usr/bin/env bash
# Runtime picker. Sourced by idleflow-run.sh, diff-gate.sh, selftest.sh and the hook scripts
# (kill-guard, attribution-guard, ownership-guard, context-hook, route-classify, prompt-cleanup).
#
#   idleflow_rt <subcommand> [args...]
#
# Runs scripts/idleflow.py on Python >= 3.8, the one runtime idleflow has:
#   1. $IDLEFLOW_RUNTIME if set: python | python3, or a full path to the binary. A value that is not
#      a Python >= 3.8 (node, the runtime idleflow had before) is ignored, so a machine that still
#      sets it keeps working.
#   2. python3, then python  (must be >= 3.8; the Windows Store stub fails the check)
# Exit 127 with what to install when there is none. The caller decides whether that is fatal: the
# hooks allow, everything else stops.

# idleflow needs bash 4 or newer. Every script that runs a runtime sources this file first, so an old
# bash (macOS ships 3.2 as /bin/bash) stops here with what to do, before anything it cannot parse.
# A hook script sets IDLEFLOW_HOOK=1 first: a hook runs in every session of every project, and an
# exit 2 from a PreToolUse hook blocks the tool call, so on an old bash a hook exits 0 and allows.
# The guards must never brick a session; idleflow-run.sh and the selftest still stop with the message.
# IDLEFLOW_TEST_BASH_MAJOR lets the selftest act as an old bash, since BASH_VERSINFO is read-only.
if [ "${IDLEFLOW_TEST_BASH_MAJOR:-${BASH_VERSINFO[0]:-0}}" -lt 4 ]; then
  if [ "${IDLEFLOW_HOOK:-}" = 1 ]; then
    # allowed, and said once a day where the human sees it (a hook's JSON systemMessage): the guards
    # being off is never silent
    _m="${TMPDIR:-/tmp}/idleflow-old-bash-$(id -u 2>/dev/null || echo 0)-$(date +%Y%m%d)"
    if [ "${IDLEFLOW_HOOK_QUIET:-}" != 1 ] && [ ! -e "$_m" ] && : > "$_m" 2>/dev/null; then
      printf '{"systemMessage":"idleflow: its guards are off, since this is bash %s and idleflow needs 4 or newer. On macOS: brew install bash, then open a new terminal."}\n' "${BASH_VERSION:-old}"
    fi
    exit 0
  fi
  echo "idleflow: needs bash 4 or newer; this is bash ${BASH_VERSION:-unknown}. On macOS: brew install bash, then open a new terminal so bash --version shows 4 or newer" >&2
  exit 2
fi

# the folder this file is in, without starting dirname (a process start is slow under Git Bash)
_idleflow_d="${BASH_SOURCE[0]}"; case "$_idleflow_d" in */*) _idleflow_d="${_idleflow_d%/*}";; *) _idleflow_d=.;; esac
_IDLEFLOW_RT_DIR="$(cd "${_idleflow_d:-/}" && pwd)"

_idleflow_py_ok() { "$1" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' </dev/null >/dev/null 2>&1; }

# Sets _IDLEFLOW_PY to the Python idleflow_rt runs: IDLEFLOW_RUNTIME, else the first python3 or
# python >= 3.8; empty when none. Found once per IDLEFLOW_RUNTIME and PATH, so a script that calls
# idleflow_rt many times checks the version once, and no call pays for a subshell.
_IDLEFLOW_PY=""; _IDLEFLOW_PY_FOR=""
_idleflow_python() {
  local py rt="${IDLEFLOW_RUNTIME:-}"   # usually unset, and every caller runs under set -u
  [ "$_IDLEFLOW_PY_FOR" = "set:$rt:$PATH" ] && return 0
  _IDLEFLOW_PY_FOR="set:$rt:$PATH"; _IDLEFLOW_PY=""
  # a value that is not a Python >= 3.8 (node, the runtime idleflow had before; a path to nothing; a
  # Python too old for -I) is passed over, so a hook never fails on it; doctor says it was ignored
  if [ -n "$rt" ] && _idleflow_py_ok "$rt"; then _IDLEFLOW_PY="$rt"; return 0; fi
  for py in python3 python; do
    if command -v "$py" >/dev/null 2>&1 && _idleflow_py_ok "$py"; then _IDLEFLOW_PY="$py"; return 0; fi
  done
}

idleflow_rt() {
  _idleflow_python
  if [ -z "$_IDLEFLOW_PY" ]; then
    echo "[idleflow] no runtime: install Python 3.8 or newer (python3), or set IDLEFLOW_RUNTIME to one" >&2
    return 127
  fi
  "$_IDLEFLOW_PY" -I "$_IDLEFLOW_RT_DIR/idleflow.py" "$@"
}

# Prints which runtime idleflow_rt would use. Used by `idleflow-run.sh conf`, doctor and selftest.
idleflow_rt_name() {
  _idleflow_python
  if [ -z "$_IDLEFLOW_PY" ]; then echo "none"; return; fi
  echo "$_IDLEFLOW_PY ($("$_IDLEFLOW_PY" --version 2>&1 | head -1))"
}

# found once here, so every $(...) a script runs inherits it instead of checking the version again
_idleflow_python
