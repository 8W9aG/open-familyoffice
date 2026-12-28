# JPM calm VIX regime trend

## In brief

- **Claim:** Holding `JPM` only when `VIXCLS` stays below 22 and trailing 126-day return is positive avoids high-volatility banking drawdowns.
- **Rule:** Each week hold `JPM` scaled to a 15% annualized volatility target when FRED `VIXCLS` sits below 22 and trailing 126-day return exceeds zero, holding three-month Treasury bills otherwise.
- **Result:** +3.95%/yr net, Sharpe +0.15, max drawdown -30.7% versus buy-and-hold Sharpe +0.45 over 1990–2026; rejected.

## Thesis

In `docs/tickers/JPM.md`, `JPM`'s daily standard deviation nearly doubles in high-VIX market conditions while mean daily returns compress. Grounded in Moreira and Muir (2017), exiting to three-month Treasury bills whenever `VIXCLS` reaches 22 tests whether an explicit volatility ceiling outperforms continuous volatility scaling.

## Result

The strategy is `rejected` over 9,309 trading days (`1990-01-09` to `2026-12-24`). It returned +3.95%/yr net with 11.30% volatility, a net Sharpe of +0.149, and a -30.68% maximum drawdown, well below `JPM` buy-and-hold (+12.56%/yr, Sharpe +0.450, -74.40% drawdown). It failed DSR (0.818 vs. 0.95), StepM, excess-after-costs, and post-2015 OOS (+0.35 vs. +0.81), with an FF5+momentum alpha of -1.33% ± 1.80% ($R^2 = 15.0\%$). Costs took 15% of gross Sharpe. Hard VIX cutoffs sit in cash during the early, high-volatility rebounds where `JPM` generates its positive skew.
