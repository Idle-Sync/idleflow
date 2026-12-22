#!/usr/bin/env bash
# Config loader. Sourced by idleflow-run.sh and diff-gate.sh.
#
#   idleflow_load_conf <repo-root> [file] -> the plugin's config/idleflow.conf, then <repo-root>/.idleflow/idleflow.conf
#                                           (or [file], when given) on top
#   idleflow_conf_valid <key> <value> -> true when the project file may set that key to that value
#
# The project file is committed, so it comes from whoever pushed to the repo: it is parsed,
# never sourced, and only the keys below with plain values are taken. Anything else is
# reported on stderr and skipped; `idleflow-run.sh doctor` lists those lines.

# the folder this file is in, without starting dirname (a process start is slow under Git Bash)
_idleflow_d="${BASH_SOURCE[0]}"; case "$_idleflow_d" in */*) _idleflow_d="${_idleflow_d%/*}";; *) _idleflow_d=.;; esac
_IDLEFLOW_CONF_DIR="$(cd "${_idleflow_d:-/}" && pwd)"

# The git commands these scripts read paths from print them as they are. git's default
# (core.quotePath) prints a non-ASCII path quoted and escaped ("caf\303\251.md"), which matches no
# glob, no file and no exclude. Only the read-only listing commands get the setting: `git -c`
# passes it on to every process git starts, and commit, merge and worktree run the repo's own
# hooks, which keep the repo's settings. The function is not exported, so commands the repo runs
# (the gate, worktree_setup) are not affected either.
# The real git, called by its path: under bash 3.2 (macOS) a failing `command git` inside a function
# exits a `set -e` script even where the caller tests it (`if git ...`, `git ... || ...`).
_IDLEFLOW_GIT="$(type -P git || true)"
git() {
  local i=1 sub=""
  [ -n "$_IDLEFLOW_GIT" ] || _IDLEFLOW_GIT="$(type -P git || true)"
  [ -n "$_IDLEFLOW_GIT" ] || { echo "git: command not found" >&2; return 127; }
  while [ "$i" -le "$#" ]; do
    case "${!i}" in
      -C|-c) i=$((i + 2));;
      -*) i=$((i + 1));;
      *) sub="${!i}"; break;;
    esac
  done
  case "$sub" in
    diff|ls-files|status|log|show|grep) "$_IDLEFLOW_GIT" -c core.quotePath=false "$@";;
    *) "$_IDLEFLOW_GIT" "$@";;
  esac
}

_idleflow_number_in() { # _idleflow_number_in <value> <min> <max>
  local re='^[0-9]+$'
  [[ "$1" =~ $re ]] && [ "$1" -ge "$2" ] && [ "$1" -le "$3" ]
}

idleflow_conf_valid() {
  local agent_re='^[A-Z][A-Z_]*$' version_re='^[0-9]+\.[0-9]+\.[0-9]+$' globs_re='^[A-Za-z0-9_.*/-]+( [A-Za-z0-9_.*/-]+)*$' glob globs
  case "$1" in
    DIFF_LIMIT|SIZE_S_MAX|SIZE_M_MAX|SIZE_S_OVERRUN|REREVIEW_ALL_LINES|QUICK_MAX_LINES|QUICK_MAX_FILES|LARGE_REPO_LOC) _idleflow_number_in "$2" 1 100000000 ;;
    DIFF_SLACK|LIGHT_FIX_LINES) _idleflow_number_in "$2" 0 100000000 ;;
    MAX_IMPLEMENTERS|SIZE_M_IMPLEMENTERS) _idleflow_number_in "$2" 1 8 ;;
    DEBATE_ROUNDS) _idleflow_number_in "$2" 1 2 ;;
    MAX_RETRIES) _idleflow_number_in "$2" 0 3 ;;
    ROUTING|PROMPT_CLEANUP) case "$2" in on|off) ;; *) return 1;; esac ;;
    ROUTE_RAISE_AFTER) _idleflow_number_in "$2" 1 10 ;;
    ROUTE_LOWER_AFTER) _idleflow_number_in "$2" 2 50 ;;
    SLOW_GATE_SECONDS) _idleflow_number_in "$2" 1 86400 ;;
    SERVICES_START_SECONDS) _idleflow_number_in "$2" 1 300 ;;
    PORT_BASE) _idleflow_number_in "$2" 1024 62535 ;;
    EXEC_WAIT_SECONDS) _idleflow_number_in "$2" 1 110 ;;
    LOCK_WAIT_SECONDS) _idleflow_number_in "$2" 1 86400 ;;
    SCOPE_GROWTH_PCT) _idleflow_number_in "$2" 1 1000 ;;
    SCOPE_CHANGES) _idleflow_number_in "$2" 1 100 ;;
    CI_EVIDENCE_MINUTES) _idleflow_number_in "$2" 1 720 ;;
    CI_EVIDENCE_TRIES) _idleflow_number_in "$2" 1 5 ;;
    STEP_DEBATE|STEP_STACK|STEP_LIBRARIES|STEP_TOOLING|STEP_DOC_KEEPER|STEP_TEST_DESIGN|STEP_MUTATION|STEP_DESIGN|STEP_DESIGN_OPTIONS|STEP_UX)
      case "$2" in auto|on|off) ;; *) return 1;; esac ;;
    # a model tier, or an older model name of one; doctor checks it names a tier of the models file
    MODEL_*) [[ "${1#MODEL_}" =~ $agent_re ]] && [[ "$2" =~ ^[a-z][a-z0-9.-]*$ ]] ;;
    REPLACED_*) [[ "${1#REPLACED_}" =~ $agent_re ]] && [[ "$2" =~ $version_re ]] ;;
    DIFF_EXCLUDE_ADD)
      [[ "$2" =~ $globs_re ]] || return 1
      # a glob with no letter or digit (**/*, **/*.*) would exclude every file from the gate
      # read -a splits without pathname expansion; an unquoted $(...) would expand **/* against the cwd
      IFS=' ' read -ra globs <<< "$2"
      for glob in "${globs[@]}"; do [[ "$glob" =~ [A-Za-z0-9] ]] || return 1; done ;;
    *) return 1 ;;
  esac
}

idleflow_load_conf() {
  local defaults="${IDLEFLOW_CONF:-$_IDLEFLOW_CONF_DIR/../config/idleflow.conf}" project line key val
  # shellcheck source=/dev/null
  [ -f "$defaults" ] && source "$defaults"
  project="${2:-${1:-}/.idleflow/idleflow.conf}"
  [ -n "${2:-}${1:-}" ] && [ -f "$project" ] || return 0
  while IFS= read -r line || [ -n "$line" ]; do
    line="${line%$'\r'}"
    case "$line" in ""|\#*) continue;; esac
    key="${line%%=*}"; val="${line#*=}"
    if [ "$key" != "$line" ] && idleflow_conf_valid "$key" "$val"; then
      printf -v "$key" '%s' "$val"
    else
      echo "[idleflow] ignored in .idleflow/idleflow.conf: $line" >&2
    fi
  done < "$project"
  if [ -n "${DIFF_EXCLUDE_ADD:-}" ]; then DIFF_EXCLUDE="${DIFF_EXCLUDE:-}"$'\n'"$(tr ' ' '\n' <<< "$DIFF_EXCLUDE_ADD")"; fi
  return 0
}
