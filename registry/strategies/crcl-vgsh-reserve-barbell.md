# CRCL and VGSH short-Treasury reserve barbell

## In brief

- **Claim:** Pairing `CRCL` with short-term US Treasuries (`VGSH`) under a 63-day trend filter and inverse-volatility weights caps `CRCL` variance drag while mirroring Circle's Treasury-bill reserve base.
- **Rule:** Each month, hold each of `CRCL` and `VGSH` with positive trailing 63-day return, weighted inversely by 42-day volatility and scaled to an 8% volatility target.
- **Result:** Sharpe -0.48 and +0.9% a year, against buy and hold's +0.5% a year, from 2010 to 2026, with a drawdown of 8.0%; rejected.

## The claim

Circle's reserve income derives from short-dated US Treasury securities (Ahmed & Aldasoro, 2025), while `CRCL` equity adds `104.77%` volatility. Inverse-volatility weighting with `VGSH` should dampen drawdowns while preserving near-zero equity beta.

## The mechanism

Short-dated Treasuries (`VGSH`) have roughly 1/50th of `CRCL`'s volatility, so inverse-volatility weights cap `CRCL`'s risk contribution and step into cash when either sleeve trends down.

## The sources

- Ahmed, R., & Aldasoro, I. (2025). Stablecoins and Safe Asset Prices. BIS Working Paper No. 1270 (`docs/literature/stablecoins-safe-asset-prices.md`).
- `docs/tickers/CRCL.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `CRCL`, `VGSH`.
- Horizon: monthly.
- Filter: `return(price, 63) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 42`, `side: long`, `target_volatility: 0.08`.
- Benchmark: 1/N buy and hold of `CRCL` and `VGSH` (`CRCL` enters at its 2025 IPO).

## The result expected, and what refutes it

Expected: positive net Sharpe above buy-and-hold and `Mkt-RF` below `0.10`. Refuted if net Sharpe falls below zero or DSR fails `0.95`.

## The test

`uv run python scripts/backtest.py --jobs 1 crcl-vgsh-reserve-barbell` over `2010-03-02` to `2026-12-31` (`4,236` trading days). Record: `backtests/crcl-vgsh-reserve-barbell.json`.

## The result

**Rejected.** While the barbell cut maximum drawdown from `-56.60%` to `-7.97%` and held `Mkt-RF = -0.011` (`R² = 0.030`), it returned only `+0.92%` a year at `1.49%` volatility for a Sharpe of `-0.48`, DSR `0.024`, and FF5+Mom alpha `-0.28%/yr`. Post-2024 out-of-sample Sharpe was `+0.02` versus `+0.19`. Trend-filtering low-volatility 1–3 year Treasuries lagged three-month bills after costs.
