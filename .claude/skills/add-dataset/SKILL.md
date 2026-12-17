---
name: add-dataset
description: Add a dataset, a ticker, or a new series of an existing dataset. Pull its history on this machine and upload it to the Modal Volume. Use whenever an issue adds a dataset, a ticker, or a series of an existing dataset. Never use `modal run` for a pull.
---

# Adding a dataset or a ticker

A new dataset's or ticker's first pull runs on this machine. You upload its files to the Modal Volume with the Modal CLI. Never run a pull with `modal run`. `#976`'s Congress pull showed why: `modal run scripts/modal_app.py::tick --task ...` starts a temporary app with `tick`'s hourly cron, so it runs the schedule twice beside the deployed tick (`#1156`). A long first pull also hits the function's two-hour limit.

## Procedure

1. **Register the dataset and its tickers.** Check `registry/README.md` for every field, then run `uv run python scripts/check_registry.py`.

   - Add `registry/datasets/<id>.yaml` with `name`, `description`, `provider`, `url`, `access`, `survivorship`, `publish`, and `frequencies`.
   - Set `publish` to say what the public site may show (`#340`). Use `raw` for public values, `derived` for computed metrics and verdicts, or `none` while terms stay unread.
   - Add or update each `registry/tickers/<id>.yaml` with its `sources`, plus `aliases` (lower-case news names for GDELT) or `wikipedia` (English Wikipedia article title) where they apply.
   - A new crypto ticker takes its prices from `coinbase-exchange`, or from another regulated venue, with its licence in the dataset's `description`. Never take a coin's prices from Yahoo Finance's composite, which averages in unregulated exchanges whose volume is mostly wash trades (`docs/literature/crypto-wash-trading.md`). `units.py` refuses a tradable crypto ticker that has `regulated: false`. A coin that is only a signal sets `tradable: false` (#1701).
   - Follow the point-in-time rule for every value: stamp when the value became public, never when the event happened. Store `known` (POSIX seconds) when the provider gives release or vintage dates, or declare a back-fill delay in `fetchers.BACKFILL` when it does not. If the dataset gives hourly bars, also declare their delay in `fetchers.HOURLY_BACKFILL`: an hourly bar is public at its close (#1229). Read delays through `fetchers.backfill(bars)`.

2. **Add the fetcher and its tests.**

   - Register the fetcher in `open_familyoffice/data/markets/fetchers.py` (`FETCHERS`) (and `fetchers.BACKFILL` if needed).
   - Write unit tests with fakes for the network so `pytest` makes no live requests.
   - Run the `test-new-paths` skill and `make mutation BASE=origin/main` until no mutant survives.

3. **Run the first pull locally into a staging store.**

   - Pull into a folder outside the repository, such as `~/.cache/open-familyoffice/volume-staging/<dataset>`, with the dataset's CLI command or `tick.pull`. Its layout matches the Volume's `/data` root, so files upload as they are.
   - If the Volume already holds part of the data, download it first so the pull skips what exists:

     ```bash
     modal volume get open-familyoffice-data <path> ~/.cache/open-familyoffice/volume-staging/<dataset>
     ```

   - Check that every staged file parses cleanly before upload (valid JSON lines, finite numbers, expected timestamps and fields).

4. **Upload the staged files to the Volume.**

   - First list the Volume's paths and check that no existing file will be overwritten:

     ```bash
     modal volume ls open-familyoffice-data <path>
     ```

     Never replace a series that the hourly tick already writes.

   - Upload one top-level path at a time, such as `observations/<dataset>/` and any side folder such as `congress/`:

     ```bash
     modal volume put open-familyoffice-data ~/.cache/open-familyoffice/volume-staging/<dataset>/<path> <path>
     ```

   - Record the upload in a comment on the issue: what you uploaded, how many files, and the UTC time.

5. **Check the next hourly tick.** Once the PR merges and deploys, watch the hourly tick's next run. Check that it pulls each new series incrementally as `"ok"` and does not pull the full history from scratch.

## Never

- **Never run `modal run` for a pull** or one-off task. Pull new datasets locally and upload with `modal volume put`, or invoke deployed tasks with `scripts/modal_task.py` (`#1156`).
- **Never commit staged data** to the repository.
- **Never upload a folder that replaces one the hourly tick writes.**
