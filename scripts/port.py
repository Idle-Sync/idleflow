#!/usr/bin/env python3
"""Builds the idleflow package of another harness from this source tree.

    python3 scripts/port.py codex|grok|antigravity <new folder>

The Claude Code plugin is the only source; a package is never edited by hand. In each, a command is a
skill. Codex: the folder is a marketplace holding one plugin, and each agent a TOML file the human
copies to ~/.codex/agents (a Codex plugin cannot hold agents). Grok Build and Antigravity: the folder
is the plugin.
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

# how to read idleflow's text on a harness: its name, then the points that differ
NOTES = """# idleflow on %s

idleflow's text is written for Claude Code. Read it this way here:

- `<plugin root>`: the folder that holds this file's `procedures` folder, as an absolute path. Write it out in every command; no variable holds it.
%s- Read, Write, Edit, Grep, Glob, Bash and Agent: your own tools for the same work. The Artifact tool: give the file's path.
- Claude Code alone has `claude plugin`, the context hook (`context install`) and `team-install`: skip them, and never offer them.
"""
AGENTS_NOTE = ("Add the line `Plugin root: <its absolute path>` to each agent's prompt. %s An agent the project "
               "replaced (`idleflow-run.sh agent` names a file under `.claude/agents/`) cannot run here: stop and say "
               "so, never spawn the built-in one in its place.\n")
ASK_NOTE = "- AskUserQuestion: ask in a message, with the options numbered and the recommended one first, then wait for the answer.\n"
INSIDE_NOTE = "where `worktrees_in:` in `.idleflow/conventions.md` is not `inside`, offer to set it before the first worktree.\n"

CODEX_NOTES = NOTES % ("Codex", (
    "- `/idleflow:<name>`: the skill `<name>` of this plugin, which the human starts from `/skills`, or with `$` and its name. `$ARGUMENTS`: what the human typed after it.\n"
    "- `idleflow:<name>` as an agent: the custom agent `idleflow-<name>`. When it is not there, stop and tell the human to copy `<plugin root>/codex-agents/*.toml` to `~/.codex/agents/`. "
    + AGENTS_NOTE % "A `model:` or `effort:` idleflow names for a spawn is passed on only when the spawn takes one."
    + ASK_NOTE +
    "- The sandbox keeps `.git` read-only and the network off, so a commit, a worktree, a merge, a push or a download needs the human's approval. Ask for it; never work around a refusal. It also refuses a folder beside the repo: " + INSIDE_NOTE +
    "- The guards are hooks, which run only once the human has trusted them (`/hooks`).\n"))
GROK_NOTES = NOTES % ("Grok Build", (
    "- `/idleflow:<name>`: the skill `<name>` of this plugin, which the human starts with `/` and its name. `$ARGUMENTS`: what the human typed after it.\n"
    "- `idleflow:<name>` as an agent: this plugin's agent `<name>`, never another of that name. When it is not there, stop and say so. "
    + AGENTS_NOTE % "A `model:` or `effort:` idleflow names for a spawn is passed on only when the spawn takes one."
    + ASK_NOTE))
ANTIGRAVITY_NOTES = NOTES % ("Antigravity", (
    "- `/idleflow:<name>`: the skill `<name>` of this plugin. `$ARGUMENTS`: what the human asked of it.\n"
    "- `idleflow:<name>` as an agent: `invoke_subagent` with the `TypeName` `<name>`, and `Workspace` `inherit`, since idleflow makes its own worktrees. "
    + AGENTS_NOTE % "Its model is set in its file, so leave out the `model:` or `effort:` idleflow names for a spawn; `MODEL_<AGENT>` and `ROUTING` change nothing here, so never offer them."
    + "- AskUserQuestion: `ask_question`.\n"
    "- WebSearch and WebFetch: `search_web`, which may not open a page. What you could not read on the page itself is reported as unchecked.\n"
    "- The sandbox keeps the network off and shows a command little beyond the project, perhaps not `<plugin root>` either. A command that fails for that runs outside it only on the human's approval; never work around a refusal. A folder beside the repo is outside it: " + INSIDE_NOTE))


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


def skill(out, name, fields, body, harness):
    lead = ("The plugin root is two folders above this skill's folder. Read `<plugin root>/procedures/harness.md` "
            "first: how to read this text on %s.\n\n" % NAMES[harness])
    head, human = "", fields.get("disable-model-invocation") == "true"
    if human and harness == "codex":
        write(os.path.join(out, "skills", name, "agents", "openai.yaml"), "policy:\n  allow_implicit_invocation: false\n")
    elif human:
        head = "disable-model-invocation: true\n"
        lead = "Only the human starts this: without their word, stop here.\n\n" + lead
    write(os.path.join(out, "skills", name, "SKILL.md"), "---\nname: %s\ndescription: %s\n%s---\n\n%s%s" % (
        name, quoted(fields["description"]), head, lead, body))


def common(out, harness, notes):
    """What every package holds, whatever the harness."""
    for folder in FOLDERS:
        shutil.copytree(os.path.join(ROOT, folder), os.path.join(out, folder), ignore=shutil.ignore_patterns(*LEFT_OUT))
    for file in FILES:
        shutil.copy(os.path.join(ROOT, file), out)

    taken = {d for d in os.listdir(os.path.join(ROOT, "skills")) if os.path.isfile(os.path.join(ROOT, "skills", d, "SKILL.md"))}
    for name in sorted(taken):
        skill(out, name, *split_prompt(os.path.join(ROOT, "skills", name, "SKILL.md")), harness)
    commands = [file[:-3] for file in prompts("commands")]
    for name in commands:
        if name in taken:
            sys.exit("port: a command and a skill are both named %s" % name)
        skill(out, name, *split_prompt(os.path.join(ROOT, "commands", name + ".md")), harness)
    write(os.path.join(out, "procedures", "harness.md"), notes)
    texts = [os.path.join(out, "ISSUES.md"), os.path.join(out, "config", "idleflow.conf")]
    for folder in ("agents", "skills", "procedures"):
        for at, _, files in os.walk(os.path.join(out, folder)):
            texts += [os.path.join(at, f) for f in files if f.endswith(".md")]
    for path in texts:
        text = read(path).replace("${CLAUDE_PLUGIN_ROOT}", "<plugin root>")
        write(path, re.sub(r"\bcommands/(%s)\.md\b" % "|".join(commands + ["<command>"]), r"skills/\1/SKILL.md", text))

    # a sandbox may let an agent write only inside the project, so a new project's worktrees go there
    path = os.path.join(out, "templates", "conventions.md")
    text = read(path)
    if "\nworktrees_in: sibling" not in text:
        sys.exit("port: templates/conventions.md has no line worktrees_in: sibling")
    write(path, text.replace("\nworktrees_in: sibling", "\nworktrees_in: inside"))

    write(os.path.join(out, "config", "harness"), harness + "\n")
    plugin = json.loads(read(os.path.join(ROOT, ".claude-plugin", "plugin.json")))
    # idleflow's scripts read the version here
    write(os.path.join(out, ".claude-plugin", "plugin.json"), json.dumps({k: plugin[k] for k in ("name", "version")}) + "\n")
    return plugin


def codex(top):
    out = os.path.join(top, "plugins", "idleflow")
    plugin = common(out, "codex", CODEX_NOTES)
    for file in prompts("agents"):
        fields, body = split_prompt(os.path.join(out, "agents", file))
        write(os.path.join(out, "codex-agents", "idleflow-" + file[:-3] + ".toml"),
              "name = %s\ndescription = %s\ndeveloper_instructions = %s\n" % (
                  quoted("idleflow-" + fields["name"]), quoted(fields["description"]), quoted(body)))

    # its matcher takes Edit and Write for apply_patch, and Bash for a shell call; it has no modules
    hooks = json.loads(read(os.path.join(ROOT, "hooks", "hooks.json")))
    write(os.path.join(out, "hooks", "hooks.json"), json.dumps({"hooks": hooks["hooks"]}, indent=2) + "\n")

    os.makedirs(os.path.join(out, "assets"))
    shutil.copy(os.path.join(ROOT, ".claude-plugin", "icon.png"), os.path.join(out, "assets", "icon.png"))
    text = plugin["description"].replace("Claude Code", "Codex")
    manifest = {key: plugin[key] for key in ("name", "version", "author", "homepage", "repository", "license", "keywords")}
    manifest.update(description=text, skills="./skills/", interface={
        "displayName": "idleflow", "shortDescription": text.split(":")[0], "longDescription": text,
        "developerName": plugin["author"]["name"], "category": "Productivity",
        "composerIcon": "./assets/icon.png", "logo": "./assets/icon.png"})
    write(os.path.join(out, ".codex-plugin", "plugin.json"), json.dumps(manifest, indent=2) + "\n")
    write(os.path.join(top, ".agents", "plugins", "marketplace.json"), json.dumps({
        "name": "idlesync", "interface": {"displayName": "IdleSync"},
        "plugins": [{"name": "idleflow", "source": {"source": "local", "path": "./plugins/idleflow"},
                     "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                     "category": "Productivity"}]}, indent=2) + "\n")


def agent_files(out, header):
    """Each agent with the header lines the harness reads; idleflow's own script reads the tier."""
    for file in prompts("agents"):
        path = os.path.join(out, "agents", file)
        fields, body = split_prompt(path)
        write(path, "---\nname: %s\ndescription: %s\n# tier: %s\n%s---\n\n%s" % (
            fields["name"], quoted(fields["description"]), fields["model"], header(fields), body))


