# JPM money-center peer momentum rotation

## In brief

- **Claim:** Holding the top two U.S. money-center banks (`JPM`, `BAC`, `GS`, `MS`, `WFC`) by trailing 126-day return captures cross-sectional leadership during banking expansions while exiting sector bear markets.
- **Rule:** Each month hold the top two of `JPM`, `BAC`, `GS`, `MS`, and `WFC` by trailing 126-day return among those with positive trailing 200-day return, scaled to a 15% annualized volatility target, holding three-month Treasury bills otherwise.
- **Result:** +4.40%/yr net, Sharpe +0.06, max drawdown -47.8% versus 1/N Sharpe +0.36 over 1973–2026; rejected.

## Thesis

Gandhi and Lustig (2015) (`docs/literature/bank-size-anomalies.md`) highlight how systemic balance-sheet differences separate U.S. banking returns across stress regimes. Cross-sectional momentum across the five largest U.S. banks tests whether rotating into relative winners beats equal-weighted buy-and-hold after realistic costs.

## Result

The strategy is `rejected` over 13,547 trading days (`1973-04-03` to `2026-12-24`). It returned +4.40%/yr net with 14.67% volatility, a net Sharpe of +0.062, and a -47.81% maximum drawdown, trailing `1/N` (+10.38%/yr, Sharpe +0.330, -76.62% drawdown). It failed DSR (0.675 vs. 0.95), StepM, excess-after-costs, and post-2005 OOS (+0.33 vs. +0.46), posting a sharply negative FF5+momentum alpha of -5.13% ± 1.65% ($R^2 = 35.1\%$). Costs took 23% of gross Sharpe. Because the five G-SIB peers share a common credit and regulatory factor, cross-sectional momentum inside banking mostly whipsaws on mean-reverting relative moves.
