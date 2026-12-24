# AMD conditioned on semiconductor industry momentum

## In brief

- **Claim:** Conditioning volatility-managed `AMD` exposure on semiconductor sector (`SMH`) relative momentum beats buy-and-hold `AMD`.
- **Rule:** Hold `AMD` weekly at a 25% volatility target when `SMH`'s 63-day return is positive and beats `SPY`, else bills.
- **Result:** Sharpe +0.53 against `AMD`'s +0.44 from 2000 to 2026 (StepM passed), with a drawdown of 32.8% against 96.2%; candidate.

## Thesis

- **Claim:** Holding 25% volatility-targeted `AMD` weekly only when the VanEck Semiconductor ETF (`SMH`) posts a positive 63-day return that outperforms `SPY` delivers higher net annual return, higher Sharpe ratio, and far smaller maximum drawdown than buy-and-hold `AMD` across 2000–2026.
- **Mechanism:** Moskowitz and Grinblatt (1999) show that industry momentum accounts for a large share of individual stock momentum. Conditioning `AMD` on `SMH > 0` and `SMH > SPY` keeps exposure during semiconductor expansion waves while stepping into Treasury bills during industry-wide inventory busts and macro crashes.
- **Sources:** Moskowitz and Grinblatt (1999), *Do Industries Explain Momentum?* (`docs/literature/industry-momentum.md`, sample end 1995, published 1999), Moreira and Muir (2017), and `docs/tickers/AMD.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py AMD` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `AMD`. When `return(SMH, 63) > 0` and `return(SMH, 63) > return(SPY, 63)`, hold `AMD` scaled to a 25% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to beat `AMD` on risk-adjusted return and slash drawdown. Refuted if cash drag or spread costs leave net Sharpe below `AMD` or fail DSR.

## Result

- **Outcome (`candidate`, DSR 0.997, StepM passed):** Over 2000-09-06 to 2026-12-22 (6,613 bars, 3,413 in market, 51.6% time in market), the rule returned **+10.70%/yr** net of costs and before UK tax at 18.9% volatility (**Sharpe +0.532**, Sortino +0.82, max drawdown **−32.8%**) against buy-and-hold `AMD`'s +10.44%/yr at 61.7% volatility (Sharpe +0.437, max drawdown −96.2%).
- **Thesis evaluation:** Held decisively. Across 26.3 years, the strategy beat `AMD` on annual return (+10.70% vs. +10.44%), net Sharpe (+0.532 vs. +0.437), volatility (18.9% vs. 61.7%), and drawdown (−32.8% vs. −96.2%), passing both DSR (0.997) and Romano-Wolf StepM.
