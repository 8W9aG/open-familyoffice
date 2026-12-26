#!/usr/bin/env bash
# Run land-experiment or next-issue in a fresh Claude Code process per iteration (#1448).
# With --cli agy, each run is a fresh Antigravity CLI (agy) process instead.
#
# Each iteration starts from zero conversation context. The script shows each tool call and
# text block as it happens, keeps every event in logs/<skill>.events.jsonl, keeps the run's
# result in logs/<skill>.jsonl, and prints one summary line with the run's length and token
# counts. Each line it prints, and each message of the loop, starts with the UTC time, such
# as 2026-12-03T17:50:40Z (#1811). Each event in the events log gets "received", the UTC
# time at which it came, to the millisecond; the CLI's own "timestamp" stays as it is. Each
# result in logs/<skill>.jsonl gets "started" and "ended", the run's UTC start and end.
#
# The loop works in its own worktree, ../<repo>-<skill> next to the main checkout, so it
# never switches branches in a checkout that a person uses. The script makes the worktree
# when it doesn't exist, and links the main checkout's .env into it. From .env, each run
# gets only the keys in AGENT_KEYS (#1528). Before each run, it
# moves the worktree to the newest origin/main. Uncommitted changes, after a run or at the
# start, go to a pushed wip/ branch, and the worktree is reset (salvage_worktree, #4361).
#
# A loop locks its worktree (logs/agent_loop.lock, a link to the loop's process ID) until
# it exits. When another live loop holds ../<repo>-<skill>, or it has uncommitted changes,
# the loop takes ../<repo>-<skill>-2, then -3, and so on. A lock whose process has ended is
# taken over.
#
# To stop after the current run, press Ctrl-C once, or create the stop file
# (default logs/<skill>.stop in the worktree) from another terminal. Press Ctrl-C twice to
# stop at once. macOS's /bin/bash 3.2 sometimes loses a Ctrl-C (#2333): if the loop doesn't
# say "stopping after run N" or "stopping now", press Ctrl-C again.
#
# Usage:
#   scripts/agent_loop.sh <land-experiment|next-issue> [options] [-- <extra claude args>]
#
# Options:
#   --runs N                  Stop after N runs (default: 0, unlimited).
#   --keep-going              Continue after a failed run instead of stopping.
#   --worktree PATH           The worktree to work in (default: the first free one of
#                             ../<repo>-<skill>, ../<repo>-<skill>-2, ...). A named worktree
#                             that another loop holds is refused.
#   --here                    Work in the current folder, with no worktree of its own.
#   --no-salvage              Refuse uncommitted changes; don't save them to a wip/ branch.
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
#                             agy, the default is also "auto", which passes --mode auto.
#                             "default" passes nothing, and any other mode passes
#                             --mode MODE. Both skills refuse bypass, bypassPermissions,
#                             --dangerously-skip-permissions,
#                             --allow-dangerously-skip-permissions, and their one-token
#                             forms with either CLI (#1528). Unattended land-experiment
#                             runs skip web search and use docs/literature/ only (#1528).
#   --max-budget-usd AMOUNT   Cap per-run spend via claude --max-budget-usd.
#   --provider NAME           Drive each run with another provider's model: deepseek
#                             or zai (scripts/providers.toml, scripts/provider.py).
#   --quiet                   Print only the summary line of each run, not its progress.
#   --stop-file PATH          Stop after the current run when PATH exists (default:
#                             logs/<skill>.stop, in the worktree). The script deletes it.
#   --dry-run                 Print the claude command and exit without running it.

set -euo pipefail

usage() {
  echo "Usage: scripts/agent_loop.sh <land-experiment|next-issue> [--runs N] [--keep-going] [--worktree PATH] [--here] [--no-salvage] [--log PATH] [--cli claude|agy] [--model NAME] [--permission-mode MODE] [--max-budget-usd AMT] [--provider NAME] [--quiet] [--stop-file PATH] [--dry-run] [-- <claude args>]" >&2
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
named=false
here=false
salvage=true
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
      named=true
      worktree="$2"
      shift 2
      ;;
    --here)
      here=true
      shift
      ;;
    --no-salvage) salvage=false; shift ;;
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
    --permission-mode=*)
      permission_mode="${1#--permission-mode=}"
      shift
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

# Both unattended skills keep permission checks on under either CLI (#1528).
# Match one-token forms too, both via --permission-mode and after --.
for arg in "$permission_mode" "${extra_args[@]+"${extra_args[@]}"}"; do
  case "$arg" in
    bypass|bypassPermissions|--dangerously-skip-permissions|--dangerously-skip-permissions=*|--allow-dangerously-skip-permissions|--allow-dangerously-skip-permissions=*|--permission-mode=bypass|--permission-mode=bypassPermissions|--mode=bypass|--mode=bypassPermissions)
      echo "${skill} refuses ${arg}: unattended runs keep permission checks on" >&2
      exit 2
      ;;
  esac
