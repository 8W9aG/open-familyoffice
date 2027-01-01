# CRCL versus COIN USDC revenue-share pair

## In brief

- **Claim:** Pairing `CRCL` and `COIN` long-short on trailing 42-day momentum isolates valuation divergence across their shared `USDC` reserve-income pool while neutralizing crypto-equity beta.
- **Rule:** Each month, rank `CRCL` and `COIN` on trailing 42-day return and hold the winner long and the laggard short in equal halves.
- **Result:** Sharpe -0.02 and -1.3% a year, against bills' +3.9% a year, from 2025 to 2026, with a drawdown of 46.3%; rejected.

## The claim

Under Circle's Form S-1 distribution agreement, Coinbase retains 100% of reserve income on Coinbase-held `USDC` and splits off-platform reserve income 50/50 with Circle. Ranking `CRCL` and `COIN` long-short should cancel their shared crypto-equity factor and harvest relative repricing.

## The mechanism

Both companies are public US equities exposed to `USDC` circulation, short-term Treasury yields, and crypto trading volumes (Lyons & Viswanath-Natraj, 2023). Equal-weighted long-short sizing targets zero market beta (`Mkt-RF`).

## The sources

- Lyons, R. K., & Viswanath-Natraj, G. (2023). What Keeps Stablecoins Stable? *Journal of International Money and Finance*, 131, 102777 (`docs/literature/what-keeps-stablecoins-stable.md`).
- `docs/tickers/CRCL.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `CRCL`, `COIN`.
- Horizon: monthly.
- Score: `return(price, 42)`.
- Sizing: `weights: equal`, `side: long_short`, `top: 1`.
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).

## The result expected, and what refutes it

Expected: positive net Sharpe above cash with `Mkt-RF` near zero. Refuted if net Sharpe fails to clear cash after costs or DSR falls below `0.95`.

## The test

`uv run python scripts/backtest.py --jobs 1 crcl-coin-revshare-spread` over `2025-09-03` to `2026-12-31` (`335` trading days). Record: `backtests/crcl-coin-revshare-spread.json`.

## The result

**Rejected.** The pair neutralized equity beta (`Mkt-RF = +0.000`, FF5+Mom `R² = 0.013`), but delivered `-1.30%` a year at `30.77%` volatility for a Sharpe of `-0.02`, a `-46.28%` maximum drawdown, DSR `0.492`, and FF5+Mom alpha `-4.72%/yr`. Cumulative costs of `10.50%` consumed `68%` of pre-cost Sharpe on a short 16-month sample.
