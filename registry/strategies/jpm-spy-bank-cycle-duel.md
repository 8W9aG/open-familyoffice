# JPM versus SPY bank-cycle duel

## In brief

- **Claim:** Rotating between `JPM` (beta 1.34 to `SPY`) and `SPY` holds bank risk only when financials lead the broad market.
- **Rule:** Each month hold the stronger of `JPM` or `SPY` by trailing 126-day return when its trailing 200-day return exceeds zero, scaled to a 12% annualized volatility target, holding three-month Treasury bills otherwise.
- **Result:** +6.13%/yr net, Sharpe +0.24, max drawdown -34.2% versus 1/N Sharpe +0.41 over 1981–2026; rejected.

## Thesis

Gandhi and Lustig (2015) (`docs/literature/bank-size-anomalies.md`) document size-adjusted return gaps for the largest U.S. banks, while `docs/tickers/JPM.md` shows `JPM` carries a 1.34 beta and 0.696 correlation to `SPY`. Switching between `JPM` and `SPY` via 126-day dual momentum tests whether sidestepping bank laggard periods improves risk-adjusted returns.

## Result

The strategy is `rejected` over 11,588 trading days (`1981-01-05` to `2026-12-24`). It earned +6.13%/yr net with 11.23% volatility, a net Sharpe of +0.240, and a -34.22% maximum drawdown, missing the 0.95 DSR threshold by 0.002 (DSR 0.948) and trailing `1/N` (+11.75%/yr, Sharpe +0.408, -74.92% drawdown). It failed StepM, excess-after-costs, and post-2005 OOS (+0.43 vs. +0.65), posting an FF5+momentum alpha of -2.45% ± 1.36% ($R^2 = 36.8\%$). Because `JPM` and `SPY` share 0.696 correlation, switching between them adds modest diversification relative to pairing `JPM` with gold or growth equities.
