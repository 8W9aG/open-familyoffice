#!/usr/bin/env bash
# Run land-experiment or next-issue in a fresh Claude Code process per iteration (#1448).
#
# Each iteration starts from zero conversation context. The script shows each tool call and
# text block as it happens, keeps every event in logs/<skill>.events.jsonl, keeps the run's
# result in logs/<skill>.jsonl, and prints one summary line with the token counts.
#
# To stop after the current run, press Ctrl-C once, or create the stop file
# (default logs/<skill>.stop) from another terminal. Press Ctrl-C twice to stop at once.
#
# Usage:
#   scripts/agent_loop.sh <land-experiment|next-issue> [options] [-- <extra claude args>]
#
# Options:
#   --runs N                  Stop after N runs (default: 0, unlimited).
#   --keep-going              Continue after a failed run instead of stopping.
#   --log PATH                JSONL output file (default: logs/<skill>.jsonl).
#   --permission-mode MODE    Pass --permission-mode MODE to claude (default: auto).
#   --max-budget-usd AMOUNT   Cap per-run spend via claude --max-budget-usd.
#   --provider NAME           Drive each run with another provider's model: deepseek, muse
#                             or zai (scripts/providers.toml, scripts/provider.py). Each PR
#                             of such a run stays a draft for a person to review.
#   --quiet                   Print only the summary line of each run, not its progress.
#   --stop-file PATH          Stop after the current run when PATH exists (default:
#                             logs/<skill>.stop). The script deletes the file.
#   --dry-run                 Print the claude command and exit without running it.

set -euo pipefail

usage() {
  echo "Usage: scripts/agent_loop.sh <land-experiment|next-issue> [--runs N] [--keep-going] [--log PATH] [--permission-mode MODE] [--max-budget-usd AMT] [--provider NAME] [--quiet] [--stop-file PATH] [--dry-run] [-- <claude args>]" >&2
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
log_file="logs/${skill}.jsonl"
permission_mode="auto"
max_budget=""
quiet=false
provider=""
stop_file="logs/${skill}.stop"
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

case "$max_runs" in
  ''|*[!0-9]*)
    echo "--runs must be a non-negative integer, got: $max_runs" >&2
    exit 2
    ;;
esac

if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  source .env
  set +a
fi

cmd=(
  claude -p "/${skill}"
  --output-format stream-json
  --verbose
  --no-session-persistence
  --permission-mode "$permission_mode"
)
if [ -n "$max_budget" ]; then
  cmd+=(--max-budget-usd "$max_budget")
fi
if [ "${#extra_args[@]}" -gt 0 ]; then
  cmd+=("${extra_args[@]}")
fi

# With a provider, provider.py sets the environment for its model, then runs claude.
driver="anthropic"
if [ -n "$provider" ] && [ "$provider" != anthropic ]; then
  driver=$(python3 scripts/provider.py driver "$provider")  # fails for an unknown name
  cmd=(python3 scripts/provider.py exec "$provider" -- "${cmd[@]}")
fi

if [ "$dry_run" = true ]; then
  printf '%q ' "${cmd[@]}"
  printf '>> %q\n' "$log_file"
  exit 0
fi

mkdir -p "$(dirname "$log_file")" "$(dirname "$stop_file")"
events_file="${log_file%.jsonl}.events.jsonl"
filter=(python3 scripts/token_usage.py --stream "$log_file" --events "$events_file"
  --driver "$driver")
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
  # The run reads no input: a job in the background that reads the terminal stops.
  ( "${cmd[@]}" < /dev/null | "${filter[@]}" --run "$run" ) &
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
