# XAR and VGIT defense-and-Treasury risk-parity sleeve

## In brief

- **Claim:** Pairing equal-weighted defense (`XAR`) with intermediate Treasuries (`VGIT`) under trend-filtered inverse-volatility sizing produces low-beta, low-drawdown compounding.
- **Rule:** Monthly, hold `XAR` and `VGIT` when trailing 200-day return exceeds zero, inverse-volatility weighted (63 days) to a 10% target; hold bills otherwise.
- **Result:** Net +5.15%/yr, Sharpe +0.53, max drawdown -11.50%, DSR 0.984, StepM fail; candidate.

## Thesis

Grounded in [Berndt, Lustig, and Yeltekin (2012)](../../docs/literature/fiscal-shocks-debt-financing.md) and `docs/tickers/XAR.md` (`data_through: 2026-12-29`), defense equities capitalize fiscal spending shocks while intermediate Treasuries buffer equity drawdowns (`XAR`-`AGG` correlation 0.071). Filtering both sleeves on 200-day trend prevents holding Treasuries through sustained rate-hiking cycles.

## Result

Net annual return reached +5.15% at 6.68% volatility (+0.534 Sharpe vs +0.655 buy-and-hold), delivering the smallest max drawdown in the entire suite (-11.50% vs -37.08%) at +0.120 market beta (`FF5 + momentum` alpha +1.99% ± 1.54%, `R^2` 0.175). DSR passes (0.984), StepM fails, and post-2010 Sharpe improves to +0.81 against +0.77.
