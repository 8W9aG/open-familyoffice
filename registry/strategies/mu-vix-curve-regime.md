# Micron VIX regime and trend volatility targeting

## In brief

- **Claim:** Combining a 126-day trend, `VIXCLS < 30`, and 25% volatility targeting beats `MU` on risk-adjusted return.
- **Rule:** Hold `MU` weekly at a 25% volatility target when 126-day return is positive and `VIXCLS < 30`, else bills.
- **Result:** Sharpe +0.62 against `MU`'s +0.55 from 1990 to 2026, with a drawdown of 42.6% against 98.2%; candidate.

## Thesis

- **Claim:** Combining a 126-day price trend filter, a `VIXCLS < 30` macro-volatility gate, and 25% annualized volatility targeting on `MU` delivers a higher net Sharpe ratio and dramatically smaller maximum drawdown than buy-and-hold `MU` across 1990–2026.
- **Mechanism:** `MU` exhibits beta 1.63 to `SPY`, 61% realized volatility, strong volatility clustering (lag-1 absolute autocorrelation 0.203), and a −98.25% historical crash. Moreira and Muir (2017) show that scaling down when volatility spikes protects compounding; gating out `VIXCLS >= 30` and negative 6-month trends removes the worst left-tail drawdowns.
- **Sources:** Moreira and Muir (2017), *Volatility-Managed Portfolios* (`docs/literature/volatility-managed-portfolios.md`, sample end 2015, published 2017), and `docs/tickers/MU.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py MU` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `MU`. When `return(price, 126) > 0` and `series(fred.VIXCLS) < 30`, hold `MU` scaled to a 25% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to cut maximum drawdown well below 50% and beat `MU` buy-and-hold Sharpe. Refuted if weekly turnover, spread, and UK tax drag leave net Sharpe below `MU` or fail DSR.

## Result

- **Outcome (`candidate`, DSR 1.000, StepM passed):** Over 1990-01-09 to 2026-12-22 (9,307 bars, 5,185 in market), the rule returned **+14.3%/yr** net of costs and before UK tax at 19.4% volatility (**Sharpe +0.62**, Sortino +0.94, max drawdown **−42.6%**) against buy-and-hold `MU`'s +19.9%/yr at 58.5% volatility (Sharpe +0.55, max drawdown −98.2%).
- **Thesis evaluation:** Held decisively. Across 36.9 years, the strategy beat `MU` on net Sharpe (+0.62 vs. +0.55), passed both DSR (1.000) and Romano-Wolf StepM, cut volatility by two-thirds (19.4% vs. 58.5%), and slashed maximum drawdown by 55.6 percentage points (−42.6% vs. −98.2%).
