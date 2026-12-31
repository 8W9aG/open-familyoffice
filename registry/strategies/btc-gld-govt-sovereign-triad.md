# BTC-USD, GLD, and GOVT sovereign triad

## In brief

- **Claim:** A faster six-month trend filter across `BTC-USD`, `GLD`, and `GOVT` improves drawdown control while preserving uncorrelated compounding.
- **Rule:** Monthly, hold each asset with positive 126-day return, inverse-volatility weighted over 63 days, scaled to 10% volatility, bills otherwise.
- **Result:** 8.35% a year, 8.69% volatility, Sharpe 0.77, Sortino 1.11, max drawdown -23.45%; candidate.

## Thesis

Because Bitcoin cycles turn quickly during Federal Reserve tightening (`docs/tickers/BTC-USD.md`), a 126-day trend gate should exit bear markets earlier than a 200-day filter while monthly rebalancing keeps `coinbase-advanced-us` fees contained. Pairing `BTC-USD` with `GLD` and broad US Treasuries (`GOVT`) under inverse-volatility sizing tests responsive risk control ([bitcoin-risks-and-returns.md](../../docs/literature/bitcoin-risks-and-returns.md)).

## Result

From `2005-06-02` to `2026-12-30` (`6,731` sessions), the strategy returned 8.35% net per year with 8.69% volatility, a 0.77 Sharpe ratio, and a -23.45% maximum drawdown, compared with 0.76 Sharpe and -81.34% drawdown for buy-and-hold. Market beta stayed at 0.017, Fama-French five-factor plus momentum alpha reached +6.78% per year (SE 1.88%, R² 0.020), and post-2018 out-of-sample Sharpe reached +0.90 versus +0.81 for the benchmark. It passed DSR (1.000), StepM, and drawdown checks, earning `candidate`, while missing the excess-after-costs-and-tax check against buy-and-hold.
