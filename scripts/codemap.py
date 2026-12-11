#!/usr/bin/env python3
"""The code map: every function, class and method of a repo, what each calls and imports, in SQLite.

idleflow-run.sh code-map runs it, on the private environment that holds the tree-sitter parsers when
it is installed (14 languages), else on idleflow's own Python, which maps Python files with `ast`.

  codemap.py query <root> <db> where|who-calls|uses <name>   NUL-separated repo paths on stdin
  codemap.py needs                                           NUL-separated repo paths on stdin; a
                                                             "<language> <package to install>" line
                                                             per language among them it cannot map,
                                                             after a "- <package>" line for what all need

A query first reparses the files whose size or time changed, so the map is never older than the files.
Calls are matched by name alone: a hit is a lead to confirm by reading the file. A function passed
without being called is not seen. Files are only read and parsed, never run, in a child process.
"""
import ast
import importlib
import importlib.util
import json
import os
import queue
import random
import re
import sqlite3
import stat
import subprocess
import sys
import threading
import time
import warnings

VERSION = 2
MAX_BYTES = 1000000   # a larger file is not read
MAX_LINES = 80        # of an answer
FILE_SECONDS = 5      # to read one file
TRIES = 3             # at a file that took longer, or ended its reader, before it counts as unreadable
TOTAL_SECONDS = 60    # to bring the map up to date, well under an agent's command limit
BATCH = 50            # files stored at a time

