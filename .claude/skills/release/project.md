# This project's release

The `release` skill reads this file. It lists this project's own steps.

## Topics

The search for new work (*Before the release*, step 4) covers the evaluation of trading strategies and portfolios. It covers backtest overfitting, multiple testing, paper trading and portfolio construction. It also covers tax-aware investing, and the markets of this project: equities, bonds, FX, commodities, crypto, sports betting, prediction markets, futures, options and futures options.

## Trust boundaries

Third-party data and the APIs of brokers, exchanges and bookmakers are untrusted input. A dataset's fetcher checks what comes back before an evaluation uses it. No secret for a data source or a paper-trading account is ever written into a record, a log or a page.

## Security sweep

The sweep (*Before the release*, step 3) runs Cloudflare's security-audit-skill at this commit, which the v0.1.0 sweep read and ran (#465):

- `c1c8a8c1471069fb0e188eeaff69b8e8db6564a8`, "Clarify guidance and full audit modes", 2026-09-14.

## Before the release

None yet. When paper trades run on Modal, check that the last hourly tick of each one passed before the release.

## Refresh

- **What the live portfolio needs:** run `uv run python scripts/portfolio_needs.py`, and commit `registry/draws/needs.json`. It weights the market of each strategy draw (#4438). Run it when another portfolio goes live too.

## Check

None beyond `make lint test`.

## The release's line and title

The release has no line, so `changelog.py collect` gets `""`. The title has no suffix.