def about(plugin, harness):
    return {**{k: plugin[k] for k in ("name", "version", "author")},
            "description": plugin["description"].replace("Claude Code", NAMES[harness])}


def grok(top):
    plugin = common(top, "grok", GROK_NOTES)
    # it reads Claude Code's agents and hooks, but no model of theirs, and documents its own name for the folder
    agent_files(top, lambda fields: "tools: %s\n" % fields["tools"] if "tools" in fields else "")
    hooks = json.loads(read(os.path.join(ROOT, "hooks", "hooks.json")))
    # it drops what an allowing prompt-submit hook prints, so the prompt cleanup could only add a wait
    hooks["hooks"].pop("UserPromptSubmit", None)
    write(os.path.join(top, "hooks", "hooks.json"),
          json.dumps({"hooks": hooks["hooks"]}, indent=2).replace("${CLAUDE_PLUGIN_ROOT}", "${GROK_PLUGIN_ROOT}") + "\n")
    write(os.path.join(top, ".claude-plugin", "plugin.json"), json.dumps(about(plugin, "grok"), indent=2) + "\n")


ANTIGRAVITY_TOOLS = {
    "Read": ["read_file"], "Glob": ["read_file"], "Grep": ["read_file"], "Edit": ["edit_file"], "MultiEdit": ["edit_file"],
    "Write": ["write_file"], "Bash": ["run_command", "manage_task"], "WebSearch": ["search_web"], "WebFetch": ["search_web"]}
