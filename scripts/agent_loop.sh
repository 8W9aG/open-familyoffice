#!/usr/bin/env bash
# Run land-experiment or next-issue in a fresh Claude Code process per iteration (#1448).
# With --cli agy, each run is a fresh Antigravity CLI (agy) process instead.
#
# Each iteration starts from zero conversation context. The script shows each tool call and
# text block as it happens, keeps every event in logs/<skill>.events.jsonl, keeps the run's
# result in logs/<skill>.jsonl, and prints one summary line with the token counts.
#
# The loop works in its own worktree, ../<repo>-<skill> next to the main checkout, so it
# never switches branches in a checkout that a person uses. The script makes the worktree
# when it doesn't exist, and links the main checkout's .env into it. Before each run, it
# moves the worktree to the newest origin/main. It refuses a worktree with uncommitted
# changes, and stops when a run leaves some.
#
# To stop after the current run, press Ctrl-C once, or create the stop file
# (default logs/<skill>.stop in the worktree) from another terminal. Press Ctrl-C twice to
# stop at once.
#
# Usage:
#   scripts/agent_loop.sh <land-experiment|next-issue> [options] [-- <extra claude args>]
#
# Options:
#   --runs N                  Stop after N runs (default: 0, unlimited).
#   --keep-going              Continue after a failed run instead of stopping.
#   --worktree PATH           The worktree to work in (default: ../<repo>-<skill>).
#   --here                    Work in the current folder, with no worktree of its own.
#   --log PATH                JSONL output file (default: logs/<skill>.jsonl, in the
#                             worktree).
#   --cli NAME                The agent CLI: claude (default) or agy, the Antigravity CLI.
#                             OFO_DRIVER names it, as with --provider.
#   --model NAME              The model, passed as --model (default: the CLI's own). For
#                             agy with no --model, scripts/agy_model.py chooses before each
#                             run the first model whose quota group has quota left:
#                             AGY_MODELS (names separated by spaces), else its PREFERRED,
#                             then agy's own list. With no quota left, the loop stops.
#   --permission-mode MODE    Pass --permission-mode MODE to claude (default: auto). For
#                             agy, the default is "bypass", which passes
#                             --dangerously-skip-permissions: agy's auto mode isn't on every
#                             account, and a run with no person can't answer its reviews.
#                             "auto" passes --mode auto, "default" passes nothing, and any
#                             other mode passes --mode MODE.
#   --max-budget-usd AMOUNT   Cap per-run spend via claude --max-budget-usd.
#   --provider NAME           Drive each run with another provider's model: deepseek, muse
#                             or zai (scripts/providers.toml, scripts/provider.py).
#   --quiet                   Print only the summary line of each run, not its progress.
#   --stop-file PATH          Stop after the current run when PATH exists (default:
#                             logs/<skill>.stop, in the worktree). The script deletes it.
#   --dry-run                 Print the claude command and exit without running it.

set -euo pipefail

usage() {
  echo "Usage: scripts/agent_loop.sh <land-experiment|next-issue> [--runs N] [--keep-going] [--worktree PATH] [--here] [--log PATH] [--cli claude|agy] [--model NAME] [--permission-mode MODE] [--max-budget-usd AMT] [--provider NAME] [--quiet] [--stop-file PATH] [--dry-run] [-- <claude args>]" >&2
  exit 2
}

if [ "$#" -lt 1 ]; then
  usage
fi

skill="$1"
shift

case "$skill" in
  land-experiment|next-issue) ;;
  -h|--help) usage ;;
  *)
    echo "Unknown skill: $skill (expected land-experiment or next-issue)" >&2
    exit 2
    ;;
esac

max_runs=0
keep_going=false
log_file=""
worktree=""
here=false
permission_mode=""  # empty: the CLI's default, below
max_budget=""
quiet=false
provider=""
cli="claude"
model=""
stop_file=""
dry_run=false
extra_args=()

while [ "$#" -gt 0 ]; do
  case "$1" in
    --runs)
      [ "$#" -ge 2 ] || usage
      max_runs="$2"
      shift 2
      ;;
    --keep-going)
      keep_going=true
      shift
      ;;
    --worktree)
      [ "$#" -ge 2 ] || usage
      worktree="$2"
      shift 2
      ;;
    --here)
      here=true
      shift
      ;;
    --log)
      [ "$#" -ge 2 ] || usage
      log_file="$2"
      shift 2
      ;;
    --permission-mode)
      [ "$#" -ge 2 ] || usage
      permission_mode="$2"
      shift 2
      ;;
    --max-budget-usd)
      [ "$#" -ge 2 ] || usage
      max_budget="$2"
      shift 2
      ;;
    --cli)
      [ "$#" -ge 2 ] || usage
      cli="$2"
      shift 2
      ;;
    --model)
      [ "$#" -ge 2 ] || usage
      model="$2"
      shift 2
      ;;
    --provider)
      [ "$#" -ge 2 ] || usage
      provider="$2"
      shift 2
      ;;
    --quiet)
      quiet=true
      shift
      ;;
    --stop-file)
      [ "$#" -ge 2 ] || usage
      stop_file="$2"
      shift 2
      ;;
    --dry-run)
      dry_run=true
      shift
      ;;
    --)
      shift
      extra_args=("$@")
      break
      ;;
    -h|--help)
      usage
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage
      ;;
  esac
