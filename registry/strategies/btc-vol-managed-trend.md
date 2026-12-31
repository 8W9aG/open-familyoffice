# BTC-USD volatility-managed six-month trend

## In brief

- **Claim:** Standalone monthly volatility-managed trend on `BTC-USD` captures multi-month crypto momentum while capping bear-market drawdowns net of Coinbase fees.
- **Rule:** Monthly, hold `BTC-USD` scaled by 63-day volatility to a 25% annualized target when its 126-day return is positive, bills otherwise.
- **Result:** 25.94% a year, 23.81% volatility, Sharpe 1.00, Sortino 1.51, max drawdown -44.00%; candidate.

## Thesis

Liu and Tsyvinski (2021) document strong time-series momentum in Bitcoin ([bitcoin-risks-and-returns.md](../../docs/literature/bitcoin-risks-and-returns.md)), while Baur and Dimpfl (2018) show that volatility scaling controls risk directly on Bitcoin ([asymmetric-volatility-cryptocurrencies.md](../../docs/literature/asymmetric-volatility-cryptocurrencies.md)). Monthly rebalancing keeps `coinbase-advanced-us` fees low enough to test whether standalone timing beats buy-and-hold.

## Result

From `2015-12-02` to `2026-12-30` (`4,047` sessions), the strategy returned 25.94% net per year with 23.81% volatility, a 1.00 Sharpe ratio, and a -44.00% maximum drawdown, compared with 1.01 Sharpe and -83.80% drawdown for buy-and-hold. Market beta stayed at 0.073, Fama-French five-factor plus momentum alpha reached +25.19% per year (SE 7.70%, R² 0.020), and post-2018 out-of-sample Sharpe reached +0.89 versus +0.90 for the benchmark. It passed DSR (1.000) and drawdown checks, earning `candidate`, while missing StepM and excess-after-costs-and-tax checks.
