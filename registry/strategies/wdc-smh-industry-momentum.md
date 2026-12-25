# WDC conditioned on semiconductor industry momentum

## In brief

- **Claim:** Holding volatility-managed `WDC` only when semiconductor ETF `SMH` posts positive relative momentum cuts crash risk.
- **Rule:** Hold `WDC` weekly at 25% target volatility when `SMH` 63-day return is positive and beats `SPY`, else bills.
- **Result:** Sharpe +0.422 against `WDC`'s +0.556 from 2000 to 2026, cutting drawdown to 48.0% against 75.2% (DSR 0.985); candidate.

## Thesis

- **Claim:** Conditioning 25% volatility-targeted `WDC` exposure on positive `SMH` 63-day momentum exceeding `SPY` captures AI and hardware capital-spending upcycles while stepping into Treasury bills during semiconductor downturns.
- **Mechanism:** Moskowitz and Grinblatt (1999) document strong industry momentum, and Moreira and Muir (2017) show volatility targeting curbs crash risk. `WDC` shares 0.557 full-sample daily correlation with `SMH` (0.713 post-spin).
- **Sources:** Moskowitz and Grinblatt (1999) (`docs/literature/industry-momentum.md`), Moreira and Muir (2017) (`docs/literature/volatility-managed-portfolios.md`), and `docs/tickers/WDC.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py WDC` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `WDC`. Hold `WDC` scaled to 25% annualized volatility (63-day window) when `return(SMH, 63) > 0` and `return(SMH, 63) > return(SPY, 63)`, else three-month Treasury bills.
- **Expected and refuting result:** Expected to pass DSR and keep maximum drawdown under 50%. Refuted if industry whipsaws leave DSR below 0.95.

## Result

- **Outcome (`candidate`, DSR 0.985, StepM not passed):** Over 2000-09-06 to 2026-12-21 (6,612 bars, 3,413 in market, 51.6% time in market), the rule returned **+8.39%/yr** net of costs and before UK tax at 18.6% volatility (**Sharpe +0.422**, Sortino +0.62, max drawdown **−48.0%**) against `WDC`'s +18.98%/yr at 54.5% volatility (Sharpe +0.556, max drawdown −75.2%).
- **Thesis evaluation:** Partially held. The rule passed DSR (0.985), cleared the 50% maximum drawdown cap (−48.0% vs. −75.2%), and slashed annualized volatility by nearly two-thirds (18.6% vs. 54.5%), though cash drag during half the sample kept net Sharpe below buy-and-hold `WDC`.
