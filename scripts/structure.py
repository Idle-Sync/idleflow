#!/usr/bin/env python3
"""The structure score: how well a repo's folders hold its code. idleflow-run.sh structure runs it.

    structure.py <repo root>

It reads tracked files and the git history, changes nothing, and prints one line per dimension in the
doctor's form ("skip" for one this repo gives no fair measure of) and then the band: healthy, watch or
act. The weights follow how well a signal has been shown to predict defects and the cost of change; the
thresholds are starting values, not validated ones. It scores how maintainable code is, not how fast an
agent works in it.

A module is a folder of code: the first folder below the repo, or below a folder that only groups others
(src, apps, packages, or one that holds such a folder). Tests, examples, generated and vendored code are left out. Imports are read for
Python, JavaScript and TypeScript; an import that cannot be followed is counted, never guessed.
"""
import ast
import json
import os
import posixpath
import re
import subprocess
import sys
import warnings

JS = (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts")
GRAPH = JS + (".py",)
CODE = GRAPH + (".go", ".rs", ".java", ".kt", ".c", ".h", ".cc", ".cpp", ".hpp", ".cs", ".rb", ".php", ".swift", ".sh",
                ".vue", ".svelte", ".scala", ".dart", ".ex", ".lua")
GROUPING = {"src", "lib", "app", "apps", "packages", "libs", "services", "modules", "features", "source", "internal", "pkg", "cmd"}
TESTS = {"test", "tests", "__tests__", "spec", "specs", "e2e", "testing", "__mocks__", "fixtures"}
LEFT_OUT = TESTS | {"node_modules", "vendor", "third_party", "dist", "build", "out", "generated", "__generated__", "migrations",
                    "examples", "example", "docs", "__pycache__"}
TEST_FILE = re.compile(r"(^test_|^conftest\.py$|[._-](test|tests|spec|stories)\.[a-z]+$)")
GENERATED = re.compile(r"(\.min\.js|\.d\.ts|_pb2(_grpc)?\.py|\.(g|gen|generated)\.[a-z]+)$")
GENERIC = {"util", "utils", "helper", "helpers", "misc", "common", "stuff"}

MAX_BYTES = 1000000
LONG_FILE = 500       # lines
BROAD_FOLDER = 20     # code files and folders directly in one folder
COMMITS = 500         # of the newest history
BIG_COMMIT = 30       # code files; a larger commit is a sweep, and says nothing about modules
MIN_COMMITS, MIN_FILES = 50, 30
WEIGHTS = {"cycles": 10, "coupling": 10, "locality": 7.5, "file-size": 5, "naming": 2.5}
MIN_WEIGHT = 17.5     # measured, before a band is given


def git(root, *args):
    done = subprocess.run(["git", "-C", root] + list(args), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return done.stdout.decode("utf-8", "surrogateescape") if done.returncode == 0 else ""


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
    return (parts[-1].endswith(CODE) and not any(p in LEFT_OUT for p in parts[:-1])
            and not TEST_FILE.search(parts[-1]) and not GENERATED.search(parts[-1]))


def read_files(root):
    """{path: text} of the code the score counts."""
    out = {}
    for path in git(root, "ls-files", "-z").split("\0"):
        full = os.path.join(root, path)
        if not path or not counted(path) or os.path.islink(full):
            continue
        try:
            with open(full, "rb") as f:
                data = f.read(MAX_BYTES + 1)
        except OSError:
            continue
        if len(data) <= MAX_BYTES:
            out[path] = data.decode("utf-8", "replace")
    return out


# --- modules ---


def module_map(paths):
    """{path: the module it is in}. A file directly in a grouping folder (an entry point) is its own."""
    tree = {}
    for path in paths:
        at = tree
        for part in path.split("/")[:-1]:
            at = at.setdefault(part, {})
        at[path.split("/")[-1]] = None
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
                    # a package of its own (it holds a src), or the one folder there is, only groups too
                    holds = any(below is not None and n.lower() in GROUPING for n, below in sub.items())
                    walk(sub, at, name.lower() in GROUPING or holds or len(folders) == 1 and not files)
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


# --- imports ---

JS_IMPORT = re.compile(r"""(?:\bfrom\s*|\bimport\s*\(?\s*|\brequire\s*\(\s*)(['"])([^'"\n]+)\1""")
JS_TYPES_ONLY = re.compile(r"\b(?:import|export)\s+type\b[^;'\"]*?from\s*['\"][^'\"]+['\"]")
JS_COMMENT = re.compile(r"/\*.*?\*/|^\s*//[^\n]*", re.S | re.M)


def js_file(base, files):
    stem = re.sub(r"\.(js|jsx|mjs|cjs)$", "", base)
    tries = [base] + [s + e for s in (base, stem) for e in JS] + [posixpath.join(base, "index" + e) for e in JS]
    return next((t for t in tries if t in files), None)


def js_imports(path, text, files, packages):
    """Yields the file each import of the repo's own code reaches, or None for one that cannot be followed."""
    text = JS_TYPES_ONLY.sub("", JS_COMMENT.sub("", text))
    for m in JS_IMPORT.finditer(text):
        name = m.group(2)
        if name.startswith("."):
            base = posixpath.normpath(posixpath.join(posixpath.dirname(path), name))
            found = js_file(base, files)
            # an import of a style sheet or an image is not code
            if found or posixpath.splitext(name)[1].lower() in ("",) + JS:
                yield found
        elif name.startswith(("@/", "~/")):
            top, found = path.split("/"), None
            for n in range(len(top) - 1, -1, -1):  # the nearest folder the alias can mean
                at = "/".join(top[:n])
                found = js_file(posixpath.join(at, "src", name[2:]), files) or js_file(posixpath.join(at, name[2:]), files)
                if found:
                    break
            yield found
        else:
            for package, at in packages.items():
                if name == package or name.startswith(package + "/"):
                    rest = name[len(package) + 1:]
                    yield next((f for f in (js_file(posixpath.normpath(posixpath.join(at, d, rest)), files) for d in ("", "src")) if f), None)
                    break


def js_packages(root):
    """{name: folder} of each package.json the repo holds."""
    out = {}
    for path in git(root, "ls-files", "-z", "--", "package.json", "*/package.json").split("\0"):
        try:
            with open(os.path.join(root, path), encoding="utf-8") as f:
                name = json.load(f).get("name")
        except (OSError, ValueError, AttributeError):
            continue
        if isinstance(name, str) and name:
            out[name] = posixpath.dirname(path)
    return out


def py_names(files):
    """{dotted name: file}, as each Python file can be imported: from its package's parent or the repo root.
    A name two files share is left out."""
    names = {}
    for path in files:
        if not path.endswith(".py"):
            continue
        parts = path[:-3].split("/")
        if parts[-1] == "__init__":
            parts.pop()
        top = len(parts)
        while top > 0 and "/".join(parts[:top - 1] + ["__init__.py"]) in files:
            top -= 1
        for start in {0, max(top - 1, 0)} | ({1} if len(parts) > 1 else set()):
            name = ".".join(parts[start:])
            if name:
                names.setdefault(name, set()).add(path)
    return {n: next(iter(p)) for n, p in names.items() if len(p) == 1}


def py_imports(path, text, names):
    """Yields the file each import of the repo's own code reaches, or None for a relative one that cannot be followed."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            tree = ast.parse(text)
        except (SyntaxError, ValueError, RecursionError, MemoryError):
            return
    folder = path.split("/")[:-1]
    by_path = {p: True for p in names.values()}

    def at(parts):
        for end in (".py", "/__init__.py"):
            if "/".join(parts) + end in by_path:
                return "/".join(parts) + end
        return None

    def named(name):  # a script's own folder comes first, as Python has it
        return at(folder + name.split(".")) or names.get(name)

    todo = [tree]
    while todo:
        node = todo.pop()
        if isinstance(node, ast.If) and "TYPE_CHECKING" in ast.dump(node.test):
            todo += node.orelse  # an import for types alone is not one at run time
            continue
        todo += list(ast.iter_child_nodes(node))
        if isinstance(node, ast.Import):
            for a in node.names:
                yield named(a.name) or False
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = folder[:len(folder) - node.level + 1] + (node.module.split(".") if node.module else [])
                for a in node.names:
                    yield at(base + [a.name]) or at(base)
            else:
                for a in node.names:
                    yield named("%s.%s" % (node.module, a.name)) or named(node.module) or False


def import_graph(root, files):
    """({file: the files it imports}, how many imports of the repo's own code could not be followed)."""
    graph = {p: set() for p in files if p.endswith(GRAPH)}
    names = py_names(graph)
    packages = js_packages(root)
    lost = 0
    for path in graph:
        found = py_imports(path, files[path], names) if path.endswith(".py") else js_imports(path, files[path], graph, packages)
        for target in found:
            if target is None:
                lost += 1
            elif target and target != path:
                graph[path].add(target)
    return graph, lost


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
    if len({module[p] for p in graph}) < 2:
        return None, "the code is in one module"
    found = cycles(modules)
    if not found:
        return 10.0, "no modules import each other in a circle"
    inside = sum(1 for p in graph if any(module[p] in g for g in found))
    share = inside / len(graph)
    return scale(share, 0, 0.5), "%s import each other in a circle (%s), %d%% of the files" % (
        plural(sum(map(len, found)), "module"), "; ".join(some(g, 4) for g in found[:3]), round(share * 100))


def score_coupling(graph):
    if len(graph) < MIN_FILES:
        return None, "fewer than %d files whose imports can be read" % MIN_FILES
    nodes = sorted(graph)
    starts = nodes[::max(1, len(nodes) // 1000)]  # on a very large repo, an even sample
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
    return scale(cost, 0.10, 0.40), "a file depends on %d%% of the others on average, directly or through them" % round(cost * 100)


def score_locality(root, module):
    if len(set(module.values())) < 2:
        return None, "the code is in one module"
    one = used = 0
    for commit in git(root, "log", "--no-merges", "-n", str(COMMITS), "--format=%x01", "--name-only", "-z", "--relative").split("\x01")[1:]:
        touched = [p for p in re.split(r"[\0\n]+", commit) if p in module]
        # a file that is its own module (an entry point) changes along with whichever module it wires in
        folders = {module[p] for p in touched if module[p] != p}
        # one file says nothing about which files change together
        if folders and 2 <= len(touched) <= BIG_COMMIT:
            used += 1
            one += len(folders) == 1
    if used < MIN_COMMITS:
        return None, "only %s changed several files of the modules there are now; %d are needed" % (plural(used, "commit"), MIN_COMMITS)
    return scale(one / used, 0.8, 0.2), "%d%% of the last %d commits that changed several files stayed in one module" % (round(100 * one / used), used)


def score_size(files):
    lines = {p: t.count("\n") + 1 for p, t in files.items()}
    long = sorted((p for p in lines if lines[p] > LONG_FILE), key=lambda p: -lines[p])
    share = sum(lines[p] for p in long) / max(1, sum(lines.values()))
    if not long:
        return 10.0, "no file is over %d lines" % LONG_FILE
    return scale(share, 0, 0.5), "%d%% of the lines are in %s over %d lines (%s)" % (
        round(share * 100), plural(len(long), "file"), LONG_FILE, some("%s: %d" % (p, lines[p]) for p in long))


def score_naming(files):
    generic = [p for p in files if GENERIC & set(p.lower().split(".")[0].split("/"))]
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
    root = argv[1]
    files = read_files(root)
    if len(files) < 10:
        print("skip structure: %s of code, too few to judge" % plural(len(files), "file"))
        return 0
    module = module_map(files)
    graph, lost = import_graph(root, files)
    graph = {p: {t for t in ts if t in graph} for p, ts in graph.items()}
    covered = len(graph) / len(files)
    links = sum(map(len, graph.values())) + lost
    if covered < 0.5:
        unread = (None, "imports are read for Python, JavaScript and TypeScript only, %d%% of the code here" % round(covered * 100))
    elif lost > 0.2 * links:
        unread = (None, "%d of %d imports of the repo's own code could not be followed" % (lost, links))
    else:
        unread = None
    found = {
        "cycles": unread or score_cycles(graph, module),
        "coupling": unread or score_coupling(graph),
        "locality": score_locality(root, module),
        "file-size": score_size(files),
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
    if weight < MIN_WEIGHT:
        print("skip structure: too little could be measured to judge it")
        return 0
    mean = total / weight
    band = "healthy" if mean >= 8 else "watch" if mean >= 5 else "act"
    why = ""
    if band == "healthy" and found["cycles"][0] not in (None, 10.0):
        band, why = "watch", "; a circle between modules keeps it from healthy"
    print("%s structure: %s (%.1f of 10 over %s%s)" % (
        {"healthy": "ok", "watch": "warn", "act": "fail"}[band], band, mean, plural(len(files), "file"), why))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace", newline="\n")
    sys.exit(main(sys.argv))
