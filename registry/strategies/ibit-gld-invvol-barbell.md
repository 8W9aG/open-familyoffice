# IBIT and GLD inverse-volatility hard-asset barbell

## In brief

- **Claim:** Pairing spot Bitcoin ETF `IBIT` with physical gold `GLD` under a 126-day trend filter and inverse-volatility weighting delivers higher risk-adjusted returns with near-zero equity beta.
- **Rule:** Each month, hold each of `IBIT` and `GLD` whose trailing 126-day return is positive, weighted inversely by 63-day volatility and scaled to a 14% volatility target.
- **Result:** Sharpe +0.65 and +9.0% a year, against buy and hold's +9.2% a year, from 2005 to 2026, with a drawdown of 24.2%; candidate.

## The claim

Combining `IBIT` and `GLD` in a trend-filtered inverse-volatility barbell captures hard-asset uptrends while automatically capping `IBIT`'s `49.21%` volatility and stepping into Treasury bills during multi-month drawdowns such as `2025-10-06` to `2026-12-16`.

## The mechanism

`IBIT` correlates at only `0.197` with `GLD` and carries roughly three times gold's daily volatility. Inverse-volatility weighting prevents crypto swings from dominating portfolio risk, while the 126-day trend filter exits falling sleeves during sustained institutional redemptions (Guliyev & Ahmadova, 2025; Liu & Tsyvinski, 2021).

## The sources

- Liu, Y., & Tsyvinski, A. (2021). Risks and Returns of Cryptocurrency. *Review of Financial Studies*, 34(6), 2689–2727 (`docs/literature/bitcoin-risks-and-returns.md`).
- Baur, D. G., & Lucey, B. M. (2010). Is Gold a Hedge or a Safe Haven? *Financial Review*, 45(2), 217–229 (`docs/literature/gold-hedge-or-safe-haven.md`).
- `docs/tickers/IBIT.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `IBIT`, `GLD`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.14`.
- Benchmark: 1/N buy and hold of `IBIT` and `GLD` (`IBIT` enters at its 2024 listing).

## The result expected, and what refutes it

Expected: Sharpe above 1/N buy and hold, lower drawdown, and `Mkt-RF` below `0.15`. Refuted if net Sharpe trails 1/N or equity beta exceeds `0.15`.

## The test

`uv run python scripts/backtest.py --jobs 1 ibit-gld-invvol-barbell` over `2005-06-02` to `2026-12-31` (`5,430` trading days). Record: `backtests/ibit-gld-invvol-barbell.json`.

## The result

**Candidate.** Net of costs, the barbell returned `+8.98%` a year at `11.8%` volatility for a Sharpe of `+0.65` (beating buy-and-hold's `+0.47`) and a `-24.19%` maximum drawdown. It passed both DSR and StepM, delivered post-2018 out-of-sample Sharpe `+0.78` versus `+0.62`, and kept equity exposure minimal (`Mkt-RF = +0.053`, `R² = 0.030`, FF5+Mom alpha `+6.95%/yr`). Because `GLD` lists in 2004 and `IBIT` in 2024, only the final three years reflect live `IBIT` participation.
