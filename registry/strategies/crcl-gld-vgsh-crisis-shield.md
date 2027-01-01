# CRCL, GLD, and VGSH crisis-shield barbell

## In brief

- **Claim:** Combining `CRCL`, physical gold (`GLD`), and short-term US Treasuries (`VGSH`) under a 63-day trend filter and inverse-volatility weights diversifies banking-rail and rate-cycle shocks with minimal equity beta.
- **Rule:** Each month, hold each of `CRCL`, `GLD`, and `VGSH` with positive trailing 63-day return, weighted inversely by 42-day volatility and scaled to a 10% volatility target.
- **Result:** Sharpe +0.29 and +3.4% a year, against buy and hold's +7.7% a year, from 2005 to 2026, with a drawdown of 16.7%; rejected.

## The claim

Adding short-term US Treasuries (`VGSH`) alongside `GLD` and `CRCL` links Circle's underlying Treasury reserve asset (Ahmed & Aldasoro, 2025) to gold's banking-crisis hedge (Diop, Chevallier & Sanhaji, 2024).

## The mechanism

Inverse-volatility weighting concentrates capital in low-volatility `VGSH`, allocates a moderate sleeve to `GLD`, and caps `CRCL` risk, stepping into three-month Treasury bills when any sleeve's 63-day trend turns negative.

## The sources

- Diop, P. O., Chevallier, J., & Sanhaji, B. (2024). Collapse of Silicon Valley Bank and USDC Depegging: A Machine Learning Experiment. *FinTech*, 3(4), 569–590 (`docs/literature/svb-collapse-usdc-depegging.md`).
- Ahmed, R., & Aldasoro, I. (2025). Stablecoins and Safe Asset Prices. BIS Working Paper No. 1270 (`docs/literature/stablecoins-safe-asset-prices.md`).
- `docs/tickers/CRCL.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `CRCL`, `GLD`, `VGSH`.
- Horizon: monthly.
- Filter: `return(price, 63) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 42`, `side: long`, `target_volatility: 0.10`.
- Benchmark: 1/N buy and hold of `CRCL`, `GLD`, and `VGSH`.

## The result expected, and what refutes it

Expected: Sharpe above 1/N buy and hold with shallow drawdown and `Mkt-RF` below `0.10`. Refuted if DSR fails `0.95` or Sharpe trails 1/N.

## The test

`uv run python scripts/backtest.py --jobs 1 crcl-gld-vgsh-crisis-shield` over `2005-03-02` to `2026-12-31` (`5,494` trading days). Record: `backtests/crcl-gld-vgsh-crisis-shield.json`.

## The result

**Rejected.** Drawdown dropped sharply from `-41.23%` to `-16.66%` with minimal equity beta (`Mkt-RF = +0.011`, `R² = 0.012`), but net return was `+3.35%` a year at `6.01%` volatility for a Sharpe of `+0.29` (trailing buy-and-hold's `+0.42`), DSR `0.910` (below `0.95`), and FF5+Mom alpha `+1.68%/yr`. Post-2024 out-of-sample Sharpe was `+0.37` versus `+0.40`. Inverse-volatility sizing over-weighted low-vol `VGSH`, diluting gold's trend return.
