# AMD timed by hyperscaler customer diffusion

## In brief

- **Claim:** Conditioning `AMD` on major cloud customers `MSFT` and `META` captures downstream AI data-center demand diffusion.
- **Rule:** Hold `AMD` weekly at a 25% volatility target when both `MSFT` and `META` have positive 63-day returns, else bills.
- **Result:** Sharpe +0.43 against `AMD`'s +0.85 from 2012 to 2026, with DSR 0.947; rejected.

## Thesis

- **Claim:** Holding 25% volatility-targeted `AMD` weekly only when hyperscaler customers `MSFT` and `META` both post positive 63-day returns clears DSR and protects against AI capex pauses.
- **Mechanism:** Cohen and Frazzini (2008) show customer equity returns predict supplier returns under investor inattention. `MSFT` and `META` are anchor buyers of EPYC CPUs and Instinct GPUs yet exhibit low daily co-movement with `AMD` (correlations 0.293 and 0.347 in 2025–2026).
- **Sources:** Cohen and Frazzini (2008), *Economic Links and Predictable Returns* (`docs/literature/economic-links-predictable-returns.md`, sample end 2004, published 2008), Moreira and Muir (2017), and `docs/tickers/AMD.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py AMD` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `AMD`. When `return(MSFT, 63) > 0` and `return(META, 63) > 0`, hold `AMD` scaled to a 25% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to clear DSR (0.95) and cut drawdown. Refuted if low customer-supplier correlation and the shorter post-2012 `META` history fail DSR.

## Result

- **Outcome (`rejected`, DSR 0.947):** Over 2012-08-21 to 2026-12-22 (3,605 bars, 1,891 in market, 52.5% time in market), the rule returned **+8.70%/yr** net of costs and before UK tax at 19.5% volatility (**Sharpe +0.426**, Sortino +0.65, max drawdown **−35.3%**) against buy-and-hold `AMD`'s +39.30%/yr at 59.0% volatility (Sharpe +0.847, max drawdown −65.4%).
- **Thesis evaluation:** Refuted. While maximum drawdown dropped from −65.4% to −35.3%, `MSFT` and `META` equity trends are driven primarily by software and advertising rather than semiconductor cycles. Requiring both to trend up missed `AMD`'s strongest turnaround phases and fell just short of DSR (0.947 vs. 0.95).
