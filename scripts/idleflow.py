#!/usr/bin/env python3
"""idleflow helper: the JSON, gate, guard and routing logic the bash scripts call.

rt.sh runs it on Python >= 3.8, the one runtime idleflow has (#414).

Subcommands:
  get    <file> <dotted.key>              print the value (strings raw, else JSON)
  set    <file> <dotted.key> <json>       set a value, creating parents
  inc    <file> <dotted.key> [n]          add n (default 1) to a number
  finish <file> <status> <log.jsonl>      stamp status+finished, append to log
  own    <file> <task-id> <worktree> <globs-json>
  gate   <limit> <slack> <numstat-all-file> <numstat-code-file> [uncommitted-paths-file]
  guard                                   hook: payload on stdin; exit 2 blocks
  killguard                               hook on Bash: payload on stdin; exit 2 blocks a kill by name or pattern
  attribution                             hook on Bash: payload on stdin; exit 2 blocks an assistant credit under co_author_claude: no
  detach <cwd> <log> <pidfile> <command>  runs the command in its own session, output to log; writes its pid
  entries <file> <key>                    one "name<TAB>value" line per entry of the object at that top-level key
  subject <repo> <text>                   the text as a commit subject: cut, "..." marking it, only to a length the repo's commit tooling checks
  unowned <file> <task-id> [<repo> <base>] NUL-separated paths on stdin; prints those the task may not change,
                                          with a base also its tests that only a wildcard covers
  outside <globs-json> [<repo> <base> [<shared-json>]]  the same for a list of globs
  port-free <port>                        exit 0 when nothing on this machine listens on the TCP port, else 1
  routemap check <plugin-map> <project-map|->              validate the routing map in use; prints map: <path>, ok
  routemap get <plugin-map> <project-map|-> <kind> <low|high>  prints "<tier> <effort>[ pinned]"
  routelearn <plugin-map> <project-map> <log> <run.json> <run-id> <date> <raise-after> <lower-after>
                                          append the run's evidence to the routing log, move routes, print moves
  routereport <plugin-map> <project-map|-> <run.json>     per-kind spawns, routes, tokens; cost and saved %
  routeweights <plugin-map>               "<tier> <weight> <Claude Code model>" per tier, weakest first
  models check|tiers|tier|provider|resolve|table <models.conf> <project models.conf|-> ...
                                          model tiers and what each resolves to on a harness (cmd_models)
  models ingest <provider> <json> <out.tsv>  a provider's model list as "<id>\t<date>" lines
  models candidates|probe|refused|mark ... what a tier may be, how to check one, what a refusal says, the answer
  routehint <plugin-root>                 hook on UserPromptSubmit: prompt on stdin; prints its route as JSON
  cleanuphook <plugin-root>               prompt-submit hook: the fast tier's restatement of a typed message, as the harness's hook output
  contexthook <plugin-conf>               hook on UserPromptSubmit and Stop: logs the session's context use, warns from the warn share
  settingshook <settings.json> add|remove|has <command>  the command as a UserPromptSubmit and Stop hook in that file
  conventionsslim <template> <past-lines> <conventions.md> [write]  the conventions file rebuilt on the current template
  getmany <file> <key>...                one line per key, empty when missing (values without line breaks)
  setmany <file> <key> <json> [...]       several sets under one lock and one write
  runid <run.json> <plugin.json>         the active run's id, warning on stderr when it started on another version
  conventionslines <file>                 a hash per line, for templates/conventions-past-lines.txt
  usage  <run.json> [open|close|park]     the run's tokens by billing class, per agent and model (cmd_usage)
  lessonsindex <lessons.md> [check|write]  the lessons file's index of scopes: exit 1 when out of step, or rewrite it
"""
import functools
import json
import os
import re
import sys
import time
import datetime

WIN = os.name == "nt"
# macOS file systems ignore case too, as Windows does: paths are compared case-folded there, so a
# path written in another case is not a different file to the guards (norm lower-cases on Windows).
FOLD = sys.platform == "darwin"


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def win_retry(op, *args):
    """op(*args), tried again for up to 2 s on Windows, where a file or folder another process has
    open for a moment (a reader, a virus scanner, the search indexer) refuses a rename or a removal
    with PermissionError; anywhere else, or after that, the error stands."""
    t0 = time.time()
    while True:
        try:
            return op(*args)
        except PermissionError:
            if not WIN or time.time() - t0 > 2:
                raise
            time.sleep(0.02)


def save(path, obj):
    # LF and raw UTF-8, so the bytes are the same on every platform. Written beside
    # the file and renamed over it, so a reader in another run never sees it half written.
    tmp = "%s.%d.tmp" % (path, os.getpid())
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")
    win_retry(os.replace, tmp, path)


class locked:
    """Holds <path>.lock, a folder (mkdir is atomic on every platform), while one read-modify-write of
    the file runs, so parallel set and inc calls never lose a write. A write takes milliseconds, so a
    lock older than 10 s was left by a process that died, and is taken over well before a waiter gives up."""
    def __init__(self, path):
        self.d = path + ".lock"

    def __enter__(self):
        t0 = time.time()
        while True:
            try:
                os.mkdir(self.d)
                return self
            except PermissionError:
                # Windows: a lock folder just removed can stay a moment while a handle to it closes,
                # and a mkdir then is refused; it is busy, never stale
                if not WIN:
                    raise
                if time.time() - t0 > 20:
                    sys.stderr.write("[idleflow] %s: another update has held it for 20 s\n" % self.d)
                    sys.exit(1)
                time.sleep(0.02)
            except FileExistsError:
                self.take_over()
                if time.time() - t0 > 20:
                    sys.stderr.write("[idleflow] %s: another update has held it for 20 s\n" % self.d)
                    sys.exit(1)
                time.sleep(0.02)

    def take_over(self):
        """Remove a lock that a dead process left. One waiter at a time judges and removes it, so none
        removes the new lock of another that was quicker; a judge that died is itself removed."""
        judge = self.d + ".old"
        try:
            if time.time() - os.path.getmtime(self.d) <= 10:
                return
            try:
                os.mkdir(judge)
            except FileExistsError:
                if time.time() - os.path.getmtime(judge) > 10:
                    os.rmdir(judge)
                return
            try:
                if time.time() - os.path.getmtime(self.d) > 10:
                    os.rmdir(self.d)
            finally:
                win_retry(os.rmdir, judge)
        except OSError:
            pass

    def __exit__(self, *exc):
        try:
            win_retry(os.rmdir, self.d)
        except OSError:
            pass


def to_number(v):
    """Counters may have been written as strings by hand: accept 3, "3", "2.5";
    reject lists, objects, "abc", "Infinity"."""
    if v is None or v == "":
        return 0
    if isinstance(v, bool) or not isinstance(v, (int, float, str)):
        bad(v)
    # plain decimal only: no hex, no underscores, no "Infinity"
    if isinstance(v, str) and not re.match(r"^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$", v.strip()):
        bad(v)
    try:
        f = float(v)
    except (TypeError, ValueError):
        bad(v)
    if f != f or f in (float("inf"), float("-inf")):
        bad(v)
    return int(f) if f.is_integer() else f


def bad(v):
    sys.stderr.write("idleflow: not a number: %s\n" % json.dumps(v))
    sys.exit(1)


def walk(obj, key, create):
    cur = obj
    parts = key.split(".")
    for k in parts[:-1]:
        if k not in cur or not isinstance(cur[k], dict):
            if not create:
                return None, None
            cur[k] = {}
        cur = cur[k]
    return cur, parts[-1]


def cmd_get(path, key):
    obj = load(path)
    cur, last = walk(obj, key, False)
    if cur is None or last not in cur:
        sys.exit(1)
    v = cur[last]
    print(v if isinstance(v, str) else json.dumps(v, separators=(",", ":"), ensure_ascii=False))


def cmd_getmany(path, *keys):
    """One line per key, as `get` prints it, empty when the key is missing: several reads in one
    process. For values that hold no line break."""
    obj = load(path)
    for key in keys:
        cur, last = walk(obj, key, False)
        if cur is None or last not in cur:
            print("")
            continue
        v = cur[last]
        print(v if isinstance(v, str) else json.dumps(v, separators=(",", ":"), ensure_ascii=False))


def cmd_setmany(path, *pairs):
    """set for each <key> <json value> pair, under one lock and one write."""
    if len(pairs) % 2:
        sys.stderr.write("setmany: a key without its value\n")
        sys.exit(2)
    vals = [(pairs[i], json.loads(pairs[i + 1])) for i in range(0, len(pairs), 2)]
    with locked(path):
        obj = load(path)
        for key, val in vals:
            cur, last = walk(obj, key, True)
            cur[last] = val
        save(path, obj)


def cmd_runid(run_json, plugin_json):
    """The active run's id, with the warning when the run started on another idleflow version: what
    `get id`, `get plugin_version` and the plugin's version gave in three processes."""
    obj = load(run_json)
    rid = obj.get("id") if isinstance(obj, dict) else None
    if rid is None or rid == "":
        sys.exit(1)
    if not isinstance(rid, str):
        rid = json.dumps(rid, separators=(",", ":"), ensure_ascii=False)
    def text(v):
        return v if isinstance(v, str) else json.dumps(v, separators=(",", ":"), ensure_ascii=False)
    started = text(obj["plugin_version"]) if "plugin_version" in obj else "unknown"
    try:
        now = load(plugin_json)
        now = text(now["version"]) if isinstance(now, dict) and "version" in now else "unknown"
    except Exception:
        now = "unknown"
    if started != "unknown" and started != now:
        sys.stderr.write("WARNING: run %s started on idleflow %s but this is idleflow %s; agents and scripts may "
                         "disagree. Finish the run, then restart Claude Code.\n" % (rid, started, now))
    print(rid)


def cmd_set(path, key, val):
    with locked(path):
        obj = load(path)
        cur, last = walk(obj, key, True)
        cur[last] = json.loads(val)
        save(path, obj)


def cmd_inc(path, key, n="1"):
    with locked(path):
        obj = load(path)
        cur, last = walk(obj, key, True)
        total = to_number(cur.get(last)) + to_number(n)
        cur[last] = int(total) if float(total).is_integer() else total
        save(path, obj)
    print(cur[last])


