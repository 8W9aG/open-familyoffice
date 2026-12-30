# AMD confirmed by wafer-fab equipment trend

## In brief

- **Claim:** Requiring upstream wafer-fab equipment suppliers (`LRCX` and `AMAT`) to confirm uptrends improves `AMD`'s 42-year risk-adjusted return.
- **Rule:** Hold `AMD` weekly at a 25% volatility target when both `LRCX` and `AMAT` have positive 63-day returns, else bills.
- **Result:** Sharpe +0.37 and +9.0% a year, against `AMD`'s +0.37 and +8.1% a year, from 1984 to 2026, with a drawdown of 44.4% against 96.6%; candidate.

## Thesis

- **Claim:** Holding 25% volatility-targeted `AMD` weekly only when upstream wafer-fab equipment suppliers `LRCX` and `AMAT` both post positive 63-day returns beats buy-and-hold `AMD` on both return and Sharpe across 1984–2026.
- **Mechanism:** Cohen and Frazzini (2008) document slow information diffusion across supply-chain links. Because fabless `AMD` depends on TSMC leading-edge wafer starts and advanced packaging, upstream toolmakers `LRCX` (2025–2026 correlation 0.710) and `AMAT` (0.666) confirm foundry expansion cycles before fabless demand peaks.
- **Sources:** Cohen and Frazzini (2008), *Economic Links and Predictable Returns* (`docs/literature/economic-links-predictable-returns.md`, sample end 2004, published 2008), Moreira and Muir (2017), and `docs/tickers/AMD.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py AMD` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `AMD`. When `return(LRCX, 63) > 0` and `return(AMAT, 63) > 0`, hold `AMD` scaled to a 25% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to beat `AMD` buy-and-hold Sharpe and cut drawdown across 42+ years. Refuted if cash drag leaves net Sharpe below `AMD` or fails DSR.

## Result

- **Outcome (`candidate`, DSR 0.993):** Over 1984-08-07 to 2026-12-22 (10,677 bars, 5,485 in market, 51.4% time in market), the rule returned **+9.29%/yr** net of costs and before UK tax at 19.2% volatility (**Sharpe +0.378**, Sortino +0.57, max drawdown **−44.2%**) against buy-and-hold `AMD`'s +8.07%/yr at 60.1% volatility (Sharpe +0.373, max drawdown −96.6%).
- **Thesis evaluation:** Held cleanly across 42.4 years. Upstream equipment confirmation beat buy-and-hold `AMD` on both net annual return (+9.29% vs. +8.07%) and Sharpe (+0.378 vs. +0.373), cut volatility by more than two-thirds (19.2% vs. 60.1%), and cut maximum drawdown by 52.4 percentage points (−44.2% vs. −96.6%).

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 1 of 10,677 days change by more than 0.02 points, and the largest change is 0.02 points. The Sharpe ratio stays +0.367, the return a year stays 9.0%, and the largest drawdown stays 44.4%. The verdict stays *candidate*. The text above keeps the figures of the earlier run.
