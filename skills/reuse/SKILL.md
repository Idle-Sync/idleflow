---
name: reuse
description: "Before writing code for a capability, find what already provides it: what the repo's research settled, what the project already depends on, then an established library, written up with sources for the human to choose from. Use before building any general capability by hand in a repo idleflow manages, as its CLAUDE.md says. Usage: /idleflow:reuse <the capability>"
argument-hint: "<the capability>"
allowed-tools: Bash, Read, Write, Grep, Glob, WebSearch, WebFetch, AskUserQuestion
---

# Reuse before building

Hand-written code for a capability an established library provides is a finding in review, not a style choice. The research folder is the one `bash "<plugin root>/scripts/run.sh" path research` prints; the plugin root is two folders above this skill's base directory. In order, stopping at the first that settles it:

1. **Settled already.** A file in the research folder about the capability, written less than a year ago, decides it: use what it chose.
2. **Already a dependency.** Search the project's manifests and lockfiles for a dependency that provides it, and use that.
3. **Research the options.** Find the established libraries that provide it, each from its official docs, its repository (latest release and its date, maintenance) and one source independent of its makers, as the plugin's `procedures/research-sources.md` says. Write `<the capability>.md` in the research folder: what is needed, each option with its fit, cost and risk and a URL on every claim, and a recommendation. Then ask the human which to use, with the recommendation first; add nothing until they answer.

Building by hand stays right when no option fits, and the write-up says why.
