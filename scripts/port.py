#!/usr/bin/env python3
"""Builds the idleflow package of another harness from this source tree.

    python3 scripts/port.py codex <new folder>

The Claude Code plugin is the only source; a package is never edited by hand. Codex: the folder is a
marketplace holding one plugin, in which each command is a skill, and each agent a TOML file the human
copies to ~/.codex/agents (a Codex plugin cannot hold agents).
"""
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
FOLDERS = ("agents", "config", "docs/research", "procedures", "scripts", "skills", "templates")
FILES = ("ISSUES.md", "vocabulary.md")
# what only idleflow's own repo or Claude Code runs
LEFT_OUT = ("selftest.sh", "shellcheck-new.sh", "route-mod-check.mjs", "port.py", "__pycache__", ".DS_Store")

CODEX_NOTES = """# idleflow on Codex

idleflow's text is written for Claude Code. Read it this way here:

- `<plugin root>`: the folder that holds this file's `procedures` folder, as an absolute path. Write it out in every command; no variable holds it.
- `/idleflow:<name>`: the skill `<name>` of this plugin, which the human starts from `/skills`, or with `$` and its name. `$ARGUMENTS`: what the human typed after it.
- `idleflow:<name>` as an agent: the custom agent `idleflow-<name>`. When it is not there, stop and tell the human to copy `<plugin root>/codex-agents/*.toml` to `~/.codex/agents/`. Add the line `Plugin root: <its absolute path>` to each agent's prompt. A `model:` or `effort:` idleflow names for a spawn is passed on only when the spawn takes one. An agent the project replaced (`idleflow-run.sh agent` names a file under `.claude/agents/`) cannot run here: stop and say so, never spawn the built-in one in its place.
- AskUserQuestion: ask in a message, with the options numbered and the recommended one first, then wait for the answer.
- Read, Write, Edit, Grep, Glob, Bash and Agent: your own tools for the same work. The Artifact tool: give the file's path.
- The sandbox keeps `.git` read-only and the network off, so a commit, a worktree, a merge, a push or a download needs the human's approval. Ask for it; never work around a refusal. It also refuses a folder beside the repo: where `worktrees_in:` in `.idleflow/conventions.md` is not `inside`, offer to set it before the first worktree.
- Claude Code alone has `claude plugin`, the context hook (`context install`) and `team-install`: skip them, and never offer them.
- The guards are hooks, which run only once the human has trusted them (`/hooks`).
"""


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def split_prompt(path):
    """A prompt file's frontmatter, as a dict of its one-line fields, and its body."""
    m = re.match(r"---\n(.*?)\n---\n(.*)", read(path), re.S)
    if not m:
        sys.exit("port: %s has no frontmatter" % path)
    fields = {}
    for line in m.group(1).split("\n"):
        key, _, value = line.partition(":")
        value = value.strip()
        fields[key] = json.loads(value) if value.startswith('"') else value
    return fields, m.group(2).lstrip("\n")


def prompts(folder):
    return sorted(f for f in os.listdir(os.path.join(ROOT, folder)) if f.endswith(".md"))


def quoted(text):
    """A string as both JSON (YAML takes it too) and TOML read it."""
    return json.dumps(text, ensure_ascii=False).replace("\x7f", "\\u007f")


def skill(out, name, fields, body):
    lead = ("The plugin root is two folders above this skill's folder. Read `<plugin root>/procedures/harness.md` "
            "first: how to read this text on Codex.\n\n")
    write(os.path.join(out, "skills", name, "SKILL.md"), "---\nname: %s\ndescription: %s\n---\n\n%s%s" % (
        name, quoted(fields["description"]), lead, body))
    if fields.get("disable-model-invocation") == "true":
        write(os.path.join(out, "skills", name, "agents", "openai.yaml"), "policy:\n  allow_implicit_invocation: false\n")


