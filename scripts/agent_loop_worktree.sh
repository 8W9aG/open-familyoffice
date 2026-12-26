#!/usr/bin/env bash
# The worktree of scripts/agent_loop.sh: choose one, lock it, and refresh it before each run.
# agent_loop.sh sources this file. The functions read its variables: main, common, worktree,
# named and lock. Its messages go through say(), which adds the UTC time.
# Uncommitted changes go to a wip/ branch before the folder is used again, unless salvage is
# false (salvage_worktree, #4361).
# shellcheck disable=SC2154  # main, common, named, skill and salvage are set in agent_loop.sh

MAX_WORKTREES=9  # ../<repo>-<skill> and -2 to -9
MAX_DIRTY=2  # dirty folders that choose_worktree skips before it stops (#4361)
FETCH_TRIES=5  # fetches of origin/main before the loop gives up
FETCH_WAIT=${AGENT_LOOP_FETCH_WAIT:-3}  # seconds before the first retry; each wait is longer
lock=""  # the lock this loop holds, removed when it exits

# Write one message to stderr, after the UTC time (#1811). The form is STAMP_FORMAT in
# scripts/loop_clock.py, which starts each line of a run: a test checks that they match.
say() {
  printf '%s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" >&2
}

# A path given relative to the current folder, made absolute before the script moves.
absolute() {
  case "$1" in
    /*) printf '%s\n' "$1" ;;
    *) printf '%s\n' "$PWD/$1" ;;
  esac
}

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
      say "fetch of origin/main failed (try $n of $FETCH_TRIES): trying again"
      sleep $((FETCH_WAIT * n))
    fi
  done
  say "fetch of origin/main failed $FETCH_TRIES times: stopping"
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
    say "created the worktree $path"
  fi
  found=$(git -C "$path" rev-parse --path-format=absolute --git-common-dir 2>/dev/null || true)
  if [ "$found" != "$common" ]; then
    say "$path is not a worktree of $main"
    return 2
  fi
  if [ "$(cd "$path" && pwd -P)" = "$(cd "$main" && pwd -P)" ]; then
    say "$path is the main checkout: pass --here to work in it"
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
    say "took over the lock of process ${holder:-unknown}, which has ended, in $path"
    rm -f "$path/logs/agent_loop.lock"
    ln -s "$$" "$path/logs/agent_loop.lock" 2>/dev/null || return 1
  fi
  lock="$path/logs/agent_loop.lock"
  # This loop holds the lock, so no other loop works in the folder while it is salvaged.
  if [ "$salvage" = true ]; then
    salvage_worktree "$path" "it had uncommitted changes when the loop started" || true
  fi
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

# Save the uncommitted changes of the worktree $1 to a new branch, push it, and then clean
# the worktree (#4361). $2 is the reason, for the commit message. A worktree with no change
# is not changed. Returns 0 when the worktree is clean at the end, and 1 when the changes
# could not be put on a branch: then the worktree is not changed.
# The commit has HEAD as its parent, and MERGE_HEAD too during a merge. An unfinished merge,
# rebase, cherry-pick or revert is not aborted, because an abort discards the conflict
# resolutions of the run. The commit keeps the files as they are, conflict markers too, and
# its message records the operation. When the push fails, the branch stays in the local
# repository, which all worktrees share.
salvage_worktree() {
  local path=$1 reason=$2 changes head unfinished="" op tree commit branch stamp
  local parents
  changes=$(git -C "$path" status --short)
  if [ -z "$changes" ]; then
    return 0
  fi
  head=$(git -C "$path" symbolic-ref -q --short HEAD || echo "detached HEAD")
  parents=(-p "$(git -C "$path" rev-parse HEAD)")
  if git -C "$path" rev-parse -q --verify MERGE_HEAD >/dev/null; then
    unfinished="a merge of $(git -C "$path" rev-parse MERGE_HEAD)"
    parents+=(-p "$(git -C "$path" rev-parse MERGE_HEAD)")
  fi
  for op in rebase-merge rebase-apply; do
    if [ -d "$(git -C "$path" rev-parse --path-format=absolute --git-path "$op")" ]; then
      unfinished="a rebase of $(cat "$(git -C "$path" rev-parse --path-format=absolute \
        --git-path "$op/head-name")" 2>/dev/null || echo "an unknown branch")"
    fi
  done
  for op in CHERRY_PICK_HEAD REVERT_HEAD; do
    if git -C "$path" rev-parse -q --verify "$op" >/dev/null; then
      unfinished="a ${op%_HEAD} of $(git -C "$path" rev-parse "$op")"
    fi
  done
  stamp=$(date -u +%Y%m%dT%H%M%SZ)
  branch="wip/${skill}-${stamp}"
  if git -C "$path" rev-parse -q --verify "refs/heads/$branch" >/dev/null; then
    branch="$branch-$$"
  fi
  # "git add -A" follows .gitignore, so logs/, .env and the local stores stay out. It also
  # marks each conflicted file as resolved, so that write-tree can write the index.
  # commit-tree makes the commit without moving the branch that is checked out.
  if ! git -C "$path" add -A \
    || ! tree=$(git -C "$path" write-tree) \
    || ! commit=$(printf '%s\n' \
      "WIP saved by scripts/agent_loop.sh ${skill} (#4361)" "" \
      "Folder: $path" "Reason: $reason" "Checked out: $head" \
      "Unfinished operation: ${unfinished:-none}" "" "git status --short:" "$changes" \
      | salvage_git "$path" commit-tree "$tree" "${parents[@]}") \
    || ! git -C "$path" branch "$branch" "$commit"; then
    say "SALVAGE FAILED in $path: could not put its changes on a branch. Nothing was reset."
    git -C "$path" status --short >&2
    return 1
  fi
  if [ -n "$unfinished" ]; then
    say "$path had an unfinished operation: $unfinished. Saved as it was, without an abort."
  fi
  if git -C "$path" push -q origin "$branch:refs/heads/$branch"; then
    say "saved the uncommitted changes of $path to $branch, pushed to origin"
  else
    say "WORK NOT PUSHED: the push of $branch failed. The changes of $path are only in the" \
      "local branch $branch of $main. Push it by hand: git push origin $branch"
  fi
  git -C "$path" reset -q --hard
  git -C "$path" clean -fdq
  # These remove the state of an unfinished rebase, cherry-pick or revert, and change no file.
  git -C "$path" rebase --quit 2>/dev/null || true
  git -C "$path" cherry-pick --quit 2>/dev/null || true
  git -C "$path" revert --quit 2>/dev/null || true
  git -C "$path" switch -q --detach origin/main
}

# git in the folder $1, with a name and an e-mail address for the commit when git has none.
salvage_git() {
  local path=$1
  shift
  if [ -z "$(git -C "$path" config user.email || true)" ]; then
    GIT_AUTHOR_NAME=${GIT_AUTHOR_NAME:-agent_loop} \
      GIT_AUTHOR_EMAIL=${GIT_AUTHOR_EMAIL:-agent_loop@localhost} \
      GIT_COMMITTER_NAME=${GIT_COMMITTER_NAME:-agent_loop} \
      GIT_COMMITTER_EMAIL=${GIT_COMMITTER_EMAIL:-agent_loop@localhost} git -C "$path" "$@"
  else
    git -C "$path" "$@"
  fi
}

# After a run: save what it left, unless salvage is false. With salvage false, the next
# fresh_worktree stops on the changes.
salvage_after_run() {
  if [ "$salvage" = true ]; then
    salvage_worktree "$worktree" "run ${run} ended with status ${status}" || true
  fi
}

# Take the named worktree, or the first free one of ../<repo>-<skill>, -2, -3, ...
# Stop when more than MAX_DIRTY folders have uncommitted changes that stay (#4361).
choose_worktree() {
  local status=0 n base=$worktree dirty=0 dirty_list=""
  if [ "$named" = true ]; then
    claim_worktree "$worktree" || status=$?
    case "$status" in
      0) return 0 ;;
      1) say "$worktree is in use by another loop (process $(readlink "$worktree/logs/agent_loop.lock"))" ;;
      3) say "$worktree has uncommitted changes. Commit or discard them, then start again."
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
      1) say "$worktree is in use by another loop: trying the next" ;;
      3) dirty=$((dirty + 1))
         dirty_list="$dirty_list $worktree"
         if [ "$dirty" -gt "$MAX_DIRTY" ]; then
           say "$dirty worktrees have uncommitted changes that the loop did not save:$dirty_list." \
             "Stopping: save or discard their changes, then start again (#4361)."
           exit 2
         fi
         say "$worktree has uncommitted changes: trying the next. Look at them when you can." ;;
    esac
  done
  say "no free worktree among $base to $base-$MAX_WORKTREES"
  exit 2
}

# Before each run: save uncommitted changes to a branch (or with salvage false, stop on
# them), then move to the newest origin/main.
fresh_worktree() {
  if [ "$salvage" = true ]; then
    salvage_worktree "$worktree" "it had uncommitted changes before run ${run:-1}" || exit 2
  fi
  if [ -n "$(git -C "$worktree" status --porcelain)" ]; then
    say "$worktree has uncommitted changes. Commit or discard them, then start again."
    git -C "$worktree" status --short >&2
    exit 2
  fi
  fetch_main "$worktree" || exit 2
  git -C "$worktree" switch -q --detach origin/main
}
