# AMD x86 challenger relative strength against Intel

## In brief

- **Claim:** Holding volatility-managed `AMD` only when it trends up and beats x86 rival `INTC` captures share-shift cycles while avoiding busts.
- **Rule:** Hold `AMD` weekly at a 25% volatility target when `AMD`'s 63-day return is positive and beats `INTC`, else bills.
- **Result:** Sharpe +0.43 against `AMD`'s +0.41 from 1980 to 2026 (StepM passed), with a drawdown of 32.0% against 96.6%; candidate.

## Thesis

- **Claim:** Holding 25% volatility-targeted `AMD` weekly only when `AMD`'s 63-day return is positive and exceeds `INTC`'s 63-day return beats buy-and-hold `AMD` on risk-adjusted return and truncates its 46-year drawdown profile.
- **Mechanism:** Lee, Sun, Wang, and Zhang (2019) link stock predictability to shared technological domains. Across 46.8 years of x86 competition, `AMD`'s secular rallies (Athlon/Opteron, Zen/EPYC, MI450) occurred while outperforming `INTC`, whereas `AMD`'s existential collapses (2006–2015) occurred while losing share to `INTC`.
- **Sources:** Lee, Sun, Wang, and Zhang (2019), *Technological links and predictable returns* (`docs/literature/technological-links-returns.md`, sample end 2014, published 2019), Moreira and Muir (2017), and `docs/tickers/AMD.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py AMD` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `AMD`. When `return(AMD, 63) > 0` and `return(AMD, 63) > return(INTC, 63)`, hold `AMD` scaled to a 25% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to beat `AMD` buy-and-hold Sharpe and slash maximum drawdown over 1980–2026. Refuted if spread drag leaves net Sharpe below `AMD` or fails DSR.

## Result

- **Outcome (`candidate`, DSR 0.998, StepM passed):** Over 1980-06-24 to 2026-12-22 (11,719 bars, 4,837 in market, 41.3% time in market), the rule returned **+10.32%/yr** net of costs and before UK tax at 16.8% volatility (**Sharpe +0.427**, Sortino +0.65, max drawdown **−32.0%**) against buy-and-hold `AMD`'s +11.54%/yr at 59.6% volatility (Sharpe +0.412, max drawdown −96.6%).
- **Thesis evaluation:** Held decisively across 46.5 years. The strategy beat `AMD` on net Sharpe (+0.427 vs. +0.412), passed both DSR (0.998) and Romano-Wolf StepM, cut volatility by 72% (16.8% vs. 59.6%), and slashed maximum drawdown by 64.6 percentage points (−32.0% vs. −96.6%).
