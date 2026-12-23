#!/usr/bin/env bash
# End-to-end check of the scripts in a throwaway repo. No agents, no Claude.
#
#   bash scripts/selftest.sh                      # the Python rt.sh picks
#   IDLEFLOW_RUNTIME=/path/to/python3 bash scripts/selftest.sh
#
# Exercises: new (on a repo with no commits, with a slug that needs JSON escaping),
# snapshot (unborn branch, gitignored docs/, unrelated staged work left alone, human
# identity kept), wt add, own, guard (blocked + allowed, POSIX and native paths, a
# non-ASCII worktree, main checkout during build, paths through a symlink), report,
# gate (ok / audit / split, excludes, empty DIFF_EXCLUDE, bad base, per-task base after
# an earlier merge),
# get / set / inc (parity cases), the plugin version check, merge (conflict → 3, unknown branch → 4), wt rm after
# finish, finish, a runtime given as a full path, a second `new` that parks a
# leftover run, ignore (info/exclude until conventions say gitignore, no duplicates),
# path, migrate from the .claude/ layout, doctor, team (note names, union merges, team-install), customize, and prompt contracts (the stack scan, researcher and R3 agree on research units,
# budget and reply counts; setup steps follow the classifier's risk and dependency
# fields; ignore rules go through idleflow-run.sh ignore; the `repo` readability mode is
# offered and enforced). Exit 0 and a final "PASS" line mean everything worked.

# Every check's test is single-quoted on purpose, so check() expands it when it runs: shellcheck
# then sees neither the expansion (SC2016) nor the variables the test reads (SC2034). The two parts
# the Windows job runs (SELFTEST_PART) end the suite early, so shellcheck takes the helpers a later
# section calls for never invoked (SC2329).
# shellcheck disable=SC2016,SC2034,SC2329
set -uo pipefail
# run inside a Claude Code session, no test may read that session's own transcripts
unset CLAUDE_CODE_SESSION_ID
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUN="$HERE/idleflow-run.sh"
GUARD="$HERE/ownership-guard.sh"
KILLG="$HERE/kill-guard.sh"
# shellcheck source=/dev/null
source "$HERE/rt.sh"

fails=0
export IDLEFLOW_NO_UPDATE_CHECK=1   # no network in the selftest
ok()   { echo "  ok    $1"; }
fail() { echo "  FAIL  $1"; fails=$((fails+1)); }
# has <grep args>: grep that reads all of its input. Under pipefail, a reader that stops at the first
# match (grep -q) kills a writer still writing with SIGPIPE, and the pipeline fails though the line
# was there; so a check never pipes into grep -q.
has() { grep "$@" >/dev/null; }
check() { if eval "$2"; then ok "$1"; else fail "$1"; evidence "$2"; fi; }
# last in every part, so every section before it is covered; each part of the check is a variable,
# so a failure shows what it saw
private_folder_check() {
  sp_mktemp="$(mktemp 2>&1)|$(bash -c 'mktemp -d' 2>&1)"
  sp_shared="$(dirname "$SUITE_PARENT")"
  sp_beside=""
  for sp_f in "$SUITE_PARENT"?* "$sp_shared"/?*"$(basename "$SUITE_PARENT")"*; do
    if [ -e "$sp_f" ] || [ -L "$sp_f" ]; then sp_beside="$sp_beside $sp_f"; fi
  done
  check "the suite makes nothing beside its private folder: the repo, the temp roots and every mktemp are inside it" '[ -O "$SUITE_PARENT" ] && [ ! -L "$SUITE_PARENT" ] && [ "$(dirname "$SUITE_ROOT")" = "$SUITE_PARENT" ] && [ "$TMPDIR" = "$SUITE_PARENT/tmp" ] && case "$IDLEFLOW_TMP_ROOT" in "$SUITE_PARENT"/*) true;; *) false;; esac && case "$sp_mktemp" in "$SUITE_PARENT/tmp/"*"|$SUITE_PARENT/tmp/"*) true;; *) false;; esac && [ -z "$sp_beside" ] && [ -n "$sp_shared" ]'
}
# the summary that ends the suite, or the part of it this job runs (SELFTEST_PART, below)
suite_end() { private_folder_check; echo; if [ "$fails" -eq 0 ]; then echo "PASS ($(idleflow_rt_name))"; exit 0; else echo "FAIL: $fails check(s)"; exit 1; fi; }
case "${SELFTEST_PART:-}" in ""|1|2) ;; *) echo "selftest: SELFTEST_PART is 1 or 2, not '$SELFTEST_PART'" >&2; exit 2;; esac
# pass_task <task-id>: what step 7 leaves before approving, an approving correctness review and a gate
# that passed, written only where the test made none, then `approved` (in the checkout of the active run)
pass_task() {
  local a; a="$(git rev-parse --show-toplevel)/.idleflow/runs/active"; mkdir -p "$a/review" "$a/tasks/$1"
  [ -f "$a/review/$1-correct.md" ] || printf 'verdict: approve\n' > "$a/review/$1-correct.md"
  [ -f "$a/tasks/$1/gate.json" ] || printf '{"verdict":"ok"}\n' > "$a/tasks/$1/gate.json"
  # a run always gives a task its globs before it builds; a check that skipped that owns everything
  idleflow_rt get "$a/ownership.json" "tasks.$1.owns" >/dev/null 2>&1 || bash "$RUN" own "$1" '["*"]' >/dev/null
  bash "$RUN" approved "$1"
}
# A failed check prints the value of every variable its test reads, so a failure that captured a
# command's output (doctor, gate, a log) shows what that command said. Nothing is run again.
# An escaped \$x is expanded by a child (sh -c, awk), not by the test, so it is left out; ${#x} and
# ${!x} show x; an array shows every element.
evidence() { # evidence <test>
  local IFS=$'\n' _ev_name _ev_seen=" " _ev_value
  for _ev_name in $(printf '%s\n' "$1" | sed 's/\\\$//g' | grep -oE '\$\{?[#!]?[A-Za-z_][A-Za-z0-9_]*' | sed 's/^\$[{]*[#!]*//'); do
    case "$_ev_seen" in *" $_ev_name "*) continue;; esac
    _ev_seen="$_ev_seen$_ev_name "
    case "$(declare -p "$_ev_name" 2>/dev/null)" in
      "declare -a"*|"declare -A"*) _ev_value="$(declare -p "$_ev_name")";;
      *) if [ -z "${!_ev_name+set}" ]; then echo "        $_ev_name is unset"; continue; fi
         _ev_value="${!_ev_name}";;
    esac
    echo "        $_ev_name:"
    printf '%s\n' "$_ev_value" | LC_ALL=C tr -d '\000-\010\016-\037' \
      | awk 'NR <= 40 { print "          " substr($0, 1, 500) (length($0) > 500 ? " ..." : "") } END { if (NR > 40) print "          ... " NR - 40 " more line(s)" }'
  done
}

native() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else echo "$1"; fi; }
# Git Bash on Windows: no file names with " \ or a tab (NTFS), no POSIX mode bits, and ln -s copies
# unless symlinks are enabled. A check that cannot hold there says so instead of failing.
on_windows=""; case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) on_windows=1;; esac
skip() { echo "  skip  $1 ($2)"; }
# a checkout's top folder as git and idleflow-run.sh print it (C:/... on Windows, where pwd says /c/... or /tmp/...)
top() { native "$(git -C "$1" rev-parse --show-toplevel)"; }
json_esc() { echo "$1" | sed 's/\\/\\\\/g'; }
guard_rc() { # guard_rc <file_path> <cwd>  -> exit code of the hook
  printf '{"tool_name":"Write","cwd":"%s","tool_input":{"file_path":"%s","content":"x"}}' "$(json_esc "$2")" "$(json_esc "$1")" | bash "$GUARD" 2>/dev/null
  echo $?
}
commit() { git -c user.name=t -c user.email=t@t commit -q "$@"; }

echo "runtime: $(idleflow_rt_name)"
# Everything the suite makes is inside one folder mktemp made, private to this OS user: the repo, the
# folders named after it (its worktrees, links, copies and backups) and, through TMPDIR, every later
# mktemp. Nothing is made at a name in the shared temp folder another user could guess and create first.
if ! sp="$(mktemp -d)" || ! sp="$(cd "$sp" && pwd)"; then echo "selftest: cannot make a private temp folder" >&2; exit 1; fi
readonly SUITE_PARENT="$sp"
cleanup() { cd / ; rm -rf "$SUITE_PARENT" 2>/dev/null || true; }
trap cleanup EXIT
if [ ! -O "$SUITE_PARENT" ] || [ -L "$SUITE_PARENT" ] || ! mkdir "$SUITE_PARENT/repo" "$SUITE_PARENT/tmp"; then
  echo "selftest: cannot make a private temp folder" >&2; exit 1
fi
export TMPDIR="$SUITE_PARENT/tmp"
# macOS's mktemp, given no template, makes its file in the per-user temp folder whatever TMPDIR says;
# every mktemp of the suite, and of the bash scripts it runs (bash takes exported functions along),
# gets a template inside TMPDIR instead. A test measure only: in real use that per-user folder is
# private already, so the scripts' own mktemp stays as it is.
mktemp() {
  case "$*" in ""|-d|-u|"-d -u"|"-u -d") command mktemp "$@" "$TMPDIR/tmp.XXXXXXXXXX";; *) command mktemp "$@";; esac
}
export -f mktemp
d="$SUITE_PARENT/repo"
# checks run through eval in this shell, so one that assigns `d` would turn the cleanup on whatever it
# names, and send every later section's folders there; both are read-only, so such a check fails at
# once instead
readonly SUITE_ROOT="$d"
readonly d
# The suite runs with a user git config of its own, as on a CI runner: no identity, no aliases, hooks
# or settings of the developer's. A commit without the commit helper's identity then fails here as it
# would on every runner. Only the folders the user trusts (safe.directory, which a container job sets)
# are carried over. The system config stays: Git for Windows keeps core.autocrlf there, the setting
# the suite's line-ending cases exist for.
# The file is made by mktemp, private to this OS user, never at a name another user could guess
# and create first; the suite stops if it cannot be written.
gc="$(mktemp)" || gc=""
if [ -z "$gc" ] || [ ! -f "$gc" ] || [ -L "$gc" ] || [ ! -O "$gc" ]; then echo "selftest: cannot make a private git config" >&2; exit 1; fi
readonly SUITE_GITCONFIG="$gc"
git config --file "$SUITE_GITCONFIG" user.useConfigOnly true || { echo "selftest: cannot write $SUITE_GITCONFIG" >&2; exit 1; }
# --get-all exits 1 when there is no entry, so the list is read first
sds="$(git config --global --get-all safe.directory 2>/dev/null || true)"
while IFS= read -r sd; do
  [ -z "$sd" ] || git config --file "$SUITE_GITCONFIG" --add safe.directory "$sd" || { echo "selftest: cannot write $SUITE_GITCONFIG" >&2; exit 1; }
