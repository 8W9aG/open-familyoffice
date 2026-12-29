# TSSI Dell anchor-customer lead-lag

## In brief

- **Claim:** Positive trailing momentum in anchor OEM customer `DELL` leads `TSSI`'s rack-integration demand and shields `TSSI` from integration slumps.
- **Rule:** Monthly, hold `TSSI` only when `DELL`'s 63-day return is positive, scaled to 20% volatility, else T-bills.
- **Result:** Net +8.86%/yr, Sharpe +0.46, max drawdown -22.6%; rejected.

## Thesis

Grounded in Cohen and Frazzini (2008), Patatoukas (2012), and [TSSI.md](../../docs/tickers/TSSI.md) (`data_through: 2026-12-28`). Because nearly all `TSSI` revenue ties to one U.S. IT OEM (`DELL`), positive 63-day `DELL` returns should predict stronger `TSSI` performance.

## Result

Over 2016-12-02 to 2026-12-28 (2,530 bars, bounded by `DELL`'s 2016 relisting), net return was +8.86%/yr at 17.11% volatility (Sharpe +0.460, Sortino +0.727, max drawdown -22.56%). It passed StepM and the post-publication OOS check (+0.618 Sharpe) and delivered the shallowest drawdown of the entire `TSSI` suite, but failed the deflated Sharpe ratio gate over the shorter 10-year window (`rejected`).
