#!/usr/bin/env bash
# idleflow's context hook for this repo, installed by `idleflow-run.sh context install` and removed by
# `idleflow-run.sh context remove`. It finds the idleflow plugin where Claude Code installed it, so a plugin
# update needs no reinstall, and runs its context hook; with no plugin found it does nothing.
set -u
root=""
list="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/plugins/installed_plugins.json"
if [ -f "$list" ]; then
  # the last install of idleflow the file lists whose folder still exists (paths in the file are JSON
  # strings, so a backslash is written twice)
  while IFS= read -r p || [ -n "$p" ]; do
    p="${p//\\\\/\\}"
    [ -f "$p/scripts/context-hook.sh" ] && root="$p"
  done < <(grep -o '"installPath": *"[^"]*"' "$list" | sed -n 's/^"installPath": *"\([^"]*[/\\]idleflow[/\\][^"]*\)"$/\1/p')
fi
# a plugin loaded from a folder rather than installed: the root `idleflow-run.sh context install` recorded
if [ -z "$root" ] && [ -f "$(dirname "${BASH_SOURCE[0]}")/plugin-root" ]; then
  IFS= read -r root < "$(dirname "${BASH_SOURCE[0]}")/plugin-root" || true
fi
if [ -z "$root" ] || [ ! -f "$root/scripts/context-hook.sh" ]; then cat > /dev/null; exit 0; fi
exec bash "$root/scripts/context-hook.sh"