# <language>: the parser's module, its function, the file endings, and the patterns. In a pattern,
# @function/@class/@method is a definition and @name its name, @call a called name, @import a name
# imported. Each is compiled alone, so one a parser's version does not know costs only itself.
JS = [
    "(function_declaration name: (identifier) @name) @function",
    "(generator_function_declaration name: (identifier) @name) @function",
    "(variable_declarator name: (identifier) @name value: [(arrow_function) (function_expression)]) @function",
    "(method_definition name: (property_identifier) @name) @method",
    "(call_expression function: (identifier) @call)",
    "(call_expression function: (member_expression property: (property_identifier) @call))",
    "(new_expression constructor: (identifier) @call)",
    "(jsx_opening_element name: (identifier) @call)",
    "(jsx_self_closing_element name: (identifier) @call)",
    "(import_statement source: (string (string_fragment) @import))",
    "(import_specifier name: (identifier) @import)",
    "(import_clause (identifier) @import)",
    "(export_statement source: (string (string_fragment) @import))",
]
TS = JS + [
    "(class_declaration name: (type_identifier) @name) @class",
    "(abstract_class_declaration name: (type_identifier) @name) @class",
    "(interface_declaration name: (type_identifier) @name) @class",
    "(type_alias_declaration name: (type_identifier) @name) @class",
    "(enum_declaration name: (identifier) @name) @class",
]
C = [
    "(function_definition declarator: (function_declarator declarator: (identifier) @name)) @function",
    "(function_definition declarator: (pointer_declarator declarator: (function_declarator declarator: (identifier) @name))) @function",
    "(struct_specifier name: (type_identifier) @name body: (_)) @class",
    "(enum_specifier name: (type_identifier) @name body: (_)) @class",
    "(call_expression function: (identifier) @call)",
    "(call_expression function: (field_expression field: (field_identifier) @call))",
    "(preproc_include path: (_) @import)",
]
LANGUAGES = {
    "python": ("tree_sitter_python", "language", (".py", ".pyi"), [
        "(function_definition name: (identifier) @name) @function",
        "(class_definition name: (identifier) @name) @class",
        "(call function: (identifier) @call)",
        "(call function: (attribute attribute: (identifier) @call))",
        "(import_statement name: (dotted_name) @import)",
        "(import_statement name: (aliased_import name: (dotted_name) @import))",
        "(import_from_statement module_name: (_) @import)",
        "(import_from_statement name: (dotted_name) @import)",
        "(import_from_statement name: (aliased_import name: (dotted_name) @import))",
    ]),
    "javascript": ("tree_sitter_javascript", "language", (".js", ".jsx", ".mjs", ".cjs"),
                   JS + ["(class_declaration name: (identifier) @name) @class"]),
    "typescript": ("tree_sitter_typescript", "language_typescript", (".ts", ".mts", ".cts"), TS),
    "tsx": ("tree_sitter_typescript", "language_tsx", (".tsx",), TS),
    "go": ("tree_sitter_go", "language", (".go",), [
        "(function_declaration name: (identifier) @name) @function",
        "(method_declaration name: (field_identifier) @name) @method",
        "(type_spec name: (type_identifier) @name) @class",
        "(call_expression function: (identifier) @call)",
        "(call_expression function: (selector_expression field: (field_identifier) @call))",
        "(import_spec path: (interpreted_string_literal) @import)",
    ]),
    "rust": ("tree_sitter_rust", "language", (".rs",), [
        "(function_item name: (identifier) @name) @function",
        "(struct_item name: (type_identifier) @name) @class",
        "(enum_item name: (type_identifier) @name) @class",
        "(trait_item name: (type_identifier) @name) @class",
        "(macro_definition name: (identifier) @name) @function",
        "(call_expression function: (identifier) @call)",
        "(call_expression function: (field_expression field: (field_identifier) @call))",
        "(call_expression function: (scoped_identifier name: (identifier) @call))",
        "(macro_invocation macro: (identifier) @call)",
        "(use_declaration argument: (_) @import)",
    ]),
    "java": ("tree_sitter_java", "language", (".java",), [
        "(method_declaration name: (identifier) @name) @method",
        "(constructor_declaration name: (identifier) @name) @method",
        "(class_declaration name: (identifier) @name) @class",
        "(interface_declaration name: (identifier) @name) @class",
        "(enum_declaration name: (identifier) @name) @class",
        "(record_declaration name: (identifier) @name) @class",
        "(method_invocation name: (identifier) @call)",
        "(object_creation_expression type: (type_identifier) @call)",
        "(import_declaration (scoped_identifier) @import)",
    ]),
    "c": ("tree_sitter_c", "language", (".c", ".h"), C),
    "cpp": ("tree_sitter_cpp", "language", (".cc", ".cpp", ".cxx", ".hh", ".hpp", ".hxx"), C + [
        "(function_definition declarator: (function_declarator declarator: (field_identifier) @name)) @method",
        "(function_definition declarator: (function_declarator declarator: (qualified_identifier name: (identifier) @name))) @method",
        "(class_specifier name: (type_identifier) @name body: (_)) @class",
        "(call_expression function: (qualified_identifier name: (identifier) @call))",
        "(new_expression type: (type_identifier) @call)",
    ]),
    "csharp": ("tree_sitter_c_sharp", "language", (".cs",), [
        "(method_declaration name: (identifier) @name) @method",
        "(constructor_declaration name: (identifier) @name) @method",
        "(local_function_statement name: (identifier) @name) @function",
        "(class_declaration name: (identifier) @name) @class",
        "(interface_declaration name: (identifier) @name) @class",
        "(struct_declaration name: (identifier) @name) @class",
        "(record_declaration name: (identifier) @name) @class",
        "(enum_declaration name: (identifier) @name) @class",
        "(invocation_expression function: (identifier) @call)",
        "(invocation_expression function: (member_access_expression name: (identifier) @call))",
        "(object_creation_expression type: (identifier) @call)",
        "(using_directive [(identifier) (qualified_name)] @import)",
    ]),
    "ruby": ("tree_sitter_ruby", "language", (".rb", ".rake"), [
        "(method name: (_) @name) @method",
        "(singleton_method name: (_) @name) @method",
        "(class name: (constant) @name) @class",
        "(module name: (constant) @name) @class",
        "(call method: (identifier) @call)",
        "(call receiver: (constant) @call method: (identifier) @_new (#eq? @_new \"new\"))",
    ]),
    "php": ("tree_sitter_php", "language_php", (".php",), [
        "(function_definition name: (name) @name) @function",
        "(method_declaration name: (name) @name) @method",
        "(class_declaration name: (name) @name) @class",
        "(interface_declaration name: (name) @name) @class",
        "(trait_declaration name: (name) @name) @class",
        "(function_call_expression function: (name) @call)",
        "(member_call_expression name: (name) @call)",
        "(scoped_call_expression name: (name) @call)",
        "(object_creation_expression (name) @call)",
        "(namespace_use_clause (qualified_name) @import)",
    ]),
    "bash": ("tree_sitter_bash", "language", (".sh", ".bash"), [
        "(function_definition name: (word) @name) @function",
        "(command name: (command_name (word) @call))",
    ]),
    "kotlin": ("tree_sitter_kotlin", "language", (".kt", ".kts"), [
        "(function_declaration name: (identifier) @name) @function",
        "(class_declaration name: (identifier) @name) @class",
        "(object_declaration name: (identifier) @name) @class",
        "(call_expression . (identifier) @call)",
        "(call_expression . (navigation_expression (identifier) @call .))",
        "(import (qualified_identifier) @import)",
    ]),
    "swift": ("tree_sitter_swift", "language", (".swift",), [
        "(function_declaration name: (simple_identifier) @name) @function",
        "(class_declaration name: (type_identifier) @name) @class",
        "(protocol_declaration name: (type_identifier) @name) @class",
        "(call_expression . (simple_identifier) @call)",
        "(call_expression . (navigation_expression suffix: (navigation_suffix suffix: (simple_identifier) @call)))",
        "(import_declaration (identifier) @import)",
    ]),
}
# The one version of each parser that is installed: these, and no other, have been tested here.
BINDING = "tree-sitter==0.26.1"
PACKAGES = {
    "tree_sitter_bash": "0.25.1", "tree_sitter_c": "0.24.2", "tree_sitter_c_sharp": "0.24.0", "tree_sitter_cpp": "0.23.4",
    "tree_sitter_go": "0.25.0", "tree_sitter_java": "0.23.5", "tree_sitter_javascript": "0.25.0", "tree_sitter_kotlin": "1.1.0",
    "tree_sitter_php": "0.25.2", "tree_sitter_python": "0.25.0", "tree_sitter_ruby": "0.23.1", "tree_sitter_rust": "0.24.2",
    "tree_sitter_swift": "0.7.4", "tree_sitter_typescript": "0.23.2",
}
ENDINGS = {end: lang for lang, spec in LANGUAGES.items() for end in spec[2]}
# source the map has no patterns for: named, so that its absence from an answer is never read as "no callers"
UNMAPPED = {
    ".vue": "vue", ".svelte": "svelte", ".astro": "astro", ".scala": "scala", ".lua": "lua", ".dart": "dart",
    ".ex": "elixir", ".exs": "elixir", ".erl": "erlang", ".hs": "haskell", ".clj": "clojure", ".m": "objective-c",
    ".pl": "perl", ".pm": "perl", ".r": "r", ".jl": "julia", ".groovy": "groovy", ".ps1": "powershell", ".sql": "sql",
    ".zig": "zig", ".nim": "nim", ".vb": "visual basic", ".fs": "f#", ".gd": "gdscript",
}
LOADED = {}


