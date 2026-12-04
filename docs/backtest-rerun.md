# The rerun of a backtest on other hardware

A backtest record that the project's machine makes is not final until a rerun on other hardware agrees with it (#2003).

## Why

The project's Linux machine (i7-13700KF, Raptor Lake) crashes in Python under load: 6 crashes in 82 hourly backtests (#1793). The likely cause is the CPU. A crash is visible. A flipped bit that doesn't crash is not visible: it can change a number in `backtests/<strategy>.json`, and that number is then published. So a GitHub runner reruns each record that a pull request adds or changes. The pull request can't merge until the two agree.

## How it works

1. `scripts/backtest.py` saves the rows that the harness read, with the venue and the tax regime, in one gzipped JSON file on the private Modal Volume, at `backtest-inputs/<strategy>/<digest>.json.gz`. The record keeps the file's SHA-256 digest as `inputs`. Raw data never enters the repository.
2. The *Backtest rerun* workflow (`.github/workflows/backtest-rerun.yml`) runs `scripts/verify_backtests.py` on each pull request. For each added or changed `backtests/<strategy>.json`, the script reads the inputs from the Volume and checks their digest. It runs the harness at the record's `run` time and compares the new record with the committed record.
3. The job fails on a difference, on inputs that are missing or have another digest, and on a record with no `inputs`.

The rerun reads the first run's own rows, not a new pull. A provider can revise a series after the run, and the Volume and the providers can hold different rows. A new pull would then give a different record, and the cause would be the data, not the machine.

## The tolerance

Two floats agree when their relative difference is at most `1e-9` (`TOLERANCE` in `scripts/backtest_inputs.py`). Every other value, such as the verdict, each check, the fingerprints and the counts, must be equal. numpy's BLAS chooses its kernels by the CPU, so the last bits of a float can differ between two correct machines. A record keeps 7 decimal places, so a difference below `1e-9` can't change a stored digit.

## What it doesn't cover yet

- Sports-betting strategies and contract strategies. They read matches or markets from other folders, and their inputs are not saved yet. The script names them and passes them (#2022).
- The portfolios' records, in `backtests/portfolios/` (#2022).
- The records on `main` from before #2003. They have no `inputs`, so a rerun can't separate the data from the machine. Each one gets `inputs` and a check when it is next run (#2023).

## Run it by hand

```bash
uv run python scripts/verify_backtests.py                  # the records changed since origin/main
uv run python scripts/verify_backtests.py <strategy> ...   # these records
```

It needs Modal credentials to read the Volume.
