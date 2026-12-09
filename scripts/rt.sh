#!/usr/bin/env bash
# Runtime picker. Sourced by run.sh, diff-gate.sh, selftest.sh and the hook scripts
# (kill-guard, attribution-guard, ownership-guard, context-hook, route-classify).
#
#   idleflow_rt <subcommand> [args...]
#
# Runs scripts/idleflow.py or scripts/idleflow.js (same program, two languages)
# on whichever runtime is available:
#   1. $IDLEFLOW_RUNTIME if set: python | python3 | node (or a full path to the binary)
#   2. python3, then python  (must be >= 3.8; the Windows Store stub fails the check)
#   3. node                  (>= 18)
# Exit 127 with a message if none is found. The caller decides whether that is fatal.

# idleflow needs bash 4 or newer. Every script that runs a runtime sources this file first, so an old
# bash (macOS ships 3.2 as /bin/bash) stops here with what to do, before anything it cannot parse.
# A hook script sets IDLEFLOW_HOOK=1 first: a hook runs in every session of every project, and an
# exit 2 from a PreToolUse hook blocks the tool call, so on an old bash a hook exits 0 and allows.
# The guards must never brick a session; run.sh and the selftest still stop with the message.
# IDLEFLOW_TEST_BASH_MAJOR lets the selftest act as an old bash, since BASH_VERSINFO is read-only.
if [ "${IDLEFLOW_TEST_BASH_MAJOR:-${BASH_VERSINFO[0]:-0}}" -lt 4 ]; then
  [ "${IDLEFLOW_HOOK:-}" = 1 ] && exit 0
  echo "idleflow: needs bash 4 or newer; this is bash ${BASH_VERSION:-unknown}. On macOS: brew install bash, then open a new terminal so bash --version shows 4 or newer" >&2
  exit 2
fi

_IDLEFLOW_RT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

_idleflow_py_ok() { "$1" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' </dev/null >/dev/null 2>&1; }

idleflow_rt() {
  local py rt="${IDLEFLOW_RUNTIME:-}"   # usually unset, and every caller runs under set -u
  # a Windows path with backslashes still has to be recognised as node
  case "${rt//\\//}" in
    "") ;;
    node|*/node|*/node.exe|node.exe) "${IDLEFLOW_RUNTIME}" "$_IDLEFLOW_RT_DIR/idleflow.js" "$@"; return ;;
    *) "${IDLEFLOW_RUNTIME}" -I "$_IDLEFLOW_RT_DIR/idleflow.py" "$@"; return ;;
  esac
  for py in python3 python; do
    if command -v "$py" >/dev/null 2>&1 && _idleflow_py_ok "$py"; then
      "$py" -I "$_IDLEFLOW_RT_DIR/idleflow.py" "$@"; return
    fi
  done
  if command -v node >/dev/null 2>&1; then
    node "$_IDLEFLOW_RT_DIR/idleflow.js" "$@"; return
  fi
  echo "[idleflow] no runtime: install Python >= 3.8 or Node >= 18, or set IDLEFLOW_RUNTIME" >&2
  return 127
}

# Prints which runtime idleflow_rt would use. Used by `run.sh conf` and selftest.
idleflow_rt_name() {
  local py rt="${IDLEFLOW_RUNTIME:-}"
  case "${rt//\\//}" in
    "") ;;
    node|*/node|*/node.exe|node.exe) echo "${IDLEFLOW_RUNTIME} ($("${IDLEFLOW_RUNTIME}" --version 2>/dev/null))"; return ;;
    *) echo "${IDLEFLOW_RUNTIME} ($("${IDLEFLOW_RUNTIME}" --version 2>&1 | head -1))"; return ;;
  esac
  for py in python3 python; do
    if command -v "$py" >/dev/null 2>&1 && _idleflow_py_ok "$py"; then
      echo "$py ($("$py" --version 2>&1 | head -1))"; return
    fi
  done
  if command -v node >/dev/null 2>&1; then echo "node ($(node --version))"; return; fi
  echo "none"
}
