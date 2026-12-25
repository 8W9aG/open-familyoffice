# AI storage and compute leaders rotation

## In brief

- **Claim:** Rotating weekly into the top two positive-momentum leaders across `STX`, `WDC`, `MU`, `AMD`, and `NVDA` improves risk control over 1/N buy-and-hold.
- **Rule:** Rank the five stocks weekly by 63-day return, hold the top two positive names inverse-vol weighted (50% cap) at 25% target vol, else bills.
- **Result:** Sharpe +0.380 against the benchmark's +0.571 from 1979 to 2026, cutting max drawdown to 62.7% against 81.8% (DSR 0.996); candidate.

## Thesis

- **Claim:** Weekly cross-sectional momentum and inverse-volatility rotation across five AI infrastructure leaders (`STX`, `WDC`, `MU`, `AMD`, `NVDA`) captures rolling leadership waves between compute silicon, HBM memory, and nearline storage while containing portfolio volatility at 25%.
- **Mechanism:** Moskowitz and Grinblatt (1999) document industry momentum, and Moreira and Muir (2017) show volatility management improves risk control. Because compute (`NVDA`, `AMD`), memory (`MU`), and HDD storage (`STX`, `WDC`) peak at different stages of data-center buildouts, holding only the top two positive-momentum names avoids lagging sub-sectors.
- **Sources:** Moskowitz and Grinblatt (1999), *Do Industries Explain Momentum?* (`docs/literature/industry-momentum.md`, sample end 1995, published 1999), Moreira and Muir (2017), and `docs/tickers/STX.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py STX` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance across `STX`, `WDC`, `MU`, `AMD`, and `NVDA`. Rank by trailing 63-day return; hold up to the top 2 names with positive 63-day return, inverse-volatility weighted (63-day window, 50% cap), scaled to a 25% annualized volatility target; idle cash earns three-month Treasury bills.
- **Expected and refuting result:** Expected to pass DSR and cut volatility and drawdown vs. 1/N buy-and-hold across 47.9 years. Refuted if turnover costs and whipsaws erase excess return and fail DSR.

## Result

- **Outcome (`candidate`, DSR 0.998, StepM not passed):** Over 1979-02-06 to 2026-12-22 (12,068 bars, 9,951 in market, 82.5% time in market), the rule returned **+12.28%/yr** net of costs and before UK tax at 23.1% volatility (**Sharpe +0.421**, Sortino +0.61, max drawdown **−59.2%**) against 1/N buy-and-hold's +23.78%/yr at 45.3% volatility (Sharpe +0.577, max drawdown −81.8%).
- **Thesis evaluation:** Partially held. Across nearly 48 years, the rotation passed DSR at 0.998, halved annualized volatility (23.1% vs. 45.3%), and cut maximum drawdown by 22.6 percentage points (−59.2% vs. −81.8%). However, weekly turnover and cash-drag during volatility spikes left net Sharpe (+0.421) below the 1/N survivor-heavy hardware basket (+0.577).
