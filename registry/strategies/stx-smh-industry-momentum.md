# STX conditioned on semiconductor industry momentum

## In brief

- **Claim:** Conditioning volatility-managed `STX` exposure on semiconductor sector (`SMH`) relative momentum cuts drawdown while keeping strong Sharpe.
- **Rule:** Hold `STX` weekly at a 25% volatility target when `SMH` 63-day return is positive and exceeds `SPY`, else bills.
- **Result:** Sharpe +0.565 against `STX`'s +0.622 from 2003 to 2026, slashing max drawdown to 40.2% against 88.9% (DSR 0.997); candidate.

## Thesis

- **Claim:** Holding 25% volatility-targeted `STX` weekly only when the VanEck Semiconductor ETF (`SMH`) posts a positive 63-day return that outperforms `SPY` captures AI and cloud hardware expansion cycles while stepping into Treasury bills during sector-wide downturns.
- **Mechanism:** Moskowitz and Grinblatt (1999) show that industry momentum drives a large share of single-stock momentum. `STX` co-moves closely with `SMH` (0.528 full-sample daily correlation; 0.677 in 2025–2026) because hyperscaler server builds simultaneously lift silicon and nearline HDD shipments.
- **Sources:** Moskowitz and Grinblatt (1999), *Do Industries Explain Momentum?* (`docs/literature/industry-momentum.md`, sample end 1995, published 1999), Moreira and Muir (2017), and `docs/tickers/STX.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py STX` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `STX`. When `return(SMH, 63) > 0` and `return(SMH, 63) > return(SPY, 63)`, hold `STX` scaled to a 25% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to pass DSR with strong risk-adjusted return and cut maximum drawdown by more than half. Refuted if sector divergence leaves net Sharpe weak or fails DSR.

## Result

- **Outcome (`candidate`, DSR 0.997, StepM not passed):** Over 2003-03-18 to 2026-12-21 (5,980 bars, 3,254 in market, 54.4% time in market), the rule returned **+11.40%/yr** net of costs and before UK tax at 19.3% volatility (**Sharpe +0.565**, Sortino +0.82, max drawdown **−40.2%**) against buy-and-hold `STX`'s +22.56%/yr at 47.1% volatility (Sharpe +0.622, max drawdown −88.9%).
- **Thesis evaluation:** Held on risk-adjusted control, short of buy-and-hold Sharpe. `stx-smh-industry-momentum` was the strongest weekly strategy of the ten tested (DSR 0.997, Sharpe +0.565, Sortino +0.82), cutting annualized volatility from 47.1% to 19.3% and slashing maximum drawdown from −88.9% to −40.2% across 23.8 years.