def codex(top):
    out = os.path.join(top, "plugins", "idleflow")
    for folder in FOLDERS:
        shutil.copytree(os.path.join(ROOT, folder), os.path.join(out, folder), ignore=shutil.ignore_patterns(*LEFT_OUT))
    for file in FILES:
        shutil.copy(os.path.join(ROOT, file), out)

    taken = {d for d in os.listdir(os.path.join(ROOT, "skills")) if os.path.isfile(os.path.join(ROOT, "skills", d, "SKILL.md"))}
    for name in sorted(taken):
        skill(out, name, *split_prompt(os.path.join(ROOT, "skills", name, "SKILL.md")))
    commands = [file[:-3] for file in prompts("commands")]
    for name in commands:
        if name in taken:
            sys.exit("port: a command and a skill are both named %s" % name)
        skill(out, name, *split_prompt(os.path.join(ROOT, "commands", name + ".md")))
    write(os.path.join(out, "procedures", "harness.md"), CODEX_NOTES)
    for folder in ("agents", "skills", "procedures"):
        for at, _, files in os.walk(os.path.join(out, folder)):
            for path in (os.path.join(at, f) for f in files if f.endswith(".md")):
                text = read(path).replace("${CLAUDE_PLUGIN_ROOT}", "<plugin root>")
                write(path, re.sub(r"\bcommands/(%s)\.md\b" % "|".join(commands + ["<command>"]), r"skills/\1/SKILL.md", text))

    for file in prompts("agents"):
        fields, body = split_prompt(os.path.join(out, "agents", file))
        write(os.path.join(out, "codex-agents", "idleflow-" + file[:-3] + ".toml"),
              "name = %s\ndescription = %s\ndeveloper_instructions = %s\n" % (
                  quoted("idleflow-" + fields["name"]), quoted(fields["description"]), quoted(body)))

    # Codex may write only inside the project, so a new project's worktrees go there
    path = os.path.join(out, "templates", "conventions.md")
    text = read(path)
    if "\nworktrees_in: sibling" not in text:
        sys.exit("port: templates/conventions.md has no line worktrees_in: sibling")
    write(path, text.replace("\nworktrees_in: sibling", "\nworktrees_in: inside"))

    # its matcher takes Edit and Write for apply_patch, and Bash for a shell call; it has no modules
    hooks = json.loads(read(os.path.join(ROOT, "hooks", "hooks.json")))
    write(os.path.join(out, "hooks", "hooks.json"), json.dumps({"hooks": hooks["hooks"]}, indent=2) + "\n")

    write(os.path.join(out, "config", "harness"), "codex\n")
    plugin = json.loads(read(os.path.join(ROOT, ".claude-plugin", "plugin.json")))
    # idleflow's scripts read the version here
    write(os.path.join(out, ".claude-plugin", "plugin.json"), json.dumps({k: plugin[k] for k in ("name", "version")}) + "\n")
    os.makedirs(os.path.join(out, "assets"))
    shutil.copy(os.path.join(ROOT, ".claude-plugin", "icon.png"), os.path.join(out, "assets", "icon.png"))
    about = plugin["description"].replace("Claude Code", "Codex")
    manifest = {key: plugin[key] for key in ("name", "version", "author", "homepage", "repository", "license", "keywords")}
    manifest.update(description=about, skills="./skills/", interface={
        "displayName": "idleflow", "shortDescription": about.split(":")[0], "longDescription": about,
        "developerName": plugin["author"]["name"], "category": "Productivity",
        "composerIcon": "./assets/icon.png", "logo": "./assets/icon.png"})
    write(os.path.join(out, ".codex-plugin", "plugin.json"), json.dumps(manifest, indent=2) + "\n")
    write(os.path.join(top, ".agents", "plugins", "marketplace.json"), json.dumps({
        "name": "idlesync", "interface": {"displayName": "IdleSync"},
        "plugins": [{"name": "idleflow", "source": {"source": "local", "path": "./plugins/idleflow"},
                     "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                     "category": "Productivity"}]}, indent=2) + "\n")


def main(args):
    if len(args) != 2 or args[0] != "codex":
        sys.exit("usage: port.py codex <new folder>")
    top = os.path.abspath(args[1])
    if os.path.lexists(top):
        sys.exit("port: %s is already there; name a new folder" % top)
    try:
        inside = os.path.commonpath([ROOT, os.path.realpath(top)]) == ROOT
    except ValueError:  # another drive
        inside = False
    if inside:
        sys.exit("port: the folder must be outside idleflow's own")
    codex(top)
    print("codex package: %s" % top)


if __name__ == "__main__":
    main(sys.argv[1:])