ANTIGRAVITY_MATCHERS = {"Edit|Write|MultiEdit|NotebookEdit": "edit_file|write_file", "Bash": "run_command"}


def antigravity_models():
    """What each model name an agent's file uses is there: the first alias of its tier."""
    tiers, older = {}, {}
    for line in read(os.path.join(ROOT, "config", "models.conf")).split("\n"):
        words = line.split()
        if words[:1] == ["older"]:
            older[words[1]] = words[2]
        elif words[:1] == ["antigravity"]:
            tiers[words[1]] = words[2].split("|")[0].replace("alias:", "")
    return {**tiers, **{name: tiers[tier] for name, tier in older.items()}}


def antigravity(top):
    plugin = common(top, "antigravity", ANTIGRAVITY_NOTES)
    models = antigravity_models()

    def header(fields):
        # its docs disagree on what an agent that names no tools gets, so every agent names them
        given = re.split(r",\s*", fields["tools"]) if "tools" in fields else list(ANTIGRAVITY_TOOLS)
        tools = sorted({t for name in given for t in ANTIGRAVITY_TOOLS[name]})
        return "model: %s\ntools: %s\nmainAgent: false\n" % (models[fields["model"]], json.dumps(tools))
    agent_files(top, header)
    # a hook runs in the plugin's folder
    groups = json.loads(read(os.path.join(ROOT, "hooks", "hooks.json")))["hooks"]["PreToolUse"]
    groups = [{"matcher": ANTIGRAVITY_MATCHERS[g["matcher"]],
               "hooks": [dict(h, command=h["command"].replace("${CLAUDE_PLUGIN_ROOT}/", "./")) for h in g["hooks"]]} for g in groups]
    write(os.path.join(top, "hooks.json"), json.dumps({"idleflow": {"PreToolUse": groups}}, indent=2) + "\n")
    write(os.path.join(top, "plugin.json"), json.dumps(about(plugin, "antigravity"), indent=2) + "\n")


BUILD = {"codex": codex, "grok": grok, "antigravity": antigravity}
NAMES = {"codex": "Codex", "grok": "Grok Build", "antigravity": "Antigravity"}


def main(args):
    if len(args) != 2 or args[0] not in BUILD:
        sys.exit("usage: port.py %s <new folder>" % "|".join(BUILD))
    top = os.path.abspath(args[1])
    if os.path.lexists(top):
        sys.exit("port: %s is already there; name a new folder" % top)
    try:
        inside = os.path.commonpath([ROOT, os.path.realpath(top)]) == ROOT
    except ValueError:  # another drive
        inside = False
    if inside:
        sys.exit("port: the folder must be outside idleflow's own")
    BUILD[args[0]](top)
    print("%s package: %s" % (args[0], top))


if __name__ == "__main__":
    main(sys.argv[1:])
