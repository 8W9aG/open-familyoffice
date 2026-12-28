# RTX volatility-managed long trend

## In brief

- **Claim:** Volatility-managing `RTX` under a 200-day trend gate captures long-run aerospace compounding while cutting aviation-crisis drawdowns (Moreira and Muir, 2017).
- **Rule:** Each month hold `RTX` scaled to a 15% annualized volatility target when its trailing 200-day return exceeds zero, holding three-month Treasury bills otherwise.
- **Result:** +7.52%/yr net, Sharpe +0.26, max drawdown -39.2% versus buy-and-hold Sharpe +0.38 and -76.5% drawdown over 1963–2026; candidate.

## Thesis

`RTX` carries 27.71% annualized volatility, 0.191 lag-1 absolute-return autocorrelation, and repeated 52% to 76% drawdowns in `docs/tickers/RTX.md`. Grounded in Moreira and Muir (2017), scaling `RTX` to a 15% volatility target under a 200-day trend gate tests whether dynamic risk sizing improves risk-adjusted returns over static ownership.

## Result

Over 16,080 trading days (`1963-02-04` to `2026-12-24`), the strategy earned `candidate` status with +7.52%/yr net, 13.16% volatility, a net Sharpe of +0.262, and a -39.18% maximum drawdown (cutting buy-and-hold's -76.51% drawdown nearly in half). It cleared DSR (0.982 vs. 0.95) and trading speed (costs took 8% of gross Sharpe) while spending 67.7% of days in the market. It trailed buy-and-hold on Sharpe (+0.262 vs. +0.383), produced -0.92% ± 1.52% FF5+momentum alpha ($R^2 = 18.9\%$), and failed StepM and excess-after-costs, so it does not qualify for the shared pool.
