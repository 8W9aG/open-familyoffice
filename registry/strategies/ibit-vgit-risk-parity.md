# IBIT and VGIT trend-filtered risk parity

## In brief

- **Claim:** Pairing `IBIT` solely with intermediate US Treasuries (`VGIT`) under a 126-day trend filter and inverse-volatility weighting delivers negative equity beta and low drawdown without gold.
- **Rule:** Each month, hold each of `IBIT` and `VGIT` with positive 126-day return, weighted inversely by 63-day volatility and scaled to a 9% volatility target.
- **Result:** Sharpe +0.15 and +2.0% a year, against buy and hold's +2.1% a year, from 2010 to 2026, with a drawdown of 6.3%; rejected.

## The claim

Removing gold tests whether intermediate US Treasury duration (`VGIT`) alone can carry a trend-filtered risk-parity barbell with `IBIT` at near-zero or negative equity beta.

## The mechanism

Because `VGIT` launched in 2009 and `IBIT` in 2024, fourteen years of the backtest hold only trend-filtered `VGIT` (which struggled in the 2021–2023 bond bear market) before `IBIT` joins in 2024.

## The sources

- Moreira, A., & Muir, T. (2017). Volatility-Managed Portfolios. *Journal of Finance*, 72(4), 1611–1644.
- Liu, Y., & Tsyvinski, A. (2021). Risks and Returns of Cryptocurrency. *Review of Financial Studies*, 34(6), 2689–2727 (`docs/literature/bitcoin-risks-and-returns.md`).
- `docs/tickers/IBIT.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `IBIT`, `VGIT`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.09`.
- Benchmark: 1/N buy and hold of `IBIT` and `VGIT`.

## The result expected, and what refutes it

Expected: negative `Mkt-RF` and ultra-low drawdown, with risk of weak full-sample Sharpe due to the 2010–2023 Treasury-only period. Refuted if DSR fails.

## The test

`uv run python scripts/backtest.py --jobs 1 ibit-vgit-risk-parity` over `2010-06-02` to `2026-12-31` (`4,172` trading days). Record: `backtests/ibit-vgit-risk-parity.json`.

## The result

**Rejected.** Although the barbell achieved the tightest equity-negative profile (`Mkt-RF = -0.038`, drawdown `-6.34%`) and beat buy and hold post-2018 out of sample (`+0.61` versus `+0.22`), its 16-year full-sample return of `+2.03%` a year (`Sharpe +0.15`, `Vol 3.5%`) failed DSR because `VGIT` alone earned low excess returns over bills prior to `IBIT`'s 2024 launch.