done

case "$max_runs" in
  ''|*[!0-9]*)
    echo "--runs must be a non-negative integer, got: $max_runs" >&2
    exit 2
    ;;
esac

# The scripts next to this one: the worktree's copies may be older or missing.
scripts=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# say, absolute, and the worktree's functions: claim_worktree, release_lock, choose_worktree,
# salvage_worktree, fresh_worktree.
# shellcheck source=scripts/agent_loop_worktree.sh
source "$scripts/agent_loop_worktree.sh"

# py: the project's Python, which runs the helper scripts below (#4360).
# shellcheck source=scripts/agent_loop_python.sh
source "$scripts/agent_loop_python.sh"
[ -z "$log_file" ] || log_file=$(absolute "$log_file")
[ -z "$stop_file" ] || stop_file=$(absolute "$stop_file")

common=""
main=""
if [ "$here" != true ]; then
  if ! common=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null); then
    say "not in a git repository: run from the repository, or pass --here"
    exit 2
  fi
  main=$(dirname "$common")
  if [ -z "$worktree" ]; then
    worktree="$(dirname "$main")/$(basename "$main")-${skill}"
  fi
  worktree=$(absolute "$worktree")
elif [ -f .git ]; then
  common=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null || true)
fi
given_log=$log_file
given_stop=$stop_file

# The log and the stop file: the ones given, else those in the folder the loop works in.
set_paths() {
  place=${worktree:-$PWD}
  log_file=${given_log:-"$place/logs/${skill}.jsonl"}
  stop_file=${given_stop:-"$place/logs/${skill}.stop"}
}
set_paths

# The prompt asks Claude to follow the skill in this session, not as "/<skill>" or as a
# subagent: claude -p streams almost nothing of a subagent's work. Each run here already
# starts from an empty context.
prompt="Run the ${skill} skill. Read .claude/skills/${skill}/SKILL.md and follow it here, in this session. Don't start it with the Skill tool or as a subagent: this process is already a fresh context, and its output streams to the terminal."
if [ "$skill" = land-experiment ]; then
  prompt="${prompt} This is an unattended run: do not search the web or fetch web pages. Build from registered datasets and literature pages already in docs/literature/ only."
fi
driver="anthropic"
if [ "$cli" = agy ]; then
  # agy is the Antigravity CLI. Its installer puts it in ~/.gemini/bin, which may not be on
  # PATH. AGY names another binary.
  agy=${AGY:-$(command -v agy || printf '%s' "$HOME/.gemini/bin/agy")}
  # Both skills default agy to auto so unattended runs keep permission checks on (#1528).
  agy_default=auto
  case "${permission_mode:-$agy_default}" in
    auto) permission=(--mode auto) ;;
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
    # Repo-checked-in permission rules apply for this session only (#3092).
    agy_settings="$(dirname "$scripts")/.gemini/antigravity-cli/settings.json"
    if [ -f "$agy_settings" ]; then
      cmd+=(--settings "$agy_settings")
    fi
    # Worktrees point .git at the main checkout's .git dir, outside the worktree sandbox.
    if [ -n "$common" ]; then
      cmd+=(--add-dir "$common")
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
  if [ "$skill" = land-experiment ]; then
    cmd+=(--disallowedTools "WebSearch,WebFetch")
  fi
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
  driver=$("$py" "$scripts/provider.py" driver "$provider")  # fails for an unknown name
  cmd=("$py" "$scripts/provider.py" exec "$provider" -- "${cmd[@]}")
fi

if [ "$dry_run" = true ]; then
  say "folder: $place"
  printf '%q ' "${cmd[@]}"
  printf '>> %q\n' "$log_file"
  exit 0
fi

if [ "$cli" = agy ] && [ ! -x "$agy" ]; then
  say "agy not found at $agy: install the Antigravity CLI, or set AGY to its path"
  exit 2
fi
if [ "$here" != true ]; then
  trap release_lock EXIT
  choose_worktree
  set_paths
fi
cd "$place"
# Mark unattended runs so skills skip web search and use local sources only (#1528).
export OFO_UNATTENDED=1
# The keys from .env that the skills' scripts read: Linear, and the data sources' fetchers.
# A run gets no other key from .env, so it can't send one out (#1528). scripts/provider.py
# reads a provider's key from .env itself.
AGENT_KEYS=(LINEAR_API_KEY FRED_API_KEY ALPHA_VANTAGE_API_KEY SEC_USER_AGENT)
if [ -f .env ]; then
  for key in "${AGENT_KEYS[@]}"; do
    # .env is read in a clean shell, so its other keys stay out of this one.
    # shellcheck disable=SC2016 # the clean shell expands the script's "$1", not this one
    if value=$(env -i "$BASH" -c \
      'set -a; source ./.env >/dev/null 2>&1; [ -n "${!1+x}" ] && printf %s "${!1}"' _ "$key"); then
      export "$key=$value"
    fi
  done
