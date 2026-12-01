#!/usr/bin/env node
// idleflow helper (Node). scripts/idleflow.py is the same program in Python.
//
// Both are kept identical in behaviour; rt.sh runs whichever runtime exists.
// If you change a subcommand here, change it in idleflow.py too and run
// scripts/selftest.sh with IDLEFLOW_RUNTIME=python and =node.
//
// Subcommands:
//   get    <file> <dotted.key>              print the value (strings raw, else JSON)
//   set    <file> <dotted.key> <json>       set a value, creating parents
//   inc    <file> <dotted.key> [n]          add n (default 1) to a number
//   finish <file> <status> <log.jsonl>      stamp status+finished, append to log
//   own    <file> <task-id> <worktree> <globs-json>
//   gate   <limit> <slack> <numstat-all-file> <numstat-code-file> [uncommitted-paths-file]
//   guard                                   hook: payload on stdin; exit 2 blocks
//   killguard                               hook on Bash: payload on stdin; exit 2 blocks a kill by name or pattern
//   attribution                             hook on Bash: payload on stdin; exit 2 blocks an assistant credit under co_author_claude: no
//   detach <cwd> <log> <pidfile> <command>  runs the command in its own session, output to log; writes its pid
//   entries <file> <key>                    one "name<TAB>value" line per entry of the object at that top-level key
//   clip   <n> <text>                       the text cut to at most n characters (not bytes), "..." marking a cut
//   unowned <file> <task-id>                NUL-separated paths on stdin; prints those the task may not change
//   outside <globs-json>                    NUL-separated paths on stdin; prints those no glob covers
//   port-free <port>                        exit 0 when nothing on this machine listens on the TCP port, else 1
//   routemap check <plugin-map> <project-map|->              validate the routing map in use; prints map: <path>, ok
//   routemap get <plugin-map> <project-map|-> <kind> <low|high>  prints "<model> <effort>[ pinned]"
//   routelearn <plugin-map> <project-map> <log> <run.json> <run-id> <date> <raise-after> <lower-after>
//                                           append the run's evidence to the routing log, move routes, print moves
//   routereport <plugin-map> <project-map|-> <run.json>     per-kind spawns, routes, tokens; cost and saved %
//   routeweights <plugin-map>               "<model> <weight>" per model, weakest first
//   routehint <plugin-root>                 hook on UserPromptSubmit: prompt on stdin; prints its route as JSON
//   contexthook <plugin-conf>               hook on UserPromptSubmit and Stop: logs the session's context use, warns from the warn share
//   settingshook <settings.json> add|remove|has <command>  the command as a UserPromptSubmit and Stop hook in that file
"use strict";
const fs = require("fs");
const path = require("path");

const WIN = process.platform === "win32";

