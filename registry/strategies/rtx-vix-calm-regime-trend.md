# RTX calm VIX regime trend

## In brief

- **Claim:** Restricting `RTX` exposure to calm-VIX uptrends avoids high-volatility aviation drawdowns where daily returns turn negative (Moreira and Muir, 2017).
- **Rule:** Each week hold `RTX` scaled to a 15% annualized volatility target when `VIXCLS` sits below 22 and trailing 126-day return exceeds zero, holding three-month Treasury bills otherwise.
- **Result:** +4.76%/yr net, Sharpe +0.22, max drawdown -28.3% versus buy-and-hold Sharpe +0.50 and -52.9% drawdown over 1990–2026; rejected.

## Thesis

In `docs/tickers/RTX.md`, `RTX` averaged +0.111%/day in low-VIX steep-curve regimes versus -0.005%/day in high-VIX flat-curve regimes while daily volatility climbed from 1.38% to 2.05%. Grounded in Moreira and Muir (2017), gating `RTX` on `VIXCLS < 22` tests whether sitting out high-volatility stress improves risk-adjusted returns.

## Result

Over 9,309 trading days (`1990-01-09` to `2026-12-24`), the strategy was `rejected` despite posting the shallowest maximum drawdown in the suite (-28.32% versus buy-and-hold's -52.89%). Sitting in bills 44.7% of the time missed sharp post-crisis recoveries, holding net return to +4.76%/yr and net Sharpe to +0.220 versus buy-and-hold's +0.504. DSR was 0.909 (below 0.95), FF5+momentum alpha was -0.55% ± 1.78% ($R^2 = 10.1\%$), and it failed StepM and excess-after-costs.
