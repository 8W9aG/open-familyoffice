# RTX yield-curve steep regime trend

## In brief

- **Claim:** Holding `RTX` only during positive-slope yield curves avoids recessionary commercial-aviation contractions (Estrella and Mishkin, 1998).
- **Rule:** Each month hold `RTX` scaled to a 15% annualized volatility target when `T10Y2Y` is positive and trailing 126-day return exceeds zero, holding three-month Treasury bills otherwise.
- **Result:** +5.91%/yr net, Sharpe +0.17, max drawdown -48.2% versus buy-and-hold Sharpe +0.43 and -52.9% drawdown over 1976–2026; rejected.

## Thesis

Commercial aerospace orders depend on airline credit and economic expansion. Grounded in Estrella and Mishkin (1998) and `docs/tickers/RTX.md`, gating `RTX` on a positive 10-year minus 2-year Treasury spread (`T10Y2Y > 0`) tests whether macro curve slope filters out cyclical industrial drawdowns.

## Result

Over 12,725 trading days (`1976-07-02` to `2026-12-24`), the strategy was `rejected` with +5.91%/yr net, 12.56% volatility, a net Sharpe of +0.174, and a -48.22% maximum drawdown versus buy-and-hold's +0.426 Sharpe and -52.89% drawdown. Spending 42.6% of days in bills forfeits defense-led rallies during inverted-curve periods (such as 2022–2024). DSR was 0.892 (below 0.95), FF5+momentum alpha was -2.49% ± 1.62% ($R^2 = 19.9\%$), and it failed StepM and excess-after-costs.