def clean(text):
    """One printable line of at most 100 characters: the repo's text must not pass for this tool's own."""
    text = "".join(c for c in " ".join(text.split()) if c.isprintable())
    return text if len(text) <= 100 else text[:97] + "..."


def last_part(text):
    """The name an import ends with: a.b.c, ./a/b.js, crate::a::b and <a/b.h> all give their last part."""
    text = re.sub(r"\.(js|jsx|ts|tsx|mjs|cjs|h|hh|hpp|php|rb)$", "", text.strip("\"'<>` \t\n;"))
    parts = [p for p in re.split(r"[./\\:]+", text) if p]
    return parts[-1] if parts else ""


def installed(lang):
    """Whether a language's parser is there, without loading it."""
    return bool(importlib.util.find_spec("tree_sitter") and importlib.util.find_spec(LANGUAGES[lang][0]))


def can_map(lang):
    return lang == "python" or installed(lang)


def load(lang):
    """The (parser, query cursor) of a language, or None when its parser is not installed."""
    if lang not in LOADED:
        LOADED[lang] = None
        module, function, _, patterns = LANGUAGES[lang]
        try:
            ts = importlib.import_module("tree_sitter")
            language = ts.Language(getattr(importlib.import_module(module), function)())
        except (ImportError, AttributeError, ValueError, TypeError):
            return None
        good = []
        for pattern in patterns:
            try:
                ts.Query(language, pattern)
            except Exception:  # each binding version has its own error class
                continue
            good.append(pattern)
        if good:
            LOADED[lang] = (ts.Parser(language), ts.QueryCursor(ts.Query(language, "\n".join(good))))
    return LOADED[lang]


