#!/usr/bin/env bash
# The Python of scripts/agent_loop.sh: agent_loop.sh sources this file after
# agent_loop_worktree.sh, and reads "py". It also reads "scripts", the folder of both files.
# shellcheck disable=SC2154  # scripts is set in agent_loop.sh
#
# The project's Python runs the loop's helper scripts, not the system python3. The system
# python3 can be older than the project needs: scripts/loop_clock.py uses datetime.UTC, which
# Python 3.11 added (#4360). "uv python find" gives the project's environment, else a Python
# that satisfies requires-python in pyproject.toml.

if ! command -v uv >/dev/null 2>&1; then
  say "uv not found: install uv (https://docs.astral.sh/uv/), which gives the project's Python"
  exit 2
fi
if ! py=$(uv python find --project "$(dirname "$scripts")" 2>/dev/null); then
  say "uv found no Python for the project: run 'uv sync' in $(dirname "$scripts")"
  exit 2
fi
# Import each helper once now, so that a helper that can't run stops the loop before run 1.
# shellcheck disable=SC2016 # Python reads sys.argv[1], not the shell
if ! problem=$("$py" -c 'import sys; sys.path.insert(0, sys.argv[1]); import agy_model, provider, token_usage' "$scripts" 2>&1); then
  say "the loop's helpers do not run under $py: $(printf '%s\n' "$problem" | tail -n 1)"
  exit 2
fi
