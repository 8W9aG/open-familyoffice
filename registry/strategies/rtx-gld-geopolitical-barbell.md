# RTX versus GLD geopolitical barbell

## In brief

- **Claim:** Rotating between `RTX` and gold (`GLD`, correlation 0.031) captures geopolitical defense tailwinds while shifting to bullion during aviation shocks (Caldara and Iacoviello, 2022).
- **Rule:** Each month hold the stronger of `RTX` or `GLD` by trailing 126-day return when its trailing 200-day return exceeds zero, scaled to a 12% annualized volatility target, holding three-month Treasury bills otherwise.
- **Result:** +7.47%/yr net, Sharpe +0.29, max drawdown -32.4% versus 1/N Sharpe +0.39 and -76.5% drawdown over 1963–2026; candidate.

## Thesis

`RTX` and `GLD` share a 0.031 daily return correlation over 5,559 trading days in `docs/tickers/RTX.md`. Grounded in Caldara and Iacoviello (2022) and Neville et al. (2021), pairing a hybrid defense-aerospace prime with gold tests whether a geopolitical barbell preserves upside while curbing commercial aviation drawdowns.

## Result

Over 16,080 trading days (`1963-02-04` to `2026-12-24`), the barbell earned `candidate` status with +7.47%/yr net, 11.16% volatility, a net Sharpe of +0.287, and a -32.40% maximum drawdown (cutting `1/N`'s -76.51% drawdown by 58%). It cleared DSR (0.989 vs. 0.95) and trading speed (8% cost drag) and was the only strategy in the `RTX` suite with positive FF5+momentum alpha (+0.17% ± 1.31%, $R^2 = 13.4\%$). It trailed `1/N` on Sharpe (+0.287 vs. +0.392) and failed StepM and excess-after-costs, so it does not qualify for the shared pool.
