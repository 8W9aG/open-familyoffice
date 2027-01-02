# HIMS versus VHT telehealth healthcare spread

## In brief

- **Claim:** A market-neutral long-short momentum spread between `HIMS` and `VHT` isolates direct-to-consumer telehealth cycles from traditional insured healthcare with near-zero equity beta.
- **Rule:** Each month, rank `HIMS` and `VHT` on trailing 63-day return and hold the leader long and the laggard short in equal halves.
- **Result:** Sharpe +0.22 and +3.7% a year, against cash's +3.0% a year, from 2020 to 2026, with a drawdown of 54.7%; rejected.

## The claim

Direct-to-consumer cash-pay telehealth (`HIMS`) operates on different demand and margin mechanics from insured healthcare incumbents (`VHT`). A long-short pair strips out broad healthcare and market beta.

## The mechanism

Monthly 63-day relative momentum rotates between high-beta DTC telehealth growth and defensive insured healthcare (Ashwood et al., 2017; Sinkinson & Starc, 2019).

## The sources

- Ashwood, J. S., Mehrotra, A., Cowling, D., & Uscher-Pines, L. (2017). Direct-To-Consumer Telehealth May Increase Access To Care But Does Not Decrease Spending. *Health Affairs*, 36(3), 485–491 (`docs/literature/dtc-telehealth-access-spending.md`).
- Sinkinson, M., & Starc, A. (2019). Ask Your Doctor? Direct-to-Consumer Advertising of Pharmaceuticals. *The Review of Economic Studies*, 86(2), 836–881 (`docs/literature/dtc-pharma-advertising-demand.md`).
- `docs/tickers/HIMS.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `HIMS`, `VHT`.
- Horizon: monthly.
- Score: `return(price, 63)`.
- Sizing: `weights: equal`, `side: long_short`, `top: 1`.
- Benchmark: `cash`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta near `0.00` and positive net Sharpe above cash. Refuted if net Sharpe is below `0.30` or DSR fails `0.95`.

## The test

`uv run python scripts/backtest.py --jobs 1 hims-vht-telehealth-spread`. Record: `backtests/hims-vht-telehealth-spread.json`.

## The result

**Rejected.** Net of costs, the telehealth-versus-healthcare spread achieved near-zero equity beta (`Mkt-RF = -0.035`, `R² = 0.004`) and returned `+3.74%/yr` (`+4.40%/yr` FF5+Mom alpha, Sharpe `+0.22`, OOS Sharpe `+0.29`), but `40.32%` volatility caused a `-54.72%` drawdown (breaching the `50%` cap) and missed DSR (`0.719`).
