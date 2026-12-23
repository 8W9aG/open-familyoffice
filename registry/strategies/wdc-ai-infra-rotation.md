# Storage and enterprise hardware leaders rotation

## In brief

- **Claim:** Rotating weekly into the top two positive-momentum leaders across `WDC`, `STX`, `MU`, `DELL`, and `HPQ` cuts risk versus 1/N.
- **Rule:** Rank the five stocks weekly by 63-day return, hold the top two positive names inverse-vol weighted (50% cap) at 25% target vol.
- **Result:** Sharpe +0.235 against 1/N's +0.476 from 1962 to 2026, cutting drawdown to 55.6% against 72.1% (DSR 0.970); candidate.

## Thesis

- **Claim:** Weekly cross-sectional momentum and inverse-volatility rotation across five storage and enterprise hardware stocks (`WDC`, `STX`, `MU`, `DELL`, `HPQ`) captures sub-sector leadership waves while capping portfolio volatility at 25%.
- **Mechanism:** Moskowitz and Grinblatt (1999) document industry momentum, Patatoukas (2012) links customer-mix shifts to diverging hardware performance, and Moreira and Muir (2017) show volatility management trims crash tails.
- **Sources:** Moskowitz and Grinblatt (1999) (`docs/literature/industry-momentum.md`), Patatoukas (2012) (`docs/literature/customer-base-concentration.md`), Moreira and Muir (2017) (`docs/literature/volatility-managed-portfolios.md`), and `docs/tickers/WDC.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py WDC` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance across `WDC`, `STX`, `MU`, `DELL`, and `HPQ`. Rank by trailing 63-day return; hold up to the top 2 positive names inverse-volatility weighted (63-day window, 50% cap) at 25% target volatility, else bills.
- **Expected and refuting result:** Expected to pass DSR and cut volatility and drawdown below 1/N buy-and-hold. Refuted if turnover costs and cash drag fail DSR.

## Result

- **Outcome (`candidate`, DSR 0.970, StepM not passed):** Over 1962-04-10 to 2026-12-22 (16,284 bars, 12,288 in market, 75.5% time in market), the rule returned **+7.64%/yr** net of costs and tax at 19.7% volatility (**Sharpe +0.235**, Sortino +0.34, max drawdown **−55.6%**) against 1/N buy-and-hold's +17.55%/yr at 37.9% volatility (Sharpe +0.476, max drawdown −72.1%).
- **Thesis evaluation:** Partially held. Across 64.7 years, the rotation passed DSR (0.970), nearly halved volatility (19.7% vs. 37.9%), and cut maximum drawdown by 16.5 percentage points, though weekly turnover and volatility-scaling cash drag lagged the survivor-heavy 1/N basket on Sharpe.