# --- reading one file (only ever in the child process, below) ---


def nest(defs):
    """Give each (start, end, name, kind, line) the dotted name of what it sits in, its nearest 10 names at most."""
    out, stack = [], []
    for start, end, name, kind, line in sorted(defs, key=lambda d: (d[0], -d[1])):
        while stack and stack[-1][0] <= start:
            stack.pop()
        qual = ".".join([s[1] for s in stack[-9:]] + [name])
        if kind == "function" and stack and stack[-1][2] == "class":
            kind = "method"
        out.append((start, end, name, qual, kind, line))
        stack.append((end, name, kind))
    return out


def attach(defs, refs):
    """Each (position, name, full, type, line) with the dotted name of the innermost definition around it."""
    out, stack, i = [], [], 0
    for pos, name, full, kind, line in sorted(refs):
        while i < len(defs) and defs[i][0] <= pos:
            stack.append(defs[i])
            i += 1
        # what ended before this point ended before every later one too
        while stack and stack[-1][1] <= pos:
            stack.pop()
        out.append((line, stack[-1][3] if stack else "", name, full, kind))
    return out


def parse_tree_sitter(lang, data):
    parser, cursor = load(lang)
    defs, refs = [], []

    def text(node):
        return clean(data[node.start_byte:min(node.end_byte, node.start_byte + 400)].decode("utf-8", "replace"))

    for _, found in cursor.matches(parser.parse(data).root_node):
        name = found.get("name")
        for kind in ("function", "class", "method"):
            if kind in found and name:
                node = found[kind][0]
                defs.append((node.start_byte, node.end_byte, text(name[0]), kind, name[0].start_point[0] + 1))
        for kind in ("call", "import"):
            for node in found.get(kind, []):
                full = text(node)
                short = full if kind == "call" else last_part(full)
                if short:
                    refs.append((node.start_byte, short, full, kind, node.start_point[0] + 1))
    defs = nest(set(defs))
    return defs, attach(defs, set(refs))


def parse_ast(data):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tree = ast.parse(data)
    defs, refs = [], []

    def at(line, col):  # one number from a line and a column, so that nesting is judged as for the parsers
        return line * 2000000 + col

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            kind = "class" if isinstance(node, ast.ClassDef) else "function"
            defs.append((at(node.lineno, node.col_offset), at(node.end_lineno, node.end_col_offset), node.name, kind, node.lineno))
        elif isinstance(node, ast.Call):
            name = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
            if name:
                refs.append((at(node.lineno, node.col_offset), name, name, "call", node.lineno))
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [a.name for a in node.names]
            if isinstance(node, ast.ImportFrom) and node.module:
                names.append(node.module)
            for full in names:
                refs.append((at(node.lineno, node.col_offset), last_part(full) or full, full, "import", node.lineno))
    defs = nest(set(defs))
    return defs, attach(defs, set(refs))


