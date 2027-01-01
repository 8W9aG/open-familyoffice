# IBIT, GLD, and VGIT all-weather triad

## In brief

- **Claim:** Pairing `IBIT`, `GLD`, and `VGIT` under a 126-day trend filter and inverse-volatility weighting balances reflation and deflation regimes with near-zero equity beta.
- **Rule:** Each month, hold each of `IBIT`, `GLD`, and `VGIT` with positive 126-day return, weighted inversely by 63-day volatility and scaled to a 10% volatility target.
- **Result:** Sharpe +0.52 and +5.3% a year, against buy and hold's +8.3% a year, from 2005 to 2026, with a drawdown of 16.3%; candidate.

## The claim

Combining spot Bitcoin (`IBIT`), physical gold (`GLD`), and intermediate US Treasuries (`VGIT`) creates a zero-equity all-weather triad whose risk budget is equalized by inverse-volatility sizing and protected by trend filtering.

## The mechanism

`IBIT` correlates at `0.197` with `GLD` and `0.021` with `AGG` (bond proxy). Scaling each trending sleeve inversely by 63-day volatility gives Treasuries and gold defensive weight during crypto drawdowns while retaining upside when `IBIT` trends higher.

## The sources

- Liu, Y., & Tsyvinski, A. (2021). Risks and Returns of Cryptocurrency. *Review of Financial Studies*, 34(6), 2689–2727 (`docs/literature/bitcoin-risks-and-returns.md`).
- Moreira, A., & Muir, T. (2017). Volatility-Managed Portfolios. *Journal of Finance*, 72(4), 1611–1644.
- `docs/tickers/IBIT.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `IBIT`, `GLD`, `VGIT`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.10`.
- Benchmark: 1/N buy and hold of `IBIT`, `GLD`, and `VGIT`.

## The result expected, and what refutes it

Expected: positive net Sharpe with drawdown under 20% and `Mkt-RF` near zero. Refuted if net Sharpe fails DSR or `Mkt-RF` exceeds `0.15`.

## The test

`uv run python scripts/backtest.py --jobs 1 ibit-gld-vgit-all-weather` over `2005-06-02` to `2026-12-31` (`5,430` trading days). Record: `backtests/ibit-gld-vgit-all-weather.json`.

## The result

**Candidate.** Net of costs, the triad returned `+5.29%` a year at `7.1%` volatility for a Sharpe of `+0.52` (versus `+0.50` for buy and hold) and a `-16.28%` maximum drawdown. It passed DSR with near-zero equity beta (`Mkt-RF = +0.009`, `R² = 0.020`, FF5+Mom alpha `+3.49%/yr`), though it did not clear StepM and post-2018 OOS Sharpe (`+0.55`) slightly trailed buy and hold (`+0.59`).
