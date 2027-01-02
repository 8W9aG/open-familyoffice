# HIMS, DBA, and USO physical-commodity barbell

## In brief

- **Claim:** Pairing `HIMS` with physical agriculture (`DBA`) and crude oil (`USO`) under a 126-day trend filter and inverse-volatility weights builds a low-beta real-asset sleeve orthogonal to gold and bond barbells.
- **Rule:** Each month, hold each of `HIMS`, `DBA`, and `USO` with positive 126-day return, weighted inversely by 63-day volatility to a 12% volatility target.
- **Result:** Sharpe +0.23 and +3.9% a year, against buy and hold's +0.7% a year, from 2006 to 2026, with a drawdown of 43.1%; rejected.

## The claim

Physical commodities (`DBA` and `USO`) hedge inflation and supply-shock regimes without relying on gold or Treasury duration, balancing `HIMS`'s high idiosyncratic growth variance.

## The mechanism

Inverse-volatility weighting gives `DBA` the largest share, trims `USO` and `HIMS` tail risk, and exits downtrending sleeves into bills (Gorton & Rouwenhorst, 2006; Gahng, Ritter, & Zhang, 2023).

## The sources

- Gorton, G., & Rouwenhorst, K. G. (2006). Facts and Fantasies about Commodity Futures. *Financial Analysts Journal*, 62(2), 47–68 (`docs/literature/facts-and-fantasies-commodity-futures.md`).
- Gahng, M., Ritter, J. R., & Zhang, D. (2023). SPACs. *The Review of Financial Studies*, 36(9), 3463–3501 (`docs/literature/spac-returns-and-dilution.md`).
- `docs/tickers/HIMS.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `HIMS`, `DBA`, `USO`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.12`.
- Benchmark: 1/N buy and hold of `HIMS`, `DBA`, and `USO`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta below `0.20` and drawdown below `25%`. Refuted if net Sharpe fails DSR `0.95` or trails 1/N buy-and-hold.

## The test

`uv run python scripts/backtest.py --jobs 1 hims-dba-uso-real-barbell`. Record: `backtests/hims-dba-uso-real-barbell.json`.

## The result

**Rejected.** Net of costs, the physical-commodity barbell returned `+3.87%` a year at `11.35%` volatility (Sharpe `+0.23` vs buy-and-hold's `+0.09`, cutting drawdown from `-86.82%` to `-43.10%`, `Mkt-RF = +0.114`, `R² = 0.059`, FF5+Mom alpha `+2.22%/yr`, post-2021 OOS Sharpe `+0.63`), but failed DSR (`0.854`) and StepM due to pre-`HIMS` `USO`/`DBA` roll drag.
