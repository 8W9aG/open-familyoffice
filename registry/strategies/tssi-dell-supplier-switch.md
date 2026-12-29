# TSSI versus DELL supplier-customer switch

## In brief

- **Claim:** Switching monthly between single-buyer integrator `TSSI` and anchor OEM `DELL` captures AI ramp bursts while stepping into `DELL` during pauses.
- **Rule:** Monthly, hold the stronger of `TSSI` or `DELL` by 126-day return when 200-day return is positive, scaled to 20% volatility, else T-bills.
- **Result:** Net +8.40%/yr, Sharpe +0.47, max drawdown -48.4%; candidate.

## Thesis

Grounded in Dhaliwal et al. (2016), Antonacci (2014), and [TSSI.md](../../docs/tickers/TSSI.md) (`data_through: 2026-12-28`). Roughly 99% of `TSSI` revenue comes from one U.S. IT OEM (`DELL`); rotating between supplier and customer tests whether momentum harvests concentration upside while avoiding single-supplier drawdowns.

## Result

Over 2006-08-02 to 2026-12-28 (5,129 bars), net return was +8.40%/yr at 18.46% volatility (Sharpe +0.470, Sortino +0.762, max drawdown -48.37%) versus +2.53%/yr (Sharpe +0.614, max drawdown -99.23%) for 1/N buy-and-hold. It passed both the deflated Sharpe ratio gate and StepM (`candidate`), cutting drawdown by 50.9 percentage points and lifting compound return by 587 bps/yr over 1/N, though post-2013 OOS Sharpe trailed slightly (+0.781 vs. +0.856).