def parse(path, lang):
    with open(path, "rb") as f:
        data = f.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        return None
    if installed(lang) and load(lang):
        return parse_tree_sitter(lang, data)
    return parse_ast(data) if lang == "python" else None


def child():
    """Read "<path> <language>" requests, one JSON line each, and answer each with one JSON line."""
    for line in sys.stdin.buffer:
        try:
            found = parse(*json.loads(line.decode("utf-8")))
        except (OSError, MemoryError):  # it may read another time
            found = False
        except Exception:  # whatever one file does, the next one is read
            found = None
        sys.stdout.write(json.dumps(found) + "\n")
        sys.stdout.flush()
    return 0


class Reader:
    """Files are read in a child process: one that hangs or crashes a parser costs that file alone."""

    process = None

    def start(self):
        self.process = subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), "parse"],
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.answers = queue.Queue()
        threading.Thread(target=self.listen, args=(self.process, self.answers), daemon=True).start()

    @staticmethod
    def listen(process, answers):
        for line in process.stdout:
            answers.put(line)
        answers.put(b"")

    def read(self, path, lang):
        """The file's (definitions, references), or None when it cannot be parsed, or False when it took
        too long or ended the process: that may be the machine, so it is tried again."""
        if self.process is None:
            self.start()
        try:
            self.process.stdin.write(json.dumps([path, lang]).encode("utf-8") + b"\n")
            self.process.stdin.flush()
            answer = self.answers.get(timeout=FILE_SECONDS)
        except (OSError, queue.Empty):
            answer = b""
        try:
            return json.loads(answer.decode("utf-8"))
        except ValueError:  # no answer, or one cut short
            self.stop()
            return False

    def stop(self):
        if self.process is not None:
            self.process.kill()
            self.process.wait()
            self.process = None


# --- the map ---


def connect(db):
    con = sqlite3.connect(db, timeout=30, isolation_level=None)
    try:
        con.execute("PRAGMA synchronous=OFF")
        # a map another version or another set of parsers made is thrown away
        made_by = "%d %s" % (VERSION, " ".join(sorted(x for x in LANGUAGES if installed(x))))
        con.execute("BEGIN IMMEDIATE")
        con.execute("CREATE TABLE IF NOT EXISTS meta (made_by TEXT)")
        if con.execute("SELECT made_by FROM meta").fetchone() != (made_by,):
            for table in ("files", "defs", "edges"):
                con.execute("DROP TABLE IF EXISTS " + table)
            con.execute("CREATE TABLE files (path TEXT PRIMARY KEY, mtime INTEGER, size INTEGER, state INTEGER)")
            con.execute("CREATE TABLE defs (path TEXT, name TEXT, qual TEXT, kind TEXT, line INTEGER)")
            con.execute("CREATE TABLE edges (path TEXT, line INTEGER, caller TEXT, name TEXT, full TEXT, kind TEXT)")
            for table, column in (("defs", "name"), ("defs", "path"), ("edges", "name"), ("edges", "path")):
                con.execute("CREATE INDEX %s_%s ON %s (%s)" % (table, column, table, column))
            con.execute("DELETE FROM meta")
            con.execute("INSERT INTO meta VALUES (?)", (made_by,))
        con.execute("COMMIT")
    except BaseException:
        con.close()
        raise
    return con


def known(con):
    """The files that need no reading until they change. A state is 1 read, 0 not readable, -n tried n times."""
    return {p: (m, s) for p, m, s in con.execute("SELECT path, mtime, size FROM files WHERE state >= 0")}