fi
say "folder: $place | log: $log_file | stop file: $stop_file"

mkdir -p "$(dirname "$log_file")" "$(dirname "$stop_file")"
events_file="${log_file%.jsonl}.events.jsonl"
filter=("$py" "$scripts/token_usage.py" --stream "$log_file" --events "$events_file")
if [ "$quiet" = true ]; then
  filter+=(--quiet)
fi
if [ -e "$stop_file" ]; then
  say "removed an old stop file: $stop_file"
  rm -f "$stop_file"
fi

# Job control puts each run in its own process group. Then Ctrl-C at the terminal reaches
# only this script, and the trap below decides what to do with it.
set -m
stopping=false
announced=false
woke=false
job=""

# The trap only sets flags. Bash 5.1 drops a SIGINT that comes while this trap runs. So the
# main loop, not the trap, prints the message of the first Ctrl-C: when a person sees it,
# the trap is done, and a second Ctrl-C runs the trap again (#1879).
on_interrupt() {
  woke=true
  if [ "$stopping" = true ]; then
    # Ignore further presses, so that one can't break into release_lock on the way out.
    trap '' INT
    say "stopping now"
    if [ -n "$job" ]; then
      end_run
    fi
    exit 130
  fi
  stopping=true
}
trap on_interrupt INT

# Stop the run's process group, and wait until no process of it is left. On macOS, a process
# that the run forks while a kill goes out can miss it and keep running (#2333). So send the
# signal again each 0.1 s: TERM for about 5 s, then KILL. Give up after about 10 s.
end_run() {
  local tries=0 signal=TERM
  kill -TERM -- "-$job" 2>/dev/null || true
  wait "$job" 2>/dev/null || true  # reap the run, so that the group can become empty
  while [ "$tries" -lt 100 ] && kill -0 -- "-$job" 2>/dev/null; do
    tries=$((tries + 1))
    if [ "$tries" -gt 50 ]; then
      signal=KILL
    fi
    kill -"$signal" -- "-$job" 2>/dev/null || true
    sleep 0.1
  done
}

# Print the message of the first Ctrl-C once, outside the trap.
announce_stop() {
  if [ "$stopping" = true ] && [ "$announced" != true ]; then
    announced=true
    say "stopping after run ${run} finishes (press Ctrl-C again to stop now)"
  fi
}

run=0
status=0
while :; do
  run=$((run + 1))
  if [ "$here" != true ]; then
    fresh_worktree
  fi
  # agy with no --model: the model with quota left, chosen again for each run.
  if [ "$cli" = agy ] && [ -z "$model" ]; then
    if ! chosen=$("$py" "$scripts/agy_model.py" choose --agy "$agy"); then
      say "stopped before run ${run}: no agy model to use (see above)"
      exit 3
    fi
    say "run ${run}: agy model ${chosen}, chosen by quota"
    agy_cmd "$chosen"
  fi
  # The run reads no input: a job in the background that reads the terminal stops.
  ( "${cmd[@]}" < /dev/null | "${filter[@]}" --driver "$driver" --run "$run" ) &
  job=$!
  # Wait in steps of at most 1 second while the run is alive. After each step, the loop
  # prints the message of a first Ctrl-C. A trapped signal that comes just before "wait"
  # starts can wait until that "wait" ends, so the step also limits that delay (#1879).
  while kill -0 "$job" 2>/dev/null; do
    announce_stop
    sleep 1 &
    wait "$!" || true
  done
  # The run has ended. A trapped signal interrupts "wait" and sets "woke". Then wait again:
  # bash keeps the run's status, so a second wait also gives it.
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
  announce_stop
  # Save what the run left. Two Ctrl-Cs skip this (a push can be slow): the next start does it.
  [ "$here" = true ] || salvage_after_run

  if [ "$status" -ne 0 ] && [ "$keep_going" != true ]; then
    exit "$status"
  fi
  if [ "$stopping" = true ]; then
    say "stopped after run ${run}"
    exit "$status"
  fi
  if [ -e "$stop_file" ]; then
    rm -f "$stop_file"
    say "stopped after run ${run}: found ${stop_file}"
    exit "$status"
  fi
  if [ "$max_runs" -gt 0 ] && [ "$run" -ge "$max_runs" ]; then
    break
  fi
done
