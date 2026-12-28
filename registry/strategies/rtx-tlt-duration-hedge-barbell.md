# RTX versus TLT duration-hedge barbell

## In brief

- **Claim:** Rotating between `RTX` and long Treasuries (`TLT`) cushions recessionary aviation shocks while capturing industrial expansions (Antonacci, 2014).
- **Rule:** Each month hold the stronger of `RTX` or `TLT` by trailing 126-day return when its trailing 200-day return exceeds zero, scaled to a 12% annualized volatility target, holding three-month Treasury bills otherwise.
- **Result:** +6.36%/yr net, Sharpe +0.20, max drawdown -41.8% versus 1/N Sharpe +0.36 and -76.5% drawdown over 1963–2026; rejected.

## Thesis

`RTX` shows near-zero bond correlation (-0.039 with `AGG`) in `docs/tickers/RTX.md`. Grounded in Antonacci (2014), switching between `RTX` and `TLT` tests whether long-duration Treasury momentum offsets commercial aviation and industrial recessions.

## Result

Over 16,080 trading days (`1963-02-04` to `2026-12-24`), the strategy was `rejected` with +6.36%/yr net, 11.20% volatility, a net Sharpe of +0.197, and a -41.82% maximum drawdown versus `1/N`'s +0.346 Sharpe and -76.51% drawdown. Its DSR of 0.942 fell just short of the 0.95 gate despite low trading-cost drag (8% of gross Sharpe). FF5+momentum alpha was -0.49% ± 1.35% ($R^2 = 10.0\%$), and it failed StepM and excess-after-costs.