def refresh(con, root, paths):
    """Bring the map up to the files; returns what an answer must not be taken to cover, as short notes."""
    other, now = {}, {}
    for path in paths:
        end = os.path.splitext(path)[1].lower()
        lang = ENDINGS.get(end) or UNMAPPED.get(end)
        if not lang:
            continue
        try:
            st = os.lstat(os.path.join(root, path))
        except OSError:
            continue
        if not stat.S_ISREG(st.st_mode):
            continue
        if end in ENDINGS and can_map(lang):
            now[path] = (st.st_mtime_ns, st.st_size, lang)
        else:
            other[lang] = other.get(lang, 0) + 1

    def forget(path):
        for table in ("files", "defs", "edges"):
            con.execute("DELETE FROM %s WHERE path = ?" % table, (path,))

    old = known(con)
    gone = [r[0] for r in con.execute("SELECT path FROM files") if r[0] not in now]
    if gone:
        con.execute("BEGIN IMMEDIATE")
        for path in gone:
            forget(path)
        con.execute("COMMIT")
    # Queries that start together share the work: each takes the files in its own order, leaves out what
    # another has read meanwhile, and holds the lock only to store a few files, never while reading them.
    todo = [p for p in now if old.get(p) != now[p][:2]]
    random.shuffle(todo)

    def state_of(path):  # of the content there is now, None when it was never tried
        row = con.execute("SELECT state FROM files WHERE path = ? AND mtime = ? AND size = ?", (path,) + now[path][:2]).fetchone()
        return row[0] if row else None

    before = {p: state_of(p) for p in todo}
    reader, until = Reader(), time.monotonic() + TOTAL_SECONDS
    try:
        while todo and time.monotonic() < until:
            done = known(con)
            batch, todo = [p for p in todo[:BATCH] if done.get(p) != now[p][:2]], todo[BATCH:]
            found = []
            for k, path in enumerate(batch):
                if time.monotonic() >= until:
                    todo += batch[k:]
                    break
                found.append((path, reader.read(os.path.join(root, path), now[path][2])))
            con.execute("BEGIN IMMEDIATE")
            for path, read in found:
                state = int(read is not None)
                if read is False:
                    tried = state_of(path)
                    if tried != before.get(path):
                        continue  # another query read it meanwhile, or counted this same busy moment
                    state = (tried or 0) - 1
                    state = state if state > -TRIES else 0
                forget(path)
                con.execute("INSERT INTO files VALUES (?, ?, ?, ?)", (path,) + now[path][:2] + (state,))
                defs, refs = read or ([], [])
                con.executemany("INSERT INTO defs VALUES (?, ?, ?, ?, ?)", [(path, d[2], d[3], d[4], d[5]) for d in defs])
                con.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?)", [[path] + list(r) for r in refs])
            con.execute("COMMIT")
    finally:
        reader.stop()
    notes = ["%s (%d files)" % x for x in sorted(other.items())]
    unread = [r[0] for r in con.execute("SELECT path FROM files WHERE state < 1 ORDER BY path")]
    if unread:
        more = " and %d more" % (len(unread) - 10) if len(unread) > 10 else ""
        notes.append("%d files that could not be read: %s%s" % (len(unread), " ".join(unread[:10]), more))
    if todo:
        notes.append("%d files not reached in time (ask again)" % len(todo))
    return notes


def definitions(con, name):
    """The plain name, and the (path, line, kind, dotted name) of each definition a plain or dotted name means."""
    short = re.split(r"\.|::|#", name)[-1]
    rows = con.execute("SELECT path, line, kind, qual FROM defs WHERE name = ? ORDER BY path, line", (short,)).fetchall()
    if short != name:
        dotted = re.sub(r"::|#", ".", name)
        rows = [r for r in rows if r[3] == dotted or r[3].endswith("." + dotted)] or rows
    return short, rows


