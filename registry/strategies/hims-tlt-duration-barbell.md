# HIMS and TLT long-duration barbell

## In brief

- **Claim:** Pairing `HIMS` with 20+ year Treasuries (`TLT`) under a 126-day trend filter and inverse-volatility weights harvests equity-bond convexity while exiting bonds during rising-rate regimes.
- **Rule:** Each month, hold each of `HIMS` and `TLT` with positive 126-day return, weighted inversely by 63-day volatility to a 12% volatility target.
- **Result:** Sharpe +0.24 and +3.8% a year, against buy and hold's +5.8% a year, from 2003 to 2026, with a drawdown of 20.3%; rejected.

## The claim

`HIMS` carries `0.075` bond correlation and `77.47%` volatility. Long-duration Treasuries (`TLT`) provide crisis convexity during growth scares while the 126-day trend gate avoids 2022-style bond drawdowns.

## The mechanism

Inverse-volatility weighting balances `TLT`'s duration against `HIMS`'s single-stock variance, exiting either sleeve into bills when its 126-day trend turns negative (Asness, Frazzini, & Pedersen, 2012).

## The sources

- Gahng, M., Ritter, J. R., & Zhang, D. (2023). SPACs. *The Review of Financial Studies*, 36(9), 3463–3501 (`docs/literature/spac-returns-and-dilution.md`).
- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2012). Leverage Aversion and Risk Parity. *Financial Analysts Journal*, 68(1), 47–59 (`docs/literature/leverage-aversion-and-risk-parity.md`).
- `docs/tickers/HIMS.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `HIMS`, `TLT`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.12`.
- Benchmark: 1/N buy and hold of `HIMS` and `TLT`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta near `0.00` and drawdown below `25%`. Refuted if net Sharpe fails DSR `0.95` or lags 1/N buy-and-hold.

## The test

`uv run python scripts/backtest.py --jobs 1 hims-tlt-duration-barbell`. Record: `backtests/hims-tlt-duration-barbell.json`.

## The result

**Rejected.** Net of costs, the long-duration barbell returned `+3.82%` a year at `10.51%` volatility (Sharpe `+0.24`, drawdown `-20.34%` vs `-65.42%`) with negative equity beta (`Mkt-RF = -0.125`, `R² = 0.067`, FF5+Mom alpha `+4.46%/yr`), but failed DSR (`0.879`) and StepM as 17 pre-`HIMS` years of `TLT` dominated the run (`+0.11` post-2021 OOS Sharpe).
