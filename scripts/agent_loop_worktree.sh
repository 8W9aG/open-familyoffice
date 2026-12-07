#!/usr/bin/env bash
# The worktree of scripts/agent_loop.sh: choose one, lock it, and refresh it before each run.
# agent_loop.sh sources this file. The functions read its variables: main, common, worktree,
# named and lock.
# shellcheck disable=SC2154  # main, common and named are set in agent_loop.sh

MAX_WORKTREES=9  # ../<repo>-<skill> and -2 to -9
FETCH_TRIES=5  # fetches of origin/main before the loop gives up
FETCH_WAIT=${AGENT_LOOP_FETCH_WAIT:-3}  # seconds before the first retry; each wait is longer
lock=""  # the lock this loop holds, removed when it exits

# Fetch origin's main into the checkout $1, and try again when it fails.
# Every worktree shares refs/remotes/origin/main. So when two loops fetch at once, git can
# refuse to lock the ref ("cannot lock ref ... but expected ..."), and the fetch fails.
# The next try sees the ref that the other loop wrote.
fetch_main() {
  local n
  for n in $(seq 1 "$FETCH_TRIES"); do
    if git -C "$1" fetch -q origin main; then
      return 0
    fi
    if [ "$n" -lt "$FETCH_TRIES" ]; then
      echo "fetch of origin/main failed (try $n of $FETCH_TRIES): trying again" >&2
      sleep $((FETCH_WAIT * n))
    fi
  done
  echo "fetch of origin/main failed $FETCH_TRIES times: stopping" >&2
  return 1
}

# Make the worktree $1 when it doesn't exist, check it, and lock it for this loop.
# Returns 0 when this loop holds it, 1 when another live loop holds it, 2 when it can't be
# used (the message says why), and 3 when it has uncommitted changes.
claim_worktree() {
  local path=$1 found holder
  if [ ! -e "$path" ]; then
    fetch_main "$main" || exit 2
    # Two loops can try at once: the one whose "worktree add" fails tries the next path.
    if ! git -C "$main" worktree add -q --detach "$path" origin/main 2>/dev/null; then
      return 1
    fi
    echo "created the worktree $path" >&2
  fi
  found=$(git -C "$path" rev-parse --path-format=absolute --git-common-dir 2>/dev/null || true)
  if [ "$found" != "$common" ]; then
    echo "$path is not a worktree of $main" >&2
    return 2
  fi
  if [ "$(cd "$path" && pwd -P)" = "$(cd "$main" && pwd -P)" ]; then
    echo "$path is the main checkout: pass --here to work in it" >&2
    return 2
  fi
  # The lock is a link whose target is the process ID: "ln -s" makes it in one step, or
  # fails when it exists. logs/ is git-ignored, so the lock is no uncommitted change.
  mkdir -p "$path/logs"
  if ! ln -s "$$" "$path/logs/agent_loop.lock" 2>/dev/null; then
    holder=$(readlink "$path/logs/agent_loop.lock" 2>/dev/null || true)
    if [ -n "$holder" ] && kill -0 "$holder" 2>/dev/null; then
      return 1
    fi
    echo "took over the lock of process ${holder:-unknown}, which has ended, in $path" >&2
    rm -f "$path/logs/agent_loop.lock"
    ln -s "$$" "$path/logs/agent_loop.lock" 2>/dev/null || return 1
  fi
  lock="$path/logs/agent_loop.lock"
  if [ -n "$(git -C "$path" status --porcelain)" ]; then
    release_lock
    return 3
  fi
  # git ignores .env, so a new worktree has none. Link the main checkout's.
  if [ ! -e "$path/.env" ] && [ -f "$main/.env" ]; then
    ln -s "$main/.env" "$path/.env"
  fi
  return 0
}

# Remove this loop's lock, if it still holds it.
release_lock() {
  if [ -n "$lock" ] && [ "$(readlink "$lock" 2>/dev/null)" = "$$" ]; then
    rm -f "$lock"
  fi
  lock=""
}

# Take the named worktree, or the first free one of ../<repo>-<skill>, -2, -3, ...
choose_worktree() {
  local status=0 n base=$worktree
  if [ "$named" = true ]; then
    claim_worktree "$worktree" || status=$?
    case "$status" in
      0) return 0 ;;
      1) echo "$worktree is in use by another loop (process $(readlink "$worktree/logs/agent_loop.lock"))" >&2 ;;
      3) echo "$worktree has uncommitted changes. Commit or discard them, then start again." >&2
         git -C "$worktree" status --short >&2 ;;
    esac
    exit 2
  fi
  for n in $(seq 1 "$MAX_WORKTREES"); do
    worktree=$base
    if [ "$n" -gt 1 ]; then
      worktree="$base-$n"
    fi
    status=0
    claim_worktree "$worktree" || status=$?
    case "$status" in
      0) return 0 ;;
      1) echo "$worktree is in use by another loop: trying the next" >&2 ;;
      3) echo "$worktree has uncommitted changes: trying the next. Look at them when you can." >&2 ;;
    esac
  done
  echo "no free worktree among $base to $base-$MAX_WORKTREES" >&2
  exit 2
}

# Before each run: stop on uncommitted changes, else move to the newest origin/main.
fresh_worktree() {
  if [ -n "$(git -C "$worktree" status --porcelain)" ]; then
    echo "$worktree has uncommitted changes. Commit or discard them, then start again." >&2
    git -C "$worktree" status --short >&2
    exit 2
  fi
  fetch_main "$worktree" || exit 2
  git -C "$worktree" switch -q --detach origin/main
}
