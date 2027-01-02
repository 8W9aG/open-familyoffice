# HIMS volatility-managed trend

## In brief

- **Claim:** Volatility-targeting `HIMS` to 12% with a 63-day trend gate eliminates most of its 77.47% volatility variance drag and 87.29% post-SPAC crash while keeping equity beta near zero.
- **Rule:** Each month, hold `HIMS` when its trailing 63-day return is positive, scaled by 63-day realized volatility to a 12% annualized target, holding Treasury bills otherwise.
- **Result:** Sharpe +0.62 and +10.4% a year, against buy and hold's +2.7% a year, from 2020 to 2026, with a drawdown of 13.4%; rejected.

## The claim

`HIMS` exhibits `77.47%` annual volatility, strong volatility clustering (`0.221` lag-1 absolute autocorrelation), and only `0.296` `SPY` correlation. Volatility scaling and trend gating should capture its `+0.68` right skew while avoiding multi-year post-SPAC drawdowns.

## The mechanism

Scaling exposure inversely with realized volatility directly trims variance drag and crisis exposure (Moreira & Muir, 2017; Gahng, Ritter, & Zhang, 2023), while remaining completely uncorrelated with gold or Treasury barbells.

## The sources

- Moreira, A., & Muir, T. (2017). Volatility-Managed Portfolios. *The Journal of Finance*, 72(4), 1611–1644 (`docs/literature/volatility-managed-portfolios.md`).
- Gahng, M., Ritter, J. R., & Zhang, D. (2023). SPACs. *The Review of Financial Studies*, 36(9), 3463–3501 (`docs/literature/spac-returns-and-dilution.md`).
- `docs/tickers/HIMS.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `HIMS`.
- Horizon: monthly.
- Filter: `return(price, 63) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.12`.
- Benchmark: `HIMS` bought and held.

## The result expected, and what refutes it

Expected: net Sharpe above `0.50`, maximum drawdown below `25%`, and `Mkt-RF` beta below `0.25`. Refuted if net Sharpe trails buy-and-hold (`0.38`) or fails DSR `0.95`.

## The test

`uv run python scripts/backtest.py --jobs 1 hims-vol-managed-trend`. Record: `backtests/hims-vol-managed-trend.json`.

## The result

**Rejected.** Net of costs, volatility-managed trend returned `+10.43%` a year at `11.91%` volatility for a Sharpe of `+0.62` (nearly quadrupling buy-and-hold's `+2.73%/yr` and slashing drawdown from `-87.29%` to `-13.43%`) while keeping equity beta near zero (`Mkt-RF = +0.081`, `R² = 0.060`, FF5+Mom alpha `+7.15%/yr`, StepM PASS, post-2021 OOS Sharpe `+0.93` vs `+0.56`). It missed `candidate` by `0.001` on DSR (`0.949` against `0.950`) due to `HIMS`'s short `1,758`-day history.
