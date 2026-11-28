# This project's release

The `release` skill reads this file. It lists this project's own steps.

## Topics

The search for new work (*Before the release*, step 4) covers the evaluation of trading strategies and portfolios. It covers backtest overfitting, multiple testing, paper trading and portfolio construction. It also covers tax-aware investing, and the markets of this project: equities, bonds, FX, commodities, crypto, sports betting, prediction markets, futures, options and futures options.

## Trust boundaries

Third-party data and the APIs of brokers, exchanges and bookmakers are untrusted input. A dataset's fetcher checks what comes back before an evaluation uses it. No secret for a data source or a paper-trading account is ever written into a record, a log or a page.

## Before the release

None yet. When paper trades run on Modal, check that the last hourly tick of each one passed before the release.

## Refresh

None yet. An evaluation that is too slow to run for each change is listed here when one exists.

## Check

None beyond `make lint test`.

## The release's line and title

The release has no line, so `changelog.py collect` gets `""`. The title has no suffix.
