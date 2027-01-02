# HIMS versus LLY GLP-1 ecosystem spread

## In brief

- **Claim:** A market-neutral long-short momentum spread between `HIMS` and `LLY` isolates regulatory and margin shifts inside the GLP-1 weight-loss ecosystem with near-zero equity beta.
- **Rule:** Each month, rank `HIMS` and `LLY` on trailing 63-day return and hold the leader long and the laggard short in equal halves.
- **Result:** Sharpe +0.22 and +2.7% a year, against cash's +3.0% a year, from 2020 to 2026, with a drawdown of 76.4%; rejected.

## The claim

`HIMS` and Eli Lilly (`LLY`) react inversely to FDA compounding rulings and GLP-1 pricing shifts while sharing category demand (Sinkinson & Starc, 2019). A dollar-neutral pair removes equity-market beta.

## The mechanism

Ranking `HIMS` and `LLY` on trailing 63-day return rides persistent regulatory and commercial leadership shifts inside the weight-loss value chain while staying orthogonal to macro barbells.

## The sources

- Sinkinson, M., & Starc, A. (2019). Ask Your Doctor? Direct-to-Consumer Advertising of Pharmaceuticals. *The Review of Economic Studies*, 86(2), 836–881 (`docs/literature/dtc-pharma-advertising-demand.md`).
- Ashwood, J. S., Mehrotra, A., Cowling, D., & Uscher-Pines, L. (2017). Direct-To-Consumer Telehealth May Increase Access To Care But Does Not Decrease Spending. *Health Affairs*, 36(3), 485–491 (`docs/literature/dtc-telehealth-access-spending.md`).
- `docs/tickers/HIMS.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `HIMS`, `LLY`.
- Horizon: monthly.
- Score: `return(price, 63)`.
- Sizing: `weights: equal`, `side: long_short`, `top: 1`.
- Benchmark: `cash`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta near `0.00` and positive net Sharpe above cash. Refuted if net Sharpe is below `0.30` or DSR fails `0.95`.

## The test

`uv run python scripts/backtest.py --jobs 1 hims-lly-glp1-spread`. Record: `backtests/hims-lly-glp1-spread.json`.

## The result

**Rejected.** Net of costs, the market-neutral GLP-1 spread stripped out equity beta (`Mkt-RF = +0.082`, `R² = 0.007`) and posted positive FF5+Mom alpha (`+3.51%/yr`, Sharpe `+0.22`, post-2013 OOS Sharpe `+0.28`), but `HIMS`'s `77.47%` volatility drove `44.43%` book volatility and a `-76.43%` drawdown (failing the `50%` drawdown cap and DSR `0.716`).
