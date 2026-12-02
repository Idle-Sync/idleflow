---
name: release
description: "Propose the release for a completed milestone in a repo whose CLAUDE.md says releases: github-tagged: the semantic version to tag, the release notes from the milestone's progress entries, and the commands that tag and publish it, for the human to run. Use when a progress milestone completes, at the end of a run or a session. Usage: /idleflow:release [milestone]"
argument-hint: "[milestone]"
allowed-tools: Bash, Read, Write, Grep
---

# Release

```
RUN="<plugin root>/scripts/run.sh"   # the plugin root is two folders above this skill's base directory; keep the quotes
```

Only under `releases: github-tagged` in `CLAUDE.md`; otherwise say nothing is tagged here and stop.

1. **The milestone.** The one the argument names, or the newest under "Milestones" in the progress file (`bash "$RUN" path progress`) whose boxes are all ticked and that has no tag yet (`git tag --list 'v*'`). With none, say so and stop.
2. **The version.** Semantic version from the newest `v` tag (none: `v0.1.0`): minor bump per milestone, patch for fixes only, major when a public interface changes in a way callers must follow.
3. **The notes.** The milestone's progress entries, written for end users, in a file in the session's scratch space, never the repo.
4. **Propose, never run.** Show the version, the notes and the two commands for the human to run once the suite is green:

```
git tag -a vX.Y.Z -m "vX.Y.Z: <milestone>" && git push --tags
gh release create vX.Y.Z --title "vX.Y.Z: <milestone>" --notes-file <the notes file>
```

Nothing is tagged or pushed by this skill.