def ask(con, question, name):
    short, rows = definitions(con, name)
    if question == "where":
        return ["%s:%d %s %s" % r for r in rows]
    if question == "who-calls":
        found = con.execute("SELECT DISTINCT path, line, caller, kind FROM edges WHERE name = ? ORDER BY kind, path, line", (short,))
        return ["%s:%d %s" % (p, n, "imports it" if k == "import" else "called in " + (c or "the file's top level")) for p, n, c, k in found]
    out = []
    for path, line, _, qual in rows:
        if len(out) > MAX_LINES:  # what is past the cut is not worked out
            break
        out.append("%s:%d %s" % (path, line, qual))
        inside = qual.replace("\\", "\\\\").replace("_", "\\_").replace("%", "\\%") + ".%"
        calls = con.execute("SELECT DISTINCT name FROM edges WHERE path = ? AND kind = 'call' AND (caller = ? OR caller LIKE ? ESCAPE '\\')"
                            " LIMIT 300", (path, qual, inside)).fetchall()
        outside = []
        for (callee,) in calls:
            home = con.execute("SELECT path, line FROM defs WHERE name = ? ORDER BY path = ? DESC, path, line LIMIT 1", (callee, path)).fetchone()
            if home:
                count = con.execute("SELECT COUNT(*) FROM defs WHERE name = ?", (callee,)).fetchone()[0]
                out.append("  calls %s at %s:%d%s" % (callee, home[0], home[1], " or %d more" % (count - 1) if count > 1 else ""))
            else:
                outside.append(callee)
        if outside:
            out.append("  calls outside the map: " + ", ".join(sorted(outside)[:40]))
        imports = [r[0] for r in con.execute("SELECT DISTINCT full FROM edges WHERE path = ? AND kind = 'import' LIMIT 40", (path,))]
        if imports:
            out.append("  its file imports: " + ", ".join(sorted(imports)))
    return out


def query(root, db, question, name, paths):
    con = connect(db)
    try:
        notes = refresh(con, root, paths)
        lines = ask(con, question, name)
    finally:
        con.close()
    for line in lines[:MAX_LINES]:
        print(line)
    if len(lines) > MAX_LINES:
        print("... and more" if question == "uses" else "... and %d more" % (len(lines) - MAX_LINES))
    if notes:
        print("code-map: not mapped, search these with grep: " + ", ".join(notes), file=sys.stderr)
    if not lines:
        print("code-map: nothing for %s; search with grep" % name, file=sys.stderr)
        return 1
    return 0


def main(argv):
    if argv[1:] == ["parse"]:
        return child()
    asked = len(argv) == 6 and argv[1] == "query" and argv[4] in ("where", "who-calls", "uses")
    if not asked and argv[1:] != ["needs"]:
        print(__doc__, file=sys.stderr)
        return 2
    paths = [os.fsdecode(p) for p in sys.stdin.buffer.read().split(b"\0") if p]
    # a name that cannot be printed on one line is left out (isprintable is false for a stray byte too)
    paths = [p for p in paths if p.isprintable()]
    if not asked:
        used = {ENDINGS.get(os.path.splitext(p)[1].lower()) for p in paths} - {None}
        wanted = sorted(x for x in used if not can_map(x))
        if wanted:
            print("-", BINDING)
        for lang in wanted:
            module = LANGUAGES[lang][0]
            print(lang, "%s==%s" % (module.replace("_", "-"), PACKAGES[module]))
        return 0
    for last in (False, True):
        try:
            return query(argv[2], argv[3], argv[4], argv[5], paths)
        except sqlite3.DatabaseError as e:
            # a file that is no map, or one of another shape, is made again, once; a busy one never
            busy = isinstance(e, sqlite3.OperationalError) and re.search("locked|busy|disk|readonly|unable", str(e))
            trouble = e
            if last or busy:
                break
        try:
            os.remove(argv[3])
        except OSError as e:
            trouble = e
            break
    print("code-map: the map could not be read (%s); search with grep" % trouble, file=sys.stderr)
    return 1


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace", newline="\n")
    sys.exit(main(sys.argv))
