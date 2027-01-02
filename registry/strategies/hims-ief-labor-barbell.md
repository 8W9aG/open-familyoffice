# HIMS and IEF labor-market barbell

## In brief

- **Claim:** Gating a `HIMS` and `IEF` inverse-volatility barbell on non-rising initial jobless claims (`ICSA`) aligns exposure with healthy consumer cash-pay demand while keeping equity beta near zero.
- **Rule:** Each month, hold `HIMS` and `IEF` sleeves with positive 126-day return when 21-day average `ICSA` is at or below its 126-day average, weighted inversely by 63-day volatility to a 10% target.
- **Result:** Sharpe +0.04 and +1.9% a year, against buy and hold's +5.4% a year, from 2003 to 2026, with a drawdown of 15.5%; rejected.

## The claim

Cash-pay DTC telehealth subscriptions (`88%` net-new utilization in Ashwood et al., 2017) are discretionary household spending. Stepping into bills when jobless claims rise should protect against labor-driven demand drops.

## The mechanism

A moving-average jobless-claims filter (`ICSA`) uses an orthogonal real-economy labor signal alongside `IEF` duration ballast to suppress `Mkt-RF` beta.

## The sources

- Ashwood, J. S., Mehrotra, A., Cowling, D., & Uscher-Pines, L. (2017). Direct-To-Consumer Telehealth May Increase Access To Care But Does Not Decrease Spending. *Health Affairs*, 36(3), 485–491 (`docs/literature/dtc-telehealth-access-spending.md`).
- `docs/tickers/HIMS.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `HIMS`, `IEF`; dataset: `fred.ICSA`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0 and mean(series(fred.ICSA), 21) <= mean(series(fred.ICSA), 126)`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.10`.
- Benchmark: 1/N buy and hold of `HIMS` and `IEF`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta below `0.15`, drawdown under `15%`, and DSR above `0.95`. Refuted if net Sharpe falls below `0.40` or fails DSR.

## The test

`uv run python scripts/backtest.py --jobs 1 hims-ief-labor-barbell`. Record: `backtests/hims-ief-labor-barbell.json`.

## The result

**Rejected.** Net of costs, the labor-gated barbell kept drawdown tight at `-15.49%` (vs `-63.86%`) and equity beta slightly negative (`Mkt-RF = -0.039`, `R² = 0.038`), but returned only `+1.88%/yr` at `4.75%` volatility (Sharpe `+0.04`, DSR `0.582`, FF5+Mom alpha `+1.02%/yr`, post-2013 OOS Sharpe `+0.46` vs `+0.34`).
