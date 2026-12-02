#!/usr/bin/env bash
# Run land-experiment or next-issue in a fresh Claude Code process per iteration (#1448).
#
# Each iteration starts from zero conversation context, appends the raw JSON output to
# logs/<skill>.jsonl, and prints one summary line with token counts and the RESULT: line.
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
#   --dry-run                 Print the claude command and exit without running it.

set -euo pipefail

usage() {
  echo "Usage: scripts/agent_loop.sh <land-experiment|next-issue> [--runs N] [--keep-going] [--log PATH] [--permission-mode MODE] [--max-budget-usd AMT] [--dry-run] [-- <claude args>]" >&2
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
  --output-format json
  --no-session-persistence
  --permission-mode "$permission_mode"
)
if [ -n "$max_budget" ]; then
  cmd+=(--max-budget-usd "$max_budget")
fi
if [ "${#extra_args[@]}" -gt 0 ]; then
  cmd+=("${extra_args[@]}")
fi

if [ "$dry_run" = true ]; then
  printf '%q ' "${cmd[@]}"
  printf '>> %q\n' "$log_file"
  exit 0
fi

mkdir -p "$(dirname "$log_file")"

run=0
while :; do
  run=$((run + 1))
  tmp_out=$(mktemp)
  status=0
  if ! "${cmd[@]}" > "$tmp_out"; then
    status=$?
  fi

  if [ -s "$tmp_out" ]; then
    # Normalize to one JSON line so logs/<skill>.jsonl stays valid JSONL.
    json_line=$(python3 -c 'import json, sys; print(json.dumps(json.loads(sys.stdin.read())))' < "$tmp_out" 2>/dev/null || true)
    if [ -n "$json_line" ]; then
      printf '%s\n' "$json_line" >> "$log_file"
      printf '%s\n' "$json_line" | python3 scripts/token_usage.py --summary-line --run "$run"
      is_error=$(printf '%s\n' "$json_line" | python3 -c 'import json, sys; print("true" if json.loads(sys.stdin.read()).get("is_error") else "false")')
      if [ "$is_error" = true ]; then
        status=1
      fi
    else
      echo "run ${run}: error | non-JSON output from claude (exit ${status})" >&2
      tail -n 20 "$tmp_out" >&2
      status=1
    fi
  else
    echo "run ${run}: error | empty output from claude (exit ${status})" >&2
    status=1
  fi
  rm -f "$tmp_out"

  if [ "$status" -ne 0 ] && [ "$keep_going" != true ]; then
    exit "$status"
  fi
  if [ "$max_runs" -gt 0 ] && [ "$run" -ge "$max_runs" ]; then
    break
  fi
done