function load(p) {
  return JSON.parse(fs.readFileSync(p, "utf8"));
}
// Written beside the file and renamed over it, so a reader in another run never sees it half written.
function save(p, obj) {
  const tmp = `${p}.${process.pid}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(obj, null, 1) + "\n");
  fs.renameSync(tmp, p);
}
function isObj(v) {
  return v !== null && typeof v === "object" && !Array.isArray(v);
}
function walk(obj, key, create) {
  let cur = obj;
  const parts = key.split(".");
  for (const k of parts.slice(0, -1)) {
    if (!isObj(cur[k])) {
      if (!create) return [null, null];
      cur[k] = {};
    }
    cur = cur[k];
  }
  return [cur, parts[parts.length - 1]];
}

function cmdGet(p, key) {
  const [cur, last] = walk(load(p), key, false);
  if (cur === null || !(last in cur)) process.exit(1);
  const v = cur[last];
  console.log(typeof v === "string" ? v : JSON.stringify(v));
}
function cmdSet(p, key, val) {
  const obj = load(p);
  const [cur, last] = walk(obj, key, true);
  cur[last] = JSON.parse(val);
  save(p, obj);
}
// Counters may have been written as strings by hand: accept 3, "3", "2.5";
// reject lists, objects, "abc", "Infinity" (identical rules in idleflow.py).
function bad(v) {
  process.stderr.write(`idleflow: not a number: ${JSON.stringify(v)}\n`);
  process.exit(1);
}
function toNumber(v) {
  if (v === undefined || v === null || v === "") return 0;
  if (typeof v === "boolean" || (typeof v !== "number" && typeof v !== "string")) bad(v);
  // plain decimal only: no hex, no underscores, no "Infinity"; same regex in idleflow.py
  if (typeof v === "string" && !/^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$/.test(v.trim())) bad(v);
  const n = Number(v);
  if (!Number.isFinite(n)) bad(v);
  return n;
}
function cmdInc(p, key, n = "1") {
  const obj = load(p);
  const [cur, last] = walk(obj, key, true);
  cur[last] = toNumber(cur[last]) + toNumber(n);
  save(p, obj);
  console.log(String(cur[last]));
}
function cmdFinish(p, status, log) {
  const r = load(p);
  r.status = status;
  r.finished = new Date().toISOString().replace(/\.\d{3}Z$/, "Z");
  save(p, r);
  fs.appendFileSync(log, JSON.stringify(r) + "\n");
}
function cmdOwn(p, tid, wt, globs) {
  const o = load(p);
  if (!isObj(o.tasks)) o.tasks = {};
  o.tasks[tid] = { worktree: wt, owns: JSON.parse(globs) };
  save(p, o);
}

// --- gate -------------------------------------------------------------------

// `git diff -z --numstat`: "added<TAB>deleted<TAB>path<NUL>", or, for a rename, an empty path
// followed by "old<NUL>new<NUL>". NUL-separated paths are never quoted, so any name arrives as is.
function parseNumstat(text) {
  const toks = text.split("\0");
  const rows = [];
  for (let i = 0; i < toks.length; ) {
    const t = toks[i++];
    const tab1 = t.indexOf("\t");
    const tab2 = tab1 < 0 ? -1 : t.indexOf("\t", tab1 + 1);
    if (tab2 < 0) continue;
    let p = t.slice(tab2 + 1);
    if (p === "" && i + 1 < toks.length) { p = toks[i + 1]; i += 2; }
    const a = t.slice(0, tab1) === "-" ? 0 : parseInt(t.slice(0, tab1), 10); // binary files
    const d = t.slice(tab1 + 1, tab2) === "-" ? 0 : parseInt(t.slice(tab1 + 1, tab2), 10);
    rows.push([p, a, d]);
  }
  return rows;
}
function cmdGate(limit, slack, allFile, codeFile, uncommittedFile) {
  limit = parseInt(limit, 10);
  slack = parseInt(slack, 10);
  const allRows = parseNumstat(fs.readFileSync(allFile, "utf8"));
  const codeRows = parseNumstat(fs.readFileSync(codeFile, "utf8"));
  const added = codeRows.reduce((s, r) => s + r[1], 0);
  const deleted = codeRows.reduce((s, r) => s + r[2], 0);
  const total = added + deleted;
  const excludedTotal = allRows.reduce((s, r) => s + r[1] + r[2], 0) - total;
  const verdict = total <= limit ? "ok" : total <= limit + slack ? "audit" : "split";
  const top = codeRows
    .map((r) => [r[0], r[1] + r[2]])
    .sort((x, y) => y[1] - x[1])
    .slice(0, 8);
  const uncommitted = uncommittedFile
    ? fs.readFileSync(uncommittedFile, "utf8").split("\0").filter((r) => r.length > 3).map((r) => r.slice(3)) // "XY path<NUL>"
    : [];
  console.log(
    JSON.stringify({
      added, deleted, total, files: codeRows.length,
      limit, slack, verdict,
      excluded_total: excludedTotal, top,
      uncommitted: uncommitted.length, uncommitted_paths: uncommitted.slice(0, 8),
    })
  );
}

// --- guard ------------------------------------------------------------------

// Absolute, forward-slash path. On Windows also maps MSYS/Cygwin forms
// (/d/x, /cygdrive/d/x) to D:/x and lower-cases for comparison.
// Absolute, forward-slash path with symlinks resolved, so a path through a link (macOS /var
// is /private/var) compares equal to the one git reports. A file about to be created does
// not exist yet, so the nearest existing parent is resolved and the rest kept as given.
function realPath(p) {
  const tail = [];
  let cur = p;
  for (;;) {
    try {
      // .native expands Windows 8.3 short names (RUNNER~1), as Python's realpath does, so one folder
      // reached by its short and its long name is the same folder
      return path.join(fs.realpathSync.native(cur), ...tail);
    } catch {
      const parent = path.dirname(cur);
      if (parent === cur) return p;
      tail.unshift(path.basename(cur));
      cur = parent;
    }
  }
}
function norm(p) {
  if (!p) return "";
  if (WIN) {
    const m = /^\/cygdrive\/([A-Za-z])(\/.*)?$/.exec(p) || /^\/([A-Za-z])(\/.*)?$/.exec(p);
    if (m) p = m[1].toUpperCase() + ":" + (m[2] || "/");
  }
  p = realPath(path.resolve(p)).replace(/\\/g, "/");
  return WIN ? p.toLowerCase() : p;
}
function isFile(p) {
  try {
    return fs.statSync(p).isFile();
  } catch {
    return false;
  }
}
function findMap(start) {
  let d = norm(start);
  for (;;) {
    let cand = path.join(d, ".idleflow", "runs", "active", "ownership.json");
    if (isFile(cand)) return cand;
    const marker = path.join(d, ".idleflow-run", "repo");
    if (isFile(marker)) {
      try {
        cand = path.join(norm(fs.readFileSync(marker, "utf8").trim()), ".idleflow", "runs", "active", "ownership.json");
        if (isFile(cand)) return cand;
      } catch {}
    }
    const parent = path.dirname(d);
    if (parent === d) return null;
    d = parent;
  }
}
// Ownership globs: '*' and '?' are the only wildcards and both cross '/'. Everything else is
// literal, brackets included: routes such as src/pages/[slug].astro are named with them.
// Same in idleflow.py.
function globToRegex(g) {
  let re = "";
  for (const c of g) {
    if (c === "*") re += ".*";
    else if (c === "?") re += ".";
    else re += c.replace(/[.*+?^${}()|[\]\\\/]/g, "\\$&");
  }
  return new RegExp("^" + re + "$", "s");
}
function globMatch(rel, globs) {
  for (let g of globs) {
    g = g.replace(/\\/g, "/");
    if (WIN) g = g.toLowerCase();
    if (globToRegex(g).test(rel)) return true;
    if (g.endsWith("/**")) {
      const base = g.slice(0, -3);
      if (rel === base || rel.startsWith(base + "/")) return true;
    }
  }
  return false;
}
function cmdGuard() {
  let payload;
  try {
    payload = JSON.parse(fs.readFileSync(0, "utf8"));
  } catch {
    process.exit(0);
  }
  const ti = payload.tool_input || {};
  const raw = ti.file_path || ti.notebook_path || "";
  if (!raw) process.exit(0);
  const p = norm(raw);
  const cwd = payload.cwd || process.cwd();

  const mp = findMap(path.dirname(p)) || findMap(cwd);
  if (mp === null) process.exit(0);
  let omap;
  try {
    omap = load(mp);
  } catch {
    process.exit(0);
  }

  // The run's own state is never edited through the editing tools: the orchestrator goes
  // through run.sh, and a task that could rewrite ownership.json, run.json or a worktree
  // marker could grant itself globs, approve itself, or make this guard find no map.
  const name = path.basename(p);
  if (p.includes("/.idleflow/runs/") && ["ownership.json", "run.json", "gate.json"].includes(name)) {
    process.stderr.write(`[idleflow] BLOCKED: ${name} is run state; use scripts/run.sh (set, own, inc) instead.\n`);
    process.exit(2);
  }
  if (p.includes("/.idleflow-run/") && name !== "result.md") {
    process.stderr.write(`[idleflow] BLOCKED: ${name} is a worktree marker; only .idleflow-run/result.md may be written.\n`);
    process.exit(2);
  }

  for (const [tid, t] of Object.entries(omap.tasks || {})) {
    const wt = norm(t.worktree || "");
    if (!wt) continue;
    if (p === wt || p.startsWith(wt + "/")) {
      const rel = p === wt ? "" : p.slice(wt.length + 1);
      const owns = Array.isArray(t.owns) ? t.owns : [];
      const shared = Array.isArray(omap.shared) ? omap.shared : [];
      if (globMatch(rel, owns.concat([".idleflow-run/result.md"], shared))) process.exit(0);
      process.stderr.write(
        `[idleflow] BLOCKED: ${rel} is not owned by task ${tid}.\n` +
          `Owned globs: ${JSON.stringify(owns)}\n` +
          `If this file must change, stop and report it in your task report under ` +
          `'blocked_on' so the orchestrator can reassign ownership. Do not work around this.\n`
      );
      process.exit(2);
    }
  }

  // Not in a worktree. While tasks are building, the main checkout is off limits for code:
  // an implementer that forgot to cd would otherwise write where no reviewer looks.
  const repo = norm(omap.repo || "");
  if (repo && (p === repo || p.startsWith(repo + "/")) && building(path.dirname(mp))) {
    const rel = p === repo ? "" : p.slice(repo.length + 1);
    if (!orchestratorFile(rel)) {
      process.stderr.write(
        `[idleflow] BLOCKED: ${rel} is in the main checkout while tasks are building.\n` +
          `Implementers edit only inside their worktree; the orchestrator edits only ` +
          `.idleflow/runs/**, .idleflow/lessons.md and suggestions.md, docs/**, root *.md and .gitignore during the build.\n`
      );
      process.exit(2);
    }
  }
  process.exit(0);
}
// True while any task in run.json has status "building".
function building(runDir) {
  let run;
  try {
    run = load(path.join(runDir, "run.json"));
  } catch {
    return false;
  }
  return Object.values(run.tasks || {}).some((t) => isObj(t) && t.status === "building");
}
// Paths the orchestrator may write in the main checkout mid-build.
function orchestratorFile(rel) {
  return (
    rel.startsWith(".idleflow/runs/") ||
    [".idleflow/lessons.md", ".idleflow/suggestions.md"].includes(rel) ||
    rel.startsWith("docs/") || rel === ".gitignore" || (!rel.includes("/") && rel.endsWith(".md"))
  );
}

// A new session: a caller that exits (a command substitution, a hook) must not take the server with it.
function cmdDetach(cwd, log, pidfile, command) {
  const { spawn } = require("child_process");
  const out = fs.openSync(log, "w");
  const proc = spawn("bash", ["-c", command], { cwd, detached: true, stdio: ["ignore", out, out] });
  proc.unref();
  fs.writeFileSync(pidfile, String(proc.pid));
}
function cmdEntries(file, key) {
  let obj;
  try {
    obj = load(file);
  } catch {
    return;
  }
  const section = isObj(obj) ? obj[key] : undefined;
  if (!isObj(section)) return;
  for (const [name, value] of Object.entries(section)) {
    const text = typeof value === "string" ? value : JSON.stringify(value);
    process.stdout.write(`${name}\t${text.replace(/[\t\n]/g, " ")}\n`);
  }
}
// The reviewers' ownership check, with the guard's matcher, so the two can never disagree.
function cmdUnowned(p, tid) {
  const omap = load(p);
  const task = (omap.tasks || {})[tid];
  if (!task) {
    process.stderr.write(`idleflow.js: task ${tid} is not in ${p}\n`);
    process.exit(1);
  }
  const owns = Array.isArray(task.owns) ? task.owns : [];
  const shared = Array.isArray(omap.shared) ? omap.shared : [];
  const allowed = owns.concat([".idleflow-run/**"], shared);
  // paths come NUL-separated (`git diff -z --name-only`), so none is quoted. git separates folders
  // with `/` on every OS; a `\` is part of a name and is kept, or `src\x.py` would pass as `src/x.py`.
  for (const rel of fs.readFileSync(0, "utf8").split("\0")) {
    if (rel && !globMatch(WIN ? rel.toLowerCase() : rel, allowed)) process.stdout.write(rel + "\n");
  }
}
function cmdOutside(globs) {
  // The plan check's matcher is the guard's, so a plan that passes is one the guard lets build.
  const allowed = JSON.parse(globs);
  for (const rel of fs.readFileSync(0, "utf8").split("\0")) {
    if (rel && !globMatch(WIN ? rel.toLowerCase() : rel, allowed)) process.stdout.write(rel + "\n");
  }
}
// --- kill guard ---------------------------------------------------------------
// A kill by name or pattern matches every process on the machine with that text, other Claude Code
// sessions' included, so only a kill of a PID the agent kept is allowed. The command is read the way
// a shell reads it: quoted text and here-document bodies are data; $(...), backticks, `bash -c`,
// `eval` and `watch` hold commands. Same in idleflow.py; the two must agree on every input.
const SHELLS = ["bash", "sh", "zsh", "dash", "ksh"];
// words that start a command without being its program
const KEYWORDS = ["then", "do", "else", "elif", "if", "while", "until", "!", "{", "}", "time", "coproc"];
// compound commands: a statement runs on to its closing word, so a whole loop is one statement
const OPENERS = ["if", "while", "until", "for", "select", "case"];
const CLOSERS = ["fi", "done", "esac"];
const HEADERS = ["for", "select", "case", "in", "esac"]; // their words are a list, not a command
// wrapper -> [short options that take a value, long options that take a value, words before the command]
const WRAPPERS = new Map(Object.entries({
  sudo: ["ugChpUrtTD", ["user", "group", "host", "prompt", "close-from", "role", "type"], 0],
  doas: ["uC", [], 0], exec: ["a", [], 0], command: ["", [], 0], builtin: ["", [], 0],
  nohup: ["", [], 0], env: ["uSCP", ["unset", "chdir", "split-string"], 0],
  nice: ["n", ["adjustment"], 0], ionice: ["cnp", ["class", "classdata", "pid"], 0],
  timeout: ["sk", ["signal", "kill-after"], 1], stdbuf: ["ioe", ["input", "output", "error"], 0],
  setsid: ["", [], 0],
  xargs: ["IinPLdsaE", ["replace", "max-args", "max-procs", "max-lines", "delimiter", "max-chars",
                        "arg-file", "eof"], 0],
  chrt: ["", [], 1], taskset: ["", [], 1], strace: ["eoOpPsSuUXba", [], 0], unbuffer: ["", [], 0],
  flock: ["Ew", ["conflict-exit-code", "wait", "timeout"], 1],
  runuser: ["ugGw", ["user", "group", "supp-group", "whitelist-environment"], 0],
  "systemd-run": ["upE", ["unit", "property", "setenv", "uid", "gid", "slice", "description"], 0],
  npx: ["p", ["package", "call"], 0], bunx: ["p", ["package"], 0], busybox: ["", [], 0],
}));
// programs that run the word after a -c option (or --command) as a shell script
const SCRIPT_OPTION = ["su", "runuser", "script", "flock"];
const NAME_KILLERS = ["pkill", "killall", "killall5", "skill", "kill-port", "fkill", "fkill-cli"];
const PID_LISTERS = ["pgrep", "pidof", "ps", "lsof", "fuser", "ss", "netstat"];
// a hook gets 10 s: refuse a command longer than MAX_INPUT, nested deeper than MAX_DEPTH, needing
// more than MAX_WORK characters lexed in all, or taking longer than MAX_MS to read
const MAX_INPUT = 100000, MAX_DEPTH = 12, MAX_WORK = 400000, MAX_MS = 4000;
const ASSIGN_RE = /^([A-Za-z_][A-Za-z0-9_]*)\+?=/;
class TooComplex extends Error {}
class Refuse extends Error {}
const baseName = (w) => w.slice(w.lastIndexOf("/") + 1);

// index just past the end of the "$(" or backtick that starts at s[i]; quotes and nesting respected
function closeAt(s, i) {
  if (s[i] === "`") {
    let j = i + 1;
    while (j < s.length && s[j] !== "`") j += s[j] === "\\" ? 2 : 1;
    return Math.min(j + 1, s.length);
  }
  let depth = 1, j = i + 2;
  while (j < s.length && depth) {
    const c = s[j];
    if (c === "\\") j += 2;
    else if (c === "'") { const k = s.indexOf("'", j + 1); j = k < 0 ? s.length : k + 1; }
    else if (c === '"') {
      j += 1;
      while (j < s.length && s[j] !== '"') j += s[j] === "\\" ? 2 : 1;
      j += 1;
    } else if (c === "(") { depth += 1; j += 1; }
    else { if (c === ")") depth -= 1; j += 1; }
  }
  return Math.min(j, s.length);
}

// [the script inside the "$(" or backtick at s[i], the index past its end]
function innerAt(s, i) {
  const k = closeAt(s, i);
  return [s[i] === "$" ? s.slice(i + 2, k - 1) : s.slice(i + 1, k - 1), k];
}

// index just past the "))" that closes the "((" at s[i], or 0 when the two do not close
// together; what it reads counts as work, since "((((..." would read the rest once per "("
function arithEnd(s, i, work) {
  let depth = 0, j = i, end = 0;
  for (; j < s.length; j++) {
    if (s[j] === "(") depth += 1;
    else if (s[j] === ")") {
      depth -= 1;
      if (depth === 1 && s[j + 1] !== ")") break;
      if (depth === 0) { end = j + 1; break; }
    }
  }
  work[0] += j - i;
  if (work[0] > MAX_WORK) throw new TooComplex();
  return end;
}

// the $(...) and backtick scripts in a piece of text that holds no other commands
function substitutions(text) {
  const subs = [];
  let k = 0;
  while (k < text.length) {
    if (text.startsWith("$(", k) || text[k] === "`") { const [inner, next] = innerAt(text, k); subs.push(inner); k = next; }
    else k += 1;
  }
  return subs;
}

// The commands of one script, nothing nested parsed yet; see _lex in idleflow.py.
function lex(s, work) {
  work[0] += s.length;
  if (work[0] > MAX_WORK || Date.now() > work[1]) throw new TooComplex();
  const cmds = [];
  let stmt = 0, compound = 0, pending = [];
  const st = { cmd: { words: [], subs: [], docs: [], stmt: 0 }, word: null, redirect: false };
  const w = () => { if (st.word === null) st.word = { text: "", subs: [] }; return st.word; };
  const endWord = () => {
    const word = st.word;
    if (word !== null) {
      if (st.redirect) { st.cmd.subs.push(...word.subs); st.redirect = false; } // a redirection target is not an argument
      else st.cmd.words.push(word);
    }
    st.word = null;
  };
  const endCmd = (boundary) => {
    endWord();
    const cmd = st.cmd;
    if (cmd.words.length || cmd.subs.length || cmd.docs.length) {
      const first = cmd.words.length ? cmd.words[0].text : "";
      cmd.stmt = stmt;
      cmds.push(cmd);
      compound = Math.max(0, compound + (OPENERS.includes(first) ? 1 : 0) - (CLOSERS.includes(first) ? 1 : 0));
    }
    if (boundary && compound === 0) stmt += 1;
    st.cmd = { words: [], subs: [], docs: [], stmt };
  };
  let i = 0, steps = 0;
  const n = s.length;
  while (i < n) {
    steps += 1;
    if (steps % 4096 === 0 && Date.now() > work[1]) throw new TooComplex();
    const c = s[i];
    const start = c === "$" ? i + 1 : i;
    let k = 0;
    if (s.startsWith("$((", i) || (s.startsWith("((", i) && st.word === null && !st.cmd.words.length)) k = arithEnd(s, start, work);
    if (k) {
      // arithmetic, which bash takes only when the "((" closes with "))"; see _lex in idleflow.py
      w().subs.push(s.slice(start + 2, k - 2));
      w().text += s.slice(i, k);
      i = k;
    } else if (c === " " || c === "\t") { endWord(); i += 1; }
    else if (c === "\n") {
      endCmd(true);
      i += 1;
      for (const [delim, quoted, strip, owner] of pending) {
        const body = [];
        while (i < n) {
          let k = s.indexOf("\n", i);
          if (k < 0) k = n;
          const line = s.slice(i, k);
          i = k + 1;
          if ((strip ? line.replace(/^\t+/, "") : line) === delim) break;
          body.push(line);
        }
        owner.docs.push([body.join("\n"), quoted]);
      }
      pending = [];
    } else if (c === "&" && s.slice(i + 1, i + 2) === ">") { endWord(); i += 2; st.redirect = true; }
    else if (";&|()".includes(c)) {
      const two = s.slice(i, i + 2);
      endCmd(c !== "|" || two === "||");
      i += ["&&", "||", ";;"].includes(two) ? 2 : 1;
    } else if ((c === "<" || c === ">") && s.slice(i + 1, i + 2) === "(") {
      const k = closeAt(s, i); // <(...) and >(...) run a command, like $(...)
      w().subs.push(s.slice(i + 2, k - 1));
      w().text += s.slice(i, k);
      i = k;
    } else if (c === "<" || c === ">") {
      const word = st.word;
      if (word !== null && /^[0-9]+$/.test(word.text) && !word.subs.length) st.word = null; // a file descriptor number, as in 2>&1
      endWord();
      if (s.startsWith("<<", i) && !s.startsWith("<<<", i)) {
        let j = i + 2;
        const strip = s.slice(j, j + 1) === "-";
        if (strip) j += 1;
        while (j < n && (s[j] === " " || s[j] === "\t")) j += 1;
        let k = j;
        while (k < n && !" \t\n;&|()<>".includes(s[k])) k += 1;
        const raw = s.slice(j, k);
        const quoted = /['"\\]/.test(raw);
        pending.push([raw.replace(/['"\\]/g, ""), quoted, strip, st.cmd]);
        i = k;
      } else {
        while (i < n && "<>&|".includes(s[i])) i += 1;
        st.redirect = true;
      }
    } else if (c === "#" && st.word === null) { const k = s.indexOf("\n", i); i = k < 0 ? n : k; }
    else if (c === "\\") { if (s.slice(i + 1, i + 2) !== "\n") w().text += s.slice(i + 1, i + 2); i += 2; }
    else if (c === "'" || (c === "$" && s.slice(i + 1, i + 2) === "'")) {
      const ansi = c === "$";
      let j = ansi ? i + 2 : i + 1;
      while (j < n && s[j] !== "'") {
        if (ansi && s[j] === "\\") {
          const e = s.slice(j + 1, j + 2);
          w().text += e === "n" ? "\n" : e === "t" ? "\t" : e;
          j += 2;
        } else { w().text += s[j]; j += 1; }
      }
      w();
      i = j + 1;
    } else if (c === '"' || (c === "$" && s.slice(i + 1, i + 2) === '"')) {
      let j = c === "$" ? i + 2 : i + 1;
      while (j < n && s[j] !== '"') {
        if (s[j] === "\\") { w().text += s.slice(j + 1, j + 2); j += 2; }
        else if (s.startsWith("$(", j) || s[j] === "`") {
          const [inner, k] = innerAt(s, j);
          w().subs.push(inner);
          w().text += s.slice(j, k);
          j = k;
        } else { w().text += s[j]; j += 1; }
      }
      w();
      i = j + 1;
    } else if (s.startsWith("$(", i) || c === "`") {
      const [inner, k] = innerAt(s, i);
      w().subs.push(inner);
      w().text += s.slice(i, k);
      i = k;
    } else { w().text += c; i += 1; }
  }
  endCmd(true);
  return cmds;
}

// index of the first word after the options that start at words[i]
function skipOptions(words, i, shortTakes, longTakes) {
  while (i < words.length) {
    const t = words[i].text;
    if (t === "--") return i + 1;
    if (!t.startsWith("-") || t === "-") return i;
    i += 1;
    if (t.startsWith("--")) { if (!t.includes("=") && longTakes.includes(t.slice(2))) i += 1; }
    else if (shortTakes.includes(t[t.length - 1])) i += 1; // the value of the cluster's last letter: -u root, -iu root
  }
  return i;
}

// index of the word after a short-option cluster holding "c" (-c, -lc, -qc) or after --command
function scriptAfterC(words) {
  for (let k = 0; k < words.length; k++) {
    const t = words[k].text;
    if (t === "--") return -1;
    if (t === "--command" || (t.startsWith("-") && !t.startsWith("--") && t.slice(1).includes("c"))) {
      return k + 1 < words.length ? k + 1 : -1;
    }
    if (!t.startsWith("-")) return -1;
  }
  return -1;
}

// [name, its words, whether xargs runs it, the indexes of `rest` that hold a script it runs]
function programOf(words) {
  let viaXargs = false, i = 0;
  while (i < words.length) {
    const t = words[i].text;
    if (KEYWORDS.includes(t) || ASSIGN_RE.test(t)) { i += 1; continue; }
    const name = baseName(t), rest = words.slice(i);
    if (SHELLS.includes(name) || SCRIPT_OPTION.includes(name)) {
      const k = scriptAfterC(rest.slice(1));
      if (k >= 0) return [name, rest, viaXargs, [1 + k]];
      if (SHELLS.includes(name)) return [name, rest, viaXargs, []];
    }
    if (name === "eval" || name === "watch") {
      const start = skipOptions(rest, 1, name === "watch" ? "nd" : "", ["interval", "differences"]);
      const at = [];
      for (let k = start; k < rest.length; k++) at.push(k);
      return [name, rest, viaXargs, at];
    }
    if (name === "command" && rest.length > 1 && (rest[1].text === "-v" || rest[1].text === "-V")) {
      return [name, rest, viaXargs, []]; // only names a program, runs nothing
    }
    if (name === "trap") {
      const k = skipOptions(rest, 1, "", []);
      return [name, rest, viaXargs, k < rest.length && rest[1].text !== "-p" && rest[1].text !== "-l" ? [k] : []];
    }
    if ((name === "pnpm" || name === "yarn") && rest.length > 1 && rest[1].text === "dlx") { i += 2; continue; }
    if (!WRAPPERS.has(name)) return [name, rest, viaXargs, []];
    let [shortTakes, longTakes, positional] = WRAPPERS.get(name);
    viaXargs = viaXargs || name === "xargs";
    const optionsEnd = skipOptions(words, i + 1, shortTakes, longTakes);
    const later = rest.slice(1).map((wd) => wd.text);
    if (name === "taskset" && later.some((t) => ["-c", "-p", "--cpu-list", "--pid"].includes(t))) {
      positional = later.some((t) => t === "-p" || t === "--pid") ? 0 : 1;
    }
    i = optionsEnd + positional;
  }
  return ["", [], viaXargs, []];
}

// PID -1 signals every process the user may signal
function killsAll(args) {
  let signal = false;
  for (let k = 0; k < args.length; k++) {
    const t = args[k].text;
    if (t === "--") return args.slice(k + 1).some((a) => a.text === "-1");
    if (t === "-1" && signal) return true;
    if (t.startsWith("-") && t !== "-l" && t !== "-L") signal = true;
  }
  return false;
}

const LISTER = "<lists pids>", DYNAMIC_KILL = "<kills a computed pid>";
const LITERAL_PID_RE = /^(--|-?[0-9]+|%[0-9]*|-[A-Za-z][A-Za-z0-9+-]*)$/;

// options of ps and lsof that only shape the output, and the ones that take a value
const PID_ONLY = {
  ps: [["-f", "-F", "-l", "-w", "-ww", "-H", "--no-headers", "--no-heading", "--forest"],
    ["-p", "-q", "--pid", "--quick-pid", "-o", "-O", "--format"]],
  lsof: [["-n", "-P", "-w", "-l", "-b", "-a", "-nP", "-Pn", "-V"], ["-p"]],
};

// ps -p <pid> / lsof -p <pid> with nothing else that selects processes; see _looks_up_given_pids
function looksUpGivenPids(name, args) {
  if (!Object.prototype.hasOwnProperty.call(PID_ONLY, name)) return false;
  const [flags, valued] = PID_ONLY[name];
  let selects = false, k = 0;
  while (k < args.length) {
    const t = args[k].text;
    let option, value;
    if (flags.includes(t)) { k += 1; continue; }
    if (valued.includes(t)) {
      if (k + 1 >= args.length) return false;
      option = t; value = args[k + 1].text; k += 2;
    } else {
      option = valued.find((v) => (v.startsWith("--") && t.startsWith(v + "=")) ||
        (!v.startsWith("--") && v.length === 2 && t.startsWith(v) && t.length > 2));
      if (option === undefined) return false;
      value = t.slice(option.length + (option.startsWith("--") ? 1 : 0)); k += 1;
    }
    if (["-p", "-q", "--pid", "--quick-pid"].includes(option)) {
      if (value.includes("^")) return false;
      selects = true;
    }
  }
  return selects;
}

function isLister(name, args) {
  return PID_LISTERS.includes(name) && !looksUpGivenPids(name, args);
}

// [refuse, what this script and everything nested in it runs: program names, plus LISTER when
// something finds PIDs, plus DYNAMIC_KILL when a kill's PID is not written out]
function scan(script, work, depth) {
  if (depth > MAX_DEPTH) throw new TooComplex();
  const seen = new Set();
  const nested = (sub) => {
    const [refuse, progs] = scan(sub, work, depth + 1);
    if (refuse) throw new Refuse();
    return progs;
  };
  const addAll = (set, items) => { for (const x of items) set.add(x); };
  try {
    for (const cmd of lex(script, work)) {
      const words = cmd.words;
      let name = "", rest = [], viaXargs = false, scriptAt = [];
      if (words.length && !HEADERS.includes(words[0].text)) [name, rest, viaXargs, scriptAt] = programOf(words);
      const args = rest.slice(1);
      const here = new Set(name ? [name] : []);
      const scriptWords = new Set(scriptAt.map((k) => rest[k]));
      if (scriptAt.length) addAll(here, nested(scriptAt.map((k) => rest[k].text).join(" ")));
      const argPrograms = new Map();
      for (const wd of words) {
        if (scriptWords.has(wd)) continue; // its substitutions are part of the script just read
        const progs = new Set();
        for (const sub of wd.subs) addAll(progs, nested(sub));
        argPrograms.set(wd, progs);
        addAll(here, progs);
      }
      for (const sub of cmd.subs) addAll(here, nested(sub));
      for (const [body, quoted] of cmd.docs) {
        if (SHELLS.includes(name) && !scriptAt.length) addAll(here, nested(body)); // bash <<EOF: the body is the script
        else if (!quoted) for (const sub of substitutions(body)) addAll(here, nested(sub));
      }
      if (NAME_KILLERS.includes(name)) return [true, seen];
      if (name === "fuser" && args.some((a) => a.text === "--kill" ||
          (a.text.startsWith("-") && !a.text.startsWith("--") && a.text.includes("k")))) return [true, seen];
      if (name === "find") {
        const texts = args.map((a) => a.text);
        for (let k = 0; k < texts.length; k++) {
          if (["-exec", "-execdir", "-ok", "-okdir"].includes(texts[k])) {
            let end = texts.length;
            for (let m = k + 1; m < texts.length; m++) if (texts[m] === ";" || texts[m] === "+") { end = m; break; }
            const [inner, innerRest, , innerAt] = programOf(args.slice(k + 1, end));
            if (NAME_KILLERS.includes(inner) || inner === "kill") return [true, seen];
            if (innerAt.length) addAll(here, nested(innerAt.map((m) => innerRest[m].text).join(" ")));
          }
        }
      }
      if (isLister(name, args)) here.add(LISTER);
      if (name === "kill") {
        if (killsAll(args) || args.some((a) => (argPrograms.get(a) || new Set()).has(LISTER))) return [true, seen];
        if (args.some((a) => a.subs.length || !LITERAL_PID_RE.test(a.text))) here.add(DYNAMIC_KILL);
      }
      if (viaXargs && (here.has("kill") || here.has(DYNAMIC_KILL))) return [true, seen]; // xargs feeds the kill PIDs from its input
      addAll(seen, here);
    }
  } catch (e) {
    if (e instanceof Refuse) return [true, seen];
    throw e;
  }
  return [false, seen];
}

// "" to allow, else the reason to refuse
function killByPattern(command) {
  if (command.length > MAX_INPUT) return "complex";
  let refuse, seen;
  try {
    [refuse, seen] = scan(command, [0, Date.now() + MAX_MS], 0);
  } catch (e) {
    if (e instanceof TooComplex) return "complex";
    throw e;
  }
  // a kill of a computed PID next to anything that finds PIDs: the PIDs may come from it, by a
  // pipe, a variable, read, mapfile or a loop, so refuse rather than follow every path
  return refuse || (seen.has(LISTER) && seen.has(DYNAMIC_KILL)) ? "pattern" : "";
}


// --- attribution guard -------------------------------------------------------------------------
// Under `co_author_claude: no` in the repo's CLAUDE.md, no commit, tag, release or pull request carries a line that
// credits an assistant or links a session. CLAUDE.md is guidance a session may judge not to apply,
// so the rule is enforced here. Only trailer-shaped lines count: a line that starts with the
// trailer, so text that mentions one in a sentence is allowed. Same in idleflow.py.
const ATTR_WRITES = new RegExp(
  "\\bgit\\b(?:\\s+(?:-C|-c)\\s+(?:\"[^\"]*\"|'[^']*'|\\S+))*\\s+(?:commit|merge|tag|notes)\\b" +
  "|\\bgh\\s+(?:pr\\s+(?:create|edit|comment|review|merge)|issue\\s+(?:create|edit|comment)|release\\s+(?:create|edit)|api)\\b", "g");
const ATTR_LINES = new RegExp(
  "^[ \\t]*(?:co-authored-by:[^\\n]*(?:@(?:anthropic\\.com|openai\\.com)\\b|copilot@users\\.noreply\\.github\\.com|\\[bot\\]@users\\.noreply\\.github\\.com)" +
  "|claude-session:" +
  "|(?:[^\\w\\s]{1,4}[ \\t]*)?generated with \\[?claude" +
  "|https?://claude\\.ai/code/session_\\S*[ \\t]*$)", "imu");
const ATTR_FILES = /(?:^|\s)(?:-F|--file|--body-file|--notes-file|--input)(?:=|\s+)(?:"([^"]+)"|'([^']+)'|(\S+))/g;
const ATTR_VALUES = /(?:^|\s)(?:-[a-zA-Z]*m|--message|-b|--body|--subject|-n|--notes|(?:-[fF]|--field|--raw-field)\s+[\w.[\]]+=)(?:=|\s*)["']?/g;
// a value read from a file: gh api's `-F <field>=@<file>`, and a shell `$(cat <file>)` or `$(< <file>)`
const ATTR_AT = /(?:^|\s)(?:-F|--field)\s+[\w.[\]]+=@(?:"([^"]+)"|'([^']+)'|(\S+))/g;
const ATTR_CAT = /\$\(\s*(?:cat\s+|<\s*)(?:"([^"]+)"|'([^']+)'|([^\s;&|)]+))\s*\)/g;
const ATTR_PLACE = /(?:^|[;&|]\s*)cd\s+(?:"([^"]+)"|'([^']+)'|([^\s;&|]+))\s*&&/g;
const ATTR_GIT_C = /\bgit\s+(?:-c\s+\S+\s+)*-C\s+(?:"([^"]+)"|'([^']+)'|(\S+))/y;

// On Windows, a path the hook got from Git Bash (/c/x, /cygdrive/c/x, or a mount such as /tmp/x) as
// the native path Node can open; any other path, or any path elsewhere, unchanged.
function winPath(p) {
  if (!WIN || !p || !p.startsWith("/") || p.startsWith("//")) return p;
  const m = /^\/cygdrive\/([A-Za-z])(\/.*)?$/.exec(p) || /^\/([A-Za-z])(\/.*)?$/.exec(p);
  if (m) return m[1].toUpperCase() + ":" + (m[2] || "/");
  try {
    const out = require("child_process").execFileSync("cygpath", ["-m", p], { encoding: "utf8", timeout: 5000, stdio: ["ignore", "pipe", "ignore"] }).trim();
    if (out) return out;
  } catch {}
  return p;
}

function repoRoot(start) {
  let d = path.resolve(start);
  for (;;) {
    if (fs.existsSync(path.join(d, ".git"))) return d;
    const up = path.dirname(d);
    if (up === d) return null;
    d = up;
  }
}

function home(p) {
  return p === "~" || p.startsWith("~/") ? path.join(require("os").homedir(), p.slice(1)) : p;
}

function attrRead(p) {
  return fs.readFileSync(p).toString("utf8");
}

function cmdAttribution() {
  let cmd, cwd;
  try {
    const payload = JSON.parse(fs.readFileSync(0, "utf8"));
    cmd = (payload.tool_input || {}).command;
    cwd = payload.cwd || process.cwd();
  } catch {
    process.exit(0);
  }
  if (typeof cmd !== "string") process.exit(0);
  // a backslash at the end of a line continues the same command on the next; the lines as written
  // are still scanned, since quoted text keeps them apart
  const raw = cmd;
  cmd = cmd.replace(/\\\r?\n/g, " ");
  cwd = winPath(cwd);
  // every command in the line that publishes text, each where it runs and with its own files
  let texts = [];
  for (const hit of cmd.matchAll(ATTR_WRITES)) {
    // where it runs: a `cd <dir> &&` before it, then git's own -C
    let where = cwd;
    for (const m of cmd.slice(0, hit.index).matchAll(ATTR_PLACE)) where = path.resolve(where, winPath(home(m[1] || m[2] || m[3])));
    ATTR_GIT_C.lastIndex = hit.index;
    const c = ATTR_GIT_C.exec(cmd);
    if (c) where = path.resolve(where, winPath(home(c[1] || c[2] || c[3])));
    const root = repoRoot(where);
    if (root === null) continue;
    let rules;
    try {
      rules = attrRead(path.join(root, "CLAUDE.md"));
    } catch {
      continue;
    }
    if (!/^co_author_claude:\s*no\s*$/m.test(rules)) continue;
    // the command that writes, up to the next command; each message value starts a paragraph of
    // the message, so it is checked as a line of its own
    const seg = cmd.slice(hit.index).split(/&&|\|\||;|\n|\|(?!\|)/)[0];
    if (!texts.length) texts = [raw, cmd, cmd.replace(ATTR_VALUES, "\n")];
    const names = [];
    for (const m of seg.matchAll(ATTR_FILES)) {
      let name = m[1] || m[2] || m[3];
      if (name === "-") {
        const r = /<\s*(?:"([^"]+)"|'([^']+)'|([^\s;&|]+))/.exec(seg) ||
          /\bcat\s+(?:"([^"]+)"|'([^']+)'|([^\s;&|]+))\s*\|[^|]*$/.exec(cmd.slice(0, hit.index));
        if (!r) continue;
        name = r[1] || r[2] || r[3];
      }
      names.push(name);
    }
    // a file read into the message, in the command or into a variable earlier in the line
    for (const m of [...seg.matchAll(ATTR_AT), ...(cmd.slice(0, hit.index) + seg).matchAll(ATTR_CAT)]) names.push(m[1] || m[2] || m[3]);
    for (let name of names) {
      try {
        name = winPath(name);
        texts.push(attrRead(path.isAbsolute(name) ? name : path.join(where, name)));
      } catch {}
    }
  }
  for (const t of texts) {
    if (ATTR_LINES.test(t)) {
      process.stderr.write(
        "[idleflow] BLOCKED: under co_author_claude: no in CLAUDE.md, no commit, tag, release or pull request " +
        "carries a line that credits an assistant or links a session (a co-author trailer naming " +
        "one, a session trailer or link, a generated-with footer). Remove that line and run it again.\n");
      process.exit(2);
    }
  }
  process.exit(0);
}

function cmdKillguard() {
  let payload;
  try {
    payload = JSON.parse(fs.readFileSync(0, "utf8"));
  } catch {
    process.exit(0);
  }
  // only inside an idleflow run, from the cwd or the session's project folder; see cmd_killguard
  if (!payload) process.exit(0);
  const places = [payload.cwd || process.cwd(), process.env.CLAUDE_PROJECT_DIR || ""];
  if (places.every((p) => !p || findMap(p) === null)) process.exit(0);
  const cmd = (payload.tool_input || {}).command;
  const why = typeof cmd === "string" ? killByPattern(cmd) : "";
  if (why === "complex") {
    process.stderr.write("[idleflow] BLOCKED: this command is too long or too deeply nested to check for " +
      "kills by name or pattern. Split it, or write a long text with the Write tool.\n");
    process.exit(2);
  }
  if (why) {
    process.stderr.write(
      "[idleflow] BLOCKED: this ends processes by name or pattern, which also ends other " +
        "sessions' work on this machine. End only a process you started, by the PID you kept " +
        "(kill <pid>, or kill -- -<pid> for its group); give a command that may hang the Bash " +
        "tool's timeout instead of killing it afterwards.\n"
    );
    process.exit(2);
  }
  process.exit(0);
}
function cmdClip(n, text) {
  n = parseInt(n, 10);
  const chars = Array.from(text); // code points, as Python counts them
  console.log(chars.length <= n ? text : chars.slice(0, n - 3).join("") + "...");
}
// Free means a server could take it now: a wildcard bind succeeds on IPv4 and, where the machine
// has it, IPv6 (Node binds with SO_REUSEADDR, so a port in TIME_WAIT counts as free), and nothing
// answers on localhost over either: BSD lets that bind pass over a specific listener.
function cmdPortFree(port) {
  const net = require("net");
  port = parseInt(port, 10);
  const bind = (host) => new Promise((done) => {
    const s = net.createServer();
    s.once("error", (e) => done(e.code));
    s.listen({ port, host, exclusive: true }, () => s.close(() => done(null)));
  });
  const answers = (host) => new Promise((done) => {
    const c = net.connect({ port, host });
    c.setTimeout(500, () => { c.destroy(); done(false); });
    c.once("connect", () => { c.destroy(); done(true); });
    c.once("error", () => done(false));
  });
  (async () => {
    const v4 = await bind("0.0.0.0");
    if (v4 !== null) process.exit(1);
    const v6 = await bind("::");
    if (v6 !== null && v6 !== "EADDRNOTAVAIL" && v6 !== "EAFNOSUPPORT") process.exit(1);
    process.exit((await answers("127.0.0.1")) || (await answers("::1")) ? 1 : 0);
  })();
}
// --- routing -----------------------------------------------------------------
// The routing map says which model and effort each kind of work runs at. A project's map replaces
// the plugin's whole; weights (relative prices) come from the plugin's map only. Same in idleflow.py.

const KINDS = ["chat", "search", "check", "mechanical", "research", "write", "build", "plan", "review"];
const MODELS = ["haiku", "sonnet", "opus", "fable"];
const EFFORTS = ["low", "medium", "high", "xhigh", "max"];
const ROUTE_LINE = "<kind> <model>/<effort> <risk model>/<risk effort> [pinned]";
const ROUTE_KIND_LINE = /^([ \t]*[^ \t#]+[ \t]+)([^ \t#]+)([ \t]+)([^ \t#]+)([\s\S]*)$/;
const EVIDENCE_LINE = /^- ([^ ]+) ([^ ]+) ([^ ]+) ([^ ]+) (pass|fail) spawns=/;
const MOVED_LINE = /^- ([^ ]+) moved ([^ ]+) /;

function routeTextLines(p) {
  const lines = fs.readFileSync(p).toString("utf8").split("\n");
  if (lines[lines.length - 1] === "") lines.pop();
  return lines.map((line) => (line.endsWith("\r") ? line.slice(0, -1) : line));
}

function routeWords(line) {
  const content = line.split("#")[0].replace(/^[ \t]+|[ \t]+$/g, "");
  if (content === "") return [];
  return content.split(/[ \t]+/);
}

function isFilePath(p) {
  try {
    return fs.statSync(p).isFile();
  } catch {
    return false;
  }
}

// [model index, effort index], or the reason the word is not a route.
function routeParseRoute(word) {
  if (word.split("/").length !== 2) return `route '${word}' is not <model>/<effort>`;
  const [model, effort] = word.split("/");
  if (!MODELS.includes(model)) return `unknown model '${model}' (models: ${MODELS.join(" ")})`;
  if (!EFFORTS.includes(effort)) return `unknown effort '${effort}' (efforts: ${EFFORTS.join(" ")})`;
  return [MODELS.indexOf(model), EFFORTS.indexOf(effort)];
}

function routeName(route) {
  return `${MODELS[route[0]]}/${EFFORTS[route[1]]}`;
}

// The reason a non-blank line is wrong, or null; records a good line in kinds or weights.
// part is "plugin" (kind and weight lines), "map" (a project map: kind lines only) or "weights".
function routeLineError(words, kinds, weights, part) {
  if (words[0] === "weight") {
    if (part === "map") return "weight lines belong in the plugin's map only";
    if (words.length !== 3) return "expected weight <model> <whole number above 0>";
    if (!MODELS.includes(words[1])) return `unknown model '${words[1]}' (models: ${MODELS.join(" ")})`;
    if (!/^[1-9][0-9]*$/.test(words[2])) return `weight '${words[2]}' is not a whole number above 0`;
    if (words[1] in weights) return `weight for ${words[1]} set twice`;
    weights[words[1]] = parseInt(words[2], 10);
    return null;
  }
  if (part === "weights") return null;
  if (!KINDS.includes(words[0])) return `unknown kind '${words[0]}' (kinds: ${KINDS.join(" ")})`;
  if (words.length !== 3 && words.length !== 4) return `expected ${ROUTE_LINE}`;
  if (words.length === 4 && words[3] !== "pinned") return `unknown word '${words[3]}' after the routes (only pinned may follow them)`;
  if (words[0] in kinds) return `kind ${words[0]} set twice (first on line ${kinds[words[0]].line})`;
  const route = routeParseRoute(words[1]);
  if (typeof route === "string") return route;
  const risk = routeParseRoute(words[2]);
  if (typeof risk === "string") return risk;
  if (risk[0] < route[0] || risk[1] < route[1]) return `risk route ${words[2]} is below the route ${words[1]} in model or effort`;
  kinds[words[0]] = { route, risk, pinned: words.length === 4, line: null };
  return null;
}

// [lines or null when unreadable, kinds, weights, errors] of one map file.
function routeParse(p, part) {
  const kinds = {}, weights = {}, errors = [];
  let lines;
  try {
    lines = routeTextLines(p);
  } catch {
    return [null, kinds, weights, [`routing map ${p}: cannot read it`]];
  }
  lines.forEach((line, i) => {
    const words = routeWords(line);
    if (!words.length) return;
    const reason = routeLineError(words, kinds, weights, part);
    if (reason !== null) errors.push(`routing map ${p} line ${i + 1}: ${reason}`);
    else if (words[0] in kinds && kinds[words[0]].line === null) kinds[words[0]].line = i + 1;
  });
  return [lines, kinds, weights, errors];
}

// The map in use (the project's when it exists, else the plugin's), its weights from the
// plugin's map, and every error found in either.
function routeLoad(plugin, project) {
  const p = project !== "-" && isFilePath(project) ? project : plugin;
  let lines, kinds, weights, errors, pluginReadable, weightErrors;
  if (p === plugin) {
    [lines, kinds, weights, errors] = routeParse(plugin, "plugin");
    pluginReadable = lines !== null;
    weightErrors = [];
  } else {
    [lines, kinds, , errors] = routeParse(p, "map");
    let pluginLines;
    [pluginLines, , weights, weightErrors] = routeParse(plugin, "weights");
    pluginReadable = pluginLines !== null;
  }
  if (lines !== null) {
    // a kind whose line is wrong is reported on that line, not again as missing
    const named = new Set(lines.map((line) => routeWords(line)[0]));
    for (const kind of KINDS) if (!named.has(kind)) errors.push(`routing map ${p}: missing kind ${kind}`);
  }
  errors.push(...weightErrors);
  if (pluginReadable) {
    for (const model of MODELS) if (!(model in weights)) errors.push(`routing map ${plugin}: missing weight for ${model}`);
  }
  return { path: p, lines, kinds, weights, errors };
}

function routeRequire(plugin, project) {
  const rmap = routeLoad(plugin, project);
  if (rmap.errors.length) {
    for (const error of rmap.errors) process.stderr.write(error + "\n");
    process.exit(1);
  }
  return rmap;
}

function cmdRoutemap(...args) {
  if (args.length === 3 && args[0] === "check") {
    const rmap = routeRequire(args[1], args[2]);
    console.log(`map: ${rmap.path}`);
    console.log("ok");
    return;
  }
  if (args.length !== 5 || args[0] !== "get") {
    process.stderr.write("usage: routemap check <plugin-map> <project-map|-> | " +
      "routemap get <plugin-map> <project-map|-> <kind> <low|high>\n");
    process.exit(2);
  }
  const [, plugin, project, kind, risk] = args;
  if (!KINDS.includes(kind)) {
    process.stderr.write(`routing: unknown kind '${kind}' (kinds: ${KINDS.join(" ")})\n`);
    process.exit(2);
  }
  if (risk !== "low" && risk !== "high") {
    process.stderr.write(`routing: risk must be low or high, not '${risk}'\n`);
    process.exit(2);
  }
  const entry = routeRequire(plugin, project).kinds[kind];
  const route = risk === "high" ? entry.risk : entry.route;
  console.log(`${MODELS[route[0]]} ${EFFORTS[route[1]]}${entry.pinned ? " pinned" : ""}`);
}

// Index of the model family a model name belongs to, or null.
function routeTier(model) {
  if (typeof model !== "string") return null;
  const name = model.toLowerCase();
  for (let i = 0; i < MODELS.length; i++) if (name.includes(MODELS[i])) return i;
  return null;
}

function routeKnownTokens(value) {
  return Number.isInteger(value) ? value : null;
}

function routeSpawnOrder(a, b) {
  const na = /^[0-9]+$/.test(a), nb = /^[0-9]+$/.test(b);
  if (na !== nb) return na ? -1 : 1;
  if (na && Number(a) !== Number(b)) return Number(a) - Number(b);
  return a < b ? -1 : a > b ? 1 : 0;
}

// {kind: {count, tokens, unknown, failed, reasons, spawns}} for the spawns a run.json records,
// each kind's spawns in spawn order. Given the map's kinds, only spawns that ran at their kind's
// plain route count: a high-risk spawn or one pinned to another model says nothing about it.
function routeSpawnsByKind(runPath, plainKinds = null) {
  let run;
  try {
    run = load(runPath);
  } catch {
    process.stderr.write(`routing: cannot read ${runPath} as JSON\n`);
    process.exit(1);
  }
  const spawns = isObj(run) ? run.spawns : undefined;
  if (spawns === undefined || spawns === null) return {};
  if (!isObj(spawns)) {
    process.stderr.write(`routing: spawns in ${runPath} is not an object\n`);
    process.exit(1);
  }
  const byKind = {};
  for (const key of Object.keys(spawns).sort(routeSpawnOrder)) {
    const spawn = spawns[key];
    const kind = isObj(spawn) ? spawn.kind : undefined;
    if (!KINDS.includes(kind)) {
      process.stderr.write(`routing: spawn ${key} in ${runPath} has no known kind\n`);
      process.exit(1);
    }
    if (plainKinds !== null && (spawn.risk === "high" ||
        `${spawn.model}/${spawn.effort}` !== routeName(plainKinds[kind].route))) continue;
    if (!(kind in byKind)) byKind[kind] = { count: 0, tokens: 0, unknown: 0, failed: false, reasons: [], spawns: [] };
    const group = byKind[kind];
    group.count += 1;
    const tokens = routeKnownTokens(spawn.tokens);
    if (tokens === null) group.unknown += 1;
    else group.tokens += tokens;
    if (spawn.outcome === "fail") {
      group.failed = true;
      if (typeof spawn.reason === "string") {
        const reason = spawn.reason.replace(/[\r\n]+/g, " ").replace(/^[ \t]+|[ \t]+$/g, "");
        if (reason) group.reasons.push(reason);
      }
    }
    const model = typeof spawn.model === "string" ? spawn.model : "unknown";
    const effort = typeof spawn.effort === "string" ? spawn.effort : "unknown";
    group.spawns.push([model, effort, tokens]);
  }
  return byKind;
}

function routeRaise([model, effort]) {
  if (effort < EFFORTS.indexOf("high")) return [model, effort + 1];
  if (model < MODELS.length - 1) return [model + 1, effort];
  if (effort < EFFORTS.length - 1) return [model, effort + 1];
  return null;
}

function routeLower([model, effort]) {
  if (effort > 0) return [model, effort - 1];
  if (model > 0) return [model - 1, effort];
  return null;
}

// The kind line with its two routes replaced; the columns after them kept where the new
// route fits in the old one's room.
function routeRewrite(line, route, risk) {
  const m = ROUTE_KIND_LINE.exec(line);
  const newRoute = routeName(route), newRisk = routeName(risk);
  let gap = m[3];
  if (!gap.includes("\t")) gap = " ".repeat(Math.max(1, m[2].length + gap.length - newRoute.length));
  return m[1] + newRoute + gap + newRisk + m[5];
}

const ROUTE_LOG_HEAD = "# Routing log\n\n" +
  "Each run adds one evidence line per kind of work it routed, and a moved line records " +
  "a change to .idleflow/routing.conf made from that kind's lines since its last move.\n\n";

function routeAppend(p, text) {
  fs.appendFileSync(p, text);
}

// {kind: [[run id, "pass"|"fail"], ...]} of evidence lines after each kind's last move.
function routeWindows(log) {
  const windows = Object.create(null);
  for (const line of routeTextLines(log)) {
    const moved = MOVED_LINE.exec(line);
    if (moved) {
      windows[moved[2]] = [];
      continue;
    }
    const evidence = EVIDENCE_LINE.exec(line);
    if (evidence) {
      if (!(evidence[3] in windows)) windows[evidence[3]] = [];
      windows[evidence[3]].push([evidence[2], evidence[5]]);
    }
  }
  return windows;
}

function routeWholeNumber(name, value) {
  if (!/^[1-9][0-9]*$/.test(value)) {
    process.stderr.write(`routing: ${name} must be a whole number above 0, not '${value}'\n`);
    process.exit(2);
  }
  return parseInt(value, 10);
}

function cmdRoutelearn(plugin, project, log, runPath, runId, date, raiseAfter, lowerAfter) {
  raiseAfter = routeWholeNumber("raise_after", raiseAfter);
  lowerAfter = routeWholeNumber("lower_after", lowerAfter);
  // both files are committed, so a clone may hold either as a link to a file outside the repo
  for (const p of [project, log]) {
    let st = null;
    try { st = fs.lstatSync(p); } catch (e) { st = null; }
    if (st && !st.isFile()) {
      process.stderr.write(`routing: ${p} is not a regular file; nothing was written\n`);
      process.exit(1);
    }
  }
  const rmap = routeRequire(plugin, project);
  const byKind = routeSpawnsByKind(runPath, rmap.kinds);
  if (!Object.keys(byKind).length) return;
  const evidence = [];
  for (const kind of KINDS) {
    if (!(kind in byKind)) continue;
    const group = byKind[kind];
    const tokens = group.unknown ? "unknown" : String(group.tokens);
    let line = `- ${date} ${runId} ${kind} ${routeName(rmap.kinds[kind].route)} ` +
      `${group.failed ? "fail" : "pass"} spawns=${group.count} tokens=${tokens}`;
    if (group.reasons.length) line += " — " + group.reasons.join("; ");
    evidence.push(line + "\n");
  }
  if (!isFilePath(log)) {
    routeAppend(log, ROUTE_LOG_HEAD);
  } else {
    const old = fs.readFileSync(log);
    if (old.length && old[old.length - 1] !== 0x0a) routeAppend(log, "\n");
  }
  routeAppend(log, evidence.join(""));

  const windows = routeWindows(log);
  const moves = [];
  for (const kind of KINDS) {
    const entry = rmap.kinds[kind];
    if (entry.pinned) continue;
    const window = windows[kind] || [];
    const fails = window.filter(([, outcome]) => outcome === "fail").map(([run]) => run);
    // the passes since the last move or the last fail, whichever is later
    let passes = [];
    for (const [run, outcome] of window) {
      if (outcome === "fail") passes = [];
      else passes.push(run);
    }
    let to, why;
    if (fails.length >= raiseAfter) {
      to = routeRaise(entry.route);
      why = `${fails.length} of ${window.length} runs failed (${fails.join(", ")})`;
    } else if (passes.length >= lowerAfter) {
      to = routeLower(entry.route);
      why = `${passes.length} passes in a row (${passes.join(", ")})`;
    } else {
      continue;
    }
    if (to === null) continue;
    const risk = [Math.max(entry.risk[0], to[0]), Math.max(entry.risk[1], to[1])];
    moves.push([kind, to, risk, `moved ${kind} ${routeName(entry.route)} -> ${routeName(to)}: ${why}`]);
  }
  if (!moves.length) return;

  let lines;
  if (rmap.path === plugin) {
    // the first move: the project's copy of the plugin's map, without the weights only it sets
    lines = rmap.lines.filter((line) => routeWords(line)[0] !== "weight");
    while (lines.length && lines[lines.length - 1].replace(/^[ \t]+|[ \t]+$/g, "") === "") lines.pop();
  } else {
    lines = rmap.lines.slice();
  }
  for (const [kind, to, risk] of moves) {
    const i = lines.findIndex((line) => routeWords(line)[0] === kind);
    if (i >= 0) lines[i] = routeRewrite(lines[i], to, risk);
  }
  const folder = path.dirname(project);
  if (folder) fs.mkdirSync(folder, { recursive: true });
  fs.writeFileSync(project, lines.join("\n") + "\n");
  routeAppend(log, moves.map(([, , , text]) => `- ${date} ${text}\n`).join(""));
  for (const [, , , text] of moves) console.log(text);
}

function cmdRoutereport(plugin, project, runPath) {
  const rmap = routeRequire(plugin, project);
  const byKind = routeSpawnsByKind(runPath);
  if (!Object.keys(byKind).length) {
    console.log("no routed spawns");
    return;
  }
  // measured against the strongest model there is, so the number does not shift with the map
  const strongest = MODELS[MODELS.length - 1];
  const topWeight = rmap.weights[strongest];
  let units = 0, baseline = 0, counted = 0;
  for (const kind of KINDS) {
    if (!(kind in byKind)) continue;
    const group = byKind[kind];
    const routes = [];
    for (const [model, effort, tokens] of group.spawns) {
      const name = `${model}/${effort}`;
      if (!routes.includes(name)) routes.push(name);
      const tier = routeTier(model);
      if (tokens === null || tier === null) continue;
      counted += 1;
      units += tokens * rmap.weights[MODELS[tier]];
      baseline += tokens * topWeight;
    }
    let tokens;
    if (group.unknown === group.count) tokens = "tokens unknown";
    else if (group.unknown) tokens = `${group.tokens} tokens, ${group.unknown} spawn${group.unknown === 1 ? "" : "s"} without a count`;
    else tokens = `${group.tokens} tokens`;
    console.log(`${kind}: ${group.count} spawn${group.count === 1 ? "" : "s"} at ${routes.join(", ")} — ${tokens}`);
  }
  if (counted === 0) {
    console.log("saved: unknown (no token counts)");
    return;
  }
  console.log(`cost: ${units} units against ${baseline} at ${strongest}`);
  if (baseline === 0) {
    console.log("saved: 0%");
    return;
  }
  // rounded half up in whole numbers, so both runtimes print the same percent
  console.log(`saved: ${Math.floor((200 * (baseline - units) + baseline) / (2 * baseline))}%`);
}

function cmdRouteweights(plugin) {
  const [lines, , weights, errors] = routeParse(plugin, "weights");
  if (lines !== null) {
    for (const model of MODELS) if (!(model in weights)) errors.push(`routing map ${plugin}: missing weight for ${model}`);
  }
  if (errors.length) {
    for (const error of errors) process.stderr.write(error + "\n");
    process.exit(1);
  }
  for (const model of MODELS) console.log(`${model} ${weights[model]}`);
}

// --- route hint (UserPromptSubmit hook) ---------------------------------------
// Reads the human's prompt, guesses its kind and risk with the word lists below, and prints that
// kind's route as one JSON line for the mod that switches the session. Any error or unmet condition
// ends silently: the hook must never block or break a prompt. The tables are identical in idleflow.py.
// Prompt text is lower-cased and every character other than a-z and 0-9 becomes a space, so the
// phrases are written that way ("people s data"); a phrase matches whole words only.

const HINT_CHAT = [
  "hi", "hello", "hey", "thanks", "thank you", "thx", "cheers", "good morning", "good evening",
  "how are you", "status", "what s the status", "how is it going", "how s it going", "are you done",
  "is it done", "where are we", "progress"
];
const HINT_CHAT_MAX_WORDS = 8;
const HINT_RISK_ONLY_KIND = "build"; // a risk word with no kind word still reads as work
const HINT_KINDS = [
  ["search", [
    "find", "where is", "where are", "where do", "locate", "search", "grep", "look for", "which file",
    "which files", "list all", "show me where"
  ]],
  ["check", [
    "check", "verify", "validate", "confirm", "lint", "typecheck", "run the tests", "run tests",
    "does it work", "do the tests pass", "is it passing", "still pass"
  ]],
  ["mechanical", [
    "rename", "reformat", "format", "bump", "typo", "typos", "move", "sort", "indent", "regenerate",
    "replace all", "find and replace", "update the version"
  ]],
  ["research", [
    "research", "compare", "investigate", "evaluate", "alternatives", "which library", "best way",
    "pros and cons", "look into", "explore", "survey", "benchmark", "why does", "why is"
  ]],
  ["write", [
    "write up", "document", "documentation", "docs", "readme", "changelog", "release notes", "explain",
    "summary", "summarise", "summarize", "draft", "blog", "email", "announcement", "description"
  ]],
  ["build", [
    "implement", "build", "add", "create", "fix", "bug", "feature", "refactor", "function", "endpoint",
    "component", "support", "integrate", "handle", "write a", "make it"
  ]],
  ["plan", [
    "plan", "design", "architecture", "architect", "approach", "strategy", "roadmap", "spec",
    "break down", "how should we", "how should i", "trade off", "tradeoff", "tradeoffs", "decide"
  ]],
  ["review", [
    "review", "audit", "critique", "look over", "feedback on", "code review", "pull request", "diff",
    "sanity check"
  ]],
];
const HINT_RISKS = [
  ["money", [
    "payment", "payments", "billing", "invoice", "invoices", "refund", "refunds", "pricing", "price",
    "prices", "stripe", "paypal", "subscription", "subscriptions", "checkout", "payout", "payouts",
    "money", "wallet", "bank", "transaction", "transactions", "tax", "ledger", "credit card",
    "charge the", "charges"
  ]],
  ["security", [
    "security", "auth", "authentication", "authorization", "login", "password", "passwords", "secret",
    "secrets", "api key", "api keys", "access token", "refresh token", "credentials", "encryption",
    "encrypt", "decrypt", "permission", "permissions", "oauth", "jwt", "csrf", "xss", "sql injection",
    "vulnerability", "cve", "2fa", "mfa", "sso", "tls", "ssl", "certificate"
  ]],
  ["data loss", [
    "drop table", "drop", "delete", "deleting", "destroy", "drop database", "drop column", "truncate", "migration", "migrations", "migrate",
    "wipe", "purge", "backup", "backups", "restore", "data loss", "delete data", "delete the database",
    "delete records", "delete rows", "delete users", "production data", "prod data", "rm rf"
  ]],
  ["other people's data", [
    "personal data", "pii", "gdpr", "ccpa", "hipaa", "user data", "customer data", "customers data",
    "people s data", "privacy", "email addresses", "phone numbers", "medical", "health records",
    "patient", "patients"
  ]],
  ["irreversible", [
    "irreversible", "production", "prod", "cannot be undone", "can t be undone", "permanent", "permanently", "force push",
    "reset hard", "deploy", "deploy to production", "go live", "publish", "send emails", "send email",
    "notify users", "mass email", "revoke", "rotate keys"
  ]],
];

// The prompt lower-cased, with every run of characters other than a-z and 0-9 one space,
// and a space at each end, so " <phrase> " finds whole words.
function hintText(prompt) {
  let out = "";
  for (const ch of prompt.toLowerCase()) out += (ch >= "a" && ch <= "z") || (ch >= "0" && ch <= "9") ? ch : " ";
  return " " + out.replace(/ +/g, " ").replace(/^ +| +$/g, "") + " ";
}

function hintHits(text, phrases) {
  let count = 0;
  for (const phrase of phrases) if (text.includes(" " + phrase + " ")) count += 1;
  return count;
}

// [kind, risk class or null], or null when nothing in the prompt says what kind it is
// and nothing in it carries a risk.
function hintClassify(prompt) {
  const text = hintText(prompt);
  let risk = null;
  for (const [name, phrases] of HINT_RISKS) {
    if (hintHits(text, phrases)) {
      risk = name;
      break;
    }
  }
  let best = null, bestHits = 0;
  for (const [kind, phrases] of HINT_KINDS) {
    const hits = hintHits(text, phrases);
    if (hits > bestHits) {
      best = kind;
      bestHits = hits;
    }
  }
  const trimmed = text.replace(/^ +| +$/g, "");
  const words = trimmed ? trimmed.split(" ").length : 0;
  if (best === null && words <= HINT_CHAT_MAX_WORDS && hintHits(text, HINT_CHAT)) best = "chat";
  if (best === null && risk !== null) best = HINT_RISK_ONLY_KIND;
  if (best === null) return null;
  return [best, risk];
}

// KEY=VALUE pairs of an idleflow.conf, read as text and never run.
function hintConf(p) {
  const values = {};
  for (let line of routeTextLines(p)) {
    line = line.replace(/^[ \t]+|[ \t]+$/g, "");
    if (!line || line.startsWith("#") || !line.includes("=")) continue;
    const at = line.indexOf("=");
    let key = line.slice(0, at).replace(/^[ \t]+|[ \t]+$/g, "");
    if (key.startsWith("export ")) key = key.slice("export ".length).replace(/^[ \t]+|[ \t]+$/g, "");
    let value = line.slice(at + 1).replace(/^[ \t]+|[ \t]+$/g, "");
    if (value.length >= 2 && value[0] === value[value.length - 1] && (value[0] === '"' || value[0] === "'")) {
      value = value.slice(1, -1);
    } else {
      value = value.split(" #")[0].replace(/^[ \t]+|[ \t]+$/g, "");
    }
    values[key] = value;
  }
  return values;
}

// The route for this prompt as an object of fields in a fixed order; an empty object when routing
// is on but the prompt fits no kind (the mod then keeps the last route); null when routing is off.
function hintRoute(payload, pluginRoot) {
  const prompt = payload.prompt;
  if (typeof prompt !== "string") return null;
  const cwd = payload.cwd || process.cwd();
  if (typeof cwd !== "string") return null;
  const root = repoRoot(winPath(cwd));
  if (root === null) return null;
  const conf = path.join(root, ".idleflow", "idleflow.conf");
  if (!isFilePath(conf) || hintConf(conf).ROUTING !== "on") return null;
  const rmap = routeLoad(path.join(pluginRoot, "config", "routing.conf"), path.join(root, ".idleflow", "routing.conf"));
  if (rmap.errors.length) return null;
  if (prompt.replace(/^[ \t\r\n]+/, "").startsWith("/")) return {};
  const found = hintClassify(prompt);
  if (found === null) return {};
  const [kind, risk] = found;
  const entry = rmap.kinds[kind];
  const route = risk ? entry.risk : entry.route;
  return { kind, risk: risk ? "high" : "low", class: risk || "", model: MODELS[route[0]], effort: EFFORTS[route[1]], pinned: entry.pinned };
}

function cmdRoutehint(pluginRoot) {
  try {
    const payload = JSON.parse(fs.readFileSync(0).toString("utf8"));
    if (!isObj(payload)) return;
    const route = hintRoute(payload, pluginRoot);
    if (route === null) return;
    process.stdout.write(JSON.stringify(route) + "\n");
  } catch {}
}
// --- context use ------------------------------------------------------------------------------
// The context hook (UserPromptSubmit and Stop) measures how full the session's context window is
// from its own transcript: the latest assistant turn's input, cache-read and cache-written tokens,
// against the window of the model the session runs. One line per firing goes to
// <repo>/.idleflow/context/<session id>.log; from the warn share up it tells the session to hand off.

// Python's str.splitlines(), str.split() and str.isdigit() on ASCII digits, so both runtimes read a
// file the same way.
const PY_LINES = /\r\n|[\n\r\v\f\x1c-\x1e\x85\u2028\u2029]/;
const PY_SPACE = /[\t\n\v\f\r\x1c-\x1f \x85\xa0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+/;
function pyLines(text) {
  const lines = text.split(PY_LINES);
  if (lines.length && lines[lines.length - 1] === "") lines.pop();
  return lines;
}
function pyWords(text) {
  return text.split(PY_SPACE).filter((w) => w !== "");
}
function pyDigits(s) {
  return /^[0-9]+$/.test(s);
}
// A JSON number written with a fraction or exponent, which Python reads as a float, not an int.
class PyFloat {
  constructor(v) {
    this.v = v;
  }
}
function pyJson(text) {
  return JSON.parse(text, (k, v, c) => (typeof v === "number" && c && typeof c.source === "string" && /[.eE]/.test(c.source) ? new PyFloat(v) : v));
}
function pyTruthy(v) {
  if (v instanceof PyFloat) return v.v !== 0;
  if (Array.isArray(v)) return v.length > 0;
  if (isObj(v)) return Object.keys(v).length > 0;
  return !!v;
}
// str() of a JSON value that is known to be truthy
function pyStr(v) {
  if (typeof v === "string") return v;
  if (v === true) return "True";
  if (v instanceof PyFloat) return String(v.v);
  return String(v);
}

function ctxGlob(pattern, text) {
  // only * is special, so a pattern can name a [1m] suffix as it is written
  // escapes only what is special outside a class: under the u flag any other escape is an error
  const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const rx = new RegExp("^" + pattern.toLowerCase().split("*").map(esc).join("[^\\n]*") + "\\n?$", "u");
  return rx.test(text.toLowerCase());
}

// warn share and window lines: a later file's warn replaces, its window lines go first.
function ctxConf(paths) {
  let warn = 70, windows = [];
  for (const p of paths) {
    let lines;
    try {
      lines = pyLines(attrRead(p));
    } catch {
      continue;
    }
    const mine = [];
    for (const line of lines) {
      const f = pyWords(line);
      if (!f.length || f[0].startsWith("#")) continue;
      if (f[0] === "warn" && f.length === 2 && pyDigits(f[1])) warn = parseInt(f[1], 10);
      else if (f[0] === "window" && f.length === 3 && pyDigits(f[2])) mine.push([f[1], parseInt(f[2], 10)]);
    }
    windows = mine.concat(windows);
  }
  return [warn, windows];
}

// the model the session's settings pin, project settings before the user's.
function ctxPinned(project) {
  const user = process.env.CLAUDE_CONFIG_DIR || path.join(require("os").homedir(), ".claude");
  for (const p of [path.join(project, ".claude", "settings.local.json"), path.join(project, ".claude", "settings.json"),
    path.join(winPath(user), "settings.json")]) {
    let m;
    try {
      const o = load(p);
      if (!isObj(o)) continue;
      m = o.model;
    } catch {
      continue;
    }
    if (typeof m === "string" && m) return m;
  }
  return "";
}

// [tokens, model] of the latest assistant turn that carries usage, read from the file's end.
function ctxLastTurn(transcript) {
  let data;
  try {
    const fd = fs.openSync(transcript, "r");
    try {
      const size = fs.fstatSync(fd).size;
      const start = Math.max(0, size - 4 * 1024 * 1024);
      const buf = Buffer.alloc(size - start);
      let got = 0;
      while (got < buf.length) {
        const n = fs.readSync(fd, buf, got, buf.length - got, start + got);
        if (n <= 0) break;
        got += n;
      }
      data = buf.subarray(0, got).toString("utf8");
    } finally {
      fs.closeSync(fd);
    }
  } catch {
    return null;
  }
  const lines = pyLines(data);
  for (let i = lines.length - 1; i >= 0; i--) {
    const line = lines[i];
    // compacted after the latest turn: its size no longer holds
    if (line.includes('"compact_boundary"')) {
      try {
        const b = pyJson(line);
        if (isObj(b) && b.subtype === "compact_boundary") return null;
      } catch {}
    }
    if (!line.includes('"assistant"') || !line.includes('"usage"')) continue;
    let row;
    try {
      row = pyJson(line);
    } catch {
      continue;
    }
    const msg = isObj(row) && row.type === "assistant" ? row.message : null;
    const use = isObj(msg) ? msg.usage : null;
    // a turn Claude Code wrote itself (an error or an interrupt) carries no usage
    if (!isObj(use) || (pyTruthy(msg.model) ? pyStr(msg.model) : "") === "<synthetic>") continue;
    let n = 0;
    for (const k of ["input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"]) {
      const v = use[k];
      if (typeof v === "boolean") n += v ? 1 : 0;
      else if (typeof v === "number") n += v;
    }
    if (n <= 0) continue;
    return [n, pyTruthy(msg.model) ? pyStr(msg.model) : ""];
  }
  return null;
}

function cmdContexthook(pluginConf) {
  try {
    const payload = JSON.parse(fs.readFileSync(0).toString("utf8"));
    if (!isObj(payload)) return;
    let project = process.env.CLAUDE_PROJECT_DIR || repoRoot(winPath(pyTruthy(payload.cwd) ? payload.cwd : process.cwd()));
    if (!project) return;
    project = winPath(project);
    // only where idleflow is set up; the hook is registered nowhere else
    let isDir = false;
    try {
      isDir = fs.statSync(path.join(project, ".idleflow")).isDirectory();
    } catch {}
    if (!isDir) return;
    const tp = payload.transcript_path;
    const turn = typeof tp === "string" && tp ? ctxLastTurn(winPath(tp)) : null;
    if (turn === null) return;
    const [used, model] = turn;
    const [warn, windows] = ctxConf([pluginConf, path.join(project, ".idleflow", "context.conf")]);
    let window = 0;
    const env = process.env.CLAUDE_CONTEXT_WINDOW || "";
    if (pyDigits(env) && parseInt(env, 10) > 0) {
      window = parseInt(env, 10);
    } else {
      // the settings' pin first, so a long-context form is seen, but only when it names the model the
      // session runs: a /model or --model choice since then wins
      let pin = ctxPinned(project);
      const base = pin.replace(/\[[^\]]*\]$/u, "").trim().toLowerCase();
      if (base === pin.trim().toLowerCase() || !base || (model && !model.toLowerCase().includes(base))) pin = "";
      for (const cand of [pin, model].filter((m) => m)) {
        const found = windows.find(([p]) => ctxGlob(p, cand));
        const hit = found ? found[1] : 0;
        if (hit) {
          window = hit;
          break;
        }
      }
    }
    if (window <= 0) return;
    // integer floor division, as Python's //
    const a = used * 100;
    let pct = Math.floor(a / window);
    if (pct * window > a) pct--;
    else if ((pct + 1) * window <= a) pct++;
    const event = pyTruthy(payload.hook_event_name) ? pyStr(payload.hook_event_name) : "?";
    const sid = (pyTruthy(payload.session_id) ? pyStr(payload.session_id) : "unknown").replace(/[^A-Za-z0-9_.-]/gu, "_");
    const logdir = path.join(project, ".idleflow", "context");
    fs.mkdirSync(logdir, { recursive: true });
    // the folder keeps itself out of git in every clone, the ones that never ran install too
    const ign = path.join(logdir, ".gitignore");
    if (!fs.existsSync(ign)) fs.writeFileSync(ign, "*\n");
    const d = new Date();
    const two = (x) => String(x).padStart(2, "0");
    const stamp = `${String(d.getFullYear()).padStart(4, "0")}-${two(d.getMonth() + 1)}-${two(d.getDate())}T${two(d.getHours())}:${two(d.getMinutes())}:${two(d.getSeconds())}`;
    fs.appendFileSync(path.join(logdir, sid + ".log"), `${stamp} ${event} ${pct}% (${used} tokens, window ${window}, ${model || "unknown-model"})\n`);
    // a week after its last line, a session's log goes
    const old = Date.now() / 1000 - 7 * 86400;
    for (const name of fs.readdirSync(logdir)) {
      const p = path.join(logdir, name);
      try {
        if (name.endsWith(".log") && fs.statSync(p).mtimeMs / 1000 < old) fs.unlinkSync(p);
      } catch {}
    }
    if (pct < warn) return;
    const msg = `Context at ${pct}% (${used} of ${window} tokens). Finish the step you are on, write the handoff ` +
      "(/idleflow:endsession), and go on in a fresh session.";
    const out = { systemMessage: msg };
    if (event === "UserPromptSubmit") out.hookSpecificOutput = { hookEventName: "UserPromptSubmit", additionalContext: msg };
    process.stdout.write(JSON.stringify(out) + "\n");
  } catch {}
}

// repr() of a str, as Python writes it in a message
function pyRepr(s) {
  const q = s.includes("'") && !s.includes('"') ? '"' : "'";
  let out = q;
  for (const ch of s) {
    const c = ch.codePointAt(0);
    if (ch === q || ch === "\\") out += "\\" + ch;
    else if (ch === "\n") out += "\\n";
    else if (ch === "\r") out += "\\r";
    else if (ch === "\t") out += "\\t";
    else if (c < 0x20 || (c >= 0x7f && c < 0xa0)) out += "\\x" + c.toString(16).padStart(2, "0");
    else out += ch;
  }
  return out + q;
}
// what Python's `for x in (v or [])` walks for a JSON value; a number or true is not iterable
function pyIter(v) {
  if (!pyTruthy(v)) return [];
  if (Array.isArray(v)) return v;
  if (typeof v === "string") return Array.from(v);
  if (isObj(v) && !(v instanceof PyFloat)) return Object.keys(v);
  throw new TypeError("not iterable");
}

// add (exit 0, prints added|present), remove (prints removed|absent) or has (exit 0 or 1) the
// command as a hook on UserPromptSubmit and Stop in a Claude Code settings file.
function cmdSettingshook(p, action, command) {
  let obj;
  try {
    obj = fs.existsSync(p) && fs.statSync(p).size > 0 ? load(p) : {};
  } catch {
    process.stderr.write(`settings: ${p} is not valid JSON\n`);
    process.exit(2);
  }
  if (!isObj(obj)) {
    process.stderr.write(`settings: ${p} is not a JSON object\n`);
    process.exit(2);
  }
  const hooks = isObj(obj.hooks) ? obj.hooks : {};
  const holds = (group) => isObj(group) && pyIter(group.hooks).some((h) => isObj(h) && h.command === command);
  const events = ["UserPromptSubmit", "Stop"];
  const present = events.filter((e) => pyIter(hooks[e]).filter(() => Array.isArray(hooks[e])).some(holds));
  if (action === "has") process.exit(present.length === events.length ? 0 : 1);
  if (action === "add") {
    if (present.length === events.length) {
      console.log("present");
      return;
    }
    for (const e of events) {
      if (present.includes(e)) continue;
      const groups = Array.isArray(hooks[e]) ? hooks[e] : [];
      groups.push({ hooks: [{ type: "command", command, timeout: 10 }] });
      hooks[e] = groups;
    }
    obj.hooks = hooks;
    console.log("added");
  } else if (action === "remove") {
    if (!present.length) {
      console.log("absent");
      return;
    }
    // only this command goes: other hooks in the same group stay, and a group or an event is dropped
    // only when nothing is left in it
    for (const e of events) {
      const groups = [];
      for (let g of pyIter(hooks[e])) {
        if (holds(g)) {
          g = Object.assign({}, g);
          g.hooks = pyIter(g.hooks).filter((h) => !(isObj(h) && h.command === command));
          if (!g.hooks.length) continue;
        }
        groups.push(g);
      }
      if (groups.length) hooks[e] = groups;
      else delete hooks[e];
    }
    if (Object.keys(hooks).length) obj.hooks = hooks;
    else delete obj.hooks;
    console.log("removed");
  } else {
    process.stderr.write(`settings: unknown action ${pyRepr(String(action))}\n`);
    process.exit(2);
  }
  fs.mkdirSync(path.dirname(path.resolve(p)), { recursive: true });
  save(p, obj);
}
const table = { get: cmdGet, set: cmdSet, inc: cmdInc, finish: cmdFinish, own: cmdOwn, gate: cmdGate, guard: cmdGuard, killguard: cmdKillguard, attribution: cmdAttribution, detach: cmdDetach, entries: cmdEntries, unowned: cmdUnowned, outside: cmdOutside, clip: cmdClip, "port-free": cmdPortFree, routemap: cmdRoutemap, routelearn: cmdRoutelearn, routereport: cmdRoutereport, routeweights: cmdRouteweights, routehint: cmdRoutehint, contexthook: cmdContexthook, settingshook: cmdSettingshook };
const [cmd, ...args] = process.argv.slice(2);
if (!cmd || !(cmd in table)) {
  process.stderr.write(`idleflow.js: unknown subcommand ${JSON.stringify(cmd)}\n`);
  process.exit(1);
}
table[cmd](...args);
