# JPM short-term pullback in uptrend

## In brief

- **Claim:** Buying five-day pullbacks in `JPM` only during positive 200-day uptrends captures short-term mean reversion without fighting primary bear markets.
- **Rule:** Each day hold `JPM` scaled to a 15% annualized volatility target when trailing 5-day return is negative and trailing 200-day return exceeds zero, holding three-month Treasury bills otherwise.
- **Result:** +0.67%/yr net, Sharpe -0.33, max drawdown -43.6% versus buy-and-hold Sharpe +0.40 over 1981–2026; rejected.

## Thesis

`JPM` shows mildly negative lag-1 daily return autocorrelation (-0.034 vs. 0.009 Bartlett SE) across 46.8 years in `docs/tickers/JPM.md`. Grounded in Jegadeesh (1990), entering only after five-day dips inside a primary uptrend tests whether short-horizon reversal survives realistic spread costs and daily turnover.

## Result

The strategy is `rejected` over 11,588 trading days (`1981-01-05` to `2026-12-24`). It earned +0.67%/yr net with 8.75% volatility, a negative net Sharpe of -0.332, and a -43.61% maximum drawdown, trailing `JPM` buy-and-hold (+12.08%/yr, Sharpe +0.401). It failed DSR (0.012 vs. 0.95), StepM, excess-after-costs, trading speed (costs consumed 82% of gross Sharpe), and post-1987 OOS (+0.09 vs. +0.55), posting an FF5+momentum alpha of -5.30% ± 1.26% ($R^2 = 12.1\%$). Daily switching churns through spreads and misses sustained multi-week bank rallies.
