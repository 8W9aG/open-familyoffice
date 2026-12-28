# RTX versus SPY defense-decoupling duel

## In brief

- **Claim:** Switching monthly between `RTX` and `SPY` captures defense-cycle decoupling when `RTX` breaks away from broad-market beta (Belo, Gala, and Li, 2013).
- **Rule:** Each month hold the stronger of `RTX` or `SPY` by trailing 126-day return when its trailing 200-day return exceeds zero, scaled to a 15% annualized volatility target, holding three-month Treasury bills otherwise.
- **Result:** +6.95%/yr net, Sharpe +0.23, max drawdown -43.7% versus 1/N Sharpe +0.36 and -76.5% drawdown over 1963–2026; candidate.

## Thesis

`RTX` correlation with `SPY` dropped from 0.618 over the full overlap to 0.450 post-merger and 0.192 in 2026 (`docs/tickers/RTX.md`). Grounded in Belo, Gala, and Li (2013) and Antonacci (2014), dual-momentum switching between `RTX` and `SPY` tests whether capturing defense-cycle divergences improves upon static `1/N`.

## Result

Over 16,080 trading days (`1963-02-04` to `2026-12-24`), the duel earned `candidate` status with +6.95%/yr net, 13.61% volatility, a net Sharpe of +0.227, and a -43.66% maximum drawdown (cutting `1/N`'s -76.51% drawdown by 43%). It cleared DSR (0.965 vs. 0.95) and trading speed (9% cost drag). It trailed `1/N` on Sharpe (+0.227 vs. +0.363), produced -2.44% ± 1.45% FF5+momentum alpha ($R^2 = 29.9\%$), and failed StepM and excess-after-costs.
