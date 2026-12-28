# JPM positive yield-curve slope trend

## In brief

- **Claim:** Restricting `JPM` trend exposure to positively sloped 10Y–2Y yield curves (`T10Y2Y > 0`) tests the textbook maturity-transformation narrative against deposit-hedged banking theory.
- **Rule:** Each week hold `JPM` scaled to a 15% annualized volatility target when FRED `T10Y2Y` exceeds zero and trailing 126-day return exceeds zero, holding three-month Treasury bills otherwise.
- **Result:** +4.47%/yr net, Sharpe +0.09, max drawdown -36.0% versus buy-and-hold Sharpe +0.40 over 1980–2026; rejected.

## Thesis

Textbook banking theory says steep yield curves expand net interest margins, while Drechsler, Savov and Schnabl (2021) (`docs/literature/banking-on-deposits-maturity-transformation.md`) and English, Van den Heuvel and Zakrajšek (2018) (`docs/literature/interest-rate-risk-bank-equity.md`) show that deposit market power hedges duration and unexpected curve steepening can depress bank valuations. Gating `JPM` trend by `T10Y2Y > 0` tests which view governs long-run returns.

## Result

The strategy is `rejected` across 11,658 trading days (`1980-09-23` to `2026-12-24`). It earned +4.47%/yr net with 11.33% volatility, a net Sharpe of +0.088, and a -36.02% maximum drawdown, far behind `JPM` buy-and-hold (+12.01%/yr, Sharpe +0.397, -74.92% drawdown). It failed DSR (0.726 vs. 0.95), StepM, excess-after-costs, and post-2007 OOS (+0.27 vs. +0.57), posting an FF5+momentum alpha of -2.30% ± 1.60% ($R^2 = 17.6\%$). Costs consumed 15% of gross Sharpe. The failure confirms that `JPM` earned strong returns during inverted-curve expansions (including 2023–2024) because its deposit franchise hedged rate risk.