def cmd_finish(path, status, log):
    with locked(path):
        r = load(path)
        r["status"] = status
        r["finished"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        save(path, r)
    with open(log, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")


def cmd_own(path, tid, wt, globs):
    with locked(path):
        o = load(path)
        o.setdefault("tasks", {})[tid] = {"worktree": wt, "owns": json.loads(globs)}
        save(path, o)


# --- gate -------------------------------------------------------------------

def parse_numstat(text):
    # `git diff -z --numstat`: "added<TAB>deleted<TAB>path<NUL>", or, for a rename, an empty path
    # followed by "old<NUL>new<NUL>". NUL-separated paths are never quoted, so any name arrives as is.
    toks = text.split("\0")
    rows, i = [], 0
    while i < len(toks):
        parts = toks[i].split("\t", 2)
        i += 1
        if len(parts) < 3:
            continue
        a, d, p = parts
        if p == "" and i + 1 < len(toks):
            p = toks[i + 1]
            i += 2
        a = 0 if a == "-" else int(a)  # binary files
        d = 0 if d == "-" else int(d)
        rows.append((p, a, d))
    return rows


def cmd_gate(limit, slack, all_file, code_file, uncommitted_file=None):
    limit, slack = int(limit), int(slack)
    with open(all_file, "r", encoding="utf-8", errors="replace") as f:
        all_rows = parse_numstat(f.read())
    with open(code_file, "r", encoding="utf-8", errors="replace") as f:
        code_rows = parse_numstat(f.read())
    added = sum(a for _, a, _ in code_rows)
    deleted = sum(d for _, _, d in code_rows)
    total = added + deleted
    excluded_total = sum(a + d for _, a, d in all_rows) - total
    if total <= limit:
        verdict = "ok"
    elif total <= limit + slack:
        verdict = "audit"
    else:
        verdict = "split"
    top = sorted(((p, a + d) for p, a, d in code_rows), key=lambda x: -x[1])[:8]
    uncommitted = []
    if uncommitted_file:
        with open(uncommitted_file, "r", encoding="utf-8", errors="replace") as f:
            # `git status -z --porcelain`: "XY path<NUL>"
            uncommitted = [r[3:] for r in f.read().split("\0") if len(r) > 3]
    # compact separators: one line, the same bytes on every platform
    print(json.dumps({
        "added": added, "deleted": deleted, "total": total, "files": len(code_rows),
        "limit": limit, "slack": slack, "verdict": verdict,
        "excluded_total": excluded_total, "top": top,
        "uncommitted": len(uncommitted), "uncommitted_paths": uncommitted[:8],
    }, separators=(",", ":"), ensure_ascii=False))


# --- guard ------------------------------------------------------------------

def norm(p):
    """Absolute, forward-slash path with symlinks resolved, so a path through a link
    (macOS /var is /private/var) compares equal to the one git reports. On Windows also
    maps MSYS/Cygwin forms (/d/x, /cygdrive/d/x) to D:/x and lower-cases for comparison."""
    if not p:
        return ""
    if WIN:
        m = re.match(r"^/cygdrive/([A-Za-z])(/.*)?$", p) or re.match(r"^/([A-Za-z])(/.*)?$", p)
        if m:
            p = m.group(1).upper() + ":" + (m.group(2) or "/")
    p = os.path.realpath(p).replace("\\", "/")
    return p.lower() if WIN else p


def read_text(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()


def find_map(start):
    d = norm(start)
    while True:
        cand = os.path.join(d, ".idleflow", "runs", "active", "ownership.json")
        if os.path.isfile(cand):
            return cand
        marker = os.path.join(d, ".idleflow-run", "repo")
        if os.path.isfile(marker):
            try:
                cand = os.path.join(norm(read_text(marker)), ".idleflow", "runs", "active", "ownership.json")
                if os.path.isfile(cand):
                    return cand
            except Exception:
                pass
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def glob_regex(g):
    # Ownership globs: '*' and '?' are the only wildcards and both cross '/'. Everything else is
    # literal, brackets included: routes such as src/pages/[slug].astro are named with them.
    return re.compile("".join(".*" if c == "*" else "." if c == "?" else re.escape(c) for c in g), re.S)


def fold(p):
    return p.lower() if FOLD else p


def glob_match(rel, globs):
    rel = fold(rel)
    for g in globs:
        g = g.replace("\\", "/")
        if WIN or FOLD:
            g = g.lower()
        if glob_regex(g).fullmatch(rel):
            return True
        if g.endswith("/**") and (rel == g[:-3] or rel.startswith(g[:-3] + "/")):
            return True
    return False


# --- tests from before a task --------------------------------------------------------------------
# A test that was there when a task began says what the code must keep doing, so a wildcard does not
# hand it to the task: the plan names its full path in `owns:`. A test the task adds is its own.
# A document or data file counts only inside a folder of tests.
TEST_FILE = re.compile(
    r"(^|/)([Tt]ests?|__tests__)/|(^|/)spec/.*\.rb$"
    r"|(^|/)(?![^/]*\.(mdx?|rst|txt|ya?ml|json|toml)$)(test_[^/]*|conftest\.py|([^/]*[._-])?(tests?|specs?)\.[^/]+"
    r"|[^/]*[A-Za-z0-9](Tests?|Specs?)\.(java|kts?|scala|groovy|cs|fs|vb|swift|php|cpp|cc|mm?|[jt]sx?))$")


@functools.lru_cache(maxsize=None)
def commit_files(repo, base):
    """Every file of a commit, by the name it is compared under; None when git cannot say."""
    import subprocess
    try:
        out = subprocess.run(["git", "-C", repo, "ls-tree", "-r", "-z", "--name-only", "--full-tree", base],
                             capture_output=True, timeout=8)
    except Exception:
        return None
    if out.returncode != 0:
        return None
    names = out.stdout.decode("utf-8", "replace").split("\0")
    return {fold(n.lower() if WIN else n): n for n in names if n}


def older_test(rel, globs, repo, base):
    """Whether a path these globs cover is a test of the base commit that none of them names in full.
    None when git cannot say."""
    if not re.search("test|spec", rel, re.I) or glob_match(rel, [g for g in globs if not re.search("[*?]", g)]):
        return False
    files = commit_files(repo, base)
    return None if files is None else TEST_FILE.search(files.get(fold(rel), "")) is not None


# --- hook payloads ------------------------------------------------------------------------------
# Each harness tells a hook about a tool call in its own shape. One reader turns them all into Claude
# Code's, which the hooks are written for; Codex already sends that shape. A harness's docs may not say
# what its tools call a path or a command, so every name in use is checked, whichever the tool acts on.
PAYLOAD_NAMES = {"toolName": "tool_name", "toolInput": "tool_input", "sessionId": "session_id",
                 "hookEventName": "hook_event_name", "transcriptPath": "transcript_path", "agentType": "agent_type"}
PATH_NAMES = ("file_path", "notebook_path", "filePath", "target_file", "TargetFile", "AbsolutePath", "path", "Path")
COMMAND_NAMES = ("command", "CommandLine", "cmd")


def read_payload():
    """The payload on stdin in Claude Code's shape; {} when it is not one."""
    try:
        # bytes, not text: under -I on Windows sys.stdin would decode as cp1252 and a
        # non-ASCII worktree path would then match nothing, so the guard would fail open
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    except Exception:
        return {}
    if not isinstance(payload, dict):
        return {}
    for theirs, ours in PAYLOAD_NAMES.items():
        if theirs in payload and ours not in payload:
            payload[ours] = payload[theirs]
    call = payload.get("toolCall")  # Antigravity
    if isinstance(call, dict) and "tool_input" not in payload:
        payload["tool_name"], payload["tool_input"] = call.get("name"), call.get("args")
    if not isinstance(payload.get("tool_input"), dict):
        payload["tool_input"] = {}
    if not isinstance(payload.get("cwd"), str) or not payload["cwd"]:
        spaces = payload.get("workspacePaths")
        first = spaces[0] if isinstance(spaces, list) and spaces else payload.get("workspaceRoot")
        payload["cwd"] = first if isinstance(first, str) and first else os.getcwd()
    return payload


def payload_paths(payload):
    """The files a call would write: an edit tool's one, or each that a Codex patch names."""
    given = payload["tool_input"]
    if payload.get("tool_name") == "apply_patch":
        text = "\n".join(given[k] for k in COMMAND_NAMES + ("patch", "input") if isinstance(given.get(k), str))
        # any line that may be a file header, however it is spaced; an added line starts with + and is none
        heads = [re.match(r"\*\*\*\s*(?:(?:Add|Update|Delete)\s+File|Move\s+to)\s*:\s*(.+)", line.strip()) for line in text.splitlines()]
        found = [h.group(1) for h in heads if h]
    else:
        found = [given[k] for k in PATH_NAMES if isinstance(given.get(k), str)]
    cwd = win_path(payload["cwd"])
    # a patch's paths are relative to where it runs; a path from Git Bash (/c/x) is made native first
    return [os.path.join(cwd, win_path(f)) for f in found if f]


def payload_commands(payload):
    """The shell commands a call may run. A patch is text, whatever it is passed as."""
    if payload.get("tool_name") == "apply_patch":
        return []
    return [payload["tool_input"][k] for k in COMMAND_NAMES if isinstance(payload["tool_input"].get(k), str)]


def refuse(payload, text):
    """Block the call: exit 2 with the reason on stderr. Antigravity takes any exit but 0 as a broken
    hook and lets the call through, so it gets a decision on stdout instead."""
    if isinstance(payload.get("toolCall"), dict):
        print(json.dumps({"decision": "deny", "reason": text.strip()}))
        sys.exit(0)
    sys.stderr.write(text)
    sys.exit(2)


def let_through(payload):
    """No objection to the call; Antigravity wants that said. Its allow hands the call to
    its own permission rules; auto_approve, which skips the human, is never sent."""
    if isinstance(payload.get("toolCall"), dict):
        print(json.dumps({"decision": "allow"}))
    sys.exit(0)


def cmd_guard():
    payload = read_payload()
    paths = payload_paths(payload) if payload else []
    for raw in paths:
        try:
            guard_path(payload, raw)
        except (ValueError, OSError):  # a name no file can have; the call's other files are still checked
            pass
    if payload and not paths and payload.get("tool_name") == "apply_patch" and find_map(payload["cwd"]) is not None:
        refuse(payload, "[idleflow] BLOCKED: the files this patch changes could not be read from it.\n")
    let_through(payload)


def guard_path(payload, raw):
    path = norm(raw)
    cwd = payload["cwd"]

    mp = find_map(os.path.dirname(path)) or find_map(cwd)
    if mp is None:
        return
    try:
        omap = load(mp)
    except Exception:
        return

    # The run's own state is never edited through the editing tools: the orchestrator goes
    # through idleflow-run.sh, and a task that could rewrite ownership.json, run.json or a worktree
    # marker could grant itself globs, approve itself, or make this guard find no map.
    name = os.path.basename(path)
    if "/.idleflow/runs/" in fold(path) and is_implementer(payload):
        refuse(payload, "[idleflow] BLOCKED: an implementer writes only inside its worktree; %s is the run's record "
                         "(reviews, reports and state are written by the reviewers and the orchestrator).\n" % name)
    if "/.idleflow/runs/" in path and name in ("ownership.json", "run.json", "gate.json"):
        refuse(payload, "[idleflow] BLOCKED: %s is run state; use scripts/idleflow-run.sh (set, own, inc) instead.\n" % name)
    if "/.idleflow-run/" in path and name != "result.md":
        refuse(payload, "[idleflow] BLOCKED: %s is a worktree marker; only .idleflow-run/result.md may be written.\n" % name)

    for tid, t in (omap.get("tasks") or {}).items():
        wt = norm(t.get("worktree", ""))
        if not wt:
            continue
        if fold(path) == fold(wt) or fold(path).startswith(fold(wt) + "/"):
            rel = path[len(wt) + 1:] if fold(path) != fold(wt) else ""
            owns = t.get("owns") or []
            implicit = [".idleflow-run/result.md"] + list(omap.get("shared") or [])
            if glob_match(rel, implicit):
                return
            if glob_match(rel, owns):
                if older_test(rel, owns, wt, task_base(mp, tid)):
                    refuse(payload,
                        "[idleflow] BLOCKED: %s is a test from before task %s, which owns it only through a wildcard.\n"
                        "Put new tests in a file the task creates. If what this test checks must change, stop and report it "
                        "under 'blocked_on': the orchestrator adds its full path to the task's globs when the task's "
                        "acceptance calls for it. Do not work around this.\n" % (rel, tid))
                return
            refuse(payload,
                "[idleflow] BLOCKED: %s is not owned by task %s.\n"
                "Owned globs: %s\n"
                "If this file must change, stop and report it in your task report under "
                "'blocked_on' so the orchestrator can reassign ownership. Do not work around this.\n"
                % (rel, tid, json.dumps(owns))
            )

    # Not in a worktree. While tasks are building, the main checkout is off limits for code:
    # an implementer that forgot to cd would otherwise write where no reviewer looks.
    repo = norm(omap.get("repo", ""))
    if repo and (fold(path) == fold(repo) or fold(path).startswith(fold(repo) + "/")) and building(os.path.dirname(mp)):
        rel = path[len(repo) + 1:] if fold(path) != fold(repo) else ""
        if not orchestrator_file(rel):
            refuse(payload,
                "[idleflow] BLOCKED: %s is in the main checkout while tasks are building.\n"
                "Implementers edit only inside their worktree; the orchestrator edits only "
                ".idleflow/runs/**, .idleflow/lessons.md and suggestions.md, docs/**, root *.md and .gitignore during the build.\n" % rel
            )


def task_base(mp, tid):
    """The commit a task started from, as run.json beside the ownership map records it; "" when it does not."""
    try:
        run = load(os.path.join(os.path.dirname(mp), "run.json"))
        return (run["tasks"].get(tid) or {}).get("base_sha") or run.get("base_sha") or ""
    except Exception:
        return ""


def building(run_dir):
    """True while any task in run.json has status "building"."""
    try:
        run = load(os.path.join(run_dir, "run.json"))
    except Exception:
        return False
    for t in (run.get("tasks") or {}).values():
        if isinstance(t, dict) and t.get("status") == "building":
            return True
    return False


def orchestrator_file(rel):
    """Paths the orchestrator may write in the main checkout mid-build."""
    return (
        rel.startswith(".idleflow/runs/")
        or rel in (".idleflow/lessons.md", ".idleflow/suggestions.md")
        or rel.startswith("docs/") or rel == ".gitignore"
        or ("/" not in rel and rel.endswith(".md"))
    )


def cmd_detach(cwd, log, pidfile, command):
    # A new session: a caller that exits (a command substitution, a hook) must not take the server with it.
    # bash is looked up on PATH: on Windows, Popen's own search tries System32 first, where WSL's bash is,
    # not Git Bash's
    import shutil
    import subprocess
    with open(log, "w", encoding="utf-8") as out:
        proc = subprocess.Popen([shutil.which("bash") or "bash", "-c", command], cwd=cwd, stdin=subprocess.DEVNULL,
                                stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
    with open(pidfile, "w", encoding="utf-8") as f:
        f.write(str(proc.pid))


def cmd_entries(path, key):
    try:
        obj = load(path)
    except Exception:
        return
    section = obj.get(key) if isinstance(obj, dict) else None
    if not isinstance(section, dict):
        return
    for name, value in section.items():
        text = value if isinstance(value, str) else json.dumps(value, separators=(",", ":"), ensure_ascii=False)
        print("%s\t%s" % (name, text.replace("\t", " ").replace("\n", " ")))


def subject_limit(repo):
    """The longest commit subject the repo's own tooling refuses past (commitlint at level 2, gitlint
    when it checks merge commits), or None."""
    found = []
    def text(name):
        try:
            with open(os.path.join(repo, name), encoding="utf-8-sig", errors="replace") as f:
                return f.read()
        except OSError:
            return None
    def uncommented(t):
        t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
        return re.sub(r"(?m)^\s*(#|//).*$", "", t)
    names = ["commitlint.config.%s" % e for e in ("js", "cjs", "mjs", "ts", "cts", "mts")]
    names += [".commitlintrc"] + [".commitlintrc.%s" % e for e in ("json", "yaml", "yml", "js", "cjs", "mjs", "ts")]
    configs = [(n, uncommented(t)) for n, t in ((n, text(n)) for n in names) if t is not None]
    pkg = text("package.json")
    if pkg:
        try:
            obj = json.loads(pkg).get("commitlint")
        except (ValueError, AttributeError):
            obj = None
        if obj is not None:
            configs.append(("package.json", json.dumps(obj)))
    levels = {"0": 0, "1": 1, "2": 2, "Disabled": 0, "Warning": 1, "Error": 2}
    for name, t in configs:
        at = t.find("header-max-length")
        if at < 0:
            if "config-conventional" in t:
                found.append(100)  # that shared config's own header-max-length, an error
            continue
        # the rule's level, condition and length, in JS, JSON or YAML (a flow or a block list)
        tokens = re.findall(r"RuleConfigSeverity\.(\w+)|\b(always|never)\b|\b(\d+)\b", t[at:at + 200])[:3]
        flat = [a or b or c for a, b, c in tokens]
        if len(flat) == 3 and flat[0] in levels and flat[1] in ("always", "never") and flat[2].isdigit():
            if levels[flat[0]] == 2 and flat[1] == "always":
                found.append(int(flat[2]))
        else:
            sys.stderr.write("idleflow.py: could not read header-max-length in %s; merge subjects are not cut for it\n" % name)
    # gitlint passes merge commits unless told to check them
    gl = uncommented(text(".gitlint") or "")
    if re.search(r"(?m)^\s*ignore-merge-commits\s*=\s*(false|no|0)\s*$", gl):
        m = re.search(r"(?ms)^\s*\[(?:title-max-length|T1)\]\s*$(?:(?!^\s*\[).)*?^\s*line-length\s*=\s*(\d+)", gl)
        found.append(int(m.group(1)) if m else 72)  # gitlint checks 72 unless set
    return min(found) if found else None


def cmd_subject(repo, text):
    n = subject_limit(repo)
    if n is None or len(text) <= n:
        print(text)
    else:
        print(text[: n - 3] + "..." if n > 3 else text[:n])


def cmd_unowned(path, tid, repo=None, base=None):
    # The reviewers' ownership check, with the guard's matcher, so the two can never disagree.
    omap = load(path)
    task = (omap.get("tasks") or {}).get(tid)
    if task is None:
        sys.stderr.write("idleflow.py: task %s is not in %s\n" % (tid, path))
        sys.exit(1)
    print_outside(list(task.get("owns") or []), [".idleflow-run/**"] + list(omap.get("shared") or []), repo, base)


def cmd_outside(globs, repo=None, base=None, shared="[]"):
    # The plan check's matcher is the guard's, so a plan that passes is one the guard lets build.
    print_outside(json.loads(globs), json.loads(shared), repo, base)


def print_outside(owns, shared, repo, base):
    """Print the paths on stdin that neither list of globs covers and, given a repo and the commit a task
    starts from, the tests of that commit `owns` covers only through a wildcard."""
    # paths come NUL-separated (`git diff -z --name-only`), so none is quoted. git separates folders
    # with `/` on every OS; a `\` is part of a name and is kept, or `src\x.py` would pass as `src/x.py`.
    for rel in sys.stdin.buffer.read().decode("utf-8", "replace").split("\0"):
        name = rel.lower() if WIN else rel
        if not rel or glob_match(name, shared):
            continue
        outside = not glob_match(name, owns) or (repo is not None and older_test(name, owns, repo, base))
        if outside is None:
            sys.stderr.write("idleflow.py: git could not list the files of %s\n" % base)
            sys.exit(1)
        if outside:
            print(rel)


# --- attribution guard ---------------------------------------------------------------------------
# Under `co_author_claude: no` in the repo's AGENTS.md, CLAUDE.md or CLAUDE.local.md, no commit, tag, release or pull request carries a line that
# credits an assistant or links a session. CLAUDE.md is guidance a session may judge not to apply,
# so the rule is enforced here. Only trailer-shaped lines count: a line that starts with the
# trailer, so text that mentions one in a sentence is allowed.
ATTR_WRITES = re.compile(
    r"\bgit\b(?:\s+(?:-C|-c)\s+(?:\"[^\"]*\"|'[^']*'|\S+))*\s+(?:commit|merge|tag|notes)\b"
    r"|\bgh\s+(?:pr\s+(?:create|edit|comment|review|merge)|issue\s+(?:create|edit|comment)|release\s+(?:create|edit)|api)\b")
ATTR_LINES = re.compile(
    r"^[ \t]*(?:co-authored-by:[^\n]*(?:@(?:anthropic\.com|openai\.com)\b|copilot@users\.noreply\.github\.com|\[bot\]@users\.noreply\.github\.com)"
    r"|claude-session:"
    r"|(?:[^\w\s]{1,4}[ \t]*)?generated with \[?claude"
    r"|https?://claude\.ai/code/session_\S*[ \t]*$)", re.I | re.M)
ATTR_FILES = re.compile(r"(?:^|\s)(?:-F|--file|--body-file|--notes-file|--input)(?:=|\s+)(?:\"([^\"]+)\"|'([^']+)'|(\S+))")
ATTR_VALUES = re.compile(r"(?:^|\s)(?:-[a-zA-Z]*m|--message|-b|--body|--subject|-n|--notes|(?:-[fF]|--field|--raw-field)\s+[\w.\[\]]+=)(?:=|\s*)[\"']?")
# a value read from a file: gh api's `-F <field>=@<file>`, and a shell `$(cat <file>)` or `$(< <file>)`
ATTR_AT = re.compile(r"(?:^|\s)(?:-F|--field)\s+[\w.\[\]]+=@(?:\"([^\"]+)\"|'([^']+)'|(\S+))")
ATTR_CAT = re.compile(r"\$\(\s*(?:cat\s+|<\s*)(?:\"([^\"]+)\"|'([^']+)'|([^\s;&|)]+))\s*\)")
ATTR_PLACE = re.compile(r"(?:^|[;&|]\s*)cd\s+(?:\"([^\"]+)\"|'([^']+)'|([^\s;&|]+))\s*&&")
ATTR_GIT_C = re.compile(r"\bgit\s+(?:-c\s+\S+\s+)*-C\s+(?:\"([^\"]+)\"|'([^']+)'|(\S+))")


def win_path(p):
    """On Windows, a path the hook got from Git Bash (/c/x, /cygdrive/c/x, or a mount such as /tmp/x)
    as the native path Python can open; any other path, or any path elsewhere, unchanged."""
    if not WIN or not p or not p.startswith("/") or p.startswith("//"):
        return p
    m = re.match(r"^/cygdrive/([A-Za-z])(/.*)?$", p) or re.match(r"^/([A-Za-z])(/.*)?$", p)
    if m:
        return m.group(1).upper() + ":" + (m.group(2) or "/")
    import subprocess
    try:
        out = subprocess.run(["cygpath", "-m", p], capture_output=True, encoding="utf-8", errors="replace", timeout=5)
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()
    except Exception:
        pass
    return p


def repo_root(start):
    d = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(d, ".git")):
            return d
        up = os.path.dirname(d)
        if up == d:
            return None
        d = up


def attr_read(path):
    with open(path, "rb") as f:
        return f.read().decode("utf-8", "replace")


def cmd_attribution():
    payload = read_payload()
    for cmd in payload_commands(payload) if payload else []:
        attribution_check(payload, cmd)
    let_through(payload)


def attribution_check(payload, cmd):
    cwd = payload["cwd"]
    # a backslash at the end of a line continues the same command on the next; the lines as written
    # are still scanned, since quoted text keeps them apart
    raw = cmd
    cmd = re.sub(r"\\\r?\n", " ", cmd)
    cwd = win_path(cwd)
    # every command in the line that publishes text, each where it runs and with its own files
    texts = []
    for hit in ATTR_WRITES.finditer(cmd):
        # where it runs: a `cd <dir> &&` before it, then git's own -C
        where = cwd
        for m in ATTR_PLACE.finditer(cmd[:hit.start()]):
            where = os.path.join(where, win_path(os.path.expanduser(m.group(1) or m.group(2) or m.group(3))))
        c = ATTR_GIT_C.match(cmd, hit.start())
        if c:
            where = os.path.join(where, win_path(os.path.expanduser(c.group(1) or c.group(2) or c.group(3))))
        root = repo_root(where)
        if root is None:
            continue
        rules = ""
        for name in ("AGENTS.md", "CLAUDE.md", "CLAUDE.local.md"):
            try:
                rules += attr_read(os.path.join(root, name)) + "\n"
            except Exception:
                pass
        if not re.search(r"^co_author_claude:\s*no\s*$", rules, re.M):
            continue
        # the command that writes, up to the next command; each message value starts a paragraph of
        # the message, so it is checked as a line of its own
        seg = re.split(r"&&|\|\||;|\n|\|(?!\|)", cmd[hit.start():], maxsplit=1)[0]
        if not texts:
            texts = [raw, cmd, ATTR_VALUES.sub("\n", cmd)]
        names = []
        for m in ATTR_FILES.finditer(seg):
            name = m.group(1) or m.group(2) or m.group(3)
            if name == "-":
                r = re.search(r"<\s*(?:\"([^\"]+)\"|'([^']+)'|([^\s;&|]+))", seg) or \
                    re.search(r"\bcat\s+(?:\"([^\"]+)\"|'([^']+)'|([^\s;&|]+))\s*\|[^|]*$", cmd[:hit.start()])
                if not r:
                    continue
                name = r.group(1) or r.group(2) or r.group(3)
            names.append(name)
        # a file read into the message, in the command or into a variable earlier in the line
        for m in list(ATTR_AT.finditer(seg)) + list(ATTR_CAT.finditer(cmd[:hit.start()] + seg)):
            names.append(m.group(1) or m.group(2) or m.group(3))
        for name in names:
            try:
                name = win_path(name)
                texts.append(attr_read(name if os.path.isabs(name) else os.path.join(where, name)))
            except Exception:
                pass
    for t in texts:
        if ATTR_LINES.search(t):
            refuse(payload,
                "[idleflow] BLOCKED: under co_author_claude: no in this repo's rules (AGENTS.md, CLAUDE.md or CLAUDE.local.md), no commit, tag, release or pull request "
                "carries a line that credits an assistant or links a session (a co-author trailer naming "
                "one, a session trailer or link, a generated-with footer). Remove that line and run it again.\n")
    return


# --- kill guard ---------------------------------------------------------------
# A kill by name or pattern matches every process on the machine with that text, other Claude Code
# sessions' included, so only a kill of a PID the agent kept is allowed. The command is read the way
# a shell reads it: quoted text and here-document bodies are data; $(...), backticks, `bash -c`,
# `eval` and `watch` hold commands.

SHELLS = ("bash", "sh", "zsh", "dash", "ksh")
# words that start a command without being its program
KEYWORDS = ("then", "do", "else", "elif", "if", "while", "until", "!", "{", "}", "time", "coproc")
# compound commands: a statement runs on to its closing word, so a whole loop is one statement
OPENERS = ("if", "while", "until", "for", "select", "case")
CLOSERS = ("fi", "done", "esac")
HEADERS = ("for", "select", "case", "in", "esac")  # their words are a list, not a command
# wrapper -> (short options that take a value, long options that take a value, words before the command)
WRAPPERS = {
    "sudo": ("ugChpUrtTD", ("user", "group", "host", "prompt", "close-from", "role", "type"), 0),
    "doas": ("uC", (), 0), "exec": ("a", (), 0), "command": ("", (), 0), "builtin": ("", (), 0),
    "nohup": ("", (), 0), "env": ("uSCP", ("unset", "chdir", "split-string"), 0),
    "nice": ("n", ("adjustment",), 0), "ionice": ("cnp", ("class", "classdata", "pid"), 0),
    "timeout": ("sk", ("signal", "kill-after"), 1), "stdbuf": ("ioe", ("input", "output", "error"), 0),
    "setsid": ("", (), 0),
    "xargs": ("IinPLdsaE", ("replace", "max-args", "max-procs", "max-lines", "delimiter", "max-chars",
                            "arg-file", "eof"), 0),
    "chrt": ("", (), 1), "taskset": ("", (), 1), "strace": ("eoOpPsSuUXba", (), 0), "unbuffer": ("", (), 0),
    "flock": ("Ew", ("conflict-exit-code", "wait", "timeout"), 1),
    "runuser": ("ugGw", ("user", "group", "supp-group", "whitelist-environment"), 0),
    "systemd-run": ("upE", ("unit", "property", "setenv", "uid", "gid", "slice", "description"), 0),
    "npx": ("p", ("package", "call"), 0), "bunx": ("p", ("package",), 0), "busybox": ("", (), 0),
}
# programs that run the word after a -c option (or --command) as a shell script
SCRIPT_OPTION = ("su", "runuser", "script", "flock")
NAME_KILLERS = ("pkill", "killall", "killall5", "skill", "kill-port", "fkill", "fkill-cli")
PID_LISTERS = ("pgrep", "pidof", "ps", "lsof", "fuser", "ss", "netstat")
# a hook gets 10 s: refuse a command longer than MAX_INPUT, nested deeper than MAX_DEPTH, needing
# more than MAX_WORK characters lexed in all, or taking longer than MAX_SECONDS to read
MAX_INPUT, MAX_DEPTH, MAX_WORK, MAX_SECONDS = 100000, 12, 400000, 4.0
ASSIGN_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\+?=")


class _TooComplex(Exception):
    pass


def _close(s, i):
    # index just past the end of the "$(" or backtick that starts at s[i]; quotes and nesting respected
    if s[i] == "`":
        j = i + 1
        while j < len(s) and s[j] != "`":
            j += 2 if s[j] == "\\" else 1
        return min(j + 1, len(s))
    depth, j = 1, i + 2
    while j < len(s) and depth:
        c = s[j]
        if c == "\\":
            j += 2
        elif c == "'":
            k = s.find("'", j + 1)
            j = len(s) if k < 0 else k + 1
        elif c == '"':
            j += 1
            while j < len(s) and s[j] != '"':
                j += 2 if s[j] == "\\" else 1
            j += 1
        elif c == "(":
            depth += 1
            j += 1
        else:
            if c == ")":
                depth -= 1
            j += 1
    return min(j, len(s))


def _inner(s, i):
    # (the script inside the "$(" or backtick at s[i], the index past its end)
    k = _close(s, i)
    return (s[i + 2:k - 1] if s[i] == "$" else s[i + 1:k - 1]), k


def _lex(s, work):
    # The commands of one script, nothing nested parsed yet. A command is a dict: "words" (each a
    # dict with "text" and "subs", the raw $(...)/backtick scripts in it), "subs" (from redirection
    # targets), "docs" (here-document bodies, each (body, delimiter_was_quoted)) and "stmt", the
    # statement it belongs to: a pipeline, or a whole compound command such as a loop.
    work[0] += len(s)
    if work[0] > MAX_WORK or time.monotonic() > work[1]:
        raise _TooComplex()
    cmds, stmt, compound, pending = [], 0, 0, []
    st = {"cmd": {"words": [], "subs": [], "docs": [], "stmt": 0}, "word": None, "redirect": False}

    def w():
        if st["word"] is None:
            st["word"] = {"parts": [], "subs": []}
        return st["word"]

    def end_word():
        word = st["word"]
        if word is not None:
            word["text"] = "".join(word.pop("parts"))  # built from parts: += on a long word is quadratic
            if st["redirect"]:
                st["cmd"]["subs"].extend(word["subs"])  # a redirection target is not an argument
                st["redirect"] = False
            else:
                st["cmd"]["words"].append(word)
        st["word"] = None

    def end_cmd(boundary):
        nonlocal stmt, compound
        end_word()
        cmd = st["cmd"]
        if cmd["words"] or cmd["subs"] or cmd["docs"]:
            first = cmd["words"][0]["text"] if cmd["words"] else ""
            cmd["stmt"] = stmt
            cmds.append(cmd)
            compound = max(0, compound + (first in OPENERS) - (first in CLOSERS))
        if boundary and compound == 0:
            stmt += 1
        st["cmd"] = {"words": [], "subs": [], "docs": [], "stmt": stmt}

    i, n, steps = 0, len(s), 0
    while i < n:
        steps += 1
        if steps % 4096 == 0 and time.monotonic() > work[1]:
            raise _TooComplex()
        c = s[i]
        start = i + 1 if c == "$" else i
        k = 0
        if s.startswith("$((", i) or (s.startswith("((", i) and st["word"] is None and not st["cmd"]["words"]):
            k = _arith_end(s, start, work)
        if k:
            # arithmetic, which bash takes only when the "((" closes with "))"; anything else is a
            # subshell, read below. Its body is also read as a script, so a misread fails closed;
            # read on its own, a "<<" in it cannot swallow the lines after it as a here-document.
            w()["subs"].append(s[start + 2:k - 2])
            w()["parts"].append(s[i:k])
            i = k
        elif c in " \t":
            end_word()
            i += 1
        elif c == "\n":
            end_cmd(True)
            i += 1
            for delim, quoted, strip, owner in pending:
                body = []
                while i < n:
                    k = s.find("\n", i)
                    k = n if k < 0 else k
                    line, i = s[i:k], k + 1
                    if (line.lstrip("\t") if strip else line) == delim:
                        break
                    body.append(line)
                owner["docs"].append(("\n".join(body), quoted))
            pending = []
        elif c == "&" and s[i + 1:i + 2] == ">":
            end_word()
            i += 2
            st["redirect"] = True
        elif c in ";&|()":
            two = s[i:i + 2]
            end_cmd(c != "|" or two == "||")
            i += 2 if two in ("&&", "||", ";;") else 1
        elif c in "<>" and s[i + 1:i + 2] == "(":
            k = _close(s, i)  # <(...) and >(...) run a command, like $(...)
            w()["subs"].append(s[i + 2:k - 1])
            w()["parts"].append(s[i:k])
            i = k
        elif c in "<>":
            word = st["word"]
            if word is not None and "".join(word["parts"]).isdigit() and not word["subs"]:
                st["word"] = None  # a file descriptor number, as in 2>&1
            end_word()
            if s.startswith("<<", i) and not s.startswith("<<<", i):
                j = i + 2
                strip = s[j:j + 1] == "-"
                j += 1 if strip else 0
                while j < n and s[j] in " \t":
                    j += 1
                k = j
                while k < n and s[k] not in " \t\n;&|()<>":
                    k += 1
                raw = s[j:k]
                quoted = any(q in raw for q in "'\"\\")
                pending.append((raw.replace("'", "").replace('"', "").replace("\\", ""), quoted, strip, st["cmd"]))
                i = k
            else:
                while i < n and s[i] in "<>&|":
                    i += 1
                st["redirect"] = True
        elif c == "#" and st["word"] is None:
            k = s.find("\n", i)
            i = n if k < 0 else k
        elif c == "\\":
            if s[i + 1:i + 2] != "\n":
                w()["parts"].append(s[i + 1:i + 2])
            i += 2
        elif c == "'" or (c == "$" and s[i + 1:i + 2] == "'"):
            ansi = c == "$"
            j = i + 2 if ansi else i + 1
            while j < n and s[j] != "'":
                if ansi and s[j] == "\\":
                    w()["parts"].append({"n": "\n", "t": "\t"}.get(s[j + 1:j + 2], s[j + 1:j + 2]))
                    j += 2
                else:
                    w()["parts"].append(s[j])
                    j += 1
            w()
            i = j + 1
        elif c == '"' or (c == "$" and s[i + 1:i + 2] == '"'):
            j = i + 2 if c == "$" else i + 1
            while j < n and s[j] != '"':
                if s[j] == "\\":
                    w()["parts"].append(s[j + 1:j + 2])
                    j += 2
                elif s.startswith("$(", j) or s[j] == "`":
                    inner, k = _inner(s, j)
                    w()["subs"].append(inner)
                    w()["parts"].append(s[j:k])
                    j = k
                else:
                    w()["parts"].append(s[j])
                    j += 1
            w()
            i = j + 1
        elif s.startswith("$(", i) or c == "`":
            inner, k = _inner(s, i)
            w()["subs"].append(inner)
            w()["parts"].append(s[i:k])
            i = k
        else:
            w()["parts"].append(c)
            i += 1
    end_cmd(True)
    return cmds


def _arith_end(s, i, work):
    # index just past the "))" that closes the "((" at s[i], or 0 when the two do not close
    # together; what it reads counts as work, since "((((..." would read the rest once per "("
    depth, j, end = 0, i, 0
    while j < len(s):
        if s[j] == "(":
            depth += 1
        elif s[j] == ")":
            depth -= 1
            if depth == 1 and s[j + 1:j + 2] != ")":
                break
            if depth == 0:
                end = j + 1
                break
        j += 1
    work[0] += j - i
    if work[0] > MAX_WORK:
        raise _TooComplex()
    return end


def _substitutions(text):
    # the $(...) and backtick scripts in a piece of text that holds no other commands
    subs, k = [], 0
    while k < len(text):
        if text.startswith("$(", k) or text[k] == "`":
            inner, k = _inner(text, k)
            subs.append(inner)
        else:
            k += 1
    return subs


def _skip_options(words, i, short_takes, long_takes):
    # index of the first word after the options that start at words[i]
    while i < len(words):
        t = words[i]["text"]
        if t == "--":
            return i + 1
        if not t.startswith("-") or t == "-":
            return i
        i += 1
        if t.startswith("--"):
            if "=" not in t and t[2:] in long_takes:
                i += 1
        elif t[-1] in short_takes:
            i += 1  # the value of the cluster's last letter: -u root, -iu root
    return i


def _script_after_c(words):
    # index of the word after a short-option cluster holding "c" (-c, -lc, -qc) or after --command
    for k, wd in enumerate(words):
        t = wd["text"]
        if t == "--":
            return -1
        if t == "--command" or (t.startswith("-") and not t.startswith("--") and "c" in t[1:]):
            return k + 1 if k + 1 < len(words) else -1
        if not t.startswith("-"):
            return -1
    return -1


def _program(words):
    # (name, its words, whether xargs runs it, the indexes of `rest` that hold a script it runs)
    via_xargs, i = False, 0
    while i < len(words):
        t = words[i]["text"]
        if t in KEYWORDS or ASSIGN_RE.match(t):
            i += 1
            continue
        name, rest = os.path.basename(t), words[i:]
        if name in SHELLS or name in SCRIPT_OPTION:
            k = _script_after_c(rest[1:])
            if k >= 0:
                return name, rest, via_xargs, [1 + k]
            if name in SHELLS:
                return name, rest, via_xargs, []
        if name in ("eval", "watch"):
            start = _skip_options(rest, 1, "nd" if name == "watch" else "", ("interval", "differences"))
            return name, rest, via_xargs, list(range(start, len(rest)))
        if name == "command" and len(rest) > 1 and rest[1]["text"] in ("-v", "-V"):
            return name, rest, via_xargs, []  # only names a program, runs nothing
        if name == "trap":
            k = _skip_options(rest, 1, "", ())
            return name, rest, via_xargs, ([k] if k < len(rest) and rest[1]["text"] not in ("-p", "-l") else [])
        if name in ("pnpm", "yarn") and len(rest) > 1 and rest[1]["text"] == "dlx":
            i += 2
            continue
        if name not in WRAPPERS:
            return name, rest, via_xargs, []
        short_takes, long_takes, positional = WRAPPERS[name]
        via_xargs = via_xargs or name == "xargs"
        options_end = _skip_options(words, i + 1, short_takes, long_takes)
        if name == "taskset" and any(wd["text"] in ("-c", "-p", "--cpu-list", "--pid") for wd in rest[1:]):
            positional = 0 if any(wd["text"] in ("-p", "--pid") for wd in rest[1:]) else 1
        i = options_end + positional
    return "", [], via_xargs, []


def _kills_all(args):
    # PID -1 signals every process the user may signal
    signal = False
    for k, wd in enumerate(args):
        t = wd["text"]
        if t == "--":
            return any(a["text"] == "-1" for a in args[k + 1:])
        if t == "-1" and signal:
            return True
        if t.startswith("-") and t not in ("-l", "-L"):
            signal = True
    return False


LISTER, DYNAMIC_KILL = "<lists pids>", "<kills a computed pid>"
LITERAL_PID_RE = re.compile(r"^(--|-?[0-9]+|%[0-9]*|-[A-Za-z][A-Za-z0-9+-]*)$")


def _lists_pids(programs):
    return LISTER in programs


# options of ps and lsof that only shape the output, and the ones that take a value
PID_ONLY = {
    "ps": (("-f", "-F", "-l", "-w", "-ww", "-H", "--no-headers", "--no-heading", "--forest"),
           ("-p", "-q", "--pid", "--quick-pid", "-o", "-O", "--format")),
    "lsof": (("-n", "-P", "-w", "-l", "-b", "-a", "-nP", "-Pn", "-V"), ("-p",)),
}


def _looks_up_given_pids(name, args):
    # ps -p <pid> / lsof -p <pid> with nothing else that selects processes: they look at PIDs the
    # caller already has instead of finding processes. Any other option (-e, ax, -u, -C, -t, -i, a
    # ^ that excludes) may select more, so the command counts as a PID lister.
    if name not in PID_ONLY:
        return False
    flags, valued = PID_ONLY[name]
    selects, k = False, 0
    while k < len(args):
        t = args[k]["text"]
        value = None
        if t in flags:
            k += 1
            continue
        if t in valued:
            if k + 1 >= len(args):
                return False
            option, value, k = t, args[k + 1]["text"], k + 2
        else:
            option = next((v for v in valued if (v.startswith("--") and t.startswith(v + "="))
                           or (not v.startswith("--") and len(v) == 2 and t.startswith(v) and len(t) > 2)), None)
            if option is None:
                return False
            value, k = t[len(option) + (1 if option.startswith("--") else 0):], k + 1
        if option in ("-p", "-q", "--pid", "--quick-pid"):
            if "^" in value:
                return False
            selects = True
    return selects


def _is_lister(name, args):
    return name in PID_LISTERS and not _looks_up_given_pids(name, args)


def _scan(script, work, depth):
    # (refuse, what this script and everything nested in it runs: program names, plus LISTER when
    # something finds PIDs, plus DYNAMIC_KILL when a kill's PID is not written out)
    if depth > MAX_DEPTH:
        raise _TooComplex()
    seen = set()

    def nested(sub):
        refuse, progs = _scan(sub, work, depth + 1)
        if refuse:
            raise _Refuse()
        return progs

    try:
        for cmd in _lex(script, work):
            words = cmd["words"]
            name, rest, via_xargs, script_at = "", [], False, []
            if words and words[0]["text"] not in HEADERS:
                name, rest, via_xargs, script_at = _program(words)
            args = rest[1:]
            here = {name} if name else set()
            script_words = {id(rest[k]) for k in script_at}
            if script_at:
                here |= nested(" ".join(rest[k]["text"] for k in script_at))
            arg_programs = {}
            for wd in words:
                if id(wd) in script_words:
                    continue  # its substitutions are part of the script just read
                progs = set()
                for sub in wd["subs"]:
                    progs |= nested(sub)
                arg_programs[id(wd)] = progs
                here |= progs
            for sub in cmd["subs"]:
                here |= nested(sub)
            for body, quoted in cmd["docs"]:
                if name in SHELLS and not script_at:
                    here |= nested(body)  # bash <<EOF: the body is the script
                elif not quoted:
                    for sub in _substitutions(body):
                        here |= nested(sub)
            if name in NAME_KILLERS:
                return True, seen
            if name == "fuser" and any(
                    a["text"] == "--kill" or (a["text"].startswith("-") and not a["text"].startswith("--")
                                              and "k" in a["text"]) for a in args):
                return True, seen
            if name == "find":
                texts = [a["text"] for a in args]
                for k, t in enumerate(texts):
                    if t in ("-exec", "-execdir", "-ok", "-okdir"):
                        end = next((m for m in range(k + 1, len(texts)) if texts[m] in (";", "+")), len(texts))
                        part = args[k + 1:end]
                        inner, inner_rest, _, inner_at = _program(part)
                        if inner in NAME_KILLERS or inner == "kill":
                            return True, seen
                        if inner_at:
                            here |= nested(" ".join(inner_rest[m]["text"] for m in inner_at))
            if _is_lister(name, args):
                here.add(LISTER)
            if name == "kill":
                if _kills_all(args) or any(LISTER in arg_programs.get(id(a), ()) for a in args):
                    return True, seen
                if any(a["subs"] or not LITERAL_PID_RE.match(a["text"]) for a in args):
                    here.add(DYNAMIC_KILL)
            if via_xargs and ("kill" in here or DYNAMIC_KILL in here):
                return True, seen  # xargs feeds the kill PIDs from its input
            seen |= here
    except _Refuse:
        return True, seen
    return False, seen


class _Refuse(Exception):
    pass


def kill_by_pattern(command):
    # "" to allow, else the reason to refuse
    if len(command) > MAX_INPUT:
        return "complex"
    try:
        refuse, seen = _scan(command, [0, time.monotonic() + MAX_SECONDS], 0)
    except _TooComplex:
        return "complex"
    # a kill of a computed PID next to anything that finds PIDs: the PIDs may come from it, by a
    # pipe, a variable, read, mapfile or a loop, so refuse rather than follow every path
    return "pattern" if refuse or (LISTER in seen and DYNAMIC_KILL in seen) else ""


# The hook input names the subagent a tool call comes from (agent_type): the plugin's implementers,
# under any prefix a customization gives them (idleflow:implementer, idleflow-implementer-hard).
def is_implementer(payload):
    return "implementer" in str(payload.get("agent_type") or "")


# idleflow-run.sh subcommands that approve, merge or change the run's state, called by any path to it
# or through any variable, the subcommand quoted or not; the JSON helper's writes; a git merge of a
# task branch. A word that only mentions one (a commit message) is not a call, and neither is a
# project's own run.sh.
ORCHESTRATOR_RUN = re.compile(
    r"""((^|[\s/"'=;&|(`])idleflow-run\.sh|\$\{?[A-Za-z_][A-Za-z0-9_]*\}?)["']?[^\S\n]+["']?(approved|merge|own|set|inc|round|finish|wt|scope|code-map["']?\s+["']?install)["']?(?=[\s;&|()<>`]|$)"""
    r"""|idleflow\.py["']?\s+["']?(set|setmany|inc|own|finish)["']?\s""")


def orchestrator_only(cmd):
    """Whether a command is one of those above. Each step reads it once, since the hook sees every command."""
    if ORCHESTRATOR_RUN.search(cmd):
        return True
    for part in re.split(r"[;&|\n]", cmd):
        git, at = re.search(r"\bgit\b", part), part.rfind("idleflow/")
        if git and at > git.end() and re.search(r"\bmerge\b(?!-base\b)", part[git.end():at]):
            return True
    return False


def without_commit_messages(cmd):
    """The command less each single-quoted message of a plain `git commit`, which the shell never runs
    whatever it mentions. Only where the quotes are surely the shell's own: nothing before them that
    quotes, comments, expands or evals; anything else is left as it is."""
    for _ in range(20):
        start = cmd.find("'")
        end = cmd.find("'", start + 1)
        before = cmd[:max(start, 0)]
        if end < 0 or any(c in before for c in "\"#<`$\\") or "eval" in before:
            break
        words = re.split(r"[;&|\n(){}]", before)[-1]
        if words.split()[:1] != ["git"] or "commit" not in words.split() or not re.search(r"\s(-[a-z]*m|--message)[= ]?$", words):
            break
        cmd = before + "message" + cmd[end + 1:]
    return cmd


def cmd_killguard():
    payload = read_payload()
    for cmd in payload_commands(payload) if payload else []:
        kill_check(payload, cmd)
    let_through(payload)


def kill_check(payload, cmd):
    # A plugin's hooks run in every session on the machine; this one acts only inside an idleflow
    # run (the main checkout of an active run or one of its task worktrees), as the ownership
    # guard does, and leaves every other session's commands alone. The session's project folder
    # counts as well as the shell's cwd, so a cd out of the run does not turn the guard off.
    places = [payload["cwd"], os.environ.get("CLAUDE_PROJECT_DIR") or os.environ.get("GROK_WORKSPACE_ROOT") or ""]
    spaces = payload.get("workspacePaths")
    places += [p for p in (spaces if isinstance(spaces, list) else []) + [payload.get("workspaceRoot")] if isinstance(p, str)]
    if all(not p or find_map(p) is None for p in places):
        return
    if is_implementer(payload):
        plain = without_commit_messages(cmd)
    else:
        plain = ""
    # as written, and with each line the shell joins to the next (an odd run of backslashes ends it) joined
    if any(orchestrator_only(c) for c in (plain, re.sub(r"(?<!\\)((?:\\\\)*)\\\n", r"\1", plain))):
        refuse(payload, "[idleflow] BLOCKED: approving, merging and changing the run's state are the "
                         "orchestrator's; an implementer runs only exec, wait, stop and the commands its prompt names.\n")
    why = kill_by_pattern(cmd)
    if why == "complex":
        refuse(payload, "[idleflow] BLOCKED: this command is too long or too deeply nested to check for "
                         "kills by name or pattern. Split it, or write a long text with the Write tool.\n")
    if why:
        refuse(payload,
            "[idleflow] BLOCKED: this ends processes by name or pattern, which also ends other "
            "sessions' work on this machine. End only a process you started, by the PID you kept "
            "(kill <pid>, or kill -- -<pid> for its group); give a command that may hang the Bash "
            "tool's timeout instead of killing it afterwards.\n")
    return


def cmd_port_free(port):
    # Free means a server could take it now: a wildcard bind succeeds on IPv4 and, where the machine
    # has it, IPv6, with SO_REUSEADDR as Node binds (so a port in TIME_WAIT counts as free), and
    # nothing answers on localhost over either: BSD lets that bind pass over a specific listener.
    import errno
    import socket
    port = int(port)
    for family, host in ((socket.AF_INET, "0.0.0.0"), (getattr(socket, "AF_INET6", None), "::")):
        if family is None:
            continue
        try:
            s = socket.socket(family, socket.SOCK_STREAM)
        except OSError:
            continue
        try:
            if not WIN:
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind((host, port))
        except OSError as e:
            if family != socket.AF_INET and e.errno in (errno.EADDRNOTAVAIL, errno.EAFNOSUPPORT):
                continue
            sys.exit(1)
        finally:
            s.close()
    for host in ("127.0.0.1", "::1"):
        try:
            socket.create_connection((host, port), timeout=0.5).close()
        except OSError:
            continue
        sys.exit(1)
    sys.exit(0)


# --- model tiers ------------------------------------------------------------
# config/models.conf names the tiers idleflow asks for, weakest first, and how each harness turns a
# tier into a model when idleflow runs: a chain of selectors, tried in order, so a new model reaches
# idleflow through the harness's own alias or the provider's list, not through a release of
# idleflow. A project's .idleflow/models.conf changes single lines of it.

MODEL_WORD = re.compile(r"^[a-z][a-z0-9.-]*$")
# a model id starts with a letter or digit, so none can pass for an option on a command line
SELECTOR = re.compile(r"^(alias:[A-Za-z0-9][A-Za-z0-9._-]*|newest:[A-Za-z0-9*][A-Za-z0-9.*_-]*|id:[A-Za-z0-9][A-Za-z0-9._:/@-]*|inherit)$")
MODEL_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/@-]*$")
MODELS_DEFAULT = {"tiers": ["fast", "standard", "frontier", "planner"],
                  "older": {"haiku": "fast", "sonnet": "standard", "opus": "frontier", "fable": "planner"}}


def models_parse(path, into, errors, plugin=True):
    """Reads one models file into the dict into (tiers, older, provider, select, probe, recheck); a
    later file replaces what an earlier one set, line by line. A probe line runs a command, so only
    the plugin's file may hold one."""
    try:
        lines = route_text_lines(path)
    except OSError:
        errors.append("models %s: cannot read it" % path)
        return
    for n, line in enumerate(lines, 1):
        words = route_words(line)
        if not words:
            continue
        where = "models %s line %d: " % (path, n)
        head = words[0]
        if head == "tiers":
            tiers = words[1:]
            bad = [t for t in tiers if not MODEL_WORD.match(t)]
            if not tiers or bad or len(set(tiers)) != len(tiers):
                errors.append(where + "expected tiers <tier> ..., each a distinct lower-case word")
            else:
                into["tiers"] = tiers
        elif head == "older":
            if len(words) != 3 or not MODEL_WORD.match(words[1]):
                errors.append(where + "expected older <name> <tier>")
            else:
                into["older"][words[1]] = words[2]
        elif head == "provider":
            if len(words) != 3:
                errors.append(where + "expected provider <harness> <provider|->")
            else:
                into["provider"][words[1]] = words[2]
        elif head == "probe":
            if not plugin:
                errors.append(where + "probe lines belong in the plugin's models file only")
            elif len(words) < 3 or "{model}" not in words[2:]:
                errors.append(where + "expected probe <harness> <command> ... {model} ... [{prompt}]")
            else:
                into["probe"][words[1]] = words[2:]
        elif head == "cleanup":
            if not plugin:
                errors.append(where + "cleanup lines belong in the plugin's models file only")
            elif len(words) < 3 or "{model}" not in words[2:]:
                errors.append(where + "expected cleanup <harness> <command> ... {model} ...")
            else:
                into["cleanup"][words[1]] = words[2:]
        elif head == "refused":
            if not plugin:
                errors.append(where + "refused lines belong in the plugin's models file only")
            elif len(words) < 3:
                errors.append(where + "expected refused <harness> <pattern>")
            else:
                # an extended regular expression idleflow-run.sh matches the probe's output with (grep -Ei)
                into["refused"][words[1]] = " ".join(words[2:])
        elif head == "recheck":
            if len(words) != 2 or not re.match(r"^[1-9][0-9]*$", words[1]):
                errors.append(where + "expected recheck <days, a whole number above 0>")
            else:
                into["recheck"] = int(words[1])
        elif len(words) == 3 and MODEL_WORD.match(head):
            chain = words[2].split("|")
            bad = [s for s in chain if not SELECTOR.match(s)]
            if bad:
                errors.append(where + "unknown selector '%s' (alias:<name>, newest:<pattern>, inherit, id:<model>)" % bad[0])
            else:
                into["select"][(head, words[1])] = (chain, n, path)
        else:
            errors.append(where + "expected tiers, older, provider or <harness> <tier> <selector>[|<selector>...]")


def models_load(plugin, project):
    """The plugin's models file with the project's lines over it, and every error in either."""
    conf = {"tiers": None, "older": {}, "provider": {}, "select": {}, "probe": {}, "cleanup": {}, "refused": {}, "recheck": 30}
    errors = []
    models_parse(plugin, conf, errors)
    if project != "-" and os.path.isfile(project):
        models_parse(project, conf, errors, plugin=False)
    if conf["tiers"] is None:
        errors.append("models %s: no tiers line" % plugin)
        conf["tiers"] = list(MODELS_DEFAULT["tiers"])
    for name, tier in sorted(conf["older"].items()):
        if tier not in conf["tiers"]:
            errors.append("models: older name %s means tier %s, which is not a tier (%s)" % (name, tier, " ".join(conf["tiers"])))
        if name in conf["tiers"]:
            errors.append("models: %s is both a tier and an older name" % name)
    harnesses = sorted(set(h for h, _ in conf["select"]))
    for (harness, tier), (_, n, path) in sorted(conf["select"].items()):
        if tier not in conf["tiers"]:
            errors.append("models %s line %d: unknown tier '%s' (tiers: %s)" % (path, n, tier, " ".join(conf["tiers"])))
    conf["errors"] = errors
    return conf


def models_beside(map_path):
    """The models file that sits beside a routing map: config/models.conf for the plugin's,
    .idleflow/models.conf for a project's."""
    return os.path.join(os.path.dirname(map_path) or ".", "models.conf")


def tier_of(conf, name):
    """The tier a word names (a tier, or an older name of one), or None."""
    if name in conf["tiers"]:
        return name
    return conf["older"].get(name)


def version_key(model_id):
    return [(0, int(part), "") if part.isdigit() else (1, 0, part) for part in re.split(r"(\d+)", model_id) if part]


def models_newest(cache_dir, provider, pattern):
    """The newest model id the provider's cached list holds that matches the pattern (* any text):
    the latest listed date, then the highest version in the id. None when nothing matches."""
    if not provider or provider == "-" or not cache_dir:
        return None
    path = os.path.join(cache_dir, provider + ".tsv")
    try:
        lines = route_text_lines(path)
    except OSError:
        return None
    rx = re.compile("^" + ".*".join(re.escape(p) for p in pattern.split("*")) + "$")
    best = None
    for line in lines:
        parts = line.split("\t")
        if not parts[0] or not rx.match(parts[0]):
            continue
        created = parts[1] if len(parts) > 1 else ""
        key = (created, version_key(parts[0]))
        if best is None or key > best[0]:
            best = (key, parts[0])
    return best[1] if best else None


def models_availability(cache_dir, harness):
    """{model: (yes|no, date, source, reason)} this machine has learned for the harness: by probing
    it (models probe) or from a spawn it refused (models mark)."""
    found = {}
    if not cache_dir:
        return found
    try:
        lines = route_text_lines(os.path.join(cache_dir, harness + ".avail.tsv"))
    except OSError:
        return found
    for line in lines:
        parts = line.split("\t")
        if len(parts) >= 4 and parts[1] in ("yes", "no"):
            found[parts[0]] = (parts[1], parts[2], parts[3], parts[4] if len(parts) > 4 else "")
    return found


def models_fresh(record, recheck, today):
    """Whether an availability record is recent enough to trust (plans change: after recheck days
    a model is checked again)."""
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", record[1]):
        return False
    try:
        then = datetime.date.fromisoformat(record[1])
    except ValueError:
        return False
    return 0 <= (today - then).days < recheck


def models_entry(conf, harness, tier):
    """The chain a tier uses on a harness: its own line, or, for a tier the harness has no line
    for (one added later), the line of the nearest weaker tier, else the nearest stronger one."""
    order = conf["tiers"]
    if tier not in order:
        return None
    i = order.index(tier)
    for t in [order[i]] + order[i - 1::-1] * (i > 0) + order[i + 1:]:
        if (harness, t) in conf["select"]:
            return conf["select"][(harness, t)]
    return None


def models_candidates(conf, harness, tier, cache_dir, today):
    """[(model, selector, state)] for each selector of the tier's chain that names a model, in
    order; state is yes or no (checked for this account on this harness, recently), or unchecked."""
    entry = models_entry(conf, harness, tier)
    if entry is None:
        return []
    known = models_availability(cache_dir, harness)
    out = []
    for selector in entry[0]:
        kind, _, value = selector.partition(":")
        if kind in ("alias", "id"):
            model = value
        elif kind == "inherit":
            out.append(("inherit", selector, "yes"))
            continue
        else:
            model = models_newest(cache_dir, conf["provider"].get(harness), value)
            if not model:
                continue
        record = known.get(model)
        state = record[0] if record and models_fresh(record, conf["recheck"], today) else "unchecked"
        out.append((model, selector, state))
    return out


def models_resolve(conf, harness, tier, cache_dir, today=None):
    """(model, selector, state, skipped) for the tier on the harness: the first model of its chain not
    known to be unavailable to this account; skipped names the ones passed over. None when none is left."""
    today = today or datetime.date.today()
    skipped = []
    for model, selector, state in models_candidates(conf, harness, tier, cache_dir, today):
        if state == "no":
            skipped.append(model)
            continue
        return model, selector, state, skipped
    return None


def models_default_cache():
    """The cache idleflow-run.sh keeps the provider lists and availability records in."""
    base = win_path(os.environ.get("XDG_CACHE_HOME") or "") or os.path.join(os.path.expanduser("~"), ".cache")
    return os.path.join(base, "idleflow", "models")


def models_line(conf, harness, tier, found):
    """One line of models table: the tier, its model, where it came from and whether it is known to
    be available to this account."""
    chain = models_entry(conf, harness, tier)[0]
    if found is None:
        return "%s: unresolved (%s)" % (tier, "|".join(chain))
    model, selector, state, skipped = found
    text = "%s: %s from %s, %s" % (tier, model, selector, "available" if state == "yes" else "not checked")
    if skipped:
        text += ", passed over %s (not available)" % " ".join(skipped)
    if selector != chain[0]:
        text += " (fell back from %s)" % chain[0]
    return text


def models_mark(cache_dir, harness, model, answer, source, date, reason):
    """Records whether a model is available to this account on the harness, replacing an older record."""
    if not MODEL_ID.match(model) or answer not in ("yes", "no"):
        sys.stderr.write("models: mark needs a model id and yes or no\n")
        sys.exit(2)
    os.makedirs(cache_dir, exist_ok=True)
    path = os.path.join(cache_dir, harness + ".avail.tsv")
    try:
        lines = [line for line in route_text_lines(path) if line.split("\t")[0] != model]
    except OSError:
        lines = []
    reason = re.sub(r"[\t\r\n]+", " ", reason).strip()[:200]
    lines.append("\t".join([model, answer, date, source, reason]))
    tmp = "%s.%d.tmp" % (path, os.getpid())
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(sorted(lines)) + "\n")
    os.replace(tmp, path)


def models_require(plugin, project):
    conf = models_load(plugin, project)
    if conf["errors"]:
        for error in conf["errors"]:
            sys.stderr.write(error + "\n")
        sys.exit(1)
    return conf


def models_ingest(provider, source, out):
    """A provider's model list (its API's JSON) as "<id>\\t<date>" lines, the date sortable as text
    (empty when the list gives none)."""
    try:
        with open(source, "rb") as f:
            data = json.loads(f.read().decode("utf-8", "replace"))
    except (OSError, ValueError):
        sys.stderr.write("models: %s is not a model list\n" % source)
        sys.exit(1)
    items = data.get("data") if isinstance(data, dict) and provider in ("anthropic", "openai") else \
        data.get("models") if isinstance(data, dict) else None
    if not isinstance(items, list):
        sys.stderr.write("models: %s holds no list of models\n" % source)
        sys.exit(1)
    rows = []
    for item in items:
        if not isinstance(item, dict):
            continue
        model_id = item.get("id") if provider != "google" else str(item.get("name") or "").replace("models/", "", 1)
        if not isinstance(model_id, str) or not MODEL_ID.match(model_id):
            continue
        created = item.get("created_at") if provider == "anthropic" else item.get("created") if provider == "openai" else ""
        if isinstance(created, (int, float)) and not isinstance(created, bool):
            created = datetime.datetime.fromtimestamp(int(created), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        elif not isinstance(created, str):
            created = ""
        rows.append("%s\t%s\n" % (model_id, created))
    tmp = "%s.%d.tmp" % (out, os.getpid())
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(sorted(rows)))
    os.replace(tmp, out)
    print(len(rows))


def cmd_models(*args):
    usage = ("usage: models check <plugin> <project|-> | models tiers <plugin> <project|-> | "
             "models tier <plugin> <project|-> <name> | models resolve <plugin> <project|-> <harness> <tier> <cache-dir> | "
             "models table <plugin> <project|-> <harness> <cache-dir> | models provider <plugin> <project|-> <harness> | "
             "models candidates <plugin> <project|-> <harness> <tier> <cache-dir> | models probe|refused <plugin> <project|-> <harness> | "
             "models mark <cache-dir> <harness> <model> <yes|no> <source> <date> [reason] | "
             "models ingest <provider> <json> <out.tsv>\n")
    if len(args) in (7, 8) and args[0] == "mark":
        _, cache_dir, harness, model, answer, source, date = args[:7]
        models_mark(cache_dir, harness, model, answer, source, date, args[7] if len(args) == 8 else "")
        return
    if len(args) == 4 and args[0] == "ingest":
        if args[1] not in ("anthropic", "openai", "google"):
            sys.stderr.write("models: unknown provider '%s' (anthropic, openai, google)\n" % args[1])
            sys.exit(2)
        models_ingest(args[1], args[2], args[3])
        return
    if len(args) < 3:
        sys.stderr.write(usage)
        sys.exit(2)
    sub, plugin, project, rest = args[0], args[1], args[2], args[3:]
    conf = models_require(plugin, project)
    if sub == "check" and not rest:
        print("ok")
    elif sub == "tiers" and not rest:
        print(" ".join(conf["tiers"]))
    elif sub == "tier" and len(rest) == 1:
        tier = tier_of(conf, rest[0])
        if tier is None:
            sys.stderr.write("models: unknown tier '%s' (tiers: %s)\n" % (rest[0], " ".join(conf["tiers"])))
            sys.exit(2)
        print(tier)
    elif sub == "provider" and len(rest) == 1:
        print(conf["provider"].get(rest[0], "-"))
    elif sub == "resolve" and len(rest) == 3:
        harness, name, cache_dir = rest
        tier = tier_of(conf, name)
        if tier is None:
            sys.stderr.write("models: unknown tier '%s' (tiers: %s)\n" % (name, " ".join(conf["tiers"])))
            sys.exit(2)
        if not any(h == harness for h, _ in conf["select"]):
            sys.stderr.write("models: no lines for harness '%s'\n" % harness)
            sys.exit(2)
        found = models_resolve(conf, harness, tier, cache_dir)
        if found is None:
            sys.stderr.write("models: nothing resolves tier %s on %s (%s); idleflow-run.sh models refresh, or add a fallback\n"
                             % (tier, harness, "|".join(models_entry(conf, harness, tier)[0])))
            sys.exit(1)
        print("%s %s %s %s" % (found[0], tier, found[1], "available" if found[2] == "yes" else "unchecked"))
    elif sub == "table" and len(rest) == 2:
        harness, cache_dir = rest
        if not any(h == harness for h, _ in conf["select"]):
            sys.stderr.write("models: no lines for harness '%s'\n" % harness)
            sys.exit(2)
        for tier in conf["tiers"]:
            print(models_line(conf, harness, tier, models_resolve(conf, harness, tier, cache_dir)))
    elif sub == "candidates" and len(rest) == 3:
        harness, name, cache_dir = rest
        tier = tier_of(conf, name)
        if tier is None or models_entry(conf, harness, tier) is None:
            sys.stderr.write("models: no tier '%s' on harness '%s'\n" % (name, harness))
            sys.exit(2)
        for model, selector, state in models_candidates(conf, harness, tier, cache_dir, datetime.date.today()):
            print("%s %s %s" % (model, selector, state))
    elif sub == "refused" and len(rest) == 1:
        print(conf["refused"].get(rest[0], "-"))
    elif sub == "probe" and len(rest) == 1:
        print("\t".join(conf["probe"].get(rest[0], ["-"])))
    else:
        sys.stderr.write(usage)
        sys.exit(2)


# --- routing ----------------------------------------------------------------
# The routing map says which model tier and effort each kind of work runs at. A project's map
# replaces the plugin's whole; weights (relative prices) come from the plugin's map only. The tiers
# are those of the models file beside each map (route_use_models).

KINDS = ("chat", "search", "check", "mechanical", "research", "write", "build", "plan", "review")
ROUTE_MODELS = {"tiers": list(MODELS_DEFAULT["tiers"]), "older": dict(MODELS_DEFAULT["older"]),
                "provider": {}, "select": {}}
EFFORTS = ("low", "medium", "high", "xhigh", "max")
ROUTE_LINE = "<kind> <tier>/<effort> <risk tier>/<risk effort> [pinned]"
ROUTE_KIND_LINE = re.compile(r"^([ \t]*[^ \t#]+[ \t]+)([^ \t#]+)([ \t]+)([^ \t#]+)(.*)$")
EVIDENCE_LINE = re.compile(r"^- ([^ ]+) ([^ ]+) ([^ ]+) ([^ ]+) (pass|fail) spawns=")
MOVED_LINE = re.compile(r"^- ([^ ]+) moved ([^ ]+) ")


def route_text_lines(path):
    with open(path, "rb") as f:
        text = f.read().decode("utf-8", "replace")
    lines = text.split("\n")
    if lines[-1] == "":
        lines.pop()
    return [line[:-1] if line.endswith("\r") else line for line in lines]


def route_words(line):
    content = line.split("#", 1)[0].strip(" \t")
    if content == "":
        return []
    return re.split(r"[ \t]+", content)


def route_use_models(plugin_map, project_map):
    """Loads the tiers the maps are read with, from the models files beside them; returns their errors."""
    global ROUTE_MODELS
    project_models = models_beside(project_map) if project_map != "-" else "-"
    ROUTE_MODELS = models_load(models_beside(plugin_map), project_models)
    return ROUTE_MODELS["errors"]


def tiers():
    return ROUTE_MODELS["tiers"]


def route_parse_route(word):
    """(tier index, effort index), or the reason the word is not a route. An older model name
    counts as the tier it means."""
    if word.count("/") != 1:
        return "route '%s' is not <tier>/<effort>" % word
    model, effort = word.split("/")
    tier = tier_of(ROUTE_MODELS, model)
    if tier is None:
        return "unknown tier '%s' (tiers: %s)" % (model, " ".join(tiers()))
    if effort not in EFFORTS:
        return "unknown effort '%s' (efforts: %s)" % (effort, " ".join(EFFORTS))
    return (tiers().index(tier), EFFORTS.index(effort))


def route_name(route):
    return "%s/%s" % (tiers()[route[0]], EFFORTS[route[1]])


def route_line_error(words, kinds, weights, part):
    """The reason a non-blank line is wrong, or None; records a good line in kinds or weights.
    part is "plugin" (kind and weight lines), "map" (a project map: kind lines only) or "weights"."""
    if words[0] == "weight":
        if part == "map":
            return "weight lines belong in the plugin's map only"
        if len(words) != 3:
            return "expected weight <tier> <whole number above 0>"
        tier = tier_of(ROUTE_MODELS, words[1])
        if tier is None:
            return "unknown tier '%s' (tiers: %s)" % (words[1], " ".join(tiers()))
        if not re.match(r"^[1-9][0-9]*$", words[2]):
            return "weight '%s' is not a whole number above 0" % words[2]
        if tier in weights:
            return "weight for %s set twice" % tier
        weights[tier] = int(words[2])
        return None
    if part == "weights":
        return None
    if words[0] not in KINDS:
        return "unknown kind '%s' (kinds: %s)" % (words[0], " ".join(KINDS))
    if len(words) not in (3, 4):
        return "expected %s" % ROUTE_LINE
    if len(words) == 4 and words[3] != "pinned":
        return "unknown word '%s' after the routes (only pinned may follow them)" % words[3]
    if words[0] in kinds:
        return "kind %s set twice (first on line %d)" % (words[0], kinds[words[0]]["line"])
    route = route_parse_route(words[1])
    if isinstance(route, str):
        return route
    risk = route_parse_route(words[2])
    if isinstance(risk, str):
        return risk
    if risk[0] < route[0] or risk[1] < route[1]:
        return "risk route %s is below the route %s in model or effort" % (words[2], words[1])
    kinds[words[0]] = {"route": route, "risk": risk, "pinned": len(words) == 4, "line": None}
    return None


def route_parse(path, part):
    """(lines or None when unreadable, kinds, weights, errors) of one map file."""
    kinds, weights, errors = {}, {}, []
    try:
        lines = route_text_lines(path)
    except OSError:
        return None, kinds, weights, ["routing map %s: cannot read it" % path]
    for n, line in enumerate(lines, 1):
        words = route_words(line)
        if not words:
            continue
        reason = route_line_error(words, kinds, weights, part)
        if reason is not None:
            errors.append("routing map %s line %d: %s" % (path, n, reason))
        elif words[0] in kinds and kinds[words[0]]["line"] is None:
            kinds[words[0]]["line"] = n
    return lines, kinds, weights, errors


def route_load(plugin, project):
    """The map in use (the project's when it exists, else the plugin's), its weights from the
    plugin's map, and every error found in either."""
    model_errors = route_use_models(plugin, project)
    path = project if project != "-" and os.path.isfile(project) else plugin
    if path == plugin:
        lines, kinds, weights, errors = route_parse(plugin, "plugin")
        plugin_readable = lines is not None
        weight_errors = []
    else:
        lines, kinds, _, errors = route_parse(path, "map")
        plugin_lines, _, weights, weight_errors = route_parse(plugin, "weights")
        plugin_readable = plugin_lines is not None
    if lines is not None:
        # a kind whose line is wrong is reported on that line, not again as missing
        named = set(route_words(line)[0] for line in lines if route_words(line))
        for kind in KINDS:
            if kind not in named:
                errors.append("routing map %s: missing kind %s" % (path, kind))
    errors.extend(weight_errors)
    if plugin_readable:
        route_fill_weights(weights, plugin, errors)
    errors = model_errors + errors
    return {"path": path, "lines": lines, "kinds": kinds, "weights": weights, "errors": errors}


def route_fill_weights(weights, plugin, errors):
    """Gives a tier the map sets no weight for (one added later) the weight of the nearest weaker
    tier that has one, else of the nearest stronger one."""
    order = tiers()
    if not any(t in weights for t in order):
        errors.append("routing map %s: no weight for any tier (%s)" % (plugin, " ".join(order)))
        return
    for i, tier in enumerate(order):
        if tier in weights:
            continue
        near = [t for t in order[i - 1::-1] if t in weights] if i > 0 else []
        near = near or [t for t in order[i + 1:] if t in weights]
        weights[tier] = weights[near[0]]


def route_require(plugin, project):
    rmap = route_load(plugin, project)
    if rmap["errors"]:
        for error in rmap["errors"]:
            sys.stderr.write(error + "\n")
        sys.exit(1)
    return rmap


def cmd_routemap(*args):
    if len(args) == 3 and args[0] == "check":
        rmap = route_require(args[1], args[2])
        print("map: %s" % rmap["path"])
        print("ok")
        return
    if len(args) == 3 and args[0] == "tiers":
        # the tiers the map in use routes to, weakest first
        rmap = route_require(args[1], args[2])
        used = set()
        for entry in rmap["kinds"].values():
            used.update((entry["route"][0], entry["risk"][0]))
        print(" ".join(tiers()[i] for i in sorted(used)))
        return
    if len(args) != 5 or args[0] != "get":
        sys.stderr.write("usage: routemap check <plugin-map> <project-map|-> | "
                         "routemap get <plugin-map> <project-map|-> <kind> <low|high>\n")
        sys.exit(2)
    _, plugin, project, kind, risk = args
    if kind not in KINDS:
        sys.stderr.write("routing: unknown kind '%s' (kinds: %s)\n" % (kind, " ".join(KINDS)))
        sys.exit(2)
    if risk not in ("low", "high"):
        sys.stderr.write("routing: risk must be low or high, not '%s'\n" % risk)
        sys.exit(2)
    entry = route_require(plugin, project)["kinds"][kind]
    route = entry["risk"] if risk == "high" else entry["route"]
    print("%s %s%s" % (tiers()[route[0]], EFFORTS[route[1]], " pinned" if entry["pinned"] else ""))


def route_tier(spawn):
    """Index of the tier a recorded spawn ran at: its tier, or the tier its model's older name
    means (a spawn recorded before tiers, or a model id holding a family name); None when unknown."""
    tier = spawn.get("tier") if isinstance(spawn.get("tier"), str) else None
    if tier in tiers():
        return tiers().index(tier)
    model = spawn.get("model")
    if not isinstance(model, str):
        return None
    name = model.lower()
    if tier_of(ROUTE_MODELS, name) is not None:
        return tiers().index(tier_of(ROUTE_MODELS, name))
    for older, meant in sorted(ROUTE_MODELS["older"].items()):
        if older in name and meant in tiers():
            return tiers().index(meant)
    return None


def route_known_tokens(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return None


def route_spawn_order(key):
    if re.match(r"^[0-9]+$", key):
        return (0, int(key), "")
    return (1, 0, key)


def route_spawns_by_kind(run_path, plain_kinds=None):
    """{kind: {count, tokens, unknown, failed, reasons, spawns}} for the spawns a run.json records,
    each kind's spawns in spawn order. Given the map's kinds, only spawns that ran at their kind's
    plain route count: a high-risk spawn or one pinned to another model says nothing about it."""
    try:
        run = load(run_path)
    except (OSError, ValueError):
        sys.stderr.write("routing: cannot read %s as JSON\n" % run_path)
        sys.exit(1)
    spawns = run.get("spawns") if isinstance(run, dict) else None
    if spawns is None:
        return {}
    if not isinstance(spawns, dict):
        sys.stderr.write("routing: spawns in %s is not an object\n" % run_path)
        sys.exit(1)
    by_kind = {}
    for key in sorted(spawns, key=route_spawn_order):
        spawn = spawns[key]
        kind = spawn.get("kind") if isinstance(spawn, dict) else None
        if kind not in KINDS:
            sys.stderr.write("routing: spawn %s in %s has no known kind\n" % (key, run_path))
            sys.exit(1)
        if plain_kinds is not None and (
                spawn.get("risk") == "high"
                or route_tier(spawn) != plain_kinds[kind]["route"][0]
                or spawn.get("effort") != EFFORTS[plain_kinds[kind]["route"][1]]):
            continue
        group = by_kind.setdefault(kind, {"count": 0, "tokens": 0, "unknown": 0, "failed": False,
                                          "reasons": [], "spawns": []})
        group["count"] += 1
        tokens = route_known_tokens(spawn.get("tokens"))
        if tokens is None:
            group["unknown"] += 1
        else:
            group["tokens"] += tokens
        if spawn.get("outcome") == "fail":
            group["failed"] = True
            reason = spawn.get("reason")
            if isinstance(reason, str):
                reason = re.sub(r"[\r\n]+", " ", reason).strip(" \t")
                if reason:
                    group["reasons"].append(reason)
        tier = route_tier(spawn)
        name = tiers()[tier] if tier is not None else (spawn.get("model") if isinstance(spawn.get("model"), str) else "unknown")
        effort = spawn.get("effort") if isinstance(spawn.get("effort"), str) else "unknown"
        group["spawns"].append((name, effort, tokens, tier))
    return by_kind


def route_raise(route):
    model, effort = route
    if effort < EFFORTS.index("high"):
        return (model, effort + 1)
    if model < len(tiers()) - 1:
        return (model + 1, effort)
    if effort < len(EFFORTS) - 1:
        return (model, effort + 1)
    return None


def route_lower(route):
    model, effort = route
    if effort > 0:
        return (model, effort - 1)
    if model > 0:
        return (model - 1, effort)
    return None


def route_rewrite(line, route, risk):
    """The kind line with its two routes replaced; the columns after them kept where the new
    route fits in the old one's room."""
    m = ROUTE_KIND_LINE.match(line)
    new_route, new_risk = route_name(route), route_name(risk)
    gap = m.group(3)
    if "\t" not in gap:
        gap = " " * max(1, len(m.group(2)) + len(gap) - len(new_route))
    return m.group(1) + new_route + gap + new_risk + m.group(5)


ROUTE_LOG_HEAD = ("# Routing log\n\n"
                  "Each run adds one evidence line per kind of work it routed, and a moved line records "
                  "a change to .idleflow/routing.conf made from that kind's lines since its last move.\n\n")


def route_append(path, text):
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(text)


def route_windows(log):
    """{kind: [(run id, "pass"|"fail"), ...]} of evidence lines after each kind's last move."""
    windows = {}
    for line in route_text_lines(log):
        moved = MOVED_LINE.match(line)
        if moved:
            windows[moved.group(2)] = []
            continue
        evidence = EVIDENCE_LINE.match(line)
        if evidence:
            windows.setdefault(evidence.group(3), []).append((evidence.group(2), evidence.group(5)))
    return windows


def route_whole_number(name, value):
    if not re.match(r"^[1-9][0-9]*$", value):
        sys.stderr.write("routing: %s must be a whole number above 0, not '%s'\n" % (name, value))
        sys.exit(2)
    return int(value)


def cmd_routelearn(plugin, project, log, run_path, run_id, date, raise_after, lower_after):
    raise_after = route_whole_number("raise_after", raise_after)
    lower_after = route_whole_number("lower_after", lower_after)
    # both files are committed, so a clone may hold either as a link to a file outside the repo
    for path in (project, log):
        if os.path.islink(path) or (os.path.exists(path) and not os.path.isfile(path)):
            sys.stderr.write("routing: %s is not a regular file; nothing was written\n" % path)
            sys.exit(1)
    rmap = route_require(plugin, project)
    by_kind = route_spawns_by_kind(run_path, rmap["kinds"])
    if not by_kind:
        return
    evidence = []
    for kind in KINDS:
        if kind not in by_kind:
            continue
        group = by_kind[kind]
        tokens = "unknown" if group["unknown"] else str(group["tokens"])
        line = "- %s %s %s %s %s spawns=%d tokens=%s" % (
            date, run_id, kind, route_name(rmap["kinds"][kind]["route"]),
            "fail" if group["failed"] else "pass", group["count"], tokens)
        if group["reasons"]:
            line += " — " + "; ".join(group["reasons"])
        evidence.append(line + "\n")
    if not os.path.isfile(log):
        route_append(log, ROUTE_LOG_HEAD)
    else:
        with open(log, "rb") as f:
            old = f.read()
        if old and not old.endswith(b"\n"):
            route_append(log, "\n")
    route_append(log, "".join(evidence))

    windows = route_windows(log)
    moves = []
    for kind in KINDS:
        entry = rmap["kinds"][kind]
        if entry["pinned"]:
            continue
        window = windows.get(kind, [])
        fails = [run for run, outcome in window if outcome == "fail"]
        # the passes since the last move or the last fail, whichever is later
        passes = []
        for run, outcome in window:
            if outcome == "fail":
                passes = []
            else:
                passes.append(run)
        if len(fails) >= raise_after:
            to = route_raise(entry["route"])
            why = "%d of %d runs failed (%s)" % (len(fails), len(window), ", ".join(fails))
        elif len(passes) >= lower_after:
            to = route_lower(entry["route"])
            why = "%d passes in a row (%s)" % (len(passes), ", ".join(passes))
        else:
            continue
        if to is None:
            continue
        risk = (max(entry["risk"][0], to[0]), max(entry["risk"][1], to[1]))
        moves.append((kind, to, risk, "moved %s %s -> %s: %s" % (
            kind, route_name(entry["route"]), route_name(to), why)))
    if not moves:
        return

    if rmap["path"] == plugin:
        # the first move: the project's copy of the plugin's map, without the weights only it sets
        lines = [line for line in rmap["lines"] if route_words(line)[:1] != ["weight"]]
        while lines and lines[-1].strip(" \t") == "":
            lines.pop()
    else:
        lines = list(rmap["lines"])
    for kind, to, risk, _ in moves:
        for i, line in enumerate(lines):
            if route_words(line)[:1] == [kind]:
                lines[i] = route_rewrite(line, to, risk)
                break
    folder = os.path.dirname(project)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(project, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    route_append(log, "".join("- %s %s\n" % (date, text) for _, _, _, text in moves))
    for _, _, _, text in moves:
        print(text)


def cmd_routereport(plugin, project, run_path, harness="claude"):
    rmap = route_require(plugin, project)
    by_kind = route_spawns_by_kind(run_path)
    if not by_kind:
        print("no routed spawns")
        return
    # measured against the strongest tier there is, so the number does not shift with the map
    strongest = tiers()[-1]
    top_weight = rmap["weights"][strongest]
    units, baseline, counted = 0, 0, 0
    for kind in KINDS:
        if kind not in by_kind:
            continue
        group = by_kind[kind]
        routes = []
        for model, effort, tokens, tier in group["spawns"]:
            name = "%s/%s" % (model, effort)
            if name not in routes:
                routes.append(name)
            if tokens is None or tier is None:
                continue
            counted += 1
            units += tokens * rmap["weights"][tiers()[tier]]
            baseline += tokens * top_weight
        if group["unknown"] == group["count"]:
            tokens = "tokens unknown"
        elif group["unknown"]:
            tokens = "%d tokens, %d spawn%s without a count" % (
                group["tokens"], group["unknown"], "" if group["unknown"] == 1 else "s")
        else:
            tokens = "%d tokens" % group["tokens"]
        print("%s: %d spawn%s at %s — %s" % (
            kind, group["count"], "" if group["count"] == 1 else "s", ", ".join(routes), tokens))
    if counted == 0:
        print("saved: unknown (no token counts)")
        return
    if harness != "claude":
        # the weights are Claude Code's prices: on another harness a tier's model and price differ
        print("saved: unknown on %s (the weights are Claude Code prices)" % harness)
        return
    print("cost: %d units against %d at %s" % (units, baseline, strongest))
    if baseline == 0:
        print("saved: 0%")
        return
    # rounded half up in whole numbers: Python's round() rounds half to even
    print("saved: %d%%" % ((200 * (baseline - units) + baseline) // (2 * baseline)))


def cmd_routeweights(plugin, project="-"):
    """"<tier> <weight> <Claude Code model>" per tier, weakest first, for the mod that routes the
    human's own messages, which runs in Claude Code only. The tiers are those of the models files
    beside the plugin's map and the project's (which need not exist)."""
    errors = route_use_models(plugin, project)
    lines, _, weights, more = route_parse(plugin, "weights")
    errors = errors + more
    if lines is not None:
        route_fill_weights(weights, plugin, errors)
    if errors:
        for error in errors:
            sys.stderr.write(error + "\n")
        sys.exit(1)
    for tier in tiers():
        found = models_resolve(ROUTE_MODELS, "claude", tier, models_default_cache())
        print("%s %d %s" % (tier, weights[tier], found[0] if found else "-"))


# --- route hint (UserPromptSubmit hook) -------------------------------------
# Reads the human's prompt, guesses its kind and risk with the word lists below, and prints that
# kind's route as one JSON line for the mod that switches the session. Any error or unmet condition
# ends silently: the hook must never block or break a prompt.
# Prompt text is lower-cased and every character other than a-z and 0-9 becomes a space, so the
# phrases are written that way ("people s data"); a phrase matches whole words only.

HINT_CHAT = ("hi", "hello", "hey", "thanks", "thank you", "thx", "cheers", "good morning",
             "good evening", "how are you", "status", "what s the status", "how is it going",
             "how s it going", "are you done", "is it done", "where are we", "progress")
HINT_CHAT_MAX_WORDS = 8
HINT_RISK_ONLY_KIND = "build"  # a risk word with no kind word still reads as work
HINT_KINDS = (
    ("search", ("find", "where is", "where are", "where do", "locate", "search", "grep", "look for",
                "which file", "which files", "list all", "show me where")),
    ("check", ("check", "verify", "validate", "confirm", "lint", "typecheck", "run the tests",
               "run tests", "does it work", "do the tests pass", "is it passing", "still pass")),
    ("mechanical", ("rename", "reformat", "format", "bump", "typo", "typos", "move", "sort",
                    "indent", "regenerate", "replace all", "find and replace", "update the version")),
    ("research", ("research", "compare", "investigate", "evaluate", "alternatives", "which library",
                  "best way", "pros and cons", "look into", "explore", "survey", "benchmark", "why does",
                  "why is")),
    ("write", ("write up", "document", "documentation", "docs", "readme", "changelog",
               "release notes", "explain", "summary", "summarise", "summarize", "draft", "blog",
               "email", "announcement", "description")),
    ("build", ("implement", "build", "add", "create", "fix", "bug", "feature", "refactor", "function",
               "endpoint", "component", "support", "integrate", "handle", "write a", "make it")),
    ("plan", ("plan", "design", "architecture", "architect", "approach", "strategy", "roadmap", "spec",
              "break down", "how should we", "how should i", "trade off", "tradeoff", "tradeoffs",
              "decide")),
    ("review", ("review", "audit", "critique", "look over", "feedback on", "code review",
                "pull request", "diff", "sanity check")),
)
HINT_RISKS = (
    ("money", ("payment", "payments", "billing", "invoice", "invoices", "refund", "refunds",
               "pricing", "price", "prices", "stripe", "paypal", "subscription", "subscriptions",
               "checkout", "payout", "payouts", "money", "wallet", "bank", "transaction",
               "transactions", "tax", "ledger", "credit card", "charge the", "charges")),
    ("security", ("security", "auth", "authentication", "authorization", "login", "password",
                  "passwords", "secret", "secrets", "api key", "api keys", "access token",
                  "refresh token", "credentials", "encryption", "encrypt", "decrypt", "permission",
                  "permissions", "oauth", "jwt", "csrf", "xss", "sql injection", "vulnerability",
                  "cve", "2fa", "mfa", "sso", "tls", "ssl", "certificate")),
    ("data loss", ("drop table", "drop", "delete", "deleting", "destroy", "drop database", "drop column", "truncate", "migration", "migrations",
                   "migrate", "wipe", "purge", "backup", "backups", "restore", "data loss",
                   "delete data", "delete the database", "delete records", "delete rows",
                   "delete users", "production data", "prod data", "rm rf")),
    ("other people's data", ("personal data", "pii", "gdpr", "ccpa", "hipaa", "user data",
                             "customer data", "customers data", "people s data", "privacy",
                             "email addresses", "phone numbers", "medical", "health records",
                             "patient", "patients")),
    ("irreversible", ("irreversible", "production", "prod", "cannot be undone", "can t be undone", "permanent",
                      "permanently", "force push", "reset hard", "deploy", "deploy to production",
                      "go live", "publish", "send emails", "send email", "notify users",
                      "mass email", "revoke", "rotate keys")),
)
def hint_text(prompt):
    """The prompt lower-cased, with every run of characters other than a-z and 0-9 one space,
    and a space at each end, so " <phrase> " finds whole words."""
    out = []
    for ch in prompt.lower():
        out.append(ch if ("a" <= ch <= "z" or "0" <= ch <= "9") else " ")
    return " " + re.sub(r" +", " ", "".join(out)).strip(" ") + " "


def hint_hits(text, phrases):
    count = 0
    for phrase in phrases:
        if " " + phrase + " " in text:
            count += 1
    return count


def hint_classify(prompt):
    """(kind, risk class or None), or None when nothing in the prompt says what kind it is
    and nothing in it carries a risk."""
    text = hint_text(prompt)
    risk = None
    for name, phrases in HINT_RISKS:
        if hint_hits(text, phrases):
            risk = name
            break
    best, best_hits = None, 0
    for kind, phrases in HINT_KINDS:
        hits = hint_hits(text, phrases)
        if hits > best_hits:
            best, best_hits = kind, hits
    words = len(text.strip(" ").split(" ")) if text.strip(" ") else 0
    if best is None and words <= HINT_CHAT_MAX_WORDS and hint_hits(text, HINT_CHAT):
        best = "chat"
    if best is None and risk is not None:
        best = HINT_RISK_ONLY_KIND
    if best is None:
        return None
    return best, risk


def hint_conf(path):
    """KEY=VALUE pairs of an idleflow.conf, read as text and never run."""
    values = {}
    for line in route_text_lines(path):
        line = line.strip(" \t")
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip(" \t")
        if key.startswith("export "):
            key = key[len("export "):].strip(" \t")
        value = value.strip(" \t")
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        else:
            value = value.split(" #", 1)[0].strip(" \t")
        values[key] = value
    return values


def hint_route(payload, plugin_root):
    """The route for this prompt as an ordered dict of fields; an empty dict when routing is on
    but the prompt fits no kind (the mod then keeps the last route); None when routing is off."""
    prompt = payload.get("prompt")
    if not isinstance(prompt, str):
        return None
    cwd = payload.get("cwd") or os.getcwd()
    if not isinstance(cwd, str):
        return None
    root = repo_root(win_path(cwd))
    if root is None:
        return None
    conf = os.path.join(root, ".idleflow", "idleflow.conf")
    if not os.path.isfile(conf) or hint_conf(conf).get("ROUTING") != "on":
        return None
    rmap = route_load(os.path.join(plugin_root, "config", "routing.conf"),
                      os.path.join(root, ".idleflow", "routing.conf"))
    if rmap["errors"]:
        return None
    if prompt.lstrip(" \t\r\n").startswith("/"):
        return {}
    found = hint_classify(prompt)
    if found is None:
        return {}
    kind, risk = found
    entry = rmap["kinds"][kind]
    route = entry["risk"] if risk else entry["route"]
    return {"kind": kind, "risk": "high" if risk else "low", "class": risk or "",
            "tier": tiers()[route[0]], "model": hint_model(route[0]), "effort": EFFORTS[route[1]],
            "pinned": entry["pinned"]}


def hint_model(tier_index):
    """The Claude Code model a tier resolves to (the mod runs in Claude Code only)."""
    found = models_resolve(ROUTE_MODELS, "claude", tiers()[tier_index], models_default_cache())
    return found[0] if found else tiers()[tier_index]


def cmd_routehint(plugin_root):
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
        if not isinstance(payload, dict):
            sys.exit(0)
        route = hint_route(payload, plugin_root)
        if route is None:
            sys.exit(0)
        print(json.dumps(route, ensure_ascii=False, separators=(",", ":")))
    except Exception:
        sys.exit(0)


# --- prompt cleanup (the prompt-submit hook, PROMPT_CLEANUP=on) --------------------------------
# The fast tier restates a message the human typed as a clear prompt, which goes to the main model
# beside the human's own words, labelled as a restatement. Any failure, skip or unmet condition ends
# silently with nothing added: the hook never blocks or changes a message.

CLEANUP_ENV = "IDLEFLOW_CLEANUP_CHILD"  # set in the model call it starts, whose own hook then does nothing
CLEANUP_MIN_WORDS = 4
# the harnesses whose prompt-submit hook can add context; Grok Build drops what an allowing hook prints,
# and Antigravity's own hooks have no such event (idleflow-run.sh doctor names them)
CLEANUP_HARNESSES = ("claude", "codex")
CLEANUP_SECONDS = 20  # below the hook's own timeout in hooks/hooks.json; the selftest sets a shorter one
CLEANUP_FULL_KINDS = ("build", "mechanical", "research", "write", "plan", "review", "check")
# the shape of a full prompt, in the way the main model's provider advises prompting it
CLEANUP_SHAPES = {
    "anthropic": "XML tags <goal>, <context>, <constraints> and <done_when>, one per part",
    "openai": "Markdown headings # Goal, # Context, # Constraints and # Done when, one per part",
    "google": "the labels Goal:, Context:, Constraints: and Done when:, one per part",
}
CLEANUP_PLAIN = "the labels Goal:, Context:, Constraints: and Done when:, one per part"
CLEANUP_ASK = """You restate one message a human typed to a coding agent, for that agent to read beside the message itself. Never answer the message or carry it out.

Reply in English whatever language the message is in. Correct typos and finish half sentences only where the meaning is certain.

If the message is clear as written, reply with the single word CLEAR and nothing else.

Otherwise the first line of your reply is the intent itself in one plain sentence, with no label, tag or markup. %s

Add nothing the message does not say or plainly imply: no files, causes, steps or limits of your own.

<message>
%s
</message>"""
CLEANUP_LIGHT = "Write nothing after that line."
CLEANUP_FULL = ("After that line, write the request as a prompt in %s: what is wanted, why, what the message "
                "says about where or how, any limits it sets, and how to tell it is done. Leave out a part "
                "the message gives nothing for.")
CLEANUP_NOTE = ("The message as the human typed it is the real request. If this restatement disagrees with it "
                "or seems wrong, ignore the restatement.")


def cleanup_harness(plugin_root):
    """The harness idleflow runs in, as idleflow-run.sh finds it."""
    name = os.environ.get("IDLEFLOW_HARNESS", "")
    if not name:
        try:
            with open(os.path.join(plugin_root, "config", "harness"), encoding="utf-8") as f:
                name = f.readline().strip()
        except OSError:
            name = ""
    return name or "claude"


def cleanup_skip(payload):
    """Why this message gets no cleanup, or None: not a message a person typed, or nothing to clean."""
    if os.environ.get(CLEANUP_ENV):
        return "the cleanup's own model call"
    # a headless run (claude -p from a script, CI or idleflow's own probe) fires the hook too; the
    # terminal, the editors' extensions and the desktop app are typed in
    if os.environ.get("CLAUDE_CODE_ENTRYPOINT", "").startswith("sdk"):
        return "not an interactive session"
    if payload.get("agent_id") or payload.get("agent_type"):
        return "a subagent"
    prompt = payload.get("prompt")
    if not isinstance(prompt, str):
        return "no prompt"
    text = prompt.strip()
    # text another program sends (a harness's notices, a message from another session) is one tag whole
    if re.match(r"<([A-Za-z][\w.:-]*)\b[^>]*>.*</\1>$", text, re.S):
        return "sent by a program"
    if text.startswith("/"):
        return "a command"
    if len(text.split()) < CLEANUP_MIN_WORDS:
        return "a short reply"
    return None


def cleanup_command(plugin_root, root, harness, tier, session_model=None):
    """The argv that runs the tier's model once, or None. A tier that inherits runs at the session's
    model when the payload names it (Codex's does), else at the harness's default."""
    conf = models_load(os.path.join(plugin_root, "config", "models.conf"),
                       os.path.join(root, ".idleflow", "models.conf"))
    if conf["errors"] or tier_of(conf, tier) is None:
        return None
    found = models_resolve(conf, harness, tier_of(conf, tier), models_default_cache())
    line = conf["cleanup"].get(harness)
    if not found or not line:
        return None
    model = found[0] if found[0] != "inherit" else session_model
    if isinstance(model, str) and model:
        return [model if w == "{model}" else w for w in line]
    # the session's model: the harness's own default, so the model and the flag naming it are left out
    at = line.index("{model}") if "{model}" in line else len(line)
    return line[:max(at - 1, 0)] + line[at + 1:] if at < len(line) else list(line)


def cleanup_run(argv, ask):
    """The fast model's reply, stripped; '' on any failure or timeout. The message goes on stdin, never
    in the command line, where other users' process lists and Windows' cmd.exe would see it."""
    import shutil
    import subprocess
    import tempfile
    # the command is looked up in absolute PATH folders only, never the current one: the hook runs in the
    # project's folder, and on Windows a bare lookup tries that folder first (npm's .cmd shims are found)
    here = os.path.realpath(os.getcwd())
    found = None
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        if not os.path.isabs(folder) or os.path.realpath(folder) == here:
            continue
        hit = shutil.which(argv[0], path=folder)
        if hit and os.path.isabs(hit) and os.path.realpath(os.path.dirname(hit)) != here:
            found = hit
            break
    if not found:
        return ""
    argv = [found] + argv[1:]
    env = dict(os.environ, **{CLEANUP_ENV: "1"})
    seconds = int(os.environ.get("IDLEFLOW_TEST_CLEANUP_SECONDS") or CLEANUP_SECONDS)
    # its own process group, so a timeout ends a launcher's child too (npm's shims start one)
    group = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    try:
        # outside the repo: the call needs the message alone, not the project's instructions
        with tempfile.TemporaryDirectory() as away:
            settings = os.path.join(away, "settings.json")
            with open(settings, "w", encoding="utf-8") as f:
                f.write('{"disableAllHooks":true}\n')
            argv = [settings if w == "{settings}" else w for w in argv]
            child = subprocess.Popen(argv, cwd=away, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, **group)
            try:
                out, _ = child.communicate(ask.encode("utf-8"), timeout=seconds)
            except subprocess.TimeoutExpired:
                if os.name == "nt":
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(child.pid)],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    os.killpg(child.pid, 9)
                child.wait()
                return ""
    except Exception:
        return ""
    if child.returncode != 0:
        return ""
    return out.decode("utf-8", "replace").strip()


def cleanup_result(payload, plugin_root, run=cleanup_run):
    """(line for the human, context for the model): ('', '') when nothing is added."""
    if cleanup_skip(payload):
        return "", ""
    cwd = payload.get("cwd") or os.getcwd()
    root = repo_root(win_path(cwd)) if isinstance(cwd, str) else None
    conf_path = os.path.join(root, ".idleflow", "idleflow.conf") if root else ""
    if not root or not os.path.isfile(conf_path):
        return "", ""
    values = hint_conf(conf_path)
    if values.get("PROMPT_CLEANUP") != "on":
        return "", ""
    harness = cleanup_harness(plugin_root)
    if harness not in CLEANUP_HARNESSES:
        return "", ""
    argv = cleanup_command(plugin_root, root, harness, values.get("MODEL_PROMPT_CLEANUP") or "fast", payload.get("model"))
    if argv is None:
        return "", ""
    prompt = payload["prompt"].strip()
    found = hint_classify(prompt)
    full = found is not None and found[0] in CLEANUP_FULL_KINDS and not prompt.endswith("?")
    provider = models_load(os.path.join(plugin_root, "config", "models.conf"), "-")["provider"].get(harness)
    how = CLEANUP_FULL % CLEANUP_SHAPES.get(provider, CLEANUP_PLAIN) if full else CLEANUP_LIGHT
    # the message cannot close the tag it is quoted in
    reply = run(argv, CLEANUP_ASK % (how, prompt.replace("</message>", "</ message>")))
    if not reply:
        return "", ""
    if reply.strip(" .").upper() == "CLEAR":
        return "cleanup: already clear", ""
    lines = [l for l in reply.split("\n") if l.strip()]
    if not full:
        lines = lines[:1]
    shown = "cleanup: " + lines[0].strip()
    if len(lines) > 1:
        shown += " (full prompt: %d lines)" % (len(lines) - 1)
    context = ('<cleaned_restatement source="fast model, not the human">\n%s\n</cleaned_restatement>\n%s'
               % ("\n".join(lines), CLEANUP_NOTE))
    return shown, context


def cleanup_output(harness, shown, context):
    """The hook's output in the harness's own shape: a line the human sees, and context the model reads."""
    out = {}
    if shown:
        out["systemMessage"] = shown
    if context:
        out["hookSpecificOutput"] = {"hookEventName": "UserPromptSubmit", "additionalContext": context}
    return out


def cmd_cleanuphook(plugin_root):
    try:
        payload = read_payload()
        shown, context = cleanup_result(payload, plugin_root)
        if context or shown:
            print(json.dumps(cleanup_output(cleanup_harness(plugin_root), shown, context), ensure_ascii=False))
    except Exception:
        pass
    sys.exit(0)


# --- context use ------------------------------------------------------------------------------
# The context hook (UserPromptSubmit and Stop) measures how full the session's context window is
# from its own transcript: the latest assistant turn's input, cache-read and cache-written tokens,
# against the window of the model the session runs. One line per firing goes to
# <repo>/.idleflow/context/<session id>.log; from the warn share up it tells the session to hand off.

def ctx_glob(pattern, text):
    # only * is special, so a pattern can name a [1m] suffix as it is written
    rx = "^" + ".*".join(re.escape(p) for p in pattern.lower().split("*")) + "$"
    return re.match(rx, text.lower()) is not None


def ctx_conf(paths):
    """warn share and window lines: a later file's warn replaces, its window lines go first."""
    warn, windows = 70, []
    for path in paths:
        try:
            lines = attr_read(path).splitlines()
        except Exception:
            continue
        mine = []
        for line in lines:
            f = line.split()
            if not f or f[0].startswith("#"):
                continue
            if f[0] == "warn" and len(f) == 2 and f[1].isdigit():
                warn = int(f[1])
            elif f[0] == "window" and len(f) == 3 and f[2].isdigit():
                mine.append((f[1], int(f[2])))
        windows = mine + windows
    return warn, windows


def ctx_pinned(project):
    """the model the session's settings pin, project settings before the user's."""
    user = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    for p in (os.path.join(project, ".claude", "settings.local.json"), os.path.join(project, ".claude", "settings.json"),
              os.path.join(win_path(user), "settings.json")):
        try:
            m = load(p).get("model")
        except Exception:
            continue
        if isinstance(m, str) and m:
            return m
    return ""


def ctx_last_turn(transcript):
    """(tokens, model) of the latest assistant turn the model answered, read from the file's end; None
    when there is none, or when the conversation was compacted after it (its size no longer holds).
    A turn Claude Code wrote itself (model <synthetic>, an error or an interrupt) carries no usage."""
    try:
        with open(transcript, "rb") as f:
            f.seek(0, 2)
            size = f.tell()
            f.seek(max(0, size - 4 * 1024 * 1024))
            data = f.read().decode("utf-8", "replace")
    except Exception:
        return None
    for line in reversed(data.splitlines()):
        if '"compact_boundary"' in line:
            try:
                if json.loads(line).get("subtype") == "compact_boundary":
                    return None
            except Exception:
                pass
        if '"assistant"' not in line or '"usage"' not in line:
            continue
        try:
            row = json.loads(line)
        except Exception:
            continue
        msg = row.get("message") if isinstance(row, dict) and row.get("type") == "assistant" else None
        use = msg.get("usage") if isinstance(msg, dict) else None
        if not isinstance(use, dict) or str(msg.get("model") or "") == "<synthetic>":
            continue
        n = 0
        for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"):
            v = use.get(k)
            n += v if isinstance(v, int) else 0
        if n <= 0:
            continue
        return n, str(msg.get("model") or "")
    return None


# --- token use of a run -------------------------------------------------------------------------
# Claude Code keeps every turn's token use in the session's transcript, and each agent's in a
# transcript of its own beside it. run.json's `spans` say which sessions worked on the run and when,
# as [session, start, end or null]: `new` and `resume` open one, finishing or parking the run closes
# it. A turn counts when it falls in a span of its session, so what a session did while the run was
# stopped does not; anything else it did meanwhile does. The classes are billed differently.
USAGE = ("input", "cache_write_5m", "cache_write_1h", "cache_read", "output")


def usage_counts(use):
    def n(box, key):
        return box[key] if isinstance(box, dict) and isinstance(box.get(key), int) else 0
    written, hour = n(use, "cache_creation_input_tokens"), n(use.get("cache_creation"), "ephemeral_1h_input_tokens")
    return [n(use, "input_tokens"), max(0, written - hour), hour, n(use, "cache_read_input_tokens"), n(use, "output_tokens")]


def usage_turns(path, spans):
    """{message id: (model, [tokens per class])}; a turn is written several times as it streams in, so
    its largest counts stand."""
    turns = {}
    with open(path, "rb") as f:
        for line in f:
            if b'"usage"' not in line or b'"assistant"' not in line:
                continue
            try:
                row = json.loads(line.decode("utf-8", "replace"))
            except ValueError:
                continue
            msg = row.get("message") if isinstance(row, dict) and row.get("type") == "assistant" else None
            use = msg.get("usage") if isinstance(msg, dict) else None
            if not isinstance(use, dict) or msg.get("model") == "<synthetic>":
                continue
            stamp = str(row.get("timestamp") or "")[:19]
            if not any(start <= stamp <= end for start, end in spans):
                continue
            mid = msg.get("id") or line
            had = turns.get(mid, ("", [0] * len(USAGE)))[1]
            turns[mid] = (str(msg.get("model") or "unknown"), [max(a, b) for a, b in zip(had, usage_counts(use))])
    return turns


def usage_files(home, sid):
    """(kind, path) of a session's transcript, then its agents', those that start as a copy of another last."""
    import glob
    for main in glob.glob(os.path.join(glob.escape(home), "projects", "*", sid + ".jsonl")):
        yield "orchestrator", main
        agents = []
        for path in glob.glob(os.path.join(glob.escape(main[:-6]), "subagents", "**", "agent-*.jsonl"), recursive=True):
            try:
                meta = load(path[:-6] + ".meta.json")
            except Exception:
                meta = {}
            kind = re.sub(r"^idleflow:", "", str(meta.get("agentType") or "unknown")) if isinstance(meta, dict) else "unknown"
            agents.append((kind == "fork" or bool(isinstance(meta, dict) and meta.get("isFork")), kind, path))
        for _, kind, path in sorted(agents):
            yield kind, path


def usage_rows(spans):
    home = win_path(os.environ.get("CLAUDE_CONFIG_DIR") or "") or os.path.join(os.path.expanduser("~"), ".claude")
    by_session = {}
    for sid, start, end in spans:
        if re.match(r"^[A-Za-z0-9-]+$", sid):
            by_session.setdefault(sid, []).append((start[:19], (end or "9")[:19]))
    groups, seen = {}, set()
    files = [(kind, path, by_session[sid]) for sid in sorted(by_session) for kind, path in usage_files(home, sid)]
    # the sessions' own transcripts first: an agent's may hold copies of their turns
    for kind, path, when in sorted(files, key=lambda f: f[0] != "orchestrator"):
        try:
            turns = usage_turns(path, when)
        except OSError:
            continue
        counted = set()
        for mid, (model, counts) in turns.items():
            if mid in seen:
                continue
            seen.add(mid)
            group = groups.setdefault((kind, model), [0] * (len(USAGE) + 1))
            group[0] += model not in counted
            counted.add(model)
            group[1:] = [a + b for a, b in zip(group[1:], counts)]
    return [dict([("agent", k), ("model", m), ("agents", g[0])] + list(zip(USAGE, g[1:]))) for (k, m), g in sorted(groups.items())]


def cmd_usage(path, mode=""):
    """open: a span of this session starts; close: the run's spans end and its tokens are kept; park: the
    same, for a run this session did not work on. Without a mode: the tokens as a table."""
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID") or ""
    if mode:
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        with locked(path):
            run = load(path)
            spans = [s for s in run.get("spans") or [] if isinstance(s, list) and len(s) == 3]
            last = max([s[1] for s in spans if not s[2]] or [s[1] for s in spans] or [str(run.get("started") or now)])
            if mode == "close" and sid and sid not in [s[0] for s in spans if not s[2]]:
                spans.append([sid, last, None])
            spans = [[s[0], s[1], s[2] or now] for s in spans]
            if mode == "open":
                spans.append([sid, now, None])
            run["spans"] = spans
            rows = usage_rows(spans) if mode != "open" else []
            if rows:
                run["usage"] = rows
            save(path, run)
        return
    run = load(path)
    rows = run.get("usage") if run.get("finished") else None
    if not isinstance(rows, list):
        rows = usage_rows([s for s in run.get("spans") or [] if isinstance(s, list) and len(s) == 3])
    rows = rows or run.get("usage")  # kept when the run was parked, its transcripts gone since
    if not rows:
        print("usage: no token counts found for this run")
        return
    shape = "%-20s %-24s %6s" + " %14s" * len(USAGE)
    print(shape % (("agent", "model", "agents") + USAGE))
    for row in rows:
        print(shape % ((row["agent"], row["model"], row["agents"]) + tuple(row[n] for n in USAGE)))
    print(shape % (("total", "", "") + tuple(sum(row[n] for row in rows) for n in USAGE)))


def cmd_contexthook(plugin_conf):
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
        if not isinstance(payload, dict):
            sys.exit(0)
        project = os.environ.get("CLAUDE_PROJECT_DIR") or repo_root(win_path(payload.get("cwd") or os.getcwd()))
        if not project:
            sys.exit(0)
        project = win_path(project)
        # only where idleflow is set up; the hook is registered nowhere else
        if not os.path.isdir(os.path.join(project, ".idleflow")):
            sys.exit(0)
        tp = payload.get("transcript_path")
        turn = ctx_last_turn(win_path(tp)) if isinstance(tp, str) and tp else None
        if turn is None:
            sys.exit(0)
        used, model = turn
        warn, windows = ctx_conf([plugin_conf, os.path.join(project, ".idleflow", "context.conf")])
        window = 0
        env = os.environ.get("CLAUDE_CONTEXT_WINDOW", "")
        if env.isdigit() and int(env) > 0:
            window = int(env)
        else:
            # the settings' pin first, so a long-context form is seen, but only when it names the model
            # the session runs: a /model or --model choice since then wins
            pin = ctx_pinned(project)
            base = re.sub(r"\[[^\]]*\]$", "", pin).strip().lower()
            if base == pin.strip().lower() or not base or (model and base not in model.lower()):
                pin = ""
            for cand in [m for m in (pin, model) if m]:
                hit = next((n for p, n in windows if ctx_glob(p, cand)), 0)
                if hit:
                    window = hit
                    break
        if window <= 0:
            sys.exit(0)
        pct = used * 100 // window
        event = str(payload.get("hook_event_name") or "?")
        sid = re.sub(r"[^A-Za-z0-9_.-]", "_", str(payload.get("session_id") or "unknown"))
        logdir = os.path.join(project, ".idleflow", "context")
        os.makedirs(logdir, exist_ok=True)
        # the folder keeps itself out of git in every clone, the ones that never ran install too
        ign = os.path.join(logdir, ".gitignore")
        if not os.path.exists(ign):
            with open(ign, "w", encoding="utf-8", newline="\n") as f:
                f.write("*\n")
        stamp = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        with open(os.path.join(logdir, sid + ".log"), "a", encoding="utf-8", newline="\n") as f:
            f.write("%s %s %d%% (%d tokens, window %d, %s)\n" % (stamp, event, pct, used, window, model or "unknown-model"))
        # a week after its last line, a session's log goes
        old = time.time() - 7 * 86400
        for name in os.listdir(logdir):
            p = os.path.join(logdir, name)
            try:
                if name.endswith(".log") and os.path.getmtime(p) < old:
                    os.remove(p)
            except Exception:
                pass
        if pct < warn:
            sys.exit(0)
        msg = ("Context at %d%% (%d of %d tokens). Finish the step you are on, then hand off: "
               "/idleflow:rollover waits for what is running, writes the handoff and restarts the "
               "session fresh." % (pct, used, window))
        out = {"systemMessage": msg}
        if event == "UserPromptSubmit":
            out["hookSpecificOutput"] = {"hookEventName": "UserPromptSubmit", "additionalContext": msg}
        print(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    except SystemExit:
        raise
    except Exception:
        sys.exit(0)


def cmd_settingshook(path, action, command):
    """add (exit 0, prints added|present), remove (prints removed|absent) or has (exit 0 or 1) the
    command as a hook on UserPromptSubmit and Stop in a Claude Code settings file."""
    try:
        obj = load(path) if os.path.exists(path) and os.path.getsize(path) > 0 else {}
    except Exception:
        sys.stderr.write("settings: %s is not valid JSON\n" % path)
        sys.exit(2)
    if not isinstance(obj, dict):
        sys.stderr.write("settings: %s is not a JSON object\n" % path)
        sys.exit(2)
    hooks = obj.get("hooks") if isinstance(obj.get("hooks"), dict) else {}

    def holds(group):
        return isinstance(group, dict) and any(isinstance(h, dict) and h.get("command") == command
                                               for h in (group.get("hooks") or []))
    events = ("UserPromptSubmit", "Stop")
    present = [e for e in events if any(holds(g) for g in (hooks.get(e) or []) if isinstance(hooks.get(e), list))]
    if action == "has":
        sys.exit(0 if len(present) == len(events) else 1)
    if action == "add":
        if len(present) == len(events):
            print("present")
            return
        for e in events:
            if e in present:
                continue
            groups = hooks.get(e) if isinstance(hooks.get(e), list) else []
            groups.append({"hooks": [{"type": "command", "command": command, "timeout": 10}]})
            hooks[e] = groups
        obj["hooks"] = hooks
        print("added")
    elif action == "remove":
        if not present:
            print("absent")
            return
        # only this command goes: other hooks in the same group stay, and a group or an event is
        # dropped only when nothing is left in it
        for e in events:
            groups = []
            for g in (hooks.get(e) or []):
                if holds(g):
                    g = dict(g)
                    g["hooks"] = [h for h in g.get("hooks") or [] if not (isinstance(h, dict) and h.get("command") == command)]
                    if not g["hooks"]:
                        continue
                groups.append(g)
            if groups:
                hooks[e] = groups
            else:
                hooks.pop(e, None)
        if hooks:
            obj["hooks"] = hooks
        else:
            obj.pop("hooks", None)
        print("removed")
    else:
        sys.stderr.write("settings: unknown action %r\n" % action)
        sys.exit(2)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    save(path, obj)


CONV_KEY = re.compile(r"^([a-z][a-z0-9_]*):(?: |$)")


def conv_norm(line):
    return " ".join(line.split())


def conv_hash(line):
    import hashlib
    return hashlib.sha1(conv_norm(line).encode("utf-8")).hexdigest()[:12]


def cmd_conventionslines(path):
    """Hashes of a file's lines, for templates/conventions-past-lines.txt."""
    seen = set()
    for line in open(path, encoding="utf-8").read().splitlines():
        if conv_norm(line) and conv_hash(line) not in seen:
            seen.add(conv_hash(line))
            print(conv_hash(line))


LESSON_LINE = re.compile(r"^- \[[^\]]*\] ")
LESSON_SEEN = re.compile(r"\s*\(seen ([0-9]+)x\)\s*$")
LESSONS_INDEX = ("<!-- lessons index -->", "<!-- lessons index end -->")
# a line the index writes: its summary, a scope or one of its lessons; never a lesson line
INDEX_LINE = re.compile(r"^(\d+ lessons?\. .*|No lessons yet\.|- (?!\[).*|  - .*)$")


def lessons_marks(lines):
    """The index markers outside fenced blocks: (start, end) line indexes of the first start marker
    with an end marker after it, or None, and the indexes a write removes: every other marker line,
    and the index lines between a further pair. Any other line there, a lesson above all, stays."""
    fence, marks = False, []
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith("```") or s.startswith("~~~"):
            fence = not fence
        elif not fence and s in LESSONS_INDEX:
            marks.append((i, s))
    block, stray, k = None, [], 0
    while k < len(marks):
        i, s = marks[k]
        if s == LESSONS_INDEX[0] and k + 1 < len(marks) and marks[k + 1][1] == LESSONS_INDEX[1]:
            j = marks[k + 1][0]
            if block is None:
                block = (i, j)
            else:
                stray += [i, j] + [x for x in range(i + 1, j) if INDEX_LINE.match(lines[x].strip("\r"))]
            k += 2
        else:
            stray.append(i)
            k += 1
    return block, stray


def lessons_parse(lines):
    """(line number, scope items, text, seen) for each lesson line, as idleflow-run.sh's lookup reads them:
    outside fenced blocks, the scope up to the first `) `. No index line is a lesson line."""
    out, fence = [], False
    for n, line in enumerate(lines, 1):
        s = line.strip()
        if s.startswith("```") or s.startswith("~~~"):
            fence = not fence
            continue
        if fence or not LESSON_LINE.match(line):
            continue
        rest = LESSON_LINE.sub("", line, count=1)
        scope, text, e = "", rest, rest.find(") ")
        if rest.startswith("(") and e > 0:
            scope, text = rest[1:e], rest[e + 2:]
        m = LESSON_SEEN.search(text)
        seen = int(m.group(1)) if m else 1
        text = LESSON_SEEN.sub("", text).strip()
        items = [i.strip() for i in scope.split(",") if i.strip()]
        out.append((n, items, text, seen))
    return out


def lessons_index(lessons):
    """The index block: each scope with its lessons, the most seen scope and lesson first."""
    groups = {}
    for n, items, text, seen in lessons:
        for it in items or [""]:
            groups.setdefault(it, []).append((seen, n, text))
    def short(text):
        words = text.split()
        t = " ".join(words[:14]) + (" …" if len(words) > 14 else "")
        return t + ("`" if t.count("`") % 2 else "")
    body = ["%d lesson%s. Each scope, the most seen first, with its lessons." % (len(lessons), "" if len(lessons) == 1 else "s")
            if lessons else "No lessons yet."]
    order = sorted(groups, key=lambda k: (-sum(s for s, _, _ in groups[k]), k == "", k.lower()))
    for k in order:
        rows = sorted(groups[k], key=lambda r: (-r[0], r[1]))
        name = "every change" if k == "" else ("`%s`" % k if re.search(r"[/*?.]", k) else k)
        body.append("- %s: %d lesson%s, seen %dx" % (name, len(rows), "" if len(rows) == 1 else "s",
                                                    sum(r[0] for r in rows)))
        body += ["  - %s%s" % (short(t), " (seen %dx)" % s if s > 1 else "") for s, _, t in rows]
    return [LESSONS_INDEX[0]] + body + [LESSONS_INDEX[1]]


def cmd_lessonsindex(path, mode="check"):
    """check: exit 1 when the lessons file's index is missing while it has lessons, out of step with
    them, or left in pieces by a merge. write: rewrite it, or put it above the lessons when the file
    has none. Lines outside the index are written back as they were read. Exit 2: unreadable."""
    try:
        raw = open(path, "rb").read().decode("utf-8")
    except (OSError, UnicodeDecodeError) as e:
        sys.stderr.write("lessonsindex: %s: %s\n" % (path, e))
        sys.exit(2)
    lines = raw.split("\n")
    last = lines.pop() if lines and lines[-1] == "" else None
    cr = "\r" if raw.count("\r\n") * 2 > raw.count("\n") else ""
    text = [l[:-1] if l.endswith("\r") else l for l in lines]
    block, stray = lessons_marks(text)
    lessons = lessons_parse(text)
    new_block = [l + cr for l in lessons_index(lessons)]
    keep = [i for i in range(len(lines)) if i not in set(stray)]
    if block:
        # a line inside the index that the index did not write, a lesson a merge put there above
        # all, is kept, below the new index
        inside = [lines[i] for i in keep if block[0] < i < block[1]
                  and text[i].strip() and not INDEX_LINE.match(text[i].strip())]
        new = ([lines[i] for i in keep if i < block[0]] + new_block + inside
               + [lines[i] for i in keep if i > block[1]])
    else:
        if mode == "check" and not lessons and not stray:
            return
        rest = [i for i in keep]
        at = next((k for k, i in enumerate(rest) if text[i].strip() == "<!-- lessons start -->"), None)
        if at is None:
            at = next((k for k, i in enumerate(rest) if lessons and i == lessons[0][0] - 1), len(rest))
        new = [lines[i] for i in rest[:at]] + new_block + [cr] + [lines[i] for i in rest[at:]]
    if new == lines:
        return
    if mode != "write":
        sys.exit(1)
    with open(path, "wb") as f:
        f.write(("\n".join(new) + ("\n" if last is not None or not new else "")).encode("utf-8"))


def cmd_conventionsslim(template, past_lines, current, write="-"):
    """Rebuild a repo's conventions file from the current template.

    Every setting keeps its value; a setting the old file lacks stays absent, so a missing line
    keeps meaning the default. Every line that no past template version had (the human's own text,
    the tooling and stack decision lists, settings the template does not carry) is kept, at the end
    of the section it stood in. Template text the old file still has goes, because the template's
    explanations now live in procedures/conventions-guide.md. Prints the new file, or writes it
    with "write"; the summary goes to stderr.
    """
    tmpl = open(template, encoding="utf-8").read().splitlines()
    known = {h.strip() for h in open(past_lines, encoding="utf-8") if h.strip()}
    known |= {conv_hash(l) for l in tmpl}
    old = open(current, encoding="utf-8").read().lstrip("\ufeff").replace("\r\n", "\n").splitlines()
    tmpl_keys = {m.group(1) for m in (CONV_KEY.match(l) for l in tmpl) if m}
    values, kinds = {}, []
    for line in old:
        m = CONV_KEY.match(line)
        if m and m.group(1) in tmpl_keys:
            if m.group(1) in values:
                kinds.append("own")  # a second line for a setting stays as written; readers use the first
            else:
                values[m.group(1)] = line
                kinds.append("key")
        elif line.startswith("## ") or not conv_norm(line):
            kinds.append("skip")
        elif conv_hash(line) in known:
            kinds.append("known")
        else:
            kinds.append("own")
    # a line with no letter or digit (a table's rule row, a divider) beside the repo's own lines is theirs
    for i, kind in enumerate(kinds):
        if kind == "known" and not re.search(r"[^\W_]", old[i]) and any(
                0 <= j < len(old) and kinds[j] == "own" for j in (i - 1, i + 1)):
            kinds[i] = "own"
    kept, order = {}, []
    heading, last = "", -2
    for i, line in enumerate(old):
        if line.startswith("## "):
            heading = conv_norm(line)
        if kinds[i] != "own":
            continue
        if heading not in kept:
            kept[heading] = []
            order.append(heading)
        elif last != i - 1:
            kept[heading].append("")
        kept[heading].append(line)
        last = i
    own = sum(1 for sec in order for l in kept[sec] if l)
    out, section = [], ""

    def flush(sec):
        if kept.get(sec):
            while out and out[-1] == "":
                out.pop()
            out.extend([""] + kept.pop(sec) + [""])

    for line in tmpl:
        if line.startswith("## "):
            flush(section)
            section = conv_norm(line)
        m = CONV_KEY.match(line)
        if m:
            if m.group(1) in values:
                out.append(values[m.group(1)])
            continue
        out.append(line)
    flush(section)
    for sec in order:
        if kept.get(sec):
            while out and out[-1] == "":
                out.pop()
            out.extend(["", sec or "## Kept from the earlier file", ""] + kept.pop(sec))
    while out and out[-1] == "":
        out.pop()
    text = "\n".join(out) + "\n"
    # a blank line left by a dropped key line would stack on the next one
    text = re.sub(r"\n{3,}", "\n\n", text)
    words_old = len(" ".join(old).split())
    words_new = len(text.split())
    sys.stderr.write("conventions: %d words, %d after the slim; %d lines of the repo's own kept\n" % (words_old, words_new, own))
    if write == "write":
        with open(current, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


def main(argv):
    # -I (isolated mode) ignores PYTHONUTF8, so on Windows stdout/stderr would be cp1252
    # and a BLOCKED message with a non-ASCII filename would come out garbled. Lines end in \n
    # there too: Windows' \r\n would reach bash, which strips only a value's last one.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace", newline="\n")
        except Exception:
            pass
    if not argv:
        sys.stderr.write(__doc__)
        sys.exit(1)
    cmd, args = argv[0], argv[1:]
    table = {
        "get": cmd_get, "getmany": cmd_getmany, "runid": cmd_runid, "set": cmd_set, "setmany": cmd_setmany, "inc": cmd_inc, "finish": cmd_finish,
        "own": cmd_own, "gate": cmd_gate, "guard": cmd_guard, "killguard": cmd_killguard, "attribution": cmd_attribution, "detach": cmd_detach, "entries": cmd_entries,
        "subject": cmd_subject, "unowned": cmd_unowned, "outside": cmd_outside, "port-free": cmd_port_free,
        "routemap": cmd_routemap, "routelearn": cmd_routelearn, "routereport": cmd_routereport,
        "routeweights": cmd_routeweights, "routehint": cmd_routehint, "cleanuphook": cmd_cleanuphook,
        "contexthook": cmd_contexthook, "settingshook": cmd_settingshook,
        "models": cmd_models,
        "conventionsslim": cmd_conventionsslim, "conventionslines": cmd_conventionslines,
        "lessonsindex": cmd_lessonsindex, "usage": cmd_usage,
    }
    if cmd not in table:
        sys.stderr.write("idleflow.py: unknown subcommand %r\n" % cmd)
        sys.exit(1)
    table[cmd](*args)


if __name__ == "__main__":
    main(sys.argv[1:])
