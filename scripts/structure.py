#!/usr/bin/env python3
"""The structure score: how well a repo's folders hold its code. idleflow-run.sh structure runs it.

    structure.py <repo root>

It reads tracked files and the git history, changes nothing, and prints one line per dimension in the
doctor's form ("skip" for one this repo gives no fair measure of) and then the band: healthy, watch or
act. The weights follow how well a signal has been shown to predict defects and the cost of change; the
thresholds are starting values, not validated ones (docs/research/repo-structure.md). It scores how maintainable code is, not how fast an
agent works in it.

A module is a folder of code: the first folder below the repo, or below a folder that only groups others
(src, apps, packages, or one that holds such a folder). Tests, examples, generated and vendored code are left out. Imports are read for
Python, JavaScript and TypeScript; an import that cannot be followed is counted, never guessed. Boundaries
and topology are held against the "Structure" lines of .idleflow/conventions.md.
"""
import ast
import json
import math
import os
import posixpath
import re
import stat
import subprocess
import sys
import warnings

JS = (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts")
GRAPH = JS + (".py",)
CODE = GRAPH + (".go", ".rs", ".java", ".kt", ".c", ".h", ".cc", ".cpp", ".hpp", ".cs", ".rb", ".php", ".swift", ".sh",
                ".vue", ".svelte", ".astro", ".scala", ".dart", ".ex", ".lua")
GROUPING = {"src", "lib", "app", "apps", "packages", "libs", "services", "modules", "features", "source", "internal", "pkg", "cmd"}
TESTS = {"test", "tests", "__tests__", "spec", "specs", "e2e", "testing", "__mocks__", "fixtures"}
LEFT_OUT = TESTS | {"node_modules", "vendor", "third_party", "dist", "build", "out", "generated", "__generated__", "migrations",
                    "examples", "example", "docs", "__pycache__"}
TEST_FILE = re.compile(r"(^test_|^conftest\.py$|[._-](test|tests|spec|stories)\.[a-z]+$)")
GENERATED = re.compile(r"(\.min\.js|\.d\.ts|_pb2(_grpc)?\.py|\.(g|gen|generated)\.[a-z]+)$")
MANIFEST = {"package.json", "pyproject.toml", "go.mod", "Cargo.toml", "composer.json", "pubspec.yaml", "build.gradle", "build.gradle.kts", "pom.xml"}
GENERIC = {"util", "utils", "helper", "helpers", "misc", "common", "stuff"}
# folders of code that features and shared code alike stand on
SUPPORT = GENERIC | {"config", "configs", "constants", "core", "database", "db", "env", "i18n", "lib", "types"}

UI = (".vue", ".svelte", ".astro")   # they import code, in a form that is not read
# what an import may name that is not code
ASSET = re.compile(r"\.(css|scss|sass|less|svg|png|jpe?g|gif|webp|avif|ico|json5?|wasm|mdx?|txt|html|gql|graphql|woff2?|ttf|mp[34]|ya?ml|csv|glsl)$")
NODE = set("""assert async_hooks buffer child_process cluster console constants crypto dgram diagnostics_channel dns domain
events fs http http2 https inspector module net os path perf_hooks process punycode querystring readline repl stream
string_decoder sys timers tls trace_events tty url util v8 vm wasi worker_threads zlib""".split())
STDLIB = set(getattr(sys, "stdlib_module_names", ())) or set(sys.builtin_module_names) | set("""abc argparse ast asyncio base64
calendar cmd code codecs collections concurrent configparser contextlib copy csv ctypes dataclasses datetime decimal difflib
email enum fileinput fnmatch functools getpass glob graphlib gzip hashlib heapq hmac html http importlib inspect io ipaddress
json keyword locale logging math mimetypes multiprocessing numbers operator os pathlib pickle pkgutil platform plistlib pprint
profile queue random re sched secrets select selectors shelve shlex shutil signal site smtplib socket sqlite3 ssl stat statistics
string struct subprocess symtable tarfile tempfile test textwrap threading time timeit token tokenize trace traceback types
typing unicodedata unittest urllib uuid warnings wave weakref xml zipfile zlib""".split())

MAX_BYTES = 1000000
MAX_DEEP = 100        # folders; a deeper path is left out
MAX_IMPORTS = 2000    # of one file
# an older Python's parser can crash, past any handler, on a long expression
PY_BYTES = MAX_BYTES if sys.version_info >= (3, 11) else 200000
LONG_FILE = 500       # lines
BROAD_FOLDER = 20     # code files and folders directly in one folder
COMMITS = 500         # of the newest history
BIG_COMMIT = 30       # code files; a larger commit is a sweep, and says nothing about modules
MIN_COMMITS, MIN_FILES = 50, 30
MOST = 0.8            # of the files: a module with this many is not judged against the rest
WEIGHTS = {"cycles": 7.5, "coupling": 10, "boundaries": 7.5, "locality": 10, "file-size": 5, "topology": 5, "naming": 2.5}


def git(root, *args):
    """What git says, or None when it fails. A clone that left its blobs behind is not made to fetch them."""
    done = subprocess.run(["git", "-C", root] + list(args), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          env=dict(os.environ, GIT_NO_LAZY_FETCH="1"))
    return done.stdout.decode("utf-8", "surrogateescape") if done.returncode == 0 else None


def clean(text):
    """The repo's own names must not pass for this tool's lines."""
    return "".join(c if c.isprintable() else "?" for c in text)[:120]


def plural(n, word):
    return "%d %s%s" % (n, word, "" if n == 1 else "s")


def some(items, n=3):
    items = list(items)
    return ", ".join(clean(i) for i in items[:n]) + (" and %d more" % (len(items) - n) if len(items) > n else "")


def scale(value, good, bad):
    """10 at good or better, 0 at bad or worse, a straight line between."""
    return max(0.0, min(10.0, 10.0 * (value - bad) / (good - bad)))


def counted(path):
    parts = path.lower().split("/")
    return (parts[-1].endswith(CODE) and len(parts) <= MAX_DEEP and not any(p in LEFT_OUT for p in parts[:-1])
            and not TEST_FILE.search(parts[-1]) and not GENERATED.search(parts[-1]))


def read(root, path):
    """The text of a file of the repo, or None: never a link, a device or a huge file."""
    full = os.path.join(root, path)
    try:
        if not stat.S_ISREG(os.lstat(full).st_mode):
            return None
        with open(full, "rb") as f:
            data = f.read(MAX_BYTES + 1)
    except (OSError, ValueError):
        return None
    return data.decode("utf-8-sig", "replace") if len(data) <= MAX_BYTES else None


def read_files(root, tracked):
    """{path: text} of the code the score counts."""
    found = ((path, read(root, path)) for path in tracked if counted(path))
    return {path: text for path, text in found if text is not None}


# --- modules ---


def module_map(paths):
    """{path: the module it is in}. A file directly in a grouping folder (an entry point) is its own."""
    tree, within = {}, {}
    for path in paths:
        at = tree
        for part in path.split("/")[:-1]:
            at = at.setdefault(part, {})
        at[path.split("/")[-1]] = None
        for i in range(1, path.count("/") + 1):
            folder = "/".join(path.split("/")[:i])
            within[folder] = within.get(folder, 0) + 1
    out = {}

    def walk(node, where, grouping):
        folders = [n for n in node if node[n] is not None]
        files = len(node) - len(folders)
        if grouping or (len(folders) == 1 and not files):
            for name, sub in node.items():
                at = where + [name]
                if sub is None:
                    out["/".join(at)] = "/".join(at)
                else:
                    # so does a package of its own (it holds a src), the one folder there is, and one that
                    # has folders and is most of the repo
                    below = [n.lower() for n in sub if sub[n] is not None]
                    most = below and within["/".join(at)] >= MOST * len(paths)
                    holds = any(n in GROUPING for n in below)
                    walk(sub, at, name.lower() in GROUPING or holds or most or len(folders) == 1 and not files)
            return

        def take(sub, at):
            for name, below in sub.items():
                if below is None:
                    out["/".join(at + [name])] = "/".join(where)
                else:
                    take(below, at + [name])
        take(node, where)

    walk(tree, [], True)
    return out


def one_module(module):
    """Why modules cannot be compared, or None."""
    sizes = {}
    for path, name in module.items():
        sizes[name] = sizes.get(name, 0) + 1
    if len(sizes) < 2 or max(sizes.values()) >= MOST * len(module):
        return "nearly all the code is in one module"
    return None


# --- imports ---
# Each reader gives, for every import, the file it reaches; None for one of the repo's own that cannot be
# followed; nothing for one from outside.

# Read left to right, so that a comment or a string is never read as code. Every form ends at the end of the
# text at the latest, which keeps the reading linear whatever the file holds.
JS_TOKEN = re.compile(r"""//[^\n]*|/\*(?:[^*]|\*(?!/))*(?:\*/)?|"(?:[^"\\\n]|\\.)*"?|'(?:[^'\\\n]|\\.)*'?|`(?:[^`\\]|\\.)*`?"""
                      # a regular expression, where a value starts (x! / y is a division); at the end of its line at the latest
                      r"""|(?:(?<=[=(,:;\[!&|?{])|(?<==>)|(?<=\breturn))(?<![\w$)\]]!)\s*/(?![/*])(?:[^/\\\[\n]|\\[^\n]|\[(?:[^\]\\\n]|\\[^\n])*\]?)+/?"""
                      r"""|[\w$]+|[^\s\w]""", re.S)


def js_names(text):
    """What a JavaScript or TypeScript file imports at run time."""
    tokens = [t for t in JS_TOKEN.findall(text) if not t.startswith(("//", "/*"))]
    tokens += [""] * 4
    end, i, out = len(tokens) - 4, 0, []

    def string(token):
        return token[1:-1] if len(token) > 2 and token[0] in "\"'`" and token[0] == token[-1] and "\\" not in token and "${" not in token else None

    while i < end and len(out) < MAX_IMPORTS:
        token, before, after = tokens[i], tokens[i - 1] if i else "", tokens[i + 1]
        i += 1
        if before == "." or token not in ("import", "export", "require"):
            continue
        if after == "(":
            name = string(tokens[i + 1])
            # import("x").Name, or typeof import("x"), is a type
            typed = before == "typeof" or tokens[i + 2:i + 4] == [")", "."] and i + 4 < end and tokens[i + 4] not in ("then", "catch", "finally")
            if name and token != "export" and not (token == "import" and typed):
                out.append(name)
        elif token == "import" and string(after):
            out.append(string(after))
        elif token == "import" or token == "export" and (after in ("*", "{") or after == "type" and tokens[i + 1] in ("*", "{")):
            start = i
            while i < end and (re.match(r"[\w$]|[{},*]", tokens[i]) and tokens[i] not in ("import", "export", "const", "require")):
                if tokens[i] == "from" and string(tokens[i + 1]):
                    break
                i += 1
            name = string(tokens[i + 1]) if tokens[i] == "from" else None
            clause = tokens[start:i]
            if not name or clause[:1] == ["type"] and clause[1:2] not in ([], [","]):
                continue
            parts = " ".join(clause).strip()
            # { type A } and { type A as B } are types; { type } and { type as A } are a value of that name
            inside = [p.split() for p in parts[1:-1].split(",") if p.strip()] if parts.startswith("{") else []
            if not inside or any(p[0] != "type" or len(p) in (1, 3) for p in inside):
                out.append(name)
    return out


def js_file(base, files):
    stem = re.sub(r"\.(js|jsx|mjs|cjs)$", "", base)
    tries = [base] + [t + e for t in (base, stem) for e in JS] + [posixpath.join(base, "index" + e) for e in JS]
    return next((t for t in tries if t in files), None)


def package_of(path, folders):
    """The innermost of these package folders that holds the path, or None."""
    parts = path.split("/")[:-1]
    return next((at for at in ("/".join(parts[:n]) for n in range(len(parts), -1, -1)) if at in folders), None)


def js_imports(path, text, files, tracked, packages, outside, folders, crossed):
    """crossed takes each (file, file) where a relative path leads out of one of these package folders into
    another beside it."""
    here = package_of(path, folders)

    def find(base):
        """(the file, whether the repo holds one there, be it one the score leaves out)"""
        base = posixpath.normpath(base)
        found = js_file(base, files)
        return found, found or js_file(base, tracked) or any(base + e in tracked for e in UI + (".d.ts",))

    for name in js_names(text):
        name = name.split("?")[0]
        if not name or ASSET.search(name):
            continue
        if name.startswith("."):
            found, there = find(posixpath.join(posixpath.dirname(path), name))
            if found:
                to = package_of(found, folders)
                # a package inside another (a demo in a library's folder) reaches its own project
                if here and to and not (here + "/").startswith(to + "/") and not (to + "/").startswith(here + "/"):
                    crossed.add((path, found))
            if found or not there:
                yield found
        elif name.startswith(("@/", "~/")):
            top, found = path.split("/"), None
            for n in range(len(top) - 1, -1, -1):  # the nearest folder the alias can mean
                at = "/".join(top[:n])
                found = find(posixpath.join(at, "src", name[2:]))[0] or find(posixpath.join(at, name[2:]))[0]
                if found:
                    break
            yield found
        else:
            parts = name.split("/")
            package = "/".join(parts[:2 if name.startswith("@") else 1])
            if package in packages:
                rest = name[len(package) + 1:]
                yield next((f for f in (find(posixpath.join(packages[package], d, rest))[0] for d in ("", "src")) if f), None)
            elif ":" not in name and parts[0] not in NODE and package not in outside:
                yield None  # an alias, most likely


def js_packages(root, tracked):
    """({name: folder} of each package.json the repo holds, the packages they say come from outside, the
    folders that are packages of their own)."""
    named, outside, folders, whole = {}, set(), set(), False
    for path in sorted(tracked):
        if posixpath.basename(path) != "package.json" or path.count("/") >= MAX_DEEP:
            continue
        try:
            package = json.loads(read(root, path) or "")
        except (ValueError, RecursionError):
            continue
        if not isinstance(package, dict):
            continue
        if isinstance(package.get("name"), str) and package["name"]:
            named[package["name"]] = posixpath.dirname(path)
            folders.add(posixpath.dirname(path))
            # published as one: a package.json below it only names an entry of it
            whole = whole or path == "package.json" and not any(map(package.get, ("private", "workspaces"))) and "pnpm-workspace.yaml" not in tracked
        for key in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
            if isinstance(package.get(key), dict):
                outside.update(package[key])
    return named, outside, set() if whole else folders


class Python:
    """Where the Python imports of a repo lead."""

    def __init__(self, files):
        self.files = {p for p in files if p.endswith(".py")}
        self.packages = {posixpath.dirname(p) for p in self.files if posixpath.basename(p) == "__init__.py"}
        # {dotted name: files} for a package imported from outside its own folder's tree (src/pk, as pk)
        self.names, self.own = {}, set()
        for path in self.files:
            parts = path[:-3].split("/")
            if parts[-1] == "__init__":
                parts.pop()
            top = len(parts)
            while top > 0 and "/".join(parts[:top - 1]) in self.packages:
                top -= 1
            if top:
                self.names.setdefault(".".join(parts[top - 1:]), set()).add(path)
                self.own.add(parts[top - 1])
            self.own.update(parts[:top])  # a folder that is no package can be one all the same

    def at(self, parts):
        for end in (".py", "/__init__.py"):
            if "/".join(parts) + end in self.files:
                return "/".join(parts) + end
        return None

    def named(self, folder, name):
        """The file a dotted name means to a file in this folder: below the nearest folder it can be
        imported from, which a package is not."""
        parts = name.split(".")
        if len(parts) == 1 and name in STDLIB:
            return None
        for n in range(len(folder), -1, -1):
            if "/".join(folder[:n]) not in self.packages:
                found = self.at(folder[:n] + parts)
                if found:
                    return found
        known = self.names.get(name, ())
        return next(iter(known)) if len(known) == 1 else None

    def imports(self, path, text):
        """None when the file cannot be read as Python."""
        if len(text) > PY_BYTES:
            return None
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                tree = ast.parse(text)
            except (SyntaxError, ValueError, RecursionError, MemoryError):
                return None
        folder, out, todo = path.split("/")[:-1], [], [tree]

        def unknown(name):
            top = name.split(".")[0]
            return [None] if top in self.own and top not in STDLIB else []

        while todo and len(out) < MAX_IMPORTS:
            node = todo.pop()
            if isinstance(node, ast.If) and (getattr(node.test, "id", None) or getattr(node.test, "attr", None)) == "TYPE_CHECKING":
                todo += node.orelse  # an import for types alone is not one at run time
                continue
            todo += list(ast.iter_child_nodes(node))
            if isinstance(node, ast.Import):
                for a in node.names:
                    found = self.named(folder, a.name)
                    out += [found] if found else unknown(a.name)
            elif isinstance(node, ast.ImportFrom) and node.level:
                base = folder[:max(0, len(folder) - node.level + 1)] + (node.module.split(".") if node.module else [])
                out += [self.at(base + [a.name]) or self.at(base) for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                found = [self.named(folder, "%s.%s" % (node.module, a.name)) or self.named(folder, node.module) for a in node.names]
                out += [f for f in found if f] or unknown(node.module)
        return out


def import_graph(files, tracked, packages, outside, folders):
    """({file whose imports could be read: the files it imports}, how many of the repo's own could not be
    followed, the imports by path from one package into another)."""
    graph = {p: set() for p in files if p.endswith(GRAPH)}
    python, crossed, lost = Python(graph), set(), 0
    for path in list(graph):
        if path.endswith(".py"):
            found = python.imports(path, files[path])
        else:
            found = js_imports(path, files[path], graph, tracked, packages, outside, folders, crossed)
        if found is None:
            del graph[path]
            continue
        for target in found:
            if target is None:
                lost += 1
            elif target != path:
                graph[path].add(target)
    return {p: {t for t in ts if t in graph} for p, ts in graph.items()}, lost, crossed


def cycles(graph):
    """The groups of nodes that reach each other, largest first (Tarjan, without recursion)."""
    index, low, on, stack, out = {}, {}, set(), [], []
    for start in sorted(graph):
        if start in index:
            continue
        work = [(start, iter(sorted(graph[start])))]
        index[start] = low[start] = len(index)
        stack.append(start)
        on.add(start)
        while work:
            node, rest = work[-1]
            for to in rest:
                if to not in index:
                    index[to] = low[to] = len(index)
                    stack.append(to)
                    on.add(to)
                    work.append((to, iter(sorted(graph[to]))))
                    break
                if to in on:
                    low[node] = min(low[node], index[to])
            else:
                work.pop()
                if work:
                    low[work[-1][0]] = min(low[work[-1][0]], low[node])
                if low[node] == index[node]:
                    group = []
                    while True:
                        group.append(stack.pop())
                        on.discard(group[-1])
                        if group[-1] == node:
                            break
                    if len(group) > 1:
                        out.append(sorted(group))
    return sorted(out, key=lambda g: (-len(g), g))


# --- the dimensions: each returns (a score of 0 to 10, or None when not measured; what it found) ---


def score_cycles(graph, module):
    modules = {m: set() for m in module.values()}
    for path, targets in graph.items():
        modules[module[path]].update(module[t] for t in targets if module[t] != module[path])
    # a package's own file takes in its modules and hands them on: passing through it is no circle
    modules = {m: {t for t in ts if not t.endswith("/__init__.py")} for m, ts in modules.items()}
    if one_module({p: module[p] for p in graph}):
        return None, one_module({p: module[p] for p in graph})
    found = cycles(modules)
    if not found:
        return 10.0, "no modules import each other in a circle"
    inside = sum(1 for p in graph if any(module[p] in g for g in found))
    share = inside / len(graph)
    return scale(share, 0, 0.5), "%s import each other in a circle (%s), %d%% of the files" % (
        plural(sum(map(len, found)), "module"), "; ".join(some(g, 4) for g in found[:3]), round(share * 100))


def coupling_ends(files):
    """The shares that score 10 and 0. A file of a small repo reaches more of it by nature, so up to 100
    files they are 20% and 50%; they fall evenly, on a log scale, to 10% and 40% at 1,000."""
    good = 0.10 * (4 - math.log10(min(1000, max(100, files))))
    return good, good + 0.30


def score_coupling(graph):
    if len(graph) < MIN_FILES:
        return None, "fewer than %d files whose imports can be read" % MIN_FILES
    nodes = sorted(graph)
    starts = nodes[::max(1, len(nodes) // 300)]  # on a very large repo, an even sample
    reached = 0
    for start in starts:
        seen, todo = {start}, [start]
        while todo:
            for to in graph[todo.pop()]:
                if to not in seen:
                    seen.add(to)
                    todo.append(to)
        reached += len(seen)
    cost = reached / (len(starts) * len(nodes))
    return scale(cost, *coupling_ends(len(nodes))), "a file depends on %d%% of the others on average, directly or through them" % round(cost * 100)


def settings(root):
    """What the Structure section of the repo's conventions says, without the lines still unset."""
    text = read(root, ".idleflow/conventions.md") or ""
    said = {k: re.search(r"^%s:(.*)" % k, text, re.M) for k in ("topology", "grouping", "shared_dir")}
    return {k: m.group(1).strip() for k, m in said.items() if m and m.group(1).strip() not in ("", "unset")}


def score_boundaries(graph, module, said):
    """Shared code that imports a feature, the one direction the conventions forbid."""
    shared = posixpath.normpath(said.get("shared_dir", "none").strip("`").replace("\\", "/")).strip("/")
    if said.get("grouping") != "feature" or shared in ("none", "."):
        return None, "the conventions name no folder of shared code beside features"
    if not any(p.startswith(shared + "/") for p in graph):
        return None, "no file whose imports can be read is in %s, the shared_dir of the conventions" % clean(shared)

    def feature(path):
        own, other = shared.split("/"), path.split("/")[:-1]
        same = len(posixpath.commonprefix([own, other]))
        # its own module (an entry point), or in a folder that holds the shared one: no folder of a feature
        if module[path] == path or same == len(other) or SUPPORT & {n.lower() for n in other[same:]}:
            return False
        # in packages/ or libs/, what lies beside a package of shared code is another one
        return not {"packages", "libs"} & set(own[:same]) or "src" in own[:same]

    edges = [(p, t) for p in graph for t in graph[p]]
    wrong = sorted((p, t) for p, t in edges if p.startswith(shared + "/") and not t.startswith(shared + "/") and feature(t))
    if not wrong:
        return 10.0, "nothing in %s imports a feature" % clean(shared)
    return scale(len(wrong) / len(edges), 0, 0.05), "%s from %s into a feature (%s)" % (
        plural(len(wrong), "import"), clean(shared), some("%s -> %s" % e for e in wrong))


def owner(url):
    """The host and account a git address names, whichever way it is written; "" when it names no account."""
    url = re.sub(r"^[a-z+]+://", "", url.strip().lower())
    at = posixpath.dirname(re.sub(r"^[^/@]*@", "", url).replace(":", "/", 1).rstrip("/"))
    return at if "/" in at else ""


def own_submodules(root, tracked):
    """The submodules of the same account as the repo itself; None when that cannot be told."""
    links = read(root, ".gitmodules")
    if links is None:
        return None
    origin, found = owner(git(root, "config", "--get", "remote.origin.url") or ""), []
    for section in re.split(r"^[ \t]*\[", links, flags=re.M)[1:]:
        at, url = (re.search(r"^[ \t]*%s[ \t]*=(.*)" % k, section, re.M) for k in ("path", "url"))
        if not at or not url or at.group(1).strip() not in tracked:
            continue
        url = url.group(1).strip()
        if url.startswith(("./", "../")):  # from the address of the repo itself
            url = posixpath.normpath(posixpath.join(origin, "repo", url))
        if not origin or not owner(url):
            return None
        if owner(url) == origin:
            found.append(at.group(1).strip())
    return found


def score_topology(root, graph, unread, crossed, folders, tracked, said):
    """Whether the repository holds its parts the way the conventions say, and the parts share code as packages."""
    # on a split, a submodule is one way to hold the project's other parts
    links = ".gitmodules" in tracked and said.get("topology") != "split"
    found = own_submodules(root, tracked) if links else []
    parts = {p.split("/")[1] for p in tracked if p.startswith("apps/") and p.count("/") == 2 and posixpath.basename(p) in MANIFEST}
    parts = sorted("apps/" + p for p in parts if not LEFT_OUT & set(re.split("[-_]", p.lower())))  # a part's tests deploy nowhere
    score, what = 10.0, []
    if found:
        score = 4.0
        what.append("%s of the project's own code (%s)" % (plural(len(found), "submodule"), some(found)))
    if said.get("topology") == "single" and len(parts) > 1:
        score = 4.0
        what.append("the conventions say topology: single, but %s deploy from here (%s)" % (plural(len(parts), "part"), some(parts)))
    if crossed and not unread:
        score = min(score, scale(len(crossed) / max(1, sum(map(len, graph.values()))), 0, 0.05))
        what.append("%s by path from one package into another (%s)" % (plural(len(crossed), "import"), some("%s -> %s" % e for e in sorted(crossed))))
    if what:
        return score, "; ".join(what)
    if found is None:
        return None, "whose code the submodules hold cannot be told"
    if len(folders) < 2 and not links and "topology" not in said:
        return None, "the repo holds no two packages, and the conventions set no topology"
    if unread:
        return unread
    return 10.0, "no package reaches into another by path, and no submodule holds the project's own code"


def score_locality(root, module):
    folders = {p: m for p, m in module.items() if m != p}
    if not folders or one_module(folders):
        return None, "nearly all the code is in one module"
    one = used = 0
    log = git(root, "log", "--no-merges", "--no-renames", "--no-show-signature", "-n", str(COMMITS), "--format=%x01", "--name-only", "-z", "--relative")
    for commit in (log or "").split("\x01")[1:]:
        touched = [p for p in re.split(r"[\0\n]+", commit) if counted(p)]
        if any(p not in module for p in touched):
            continue  # a file since moved or removed: which module it was in is not known
        # a file that is its own module (an entry point) changes along with whichever module it wires in
        folders = {module[p] for p in touched if module[p] != p}
        # one file says nothing about which files change together
        if folders and 2 <= len(touched) <= BIG_COMMIT:
            used += 1
            one += len(folders) == 1
    if used < MIN_COMMITS:
        return None, "only %s changed several files of the modules there are now; it takes %d" % (plural(used, "commit"), MIN_COMMITS)
    return scale(one / used, 0.8, 0.2), "%d%% of the last %d commits that changed several files stayed in one module" % (round(100 * one / used), used)


def score_size(files):
    lines = {p: t.count("\n") + (not t.endswith("\n")) for p, t in files.items()}
    long = sorted((p for p in lines if lines[p] > LONG_FILE), key=lambda p: -lines[p])
    share = sum(lines[p] for p in long) / max(1, sum(lines.values()))
    if not long:
        return 10.0, "no file is over %d lines" % LONG_FILE
    return scale(share, 0, 0.5), "%d%% of the lines are in %s over %d lines (%s)" % (
        round(share * 100), plural(len(long), "file"), LONG_FILE, some("%s: %d" % (p, lines[p]) for p in long))


def score_naming(files):
    generic = [p for p in files if GENERIC & set(posixpath.splitext(p.lower())[0].split("/"))]
    entries = {}
    for path in files:
        parts = path.split("/")
        for i in range(len(parts)):
            entries.setdefault("/".join(parts[:i]), set()).add(parts[i])
    broad = sorted((d for d in entries if len(entries[d]) > BROAD_FOLDER), key=lambda d: -len(entries[d]))
    crowded = sum(len(entries[d]) for d in broad)
    share = len(generic) / len(files) + 0.5 * crowded / sum(map(len, entries.values()))
    said = []
    if generic:
        said.append("%s under a name that says nothing (%s)" % (plural(len(generic), "file"), some(sorted(generic))))
    if broad:
        said.append("%s with over %d entries (%s)" % (plural(len(broad), "folder"), BROAD_FOLDER, some("%s: %d" % (d or "the top one", len(entries[d])) for d in broad)))
    return scale(share, 0.02, 0.4), "; ".join(said) or "names are specific, and no folder is crowded"


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    root = os.path.abspath(argv[1])
    # Windows looks for git in the current folder first, which may be the repo: never run one it holds
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    listed = git(root, "ls-files", "-z")
    if listed is None:
        print("skip structure: not a git repo that can be read")
        return 0
    tracked = {p for p in listed.split("\0") if p}
    files = read_files(root, sorted(tracked))
    if len(files) < 10:
        print("skip structure: %s of code, too few to judge" % plural(len(files), "file"))
        return 0
    module = module_map(files)
    packages, outside, folders = js_packages(root, tracked)
    graph, lost, crossed = import_graph(files, tracked, packages, outside, folders)
    said = settings(root)
    covered = len(graph) / len(files)
    links = sum(map(len, graph.values())) + lost
    if covered < 0.5:
        unread = (None, "imports can be read in %d%% of the code (Python, JavaScript and TypeScript only)" % round(covered * 100))
    elif sum(p.endswith(UI) for p in files) > 0.1 * len(files):
        unread = (None, "much of the code is in Vue, Svelte or Astro files, whose imports are not read")
    elif not links:
        unread = (None, "no file imports another, so how they depend on each other cannot be seen")
    elif lost > 0.1 * links:
        unread = (None, "%d of %d imports of the repo's own code could not be followed" % (lost, links))
    else:
        unread = None
    found = {
        "cycles": unread or score_cycles(graph, module),
        "coupling": unread or score_coupling(graph),
        "boundaries": unread or score_boundaries(graph, module, said),
        "locality": score_locality(root, module),
        "file-size": score_size(files),
        "topology": score_topology(root, graph, unread, crossed, folders, tracked, said),
        "naming": score_naming(files),
    }
    weight = total = 0.0
    for name, (score, detail) in found.items():
        if score is None:
            print("skip structure-%s: not measured: %s" % (name, detail))
            continue
        weight += WEIGHTS[name]
        total += WEIGHTS[name] * score
        print("%s structure-%s: %.1f of 10: %s" % ("ok" if score >= 8 else "warn" if score >= 5 else "fail", name, score, detail))
    if found["cycles"][0] is None and found["coupling"][0] is None:
        print("skip structure: too little could be measured to judge it")
        return 0
    mean = total / weight
    band = "healthy" if mean >= 8 else "watch" if mean >= 5 else "act"
    why = ""
    if band == "healthy" and found["cycles"][0] not in (None, 10.0):
        band, why = "watch", "; a circle between modules keeps it from healthy"
    elif band == "healthy" and found["boundaries"][0] not in (None, 10.0):
        band, why = "watch", "; shared code that imports a feature keeps it from healthy"
    print("%s structure: %s (%.1f of 10 over %s%s)" % (
        {"healthy": "ok", "watch": "warn", "act": "fail"}[band], band, mean, plural(len(files), "file"), why))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace", newline="\n")
    sys.exit(main(sys.argv))
