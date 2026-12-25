# Storage and enterprise hardware leaders rotation

## In brief

- **Claim:** Rotating weekly into the top two positive-momentum leaders across `WDC`, `STX`, `MU`, `DELL`, and `HPQ` cuts risk versus 1/N.
- **Rule:** Rank the five stocks weekly by 63-day return, hold the top two positive names inverse-vol weighted (50% cap) at 25% target vol.
- **Result:** Sharpe +0.189 against the benchmark's +0.467 from 1962 to 2026, cutting drawdown to 59.0% against 72.2% (DSR 0.936); rejected.

## Thesis

- **Claim:** Weekly cross-sectional momentum and inverse-volatility rotation across five storage and enterprise hardware stocks (`WDC`, `STX`, `MU`, `DELL`, `HPQ`) captures sub-sector leadership waves while capping portfolio volatility at 25%.
- **Mechanism:** Moskowitz and Grinblatt (1999) document industry momentum, Patatoukas (2012) links customer-mix shifts to diverging hardware performance, and Moreira and Muir (2017) show volatility management trims crash tails.
- **Sources:** Moskowitz and Grinblatt (1999) (`docs/literature/industry-momentum.md`), Patatoukas (2012) (`docs/literature/customer-base-concentration.md`), Moreira and Muir (2017) (`docs/literature/volatility-managed-portfolios.md`), and `docs/tickers/WDC.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py WDC` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance across `WDC`, `STX`, `MU`, `DELL`, and `HPQ`. Rank by trailing 63-day return; hold up to the top 2 positive names inverse-volatility weighted (63-day window, 50% cap) at 25% target volatility, else bills.
- **Expected and refuting result:** Expected to pass DSR and cut volatility and drawdown below 1/N buy-and-hold. Refuted if turnover costs and cash drag fail DSR.

## Result

- **Outcome (`rejected`, DSR 0.936, StepM not passed):** Over 1962-04-10 to 2026-12-23 (16,285 bars, 75.4% time in market), the rule returned **+6.64%/yr** net of costs and square-root impact and before UK tax at 19.7% volatility (**Sharpe +0.189**, Sortino +0.27, max drawdown **−59.0%**) against 1/N buy-and-hold's +17.16%/yr at 37.9% volatility (Sharpe +0.467, max drawdown −72.2%).
- **Thesis evaluation:** Refuted on the statistical gate (DSR 0.936 vs. 0.95). While the rotation nearly halved volatility and cut maximum drawdown by 13.2 percentage points across 64.7 years, weekly cross-sectional turnover under square-root price impact pushed DSR below the 0.95 bar.
