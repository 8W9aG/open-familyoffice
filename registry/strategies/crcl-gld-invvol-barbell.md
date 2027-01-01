# CRCL and GLD inverse-volatility hard-asset barbell

## In brief

- **Claim:** Pairing `CRCL` with physical gold (`GLD`) under a 63-day trend filter and inverse-volatility weights caps `CRCL`'s `104.77%` volatility while delivering uncorrelated risk-adjusted returns.
- **Rule:** Each month, hold each of `CRCL` and `GLD` with positive trailing 63-day return, weighted inversely by 42-day volatility and scaled to a 10% volatility target.
- **Result:** Sharpe +0.47 and +5.6% a year, against buy and hold's +9.0% a year, from 2005 to 2026, with a drawdown of 30.6%; candidate.

## The claim

`CRCL` carries banking-rail and crypto tail risk (Diop, Chevallier & Sanhaji, 2024) alongside a low `0.182` correlation with `GLD`. Inverse-volatility weighting and a 63-day trend gate should preserve non-equity hard-asset upside while curbing post-IPO variance drag.

## The mechanism

Gold acts as a non-sovereign safe haven with minimal equity beta (Baur & Lucey, 2010). Scaling weights inversely by 42-day volatility ensures `CRCL` never dominates portfolio risk, while the 63-day trend filter exits falling sleeves into three-month Treasury bills.

## The sources

- Diop, P. O., Chevallier, J., & Sanhaji, B. (2024). Collapse of Silicon Valley Bank and USDC Depegging: A Machine Learning Experiment. *FinTech*, 3(4), 569–590 (`docs/literature/svb-collapse-usdc-depegging.md`).
- Baur, D. G., & Lucey, B. M. (2010). Is Gold a Hedge or a Safe Haven? *Financial Review*, 45(2), 217–229 (`docs/literature/gold-hedge-or-safe-haven.md`).
- `docs/tickers/CRCL.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `CRCL`, `GLD`.
- Horizon: monthly.
- Filter: `return(price, 63) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 42`, `side: long`, `target_volatility: 0.10`.
- Benchmark: 1/N buy and hold of `CRCL` and `GLD` (`CRCL` enters at its 2025 IPO).

## The result expected, and what refutes it

Expected: net Sharpe above 1/N buy and hold, materially lower drawdown, and `Mkt-RF` below `0.10`. Refuted if net Sharpe trails 1/N or DSR fails `0.95`.

## The test

`uv run python scripts/backtest.py --jobs 1 crcl-gld-invvol-barbell` over `2005-03-02` to `2026-12-31` (`5,494` trading days). Record: `backtests/crcl-gld-invvol-barbell.json`.

## The result

**Candidate.** Net of costs, the barbell returned `+5.64%` a year at `8.70%` volatility for a Sharpe of `+0.47` (beating buy-and-hold's `+0.41`) and cut maximum drawdown from `-56.53%` to `-30.62%`. It cleared both DSR (`0.987`) and StepM with near-zero equity exposure (`Mkt-RF = +0.023`, `R² = 0.016`, FF5+Mom alpha `+4.00%/yr`) and delivered post-2023 out-of-sample Sharpe `+1.45` versus `+0.53`. Because `GLD` lists in 2004 and `CRCL` in June 2025, `GLD` drives roughly 93% of the full sample while the trend-and-vol gate shielded the book during `CRCL`'s `-84.55%` post-IPO drawdown.
