# HIMS, WMT, and IEF retail-demand shield

## In brief

- **Claim:** Pairing `HIMS`, `WMT`, and `IEF` under a 126-day trend gate and non-falling real retail sales (`RRSFS`) aligns exposure with consumer demand expansions while keeping equity beta low.
- **Rule:** Each month, hold `HIMS`, `WMT`, and `IEF` sleeves with positive 126-day return when 63-day `RRSFS` return is at or above zero, weighted inversely by 63-day volatility to a 10% target.
- **Result:** Sharpe +0.09 and +2.7% a year, against buy and hold's +11.1% a year, from 1997 to 2026, with a drawdown of 39.3%; rejected.

## The claim

Cash-pay DTC telehealth (`HIMS`) and staple retail (`WMT`) share U.S. consumer spending fundamentals while `IEF` provides bond ballast. Stepping into bills when real retail sales (`RRSFS`) fall should trim macro drawdowns.

## The mechanism

Combining a real-retail-sales macro gate (`RRSFS`) with inverse-volatility weights creates a consumer-demand sleeve completely orthogonal to gold, dollar, or VIX strategies (Ashwood et al., 2017; Sinkinson & Starc, 2019).

## The sources

- Ashwood, J. S., Mehrotra, A., Cowling, D., & Uscher-Pines, L. (2017). Direct-To-Consumer Telehealth May Increase Access To Care But Does Not Decrease Spending. *Health Affairs*, 36(3), 485–491 (`docs/literature/dtc-telehealth-access-spending.md`).
- Sinkinson, M., & Starc, A. (2019). Ask Your Doctor? Direct-to-Consumer Advertising of Pharmaceuticals. *The Review of Economic Studies*, 86(2), 836–881 (`docs/literature/dtc-pharma-advertising-demand.md`).
- `docs/tickers/HIMS.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `HIMS`, `WMT`, `IEF`; dataset: `fred.RRSFS`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0 and return(series(fred.RRSFS), 63) >= 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.10`.
- Benchmark: 1/N buy and hold of `HIMS`, `WMT`, and `IEF`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta below `0.20`, drawdown under `15%`, and DSR above `0.95`. Refuted if net Sharpe falls below `0.40` or fails DSR.

## The test

`uv run python scripts/backtest.py --jobs 1 hims-wmt-ief-retail-shield`. Record: `backtests/hims-wmt-ief-retail-shield.json`.

## The result

**Rejected.** Net of costs, the retail-demand shield returned `+2.70%` a year at `7.84%` volatility (Sharpe `+0.09`, drawdown `-39.30%`, `Mkt-RF = +0.105`, `R² = 0.073`, FF5+Mom alpha `-0.26%/yr`, post-2013 OOS Sharpe `+0.60` vs `+0.56`), failing DSR (`0.695`) and StepM across its 29-year `WMT`/`IEF` pre-`HIMS` span.
