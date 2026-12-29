# TSSI weekly trend-filtered short-term reversal

## In brief

- **Claim:** Buying weekly pullbacks in `TSSI` inside an uptrend harvests its strong negative lag-1 autocorrelation (-0.179) and OTC bid-ask bounce.
- **Rule:** Weekly, hold `TSSI` when its 5-day return is negative and 200-day return is positive, scaled to 20% volatility, else T-bills.
- **Result:** Net -1.63%/yr, Sharpe -0.40, max drawdown -38.5%; rejected.

## Thesis

Grounded in Brüggemann et al. (2018) and [TSSI.md](../../docs/tickers/TSSI.md) (`data_through: 2026-12-28`). `TSSI` exhibits `-0.179` lag-1 daily autocorrelation, suggesting short-term overreaction or bid-ask bounce that a weekly dip buyer might harvest.

## Result

Over 2006-07-25 to 2026-12-28 (5,135 bars), net return was -1.63%/yr at 8.30% volatility (Sharpe -0.395, Sortino -0.611, max drawdown -38.47%) versus +0.10%/yr (Sharpe +0.646, max drawdown -99.39%) for buy-and-hold. It posted the worst return and Sharpe in the suite (OOS Sharpe -0.085 vs. +0.824), demonstrating that `TSSI`'s negative lag-1 autocorrelation reflects untradable OTC microstructure friction rather than a harvestable weekly reversal edge (`rejected`).
