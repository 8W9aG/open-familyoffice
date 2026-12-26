---
name: land-experiment
description: Run one experiment from draw to merge. It runs in the session that starts it. It runs `choose-next-experiment`, builds the site, marks the PR ready, merges main in, waits for CI in one blocking call, and merges when every check passes. Use as `/loop /land-experiment` interactively or via `scripts/agent_loop.sh land-experiment` unattended. It ends with one `RESULT:` line.
---

# Land an experiment

This skill turns one draw into a merged PR (#610). Start each run in a fresh context, so prior runs do not bloat input tokens (#1448).

## Fresh context

- **Interactive loop:** Run `/loop /land-experiment`. The skill runs in the session that starts it, so you see each step as it happens. Each firing adds its work to that session's context. To keep the context small, run `/clear` between runs, or use the headless loop below, which starts each run in a fresh process (#2438).
- **Unattended headless loop:** Run `scripts/agent_loop.sh land-experiment` (pass `--runs N` to cap iterations). The loop works in its own worktree, `../<repo>-land-experiment`, and makes it when it doesn't exist. It locks that worktree while it runs. When another loop holds it, the next loop takes `../<repo>-land-experiment-2`, then `-3`, and so on. Before each run, it moves that worktree to the newest `origin/main`. A run can leave uncommitted changes, or the worktree can have some when the loop takes it. Then the loop commits them, untracked files too, to a new branch `wip/<skill>-<UTC time>`. It pushes the branch and resets the worktree (#4361). Pass `--no-salvage` to refuse such a worktree instead. The loop stops when more than two worktrees have changes that it could not save. Each run starts a fresh `claude -p` process and shows each tool call as it happens. The run follows this file in its own session, not in a forked subagent: `claude -p` streams almost nothing of a fork's work. Unattended runs set `OFO_UNATTENDED=1` and skip web search, building from registered datasets and `docs/literature/` only (#1528). `--quiet` shows only the summary line. The script keeps the result in `logs/land-experiment.jsonl`, with the run's UTC `started` and `ended`, and every event in `logs/land-experiment.events.jsonl`, with the UTC time it came as `received`. It prints one summary line with the run's length and tokens. Each line that the loop prints starts with the UTC time (#1811). To stop after the current run, press Ctrl-C once or `touch ../<repo>-land-experiment/logs/land-experiment.stop`. Press Ctrl-C twice to stop at once.
- **Another provider's model:** Run `scripts/agent_loop.sh land-experiment --provider deepseek` (or `zai`). See `docs/providers.md`.
- **The Antigravity CLI (`agy`):** Run `scripts/agent_loop.sh land-experiment --cli agy`. With no `--model`, the loop chooses before each run a model that has quota left. `agy models` lists the models. See `docs/providers.md`.

## Another provider

Check the driver first: `echo "$OFO_DRIVER"`. When it is set, another model or another CLI works this run. Land the PR as usual, as the steps below say. Also do these:

- Put `Driver: <the value of $OFO_DRIVER>` as the first line of the PR body.
- End with `RESULT: ... (driver: <$OFO_DRIVER>)`.

The maintainer decided on 2026-12-02 that these PRs merge like any other, when every check passes.

## Procedure

1. **Run `choose-next-experiment`** to its end: the draw is claimed, the thesis is committed, the unit is tested, and the write-up is done.
2. **Build the site once** after the write-up, keeping output out of context:
   ```bash
   mkdir -p logs && make build > logs/build.log 2>&1 || tail -50 logs/build.log
   ```
3. **Run the checks quietly:**
   ```bash
   mkdir -p logs && make lint BASE=origin/main > logs/lint.log 2>&1 || tail -50 logs/lint.log
   make test BASE=origin/main
   ```
   Run mutation testing only when a package file changed (`work-an-issue`, step 6):
   ```bash
   if git diff --name-only origin/main | grep -q '^open_familyoffice/'; then make mutation BASE=origin/main; fi
   ```
4. **Mark the PR ready:** `gh pr ready <number>`.
5. **Merge `main` in,** then push. If that conflicts, resolve it yourself, keeping both sides' work. The maintainer decided this on 2026-12-01.
   - Each draw is a file of its own in `registry/draws/`, so two draws never conflict (#1076).
   - In any other file, keep main's change and fit this branch's change to it. Then rerun the quiet lint and test commands before the push.
   - Do not run `make build` again after merging `main` unless `main` changed a site, template, docs, or registry file (`git diff --name-only HEAD@{1}..HEAD | grep -qE '^(templates/|open_familyoffice/site|docs/|registry/)'`).
6. **Wait for CI in one blocking call,** then merge as `next-issue` step 6 does. Run one blocking background command with a completion notification:
   ```bash
   gh pr checks <number> --watch --fail-fast --interval 30
   ```
   Never poll `gh pr checks` every two minutes in a loop. Use the same single blocking `--watch` call after merging `main` or pushing a fix. Merge with `gh pr merge <number> --squash --match-head-commit <sha>`. Never pass `--admin`.
   - A PR that adds only files under `registry/` (the spec, its thesis and any new ticker) may merge when every check passes.
   - A PR for a research draw (`kind: "research"`, #1706) that adds `registry/draws/<id>.json` and adds or updates `docs/tickers/<TICKER>.md` may merge when every check passes.
   - So may a PR that adds an operator to the interpreter, with its tests. The maintainer decided this on 2026-11-28.
   - So may a PR that extends the grammar or fixes the harness so that a thesis can be tested, with tests of each new path. The maintainer decided this on 2026-12-01.
7. **End with one line:**
   ```text
   RESULT: <draw id> <unit id> <verdict label> <PR number> <merged or why not>
   ```
   For a research draw, name the ticker in place of the unit id and write `research` for the verdict label:
   ```text
   RESULT: <draw id> <TICKER> research <PR number> <merged or why not>
   ```
