# HIMS and DBA agriculture barbell

## In brief

- **Claim:** Pairing `HIMS` with agricultural commodities (`DBA`) under a 126-day trend filter and inverse-volatility weights creates an orthogonal, low-beta barbell uncorrelated with equity and gold strategies.
- **Rule:** Each month, hold each of `HIMS` and `DBA` with positive trailing 126-day return, weighted inversely by 63-day volatility to a 12% volatility target.
- **Result:** Sharpe +0.24 and +3.6% a year, against buy and hold's +2.2% a year, from 2007 to 2026, with a drawdown of 35.6%; rejected.

## The claim

Agricultural futures (`DBA`) are driven by weather and supply shocks rather than interest rates or tech multiples, making `DBA` an orthogonal ballast for `HIMS`'s `77.47%` volatility.

## The mechanism

Inverse-volatility weighting allocates most capital to lower-volatility `DBA` while capping `HIMS` tail risk and stepping into bills during downtrends (Ashwood et al., 2017; Gorton & Rouwenhorst, 2006).

## The sources

- Ashwood, J. S., Mehrotra, A., Cowling, D., & Uscher-Pines, L. (2017). Direct-To-Consumer Telehealth May Increase Access To Care But Does Not Decrease Spending. *Health Affairs*, 36(3), 485–491 (`docs/literature/dtc-telehealth-access-spending.md`).
- Gorton, G., & Rouwenhorst, K. G. (2006). Facts and Fantasies about Commodity Futures. *Financial Analysts Journal*, 62(2), 47–68 (`docs/literature/facts-and-fantasies-commodity-futures.md`).
- `docs/tickers/HIMS.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `HIMS`, `DBA`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.12`.
- Benchmark: 1/N buy and hold of `HIMS` and `DBA`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta below `0.20`, maximum drawdown below `25%`, and net Sharpe above 1/N buy-and-hold. Refuted if DSR fails `0.95`.

## The test

`uv run python scripts/backtest.py --jobs 1 hims-dba-agri-barbell`. Record: `backtests/hims-dba-agri-barbell.json`.

## The result

**Rejected.** Net of costs, the agriculture barbell returned `+3.58%` a year at `9.87%` volatility (Sharpe `+0.24`, drawdown `-35.57%`, `Mkt-RF = +0.079`, `R² = 0.043`, FF5+Mom alpha `+2.17%/yr`, post-2013 OOS Sharpe `+0.36` vs `+0.27`). It beat 1/N buy-and-hold (`+0.16` Sharpe, `-72.45%` DD) but failed DSR (`0.856`) and StepM because twelve pre-`HIMS` years of `DBA` commodity drag dominated the sample.