done

case "$cli" in
  claude) ;;
  agy)
    if [ -n "$provider" ] && [ "$provider" != anthropic ]; then
      echo "--provider works only with --cli claude: agy chooses its model with --model" >&2
      exit 2
    fi
    if [ -n "$max_budget" ]; then
      echo "--max-budget-usd works only with --cli claude: agy has no spending cap" >&2
      exit 2
    fi
    ;;
  *)
    echo "Unknown CLI: $cli (expected claude or agy)" >&2
    exit 2
    ;;
esac

case "$max_runs" in
  ''|*[!0-9]*)
    echo "--runs must be a non-negative integer, got: $max_runs" >&2
    exit 2
    ;;
esac

# A path given relative to the current folder, made absolute before the script moves.
absolute() {
  case "$1" in
    /*) printf '%s\n' "$1" ;;
    *) printf '%s\n' "$PWD/$1" ;;
  esac
}

# The scripts next to this one: the worktree's copies may be older or missing.
scripts=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
[ -z "$log_file" ] || log_file=$(absolute "$log_file")
[ -z "$stop_file" ] || stop_file=$(absolute "$stop_file")

common=""
main=""
if [ "$here" != true ]; then
  if ! common=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null); then
    echo "not in a git repository: run from the repository, or pass --here" >&2
    exit 2
  fi
  main=$(dirname "$common")
  if [ -z "$worktree" ]; then
    worktree="$(dirname "$main")/$(basename "$main")-${skill}"
  fi
  worktree=$(absolute "$worktree")
fi
place=${worktree:-$PWD}
[ -n "$log_file" ] || log_file="$place/logs/${skill}.jsonl"
[ -n "$stop_file" ] || stop_file="$place/logs/${skill}.stop"

# Make the worktree when it doesn't exist, and check that it is safe to work in.
prepare_worktree() {
  if [ ! -e "$worktree" ]; then
    git -C "$main" fetch -q origin main
    git -C "$main" worktree add -q --detach "$worktree" origin/main
    echo "created the worktree $worktree" >&2
  fi
  local found
  found=$(git -C "$worktree" rev-parse --path-format=absolute --git-common-dir 2>/dev/null || true)
  if [ "$found" != "$common" ]; then
    echo "$worktree is not a worktree of $main" >&2
    exit 2
  fi
  if [ "$(cd "$worktree" && pwd -P)" = "$(cd "$main" && pwd -P)" ]; then
    echo "$worktree is the main checkout: pass --here to work in it" >&2
    exit 2
  fi
  # git ignores .env, so a new worktree has none. Link the main checkout's.
  if [ ! -e "$worktree/.env" ] && [ -f "$main/.env" ]; then
    ln -s "$main/.env" "$worktree/.env"
  fi
}

# Before each run: stop on uncommitted changes, else move to the newest origin/main.
fresh_worktree() {
  if [ -n "$(git -C "$worktree" status --porcelain)" ]; then
    echo "$worktree has uncommitted changes. Commit or discard them, then start again." >&2
    git -C "$worktree" status --short >&2
    exit 2
  fi
  git -C "$worktree" fetch -q origin main
  git -C "$worktree" switch -q --detach origin/main
}

# The prompt asks Claude to follow the skill in this session, not as "/<skill>". The skill's
# "context: fork" would run it in a forked subagent, and claude -p streams almost nothing of
# a forked subagent's work. Each run here already starts from an empty context.
prompt="Run the ${skill} skill. Read .claude/skills/${skill}/SKILL.md and follow it here, in this session. Don't start it with the Skill tool or as a subagent: this process is already a fresh context, and its output streams to the terminal."
driver="anthropic"
if [ "$cli" = agy ]; then
  # agy is the Antigravity CLI. Its installer puts it in ~/.gemini/bin, which may not be on
  # PATH. AGY names another binary.
  agy=${AGY:-$(command -v agy || printf '%s' "$HOME/.gemini/bin/agy")}
  # The maintainer chose "bypass" as agy's default on 2026-12-02: with --mode auto missing
  # from the account, agy asks for reviews that an unattended run can't give.
  case "${permission_mode:-bypass}" in
    auto) permission=(--mode auto) ;;
    bypass|bypassPermissions) permission=(--dangerously-skip-permissions) ;;
    default) permission=() ;;
    *) permission=(--mode "$permission_mode") ;;
  esac
  # The command for one run with the model $1. An empty $1 lets agy choose.
  agy_cmd() {
    driver="agy/${1:-default}"
    # OFO_DRIVER (open_familyoffice.draw.DRIVER) names the driver for the draw ledger, the
    # PR body and the summary line.
    cmd=(
      env "OFO_DRIVER=${driver}"
      "$agy" -p "$prompt"
      --output-format stream-json
    )
    # An empty array is "unbound" to bash 3.2 under set -u, so add it only when it has items.
    if [ "${#permission[@]}" -gt 0 ]; then
      cmd+=("${permission[@]}")
    fi
    if [ -n "$1" ]; then
      cmd+=(--model "$1")
    fi
    if [ "${#extra_args[@]}" -gt 0 ]; then
      cmd+=("${extra_args[@]}")
    fi
  }
  if [ -n "$model" ]; then
    agy_cmd "$model"
  else
    agy_cmd "<chosen by quota before each run>"  # the dry run's view; each run chooses
  fi
else
  cmd=(
    claude -p "$prompt"
    --output-format stream-json
    --verbose
    --no-session-persistence
    --permission-mode "${permission_mode:-auto}"
  )
  if [ -n "$max_budget" ]; then
    cmd+=(--max-budget-usd "$max_budget")
  fi
  if [ "${#extra_args[@]}" -gt 0 ]; then
    cmd+=("${extra_args[@]}")
  fi
  if [ -n "$model" ]; then
    cmd+=(--model "$model")
  fi
fi

# With a provider, provider.py sets the environment for its model, then runs claude.
if [ -n "$provider" ] && [ "$provider" != anthropic ]; then
  driver=$(python3 "$scripts/provider.py" driver "$provider")  # fails for an unknown name
  cmd=(python3 "$scripts/provider.py" exec "$provider" -- "${cmd[@]}")
fi

if [ "$dry_run" = true ]; then
  echo "folder: $place" >&2
  printf '%q ' "${cmd[@]}"
  printf '>> %q\n' "$log_file"
  exit 0
fi

if [ "$cli" = agy ] && [ ! -x "$agy" ]; then
  echo "agy not found at $agy: install the Antigravity CLI, or set AGY to its path" >&2
  exit 2
fi
if [ "$here" != true ]; then
  prepare_worktree
fi
cd "$place"
if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  source .env
  set +a
fi
echo "folder: $place | log: $log_file | stop file: $stop_file" >&2

mkdir -p "$(dirname "$log_file")" "$(dirname "$stop_file")"
events_file="${log_file%.jsonl}.events.jsonl"
filter=(python3 "$scripts/token_usage.py" --stream "$log_file" --events "$events_file")
if [ "$quiet" = true ]; then
  filter+=(--quiet)
fi
if [ -e "$stop_file" ]; then
  echo "removed an old stop file: $stop_file" >&2
  rm -f "$stop_file"
fi

# Job control puts each run in its own process group. Then Ctrl-C at the terminal reaches
# only this script, and the trap below decides what to do with it.
set -m
stopping=false
woke=false
job=""

on_interrupt() {
  woke=true
  if [ "$stopping" = true ]; then
    echo "stopping now" >&2
    if [ -n "$job" ]; then
      kill -TERM -- "-$job" 2>/dev/null || true
    fi
    exit 130
  fi
  stopping=true
  echo "stopping after run ${run} finishes (press Ctrl-C again to stop now)" >&2
}
trap on_interrupt INT

run=0
status=0
while :; do
  run=$((run + 1))
  if [ "$here" != true ]; then
    fresh_worktree
  fi
  # agy with no --model: the model with quota left, chosen again for each run.
  if [ "$cli" = agy ] && [ -z "$model" ]; then
    if ! chosen=$(python3 "$scripts/agy_model.py" choose --agy "$agy"); then
      echo "stopped before run ${run}: no agy model to use (see above)" >&2
      exit 3
    fi
    echo "run ${run}: agy model ${chosen}, chosen by quota" >&2
    agy_cmd "$chosen"
  fi
  # The run reads no input: a job in the background that reads the terminal stops.
  ( "${cmd[@]}" < /dev/null | "${filter[@]}" --driver "$driver" --run "$run" ) &
  job=$!
  # A trapped signal interrupts "wait" and sets "woke". Then wait again: bash keeps the
  # run's status, so a second wait also gives it when the run ended at the same time.
  while :; do
    woke=false
    if wait "$job"; then
      status=0
    else
      status=$?
    fi
    if [ "$woke" != true ]; then
      break
    fi
  done
  job=""

  if [ "$status" -ne 0 ] && [ "$keep_going" != true ]; then
    exit "$status"
  fi
  if [ "$stopping" = true ]; then
    echo "stopped after run ${run}" >&2
    exit "$status"
  fi
  if [ -e "$stop_file" ]; then
    rm -f "$stop_file"
    echo "stopped after run ${run}: found ${stop_file}" >&2
    exit "$status"
  fi
  if [ "$max_runs" -gt 0 ] && [ "$run" -ge "$max_runs" ]; then
    break
  fi
done
