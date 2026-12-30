# Micron timed by Korea DRAM oligopoly lead-lag

## In brief

- **Claim:** Holding `MU` weekly only when South Korea's `EWY` rallies and outperforms `SPY` captures global DRAM demand.
- **Rule:** Hold `MU` long when `EWY` 21-day return is positive and exceeds `SPY` 21-day return, else bills.
- **Result:** Sharpe +0.40 against `MU`'s +0.40 from 2000 to 2026, with a drawdown of 81.6% against 98.2%; candidate.

## Thesis

- **Claim:** Holding `MU` weekly only when the South Korea ETF (`EWY`, dominated by Samsung Electronics and SK Hynix) posts a positive trailing 21-day return that beats `SPY` improves risk-adjusted return over buy-and-hold `MU`.
- **Mechanism:** DRAM is a three-firm global oligopoly (`MU`, Samsung, SK Hynix). Cohen and Frazzini (2008) show that economically linked firms transmit demand shocks with a lag. When Seoul memory leaders outperform the U.S. market, global DRAM pricing is tightening; when they lag, `MU` faces industry headwinds.
- **Sources:** Cohen and Frazzini (2008), *Economic Links and Predictable Returns* (`docs/literature/economic-links-predictable-returns.md`, sample end 2004, published 2008), and `docs/tickers/MU.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py MU` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `MU`. Hold `MU` 100% long when `return(series(yahoo-finance.EWY, Close), 21) > 0` and `return(series(yahoo-finance.EWY, Close), 21) > return(series(yahoo-finance.SPY, Close), 21)`; otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to sidestep global DRAM downturns and beat `MU` buy-and-hold Sharpe. Refuted if Korean index currency/non-semi noise creates excessive cash drag and lower net Sharpe than `MU`.

## Result

- **Outcome (`candidate`, DSR 0.981):** Over 2000-06-20 to 2026-12-22 (6,667 bars, 2,827 in market), the rule returned **+10.5%/yr** net of costs and before UK tax at 34.6% volatility (**Sharpe +0.404**, Sortino +0.61, max drawdown **−81.2%**) against buy-and-hold `MU`'s +8.9%/yr at 56.5% volatility (Sharpe +0.398, max drawdown −98.2%).
- **Thesis evaluation:** Held. Over 26.5 years, `EWY` relative strength beat `MU` buy-and-hold on net annual return (+10.5% vs. +8.9%), Sharpe (+0.404 vs. +0.398), volatility (34.6% vs. 56.5%), and maximum drawdown (−81.2% vs. −98.2%), clearing DSR (0.981) while invested only 42% of the time.
- **Proxy limits:** Uses `EWY` rather than direct Samsung Electronics and SK Hynix shares (`wanted`).

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 4 of 6,667 days change by more than 0.02 points, and the largest change is 0.05 points. The Sharpe ratio goes from +0.396 to +0.397, the return a year stays 10.2%, and the largest drawdown stays 81.6%. The verdict stays *candidate*. The text above keeps the figures of the earlier run.
