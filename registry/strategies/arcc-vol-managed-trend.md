# ARCC volatility-managed trend

## In brief

- **Claim:** Gating `ARCC` on its 200-day trend and targeting 15% volatility cuts crisis drawdowns without sacrificing BDC carry.
- **Rule:** Monthly, hold `ARCC` when 200-day return is positive, scaled to 15% volatility by 63-day realized volatility, else T-bills.
- **Result:** Net +4.46%/yr, Sharpe +0.31, max drawdown -22.1%; rejected.

## Thesis

Grounded in Moskowitz, Ooi, and Pedersen (2012), Moreira and Muir (2017), and [ARCC.md](../../docs/tickers/ARCC.md) (`data_through: 2026-12-28`). Because `ARCC` shows strong volatility clustering (`0.464` lag-1 and `0.442` lag-5 absolute-return autocorrelation) and a `79.37%` financial-crisis loss, volatility-managed trend following tests whether stepping out during credit sell-offs improves risk-adjusted returns.

## Result

Over 2005-08-02 to 2026-12-28 (5,385 bars), net return was +4.46%/yr at 11.11% volatility (Sharpe +0.310, Sortino +0.426, max drawdown -22.13%) versus +9.38%/yr (Sharpe +0.402, max drawdown -80.18%) for `ARCC` buy-and-hold. Although it cut max drawdown by nearly three-quarters, missing dividend carry and fast post-crash recoveries kept Sharpe below buy-and-hold, failing both DSR and StepM (`rejected`).
