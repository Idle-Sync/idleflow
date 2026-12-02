---
name: reuse
description: "Before writing code for a capability, find what already provides it: what the repo's research settled, what the project already depends on, then an established library, written up with sources for the human to choose from. Use before building any general capability by hand in a repo idleflow manages, as its CLAUDE.md says. Usage: /idleflow:reuse <the capability>"
argument-hint: "<the capability>"
allowed-tools: Bash, Read, Write, Grep, Glob, WebSearch, WebFetch, AskUserQuestion
---

# Reuse before building

Hand-written code for a capability an established library provides is a review finding. The research folder: `bash "<plugin root>/scripts/run.sh" path research` (plugin root: two folders above this skill's base directory). In order, stop at the first that settles it:

1. **Settled already.** A research-folder file on the capability, under a year old: use what it chose.
2. **Already a dependency.** A dependency in the project's manifests or lockfiles that provides it: use it.
3. **Research the options.** Find the established libraries that provide it, each from its official docs, its repository (latest release, its date, maintenance) and one source independent of its makers, as the plugin's `procedures/research-sources.md` says. Write `<the capability>.md` in the research folder: what is needed, each option's fit, cost and risk with a URL on every claim, and a recommendation. Ask the human which to use, recommendation first; add nothing until they answer.

Build by hand only when no option fits, and the write-up says why.

## Text too

Before adding a rule, step or explanation to a prompt, a `CLAUDE.md`, a procedure or a doc, search the files its reader loads for one that already says it. Extend or point to that one; add new text only when none covers it.
