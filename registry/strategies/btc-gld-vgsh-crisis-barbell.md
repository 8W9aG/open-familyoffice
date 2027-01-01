# BTC-USD, GLD, and VGSH crisis barbell

## In brief

- **Claim:** Pairing `BTC-USD`, `GLD`, and `VGSH` under trend-filtered inverse-volatility sizing delivers high Sharpe with minimal equity beta and shallow drawdowns.
- **Rule:** Monthly, hold each asset with positive 200-day return, inverse-volatility weighted over 63 days, scaled to 10% volatility, bills otherwise.
- **Result:** 6.05% a year, 7.32% volatility, Sharpe 0.63, Sortino 0.91, max drawdown -15.34%; candidate.

## Thesis

Adding short-term US Treasuries (`VGSH`) alongside `BTC-USD` and `GLD` anchors portfolio variance during liquidity shocks when global crypto order flow sells off ([crypto-trading-and-arbitrage.md](../../docs/literature/crypto-trading-and-arbitrage.md)). Inverse-volatility weighting lets `VGSH` and `GLD` absorb risk while `BTC-USD` contributes asymmetric upside during uptrends ([bitcoin-risks-and-returns.md](../../docs/literature/bitcoin-risks-and-returns.md)).

## Result

From `2005-10-04` to `2026-12-30` (`6,645` sessions), the strategy returned 6.05% net per year with 7.32% volatility, a 0.63 Sharpe ratio, and a -15.34% maximum drawdown, compared with 0.73 Sharpe and -81.35% drawdown for buy-and-hold. Market beta stayed at 0.012, Fama-French five-factor plus momentum alpha reached +4.64% per year (SE 1.58%, R² 0.021), and post-2018 out-of-sample Sharpe reached +0.77 versus +0.81 for the benchmark. It passed DSR (0.998) and drawdown checks, earning `candidate`, while missing StepM and excess-after-costs-and-tax checks.
