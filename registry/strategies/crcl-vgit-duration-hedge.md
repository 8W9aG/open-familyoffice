# CRCL and VGIT rate-cut duration hedge

## In brief

- **Claim:** Pairing `CRCL` with intermediate US Treasuries (`VGIT`) hedges Federal Reserve rate-cut risk to Circle's reserve income while capping equity beta near zero.
- **Rule:** Each month, hold each of `CRCL` and `VGIT` with positive trailing 63-day return, weighted inversely by 42-day volatility and scaled to an 8% volatility target.
- **Result:** Sharpe -0.01 and +1.5% a year, against buy and hold's +1.1% a year, from 2010 to 2026, with a drawdown of 8.0%; rejected.

## The claim

Lower short-term interest rates compress Circle's `USDC` reserve yield (Ahmed & Aldasoro, 2025) while lifting intermediate US Treasury bond prices (`VGIT`). Combining both sleeves under a trend gate and inverse-volatility weights should smooth returns across rate cycles.

## The mechanism

Inverse-volatility sizing assigns the bulk of capital to lower-volatility `VGIT` while keeping a small risk-balanced sleeve in `CRCL` during uptrends, exiting to three-month Treasury bills during bond or equity selloffs.

## The sources

- Ahmed, R., & Aldasoro, I. (2025). Stablecoins and Safe Asset Prices. BIS Working Paper No. 1270 (`docs/literature/stablecoins-safe-asset-prices.md`).
- `docs/tickers/CRCL.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `CRCL`, `VGIT`.
- Horizon: monthly.
- Filter: `return(price, 63) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 42`, `side: long`, `target_volatility: 0.08`.
- Benchmark: 1/N buy and hold of `CRCL` and `VGIT` (`CRCL` enters at its 2025 IPO).

## The result expected, and what refutes it

Expected: positive net Sharpe above buy-and-hold and `Mkt-RF` below `0.10`. Refuted if net Sharpe fails to beat cash or DSR misses `0.95`.

## The test

`uv run python scripts/backtest.py --jobs 1 crcl-vgit-duration-hedge` over `2010-03-02` to `2026-12-31` (`4,236` trading days). Record: `backtests/crcl-vgit-duration-hedge.json`.

## The result

**Rejected.** Drawdown fell from `-56.92%` to `-7.97%` with negative equity beta (`Mkt-RF = -0.052`, `R² = 0.100`), but net return was `+1.49%` a year at `3.25%` volatility for a Sharpe of `-0.01`, DSR `0.483`, and FF5+Mom alpha `+0.84%/yr`. Post-2024 out-of-sample Sharpe was `-0.02` versus `+0.19`. Because `CRCL` only joined in June 2025, 63-day trend whipsaws on `VGIT` dominated the 16-year result.