done <<< "$sds"
export GIT_CONFIG_GLOBAL="$SUITE_GITCONFIG"
can_symlink=""; ln -s "$d" "$d.probe" 2>/dev/null && [ -L "$d.probe" ] && can_symlink=1; rm -f "$d.probe"
# the suite's own root for task temp folders and port claims, so a suite running beside it never meets it
export IDLEFLOW_TMP_ROOT="$d-tmp"; mkdir -p "$IDLEFLOW_TMP_ROOT"; utmp="$IDLEFLOW_TMP_ROOT/idleflow-$(id -u)"

no_wt() { [ ! -d "${PWD}__wt/$1" ] && [ ! -d "$PWD/.idleflow/worktrees/$1" ] && ! git worktree list --porcelain | grep -E "^worktree .*/$1\$" >/dev/null; }
cd "$d" || exit 1
git init -q && git config user.name Human && git config user.email human@example.com
mkdir -p .idleflow src; printf "mode: balanced\nignore_in: gitignore\n" > .idleflow/conventions.md
printf ".idleflow/runs/\n" > .gitignore; echo a > src/a.txt; git add .; commit -m base; scratch="$(mktemp -d)"
echo "--- resume a stopped run"
rid="$(bash "$RUN" new resume-me 2>/dev/null)"
wr1="$(bash "$RUN" wt add T1 2>/dev/null)"; ( cd "$wr1" && echo r1 >> src/keep.py && git add src/keep.py && commit -m "keep r1" )
printf '## Tasks\n\n### T1: keep r1\n\n### T2: keep r2\n\n### T3: keep r3\n\n### T4: four\n\n### T5: five\n\n### T6: six\n\n### T7: seven\n\n### T8: eight\n\n### T9: nine\n\n### T10: ten\n\n### T11: eleven\n\n### T12: twelve\n\n### T13: thirteen\n\n### T14: fourteen\n\n### T15: fifteen\n\n### T16: sixteen\n\n### T17: seventeen\n\n### T18: eighteen\n' > .idleflow/runs/active/plan.md
pass_task T1 >/dev/null; bash "$RUN" merge T1 >/dev/null 2>&1
check "a merge moves the commit the plan counts as checked on, so a resume never names the run's own merges" '[ "$(bash "$RUN" get plan_base)" = "$(git rev-parse HEAD)" ]'
# tasks that stopped at different points: T4 mid-build, T5 and T6 built, all from the base before
# the branch moved on; T5's file is then written differently on the branch, so its commits no longer apply
wr4="$(bash "$RUN" wt add T4 2>/dev/null)"; ( cd "$wr4" && echo f4 > src/t4.py && git add src/t4.py && commit -m "four" )
wr5="$(bash "$RUN" wt add T5 2>/dev/null)"; ( cd "$wr5" && echo f5 > src/t5.py && git add src/t5.py && commit -m "five" )
wr6="$(bash "$RUN" wt add T6 2>/dev/null)"; ( cd "$wr6" && echo f6 > src/t6.py && git add src/t6.py && commit -m "six" )
# T11 was built and rejected before the branch moved on, and no round answers its rejection yet
wr11="$(bash "$RUN" wt add T11 2>/dev/null)"; ( cd "$wr11" && echo f11 > src/t11.py && git add src/t11.py && commit -m "eleven" )
printf 'verdict: reject\nremedy: report\n' > .idleflow/runs/active/review/T11-correct.md; printf 'verdict: approve\n' > .idleflow/runs/active/review/T11-conform.md
mkdir -p .idleflow/runs/active/tasks/T11; echo '{}' > .idleflow/runs/active/tasks/T11/gate.json
# T14 was fixing a rejection when the run stopped, and the branch has moved on since it was built
wr14="$(bash "$RUN" wt add T14 2>/dev/null)"; ( cd "$wr14" && echo f14 > src/t14.py && git add src/t14.py && commit -m "fourteen" )
printf 'verdict: reject\nremedy: report\n' > .idleflow/runs/active/review/T14-correct.md; bash "$RUN" round T14 report >/dev/null 2>&1
( cd "$wr14" && echo f14b >> src/t14.py && git add src/t14.py && commit -m "fourteen, fixed" )
t4_sha="$(git -C "$wr4" rev-parse HEAD)"; t5_sha="$(git -C "$wr5" rev-parse HEAD)"; old_base="$(bash "$RUN" get tasks.T6.base_sha)"
mkdir -p .idleflow/runs/active/tasks/T6; printf 'task: T6\nstatus: done\n' > .idleflow/runs/active/tasks/T6/report.md; echo '{}' > .idleflow/runs/active/tasks/T6/gate.json
printf 'verdict: approve\n' > .idleflow/runs/active/review/T6-correct.md; pass_task T6 >/dev/null
mkdir -p .idleflow/runs/active/tasks/T4; printf 'task: T4\nstatus: blocked\n' > .idleflow/runs/active/tasks/T4/report.md
echo main5 > src/t5.py && git add src/t5.py && commit -m "t5 on the branch"
wr2="$(bash "$RUN" wt add T2 2>/dev/null)"; ( cd "$wr2" && echo r2 >> src/keep.py && git add src/keep.py && commit -m "keep r2" )
# T3 was built, rejected and fixed once, and its branch no longer starts from the base it records
wr3="$(bash "$RUN" wt add T3 2>/dev/null)"; ( cd "$wr3" && echo f3 > src/t3.py && git add src/t3.py && commit -m "three" ); t3_sha="$(git -C "$wr3" rev-parse HEAD)"
printf 'verdict: reject\nremedy: rebuild\n' > .idleflow/runs/active/review/T3-correct.md
bash "$RUN" set tasks.T3.retries 1; bash "$RUN" set tasks.T3.fixes 2; bash "$RUN" set tasks.T3.base_sha "\"$t5_sha\""
# T10 was rejected, its report round counted, and its implementer committed once before the stop
wr10="$(bash "$RUN" wt add T10 2>/dev/null)"; ( cd "$wr10" && echo f10 > src/t10.py && git add src/t10.py && commit -m "ten" )
printf 'verdict: reject\nremedy: report\nfinding one\n' > .idleflow/runs/active/review/T10-correct.md
round_out="$(bash "$RUN" round T10 report 2>&1)"; t10_fix_base="$(git -C "$wr10" rev-parse HEAD)"
bash "$RUN" round T10 report >/dev/null 2>&1; round_again=$?
( cd "$wr10" && echo f10b >> src/t10.py && git add src/t10.py && commit -m "ten, fixed" )
check "a rejected round stays in the work history with its reviewers and the commit they saw" 'sid="$(bash "$RUN" get id)" && bash "$RUN" history "$sid" T10 | has "^- T10 round 1: rejected by correct (report next): correct: [^;]*; model [^;]*; at ${t10_fix_base:0:12} on branch idleflow/$sid/T10$"'
check "round counts a fix round once, with the head it starts from and the reviews it answers" 'echo "$round_out" | has -F "round: report for T10, answering: correct" && [ "$round_again" = 5 ] && [ "$(bash "$RUN" get tasks.T10.fixes)" = 1 ] && [ "$(bash "$RUN" get tasks.T10.fix_base)" = "$t10_fix_base" ] && [ "$(bash "$RUN" get tasks.T10.round.kind)" = report ] && ! bash "$RUN" round T2 report 2>/dev/null && ! bash "$RUN" round T10 nonsense 2>/dev/null'
# T12 used its one retry, and the re-review rejected it again with new findings
wr12="$(bash "$RUN" wt add T12 2>/dev/null)"; ( cd "$wr12" && echo f12 > src/t12.py && git add src/t12.py && commit -m "twelve" )
printf 'verdict: reject\nremedy: rebuild\nfirst\n' > .idleflow/runs/active/review/T12-correct.md
bash "$RUN" round T12 rebuild >/dev/null 2>&1; r12a=$?
bash "$RUN" round T12 --review >/dev/null 2>&1
# the re-review rejects in the very words of the first: still a new rejection
printf 'verdict: reject\nremedy: rebuild\nfirst\n' > .idleflow/runs/active/review/T12-correct.md
bash "$RUN" round T12 rebuild >/dev/null 2>"$scratch/round.err"; r12b=$?
# T13 was fixed, both rejecting reviews moved aside, and one reviewer had run again when the run stopped
wr13="$(bash "$RUN" wt add T13 2>/dev/null)"; ( cd "$wr13" && echo f13 > src/t13.py && git add src/t13.py && commit -m "thirteen" )
printf 'verdict: reject\nremedy: report\n' > .idleflow/runs/active/review/T13-correct.md; printf 'verdict: reject\nremedy: report\n' > .idleflow/runs/active/review/T13-conform.md
bash "$RUN" round T13 report >/dev/null 2>&1; ( cd "$wr13" && echo f13b >> src/t13.py && git add src/t13.py && commit -m "thirteen, fixed" )
mkdir -p .idleflow/runs/active/tasks/T13; printf 'task: T13\nstatus: done\n' > .idleflow/runs/active/tasks/T13/report.md
review_out="$(bash "$RUN" round T13 --review 2>&1)"; printf 'verdict: approve\n' > .idleflow/runs/active/review/T13-correct.md
check "round --review moves every rejecting review aside at once, and refuses with no round fixing" 'echo "$review_out" | has -F "reviews moved aside: correct conform" && [ ! -f .idleflow/runs/active/review/T13-conform.md ] && [ -f .idleflow/runs/active/review/T13-conform.1.md ] && [ "$(bash "$RUN" get tasks.T13.round.state)" = reviewing ] && ! bash "$RUN" round T13 --review 2>/dev/null'
# T15: both reviews moved aside after the fix, and the one that ran again rejected again before the stop
wr15="$(bash "$RUN" wt add T15 2>/dev/null)"; ( cd "$wr15" && echo f15 > src/t15.py && git add src/t15.py && commit -m "fifteen" )
printf 'verdict: reject\nremedy: report\n' > .idleflow/runs/active/review/T15-correct.md; printf 'verdict: reject\nremedy: report\n' > .idleflow/runs/active/review/T15-conform.md
bash "$RUN" round T15 report >/dev/null 2>&1; ( cd "$wr15" && echo f15b >> src/t15.py && git add src/t15.py && commit -m "fifteen, fixed" )
mkdir -p .idleflow/runs/active/tasks/T15; printf 'task: T15\nstatus: done\n' > .idleflow/runs/active/tasks/T15/report.md
bash "$RUN" round T15 --review >/dev/null 2>&1; printf 'verdict: reject\nremedy: report\nagain\n' > .idleflow/runs/active/review/T15-correct.md
# T16: a rebuild, whose approving review saw only the code before it
wr16="$(bash "$RUN" wt add T16 2>/dev/null)"; ( cd "$wr16" && echo f16 > src/t16.py && git add src/t16.py && commit -m "sixteen" )
printf 'verdict: reject\nremedy: rebuild\n' > .idleflow/runs/active/review/T16-correct.md; printf 'verdict: approve\n' > .idleflow/runs/active/review/T16-conform.md
bash "$RUN" round T16 rebuild >/dev/null 2>&1; ( cd "$wr16" && echo f16b > src/t16.py && git add src/t16.py && commit -m "sixteen, rebuilt" )
mkdir -p .idleflow/runs/active/tasks/T16; printf 'task: T16\nstatus: done\n' > .idleflow/runs/active/tasks/T16/report.md
bash "$RUN" round T16 --review >/dev/null 2>&1
# T17: an edit large enough that rereview sends the approving reviewer back too
wr17="$(bash "$RUN" wt add T17 2>/dev/null)"; ( cd "$wr17" && echo f17 > src/t17.py && git add src/t17.py && commit -m "seventeen" )
printf 'verdict: reject\nremedy: edit\nwhere: src/t17.py:1\n' > .idleflow/runs/active/review/T17-correct.md; printf 'verdict: approve\n' > .idleflow/runs/active/review/T17-conform.md
bash "$RUN" round T17 edit >/dev/null 2>&1; ( cd "$wr17" && seq 1 60 >> src/t17.py && git add src/t17.py && commit -m "seventeen, edited" )
mkdir -p .idleflow/runs/active/tasks/T17; printf 'task: T17\nstatus: done\n' > .idleflow/runs/active/tasks/T17/report.md
t17_out="$(bash "$RUN" round T17 --review 2>&1)"
# T18: round --review stopped after recording what goes aside, before moving it
wr18="$(bash "$RUN" wt add T18 2>/dev/null)"; ( cd "$wr18" && echo f18 > src/t18.py && git add src/t18.py && commit -m "eighteen" )
printf 'verdict: reject\nremedy: report\n' > .idleflow/runs/active/review/T18-correct.md
bash "$RUN" round T18 report >/dev/null 2>&1; ( cd "$wr18" && echo f18b >> src/t18.py && git add src/t18.py && commit -m "eighteen, fixed" )
mkdir -p .idleflow/runs/active/tasks/T18; printf 'task: T18\nstatus: done\n' > .idleflow/runs/active/tasks/T18/report.md
bash "$RUN" set tasks.T18.round.aside '"correct "'; bash "$RUN" set tasks.T18.round.state '"moving"'
check "round --review sends back every review a rebuild or a large edit leaves unseen" '[ ! -f .idleflow/runs/active/review/T16-conform.md ] && [ ! -f .idleflow/runs/active/review/T16-correct.md ] && [ ! -f .idleflow/runs/active/review/T17-conform.md ] && echo "$t17_out" | has "moved aside: .*conform"'
check "a rebuild round is a retry, refused once the task has none left" '[ "$r12a" = 0 ] && [ "$r12b" = 4 ] && has -F "MAX_RETRIES" "$scratch/round.err" && [ "$(bash "$RUN" get tasks.T12.retries)" = 1 ]'
# T7 was approved, but its implementer had more in the worktree when the run stopped
wr7="$(bash "$RUN" wt add T7 2>/dev/null)"; ( cd "$wr7" && echo f7 > src/t7.py && git add src/t7.py && commit -m "seven" )
pass_task T7 >/dev/null; printf 'verdict: approve\n' > .idleflow/runs/active/review/T7-correct.md
t2_sha="$(git -C "$wr2" rev-parse HEAD)"; pass_task T2 >/dev/null
printf 'verdict: approve\n' > .idleflow/runs/active/review/T2-correct.md
printf 'verdict: approve\n' > .idleflow/runs/active/review/T2-api.md
printf 'verdict: approve\n' > .idleflow/runs/active/review/T2-security.md
echo "- a test — fails — \"x\" — T2 base job 1" > .idleflow/runs/active/known-failures.md
# T8 got a commit after its approval; T9 was approved by an idleflow whose approvals named no commit
wr8="$(bash "$RUN" wt add T8 2>/dev/null)"; ( cd "$wr8" && echo f8 > src/t8.py && git add src/t8.py && commit -m "eight" )
printf 'verdict: approve\n' > .idleflow/runs/active/review/T8-correct.md; pass_task T8 >/dev/null
( cd "$wr8" && echo late >> src/t8.py && git add src/t8.py && commit -m "eight, after its review" )
wr9="$(bash "$RUN" wt add T9 2>/dev/null)"; ( cd "$wr9" && echo f9 > src/t9.py && git add src/t9.py && commit -m "nine" )
mkdir -p .idleflow/runs/active/tasks/T9; printf 'task: T9\nstatus: done\n' > .idleflow/runs/active/tasks/T9/report.md
printf 'verdict: approve\n' > .idleflow/runs/active/review/T9-correct.md; idleflow_rt set .idleflow/runs/active/run.json tasks.T9.status '"approved"'
bash "$RUN" wt rm T1; bash "$RUN" finish needs-human >/dev/null
# a time-limit stop leaves the worktree: uncommitted work in it stops the resume before anything moves
echo dirty > "$wr2/dirty.txt"
check "resume refuses while a left worktree holds uncommitted work, and moves nothing" '! bash "$RUN" resume "$rid" 2>/dev/null && [ -d ".idleflow/runs/$rid" ] && [ ! -d .idleflow/runs/active ] && [ -f "$wr2/dirty.txt" ]'
rm "$wr2/dirty.txt"
idleflow_rt set ".idleflow/runs/$rid/ownership.json" tasks.T2.owns '["src/**"]'
echo link > "$wr2/setup-made.txt"; echo new > "$wr2/src/new-of-t2.py"
check "a new file inside the task's globs still stops the resume, and names only it" '! bash "$RUN" resume "$rid" 2>"$scratch/resume.err" && grep -q "src/new-of-t2.py" "$scratch/resume.err" && ! grep -q "setup-made.txt" "$scratch/resume.err" && [ -d ".idleflow/runs/$rid" ]'
rm "$wr2/src/new-of-t2.py"
t1_merge="$(git log -1 --format=%H --all-match --grep="^Run: $rid\$" --grep="^Task: T1\$" HEAD)"; tip="$(git rev-parse HEAD)"
git branch -q -m "idleflow/$rid/T1" "idleflow/$rid/T1-away"; git reset -q --hard "$t1_merge^1"
check "resume refuses when the branch no longer holds a merge whose task branch is gone" '[ -n "$t1_merge" ] && ! bash "$RUN" resume "$rid" 2>"$scratch/resume.err" && grep -q "no longer holds that merge" "$scratch/resume.err" && [ -d ".idleflow/runs/$rid" ]'
git reset -q --hard "$tip"
git checkout -q -b elsewhere
check "resume refuses on a branch other than the one the run merged into" '! bash "$RUN" resume "$rid" 2>/dev/null && [ -d ".idleflow/runs/$rid" ]'
git checkout -q -
# T4's implementer was mid-change when the run stopped
echo f4b >> "$wr4/src/t4.py"; echo n4 > "$wr4/src/t4-new.py"; echo f7b >> "$wr7/src/t7.py"
check "resume refuses a task worktree's uncommitted work and offers to save it" '! bash "$RUN" resume "$rid" 2>"$scratch/resume.err" && has -F "resume --save-work $rid commits it on the task" "$scratch/resume.err" && [ -d ".idleflow/runs/$rid" ]'
bash "$RUN" new something-else >/dev/null 2>&1
# a save that cannot commit (here a signing program that always fails) stops the resume and loses nothing
git config commit.gpgsign true; git config gpg.program false
bash "$RUN" resume --save-work "$rid" > /dev/null 2>"$scratch/resume.err"; rc=$?
git config --unset commit.gpgsign; git config --unset gpg.program
check "a save that fails stops the resume and leaves the work in the worktree" '[ "$rc" = 1 ] && has -F "uncommitted work could not be committed" "$scratch/resume.err" && [ -d "$wr4" ] && grep -qx f4b "$wr4/src/t4.py" && [ -f "$wr4/src/t4-new.py" ]'
out="$(bash "$RUN" resume --save-work "$rid" 2>&1)"
check "resume makes the stopped run active again and parks the one in its way" '[ "$(bash "$RUN" get id)" = "$rid" ] && [ "$(bash "$RUN" get status)" = building ] && [ "$(bash "$RUN" get resumed_from)" = needs-human ] && [ -n "$(ls -d .idleflow/runs/*-something-else 2>/dev/null)" ]'
check "resume says where each task goes on from, and why the others start again" 'echo "$out" | has -F "merged: T1; to go on: T4 (build) T6 (gate) T11 (remedy) T14 (fix) T2 (merge) T10 (fix) T12 (gate) T13 (gate) T15 (gate) T16 (gate) T17 (gate) T18 (gate) T7 (build) T8 (build) T9 (gate); to build again: T5 (its commits no longer apply to the branch as it is now) T3 (its branch no longer starts from its base);" && [ -n "$(bash "$RUN" get tasks.T1.t_merge)" ] && grep -q "^r1$" src/keep.py && [ ! -d "$wr2" ] && [ ! -d "$wr4" ]'
check "an approved task whose commits still sit on the branch keeps its commits, status and reviews" '[ "$(git rev-parse "idleflow/$rid/T2")" = "$t2_sha" ] && [ "$(bash "$RUN" get tasks.T2.status)" = approved ] && [ "$(bash "$RUN" get tasks.T2.resume_at)" = merge ] && [ -f .idleflow/runs/active/review/T2-correct.md ] && [ -f .idleflow/runs/active/review/T2-api.md ]'
check "a built task the branch moved past is rebased onto it, keeps its report and is gated and reviewed again" '[ "$(bash "$RUN" get tasks.T6.resume_at)" = gate ] && [ "$(bash "$RUN" get tasks.T6.status)" = building ] && [ "$(bash "$RUN" get tasks.T6.base_sha)" = "$(git rev-parse HEAD)" ] && [ "$(bash "$RUN" get tasks.T6.base_sha)" != "$old_base" ] && git merge-base --is-ancestor HEAD "idleflow/$rid/T6" && [ "$(git show "idleflow/$rid/T6:src/t6.py")" = f6 ] && [ -f .idleflow/runs/active/tasks/T6/report.md ] && [ ! -f .idleflow/runs/active/tasks/T6/gate.json ] && [ ! -f .idleflow/runs/active/review/T6-correct.md ] && [ -f .idleflow/runs/active/review/T6-correct.1.md ]'
check "a task stopped mid-build keeps its commits and its saved work, and its unfinished report goes aside" '[ "$(bash "$RUN" get tasks.T4.resume_at)" = build ] && git merge-base --is-ancestor HEAD "idleflow/$rid/T4" && [ "$(git show "idleflow/$rid/T4:src/t4.py")" = "$(printf "f4\nf4b")" ] && [ "$(git show "idleflow/$rid/T4:src/t4-new.py")" = n4 ] && git log -1 --format=%s "idleflow/$rid/T4" | has -ix "\(chore: \)\{0,1\}save the unfinished work the run stopped with" && [ ! -f .idleflow/runs/active/tasks/T4/report.md ] && has -F "saved T4" <(echo "$out")'
check "an approved task with saved work is unfinished again: no merge before its new commit is built, gated and reviewed" '[ "$(bash "$RUN" get tasks.T7.resume_at)" = build ] && [ "$(bash "$RUN" get tasks.T7.status)" = building ] && [ ! -f .idleflow/runs/active/review/T7-correct.md ] && [ "$(git show "idleflow/$rid/T7:src/t7.py")" = "$(printf "f7\nf7b")" ]'
check "an approval the branch moved past, or one that names no commit, sends the task back to its gate and every review" '[ "$(bash "$RUN" get tasks.T8.status)" = building ] && [ "$(bash "$RUN" get tasks.T8.approved_sha)" = null ] && [ ! -f .idleflow/runs/active/review/T8-correct.md ] && [ -f .idleflow/runs/active/review/T8-correct.1.md ] && [ "$(git show "idleflow/$rid/T8:src/t8.py")" = "$(printf "f8\nlate")" ] && [ "$(bash "$RUN" get tasks.T9.status)" = building ] && [ ! -f .idleflow/runs/active/review/T9-correct.md ] && [ -f .idleflow/runs/active/tasks/T9/report.md ]'
check "a round stopped during its re-review goes on to the reviewers still to run, counting nothing" '[ "$(bash "$RUN" get tasks.T13.resume_at)" = gate ] && [ "$(bash "$RUN" get tasks.T13.fixes)" = 1 ] && [ ! -f .idleflow/runs/active/review/T13-conform.md ] && [ -f .idleflow/runs/active/review/T13-correct.md ]'
check "a stop after a reviewer rejected again goes on to the reviewers still to run, so every review is judged together" '[ "$(bash "$RUN" get tasks.T15.resume_at)" = gate ] && [ -f .idleflow/runs/active/review/T15-correct.md ] && [ ! -f .idleflow/runs/active/review/T15-conform.md ] && [ "$(bash "$RUN" get tasks.T15.fixes)" = 1 ]'
check "a stop inside round --review is finished on resume from the list it recorded" '[ "$(bash "$RUN" get tasks.T18.resume_at)" = gate ] && [ "$(bash "$RUN" get tasks.T18.round.state)" = reviewing ] && [ ! -f .idleflow/runs/active/review/T18-correct.md ] && [ -f .idleflow/runs/active/review/T18-correct.1.md ]'
check "a fix stopped before the branch moved goes on from the rebased commits, its rejection kept" '[ "$(bash "$RUN" get tasks.T14.resume_at)" = fix ] && [ "$(bash "$RUN" get tasks.T14.fix_base)" = "$(git rev-parse HEAD)" ] && [ "$(bash "$RUN" get tasks.T14.base_sha)" = "$(git rev-parse HEAD)" ] && [ -f .idleflow/runs/active/review/T14-correct.md ] && [ "$(git show "idleflow/$rid/T14:src/t14.py")" = "$(printf "f14\nf14b")" ]'
check "a stopped round goes on as that round, counted once, with the rejection it answers" '[ "$(bash "$RUN" get tasks.T10.resume_at)" = fix ] && [ "$(bash "$RUN" get tasks.T10.fixes)" = 1 ] && [ -f .idleflow/runs/active/review/T10-correct.md ] && [ "$(git show "idleflow/$rid/T10:src/t10.py")" = "$(printf "f10\nf10b")" ]'
check "a rejection no round answers waits for its remedy, kept across a rebase while the approvals and gate go, and a new rejection in a re-review goes on to the reviews" '[ "$(bash "$RUN" get tasks.T11.resume_at)" = remedy ] && [ -f .idleflow/runs/active/review/T11-correct.md ] && [ ! -f .idleflow/runs/active/review/T11-conform.md ] && [ ! -f .idleflow/runs/active/tasks/T11/gate.json ] && [ "$(bash "$RUN" get tasks.T11.base_sha)" = "$(git rev-parse HEAD)" ] && [ "$(bash "$RUN" get tasks.T12.resume_at)" = gate ] && [ "$(bash "$RUN" get tasks.T12.retries)" = 1 ]'
check "a task that starts again keeps its retries and fixes, and its commits on a branch of their own" '[ "$(bash "$RUN" get tasks.T3.retries)" = 1 ] && [ "$(bash "$RUN" get tasks.T3.fixes)" = 2 ] && [ -z "$(bash "$RUN" get tasks.T3.base_sha)" -o "$(bash "$RUN" get tasks.T3.base_sha)" = null ] && [ "$(bash "$RUN" get tasks.T5.retries)" = 0 ] && [ "$(git rev-parse "idleflow/$rid/T3-before-resume")" = "$t3_sha" ] && [ "$(git rev-parse "idleflow/$rid/T5-before-resume")" = "$t5_sha" ] && ! git show-ref -q --verify "refs/heads/idleflow/$rid/T3" && [ ! -f .idleflow/runs/active/review/T3-correct.md ] && [ -f .idleflow/runs/active/review/T3-correct.1.md ] && [ -z "$(git worktree list | grep _resume-)" ]'
check "resume takes the base failures again, on the commit it goes on from" '[ "$(bash "$RUN" get gate_base)" = "$(git rev-parse HEAD)" ] && [ ! -f .idleflow/runs/active/known-failures.md ] && [ -f .idleflow/runs/active/known-failures.1.md ]'
wr4b="$(bash "$RUN" wt add T4 --keep 2>/dev/null)"
check "wt add --keep gives a kept task its worktree on its branch as it is, from the base it records" '[ "$(git -C "$wr4b" rev-parse HEAD)" = "$(git rev-parse "idleflow/$rid/T4")" ] && [ -f "$wr4b/src/t4-new.py" ] && [ "$(bash "$RUN" get tasks.T4.base_sha)" = "$(git rev-parse HEAD)" ]'
check "wt add --keep refuses a task with no branch of its own" '! bash "$RUN" wt add T3 --keep 2>/dev/null'
gbr="$(mktemp -d)"; ( cd "$gbr" && git init -q && mkdir -p .idleflow src && printf 'gate: true\n' > .idleflow/conventions.md && echo a > src/a && git add -A && commit -m base && bash "$RUN" new gb && bash "$RUN" approve gate && bash "$RUN" wt add T1 && bash "$RUN" set tasks.T1.t_merge 1 && bash "$RUN" set gate_base null ) >/dev/null 2>&1
gbn="$(cd "$gbr" && bash "$RUN" repo-gate base 2>&1)"; gbc=$?
check "with no baseline once a task has merged, the base gate refuses to take HEAD for it" '[ "$gbc" = 1 ] && echo "$gbn" | has "no baseline was taken before this run.s tasks merged"'
check "a kept task claims its ports afresh, since resume gave back the stopped run's claims" '[ -n "$(bash "$RUN" get tasks.T4.port)" ] && [ "$(bash "$RUN" get tasks.T4.port)" != null ] && [ "$(bash "$RUN" get tasks.T4.port_db)" != null ]'
bash "$RUN" wt rm T4
wr2b="$(bash "$RUN" wt add T3 2>/dev/null)"
# a job another session still runs: a job folder with a live process and no exit code yet
sleep 30 & busy=$!; jb=".idleflow/runs/active/tasks/T2/jobs/99"; mkdir -p "$jb"; echo "$busy" > "$jb/pid"
check "a resume in place refuses while a job of the run still runs" '! bash "$RUN" resume "$rid" 2>"$scratch/resume.err" && grep -q "may still be built by another session: job 99 of T2 still runs" "$scratch/resume.err" && grep -q "stop T2 99" "$scratch/resume.err" && [ -d "$wr2b" ]'
kill "$busy" 2>/dev/null; wait "$busy" 2>/dev/null; echo 143 > "$jb/status"
check "a reset task builds from the branch as it is now" '[ "$(bash "$RUN" get tasks.T3.base_sha)" = "$(git rev-parse HEAD)" ] && [ ! -e "$wr2b/src/t3.py" ] && grep -q "^r1$" "$wr2b/src/keep.py"'
# stopped and resumed again: the second build's commits get a name of their own too
( cd "$wr2b" && echo f3b > src/t3.py && git add src/t3.py && commit -m "three again" ); t3b_sha="$(git -C "$wr2b" rev-parse HEAD)"
bash "$RUN" set tasks.T3.base_sha "\"$t5_sha\""
# a resume stopped after rebasing T6 but before recording its base: the branch sits on HEAD, the base is the old one
bash "$RUN" set tasks.T6.base_sha "\"$old_base\""; pass_task T6 >/dev/null; printf 'verdict: approve\n' > .idleflow/runs/active/review/T6-correct.md
bash "$RUN" wt rm T3; bash "$RUN" finish needs-human >/dev/null; bash "$RUN" resume "$rid" >/dev/null 2>&1
check "a resume run again after one stopped half way records the base and judges the rewritten commits again" '[ "$(bash "$RUN" get tasks.T6.resume_at)" = gate ] && [ "$(bash "$RUN" get tasks.T6.status)" = building ] && [ "$(bash "$RUN" get tasks.T6.base_sha)" = "$(git rev-parse HEAD)" ] && [ ! -f .idleflow/runs/active/review/T6-correct.md ]'
check "a second resume never overwrites the branch the first one kept" '[ "$(git rev-parse "idleflow/$rid/T3-before-resume")" = "$t3_sha" ] && [ "$(git rev-parse "idleflow/$rid/T3-before-resume-2")" = "$t3b_sha" ]'
check "a resume run again on the active run goes on where it is" 'bash "$RUN" resume "$rid" >/dev/null 2>&1 && [ "$(bash "$RUN" get id)" = "$rid" ]'
bash "$RUN" finish "done" >/dev/null
check "resume refuses a run that finished done, and a name that is no run" '! bash "$RUN" resume "$rid" 2>/dev/null && ! bash "$RUN" resume no-such-run 2>/dev/null && ! bash "$RUN" resume ../x 2>/dev/null'
# a run stopped before any task, and the branch gained a commit from elsewhere since its plan was checked
mrid="$(bash "$RUN" new moved-base 2>/dev/null)"; printf '%s\n' '## Tasks' '### T1: one' 'owns: [src/**]' 'acceptance:' '  - A1: ok → verify: true' > .idleflow/runs/active/plan.md
mpc="$(bash "$RUN" plan-check 2>&1)"; mpc="$?: $mpc"; mpb="$(bash "$RUN" get plan_base)"; bash "$RUN" finish needs-human >/dev/null
echo moved > src/moved.py && git add src/moved.py && commit -m "moved under the plan"
mout="$(bash "$RUN" resume "$mrid" 2>&1)"
check "a resume names the commits that reached the branch since the plan was checked" '[ "${mpc%%:*}" = 0 ] && echo "$mout" | has -F "moved: ${mpb:0:12}..$(git rev-parse HEAD | cut -c1-12), 1 commit since the plan was checked"'
bash "$RUN" plan-check >/dev/null 2>&1; mout2="$(bash "$RUN" resume "$mrid" 2>&1)"
check "once the plan is checked again on the moved branch, a resume names no move" '[ "$(bash "$RUN" get plan_base)" = "$(git rev-parse HEAD)" ] && ! echo "$mout2" | has "^moved:"'
bash "$RUN" finish needs-human >/dev/null
git branch -q -D "idleflow/$rid/T3-before-resume" "idleflow/$rid/T3-before-resume-2" "idleflow/$rid/T5-before-resume" "idleflow/$rid/T1-away"; git branch -q -D elsewhere

suite_end
