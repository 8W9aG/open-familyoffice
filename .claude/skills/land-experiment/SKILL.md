---
name: land-experiment
description: Run one experiment from draw to merge. It runs `choose-next-experiment`, then builds the site, marks the PR ready, merges main in, waits for CI, and merges when every check passes. Use when the user asks to land an experiment, or as `/loop land-experiment` to build strategies and portfolios with no person choosing each one. It ends with one `RESULT:` line.
---

# Land an experiment

This skill turns one draw into a merged PR (#610). Run it once, or as `/loop land-experiment`.

## Procedure

1. **Run `choose-next-experiment`** to its end: the draw is claimed, the thesis is committed, the unit is tested, and the write-up is done.
2. **Build the site** and look at the unit's page, which shows the write-up:
   ```bash
   make build
   ```
3. **Run the checks** that the PR needs: `make lint` and `make test`. A PR that changes a package file also needs `make mutation BASE=origin/main` (`work-an-issue`, step 6).
4. **Mark the PR ready:** `gh pr ready <number>`.
5. **Merge `main` in,** then push. If that conflicts, resolve it yourself, keeping both sides' work. The maintainer decided this on 2026-12-01.
   - `registry/draws.jsonl` is append-only: keep every line from both sides, in `drawn_at` order. `.gitattributes` marks it `merge=union`, so a local merge usually does this alone.
   - In any other file, keep main's change and fit this branch's change to it. Then run `make lint` and `make test` again before the push.
6. **Wait for every check,** then merge as `next-issue` step 6 does. Use `gh pr merge <number> --squash --match-head-commit <sha>`. Never pass `--admin`.
   - A PR that adds only files under `registry/` (the spec, its thesis and any new ticker) may merge when every check passes.
   - So may a PR that adds an operator to the interpreter, with its tests. The maintainer decided this on 2026-11-28.
   - So may a PR that extends the grammar or fixes the harness so that a thesis can be tested, with tests of each new path. The maintainer decided this on 2026-12-01.
7. **End with one line:**
   ```text
   RESULT: <draw id> <unit id> <verdict label> <PR number> <merged or why not>
   ```
