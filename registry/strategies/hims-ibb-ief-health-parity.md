# HIMS, IBB, and IEF healthcare-rate parity

## In brief

- **Claim:** Pairing `HIMS`, biotechnology (`IBB`), and 7–10 year Treasuries (`IEF`) under a 126-day trend filter and inverse-volatility weights builds a low-beta healthcare-duration sleeve orthogonal to gold and tech strategies.
- **Rule:** Each month, hold each of `HIMS`, `IBB`, and `IEF` with positive 126-day return, weighted inversely by 63-day volatility to a 10% volatility target.
- **Result:** Sharpe +0.17 and +2.9% a year, against buy and hold's +6.5% a year, from 2001 to 2026, with a drawdown of 22.2%; rejected.

## The claim

Biotechnology (`IBB`) and DTC telehealth (`HIMS`) are driven by FDA approvals and clinical adoption cycles rather than industrial or tech capex, while `IEF` dampens duration and equity shocks.

## The mechanism

Inverse-volatility weighting caps `HIMS`'s `77.47%` variance and `IBB`'s drawdown while the 126-day trend gate steps into bills during rate or biotech bear markets (Ashwood et al., 2017; Sinkinson & Starc, 2019).

## The sources

- Ashwood, J. S., Mehrotra, A., Cowling, D., & Uscher-Pines, L. (2017). Direct-To-Consumer Telehealth May Increase Access To Care But Does Not Decrease Spending. *Health Affairs*, 36(3), 485–491 (`docs/literature/dtc-telehealth-access-spending.md`).
- Sinkinson, M., & Starc, A. (2019). Ask Your Doctor? Direct-to-Consumer Advertising of Pharmaceuticals. *The Review of Economic Studies*, 86(2), 836–881 (`docs/literature/dtc-pharma-advertising-demand.md`).
- `docs/tickers/HIMS.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `HIMS`, `IBB`, `IEF`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.10`.
- Benchmark: 1/N buy and hold of `HIMS`, `IBB`, and `IEF`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta below `0.20`, drawdown below `20%`, and DSR above `0.95`. Refuted if net Sharpe falls below `0.40` or fails DSR.

## The test

`uv run python scripts/backtest.py --jobs 1 hims-ibb-ief-health-parity`. Record: `backtests/hims-ibb-ief-health-parity.json`.

## The result

**Rejected.** Net of costs, the healthcare-rate parity sleeve returned `+2.92%` a year at `8.31%` volatility (Sharpe `+0.17`, drawdown `-22.20%` vs `-58.29%`, `Mkt-RF = +0.127`, `R² = 0.185`, FF5+Mom alpha `+0.49%/yr`, OOS Sharpe `+0.45` vs `+0.46`), failing DSR (`0.805`) and StepM.
