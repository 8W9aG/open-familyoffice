# BTC-USD, ETH-USD, and GLD digital-and-physical scarcity triad

## In brief

- **Claim:** Adding `ETH-USD` alongside `BTC-USD` and `GLD` under trend-filtered inverse-volatility sizing tests whether multi-coin scarcity improves or dilutes hard-asset Sharpe.
- **Rule:** Monthly, hold each asset with positive 126-day return, inverse-volatility weighted over 63 days, scaled to 15% volatility, bills otherwise.
- **Result:** 15.94% a year, 14.69% volatility, Sharpe 0.98, Sortino 1.42, max drawdown -28.99%; candidate.

## Thesis

Makarov and Schoar (2020) show that a single global order-flow component drives 80% to 85% of Bitcoin variance ([crypto-trading-and-arbitrage.md](../../docs/literature/crypto-trading-and-arbitrage.md)), while Liu and Tsyvinski (2021) find strong momentum across both Bitcoin and Ether ([bitcoin-risks-and-returns.md](../../docs/literature/bitcoin-risks-and-returns.md)). Testing `ETH-USD` alongside `BTC-USD` and `GLD` evaluates whether adding a second crypto leg improves risk-adjusted returns net of Coinbase fees.

## Result

From `2005-06-02` to `2026-12-30` (`6,731` sessions), the strategy returned 15.94% net per year with 14.69% volatility, a 0.98 Sharpe ratio, and a -28.99% maximum drawdown, compared with 0.88 Sharpe and -73.14% drawdown for buy-and-hold. Market beta stayed at 0.080, Fama-French five-factor plus momentum alpha reached +13.83% per year (SE 3.20%, R² 0.031), and post-2018 out-of-sample Sharpe reached +0.95 versus +0.91 for the benchmark. It passed DSR (1.000), StepM, and drawdown checks, earning `candidate`, while missing the excess-after-costs-and-tax check against buy-and-hold.
