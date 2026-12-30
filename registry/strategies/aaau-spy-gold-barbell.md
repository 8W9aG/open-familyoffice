# AAAU and SPY equity-gold barbell

## In brief

- **Claim:** Pairing low-fee `AAAU` with `SPY` (`0.142` correlation) under trend and volatility control delivers equity-like Sharpe with shallow drawdowns.
- **Rule:** Monthly, hold each of `AAAU` and `SPY` with positive 200-day return, inverse-volatility weighted to 12% volatility, else T-bills.
- **Result:** Net +8.26%/yr, Sharpe +0.57, max drawdown -19.3%; candidate.

## Thesis

Grounded in Baur and Lucey (2010) and [AAAU.md](../../docs/tickers/AAAU.md) (`data_through: 2026-12-29`). Gold acts as a structural equity hedge on average (`0.142` correlation, `β = 0.13` to `SPY`). Combining both sleeves under a 200-day trend filter and 12% volatility target tests whether permanent gold pairing outperforms passive equity-gold exposure.

## Result

Over 1993-12-02 to 2026-12-29 (8,324 bars, with `AAAU` joining at listing on 2018-08-15), net return was +8.26%/yr at 10.89% volatility (Sharpe +0.575, Sortino +0.796, max drawdown -19.28%) versus +10.57%/yr (Sharpe +0.552, max drawdown -55.40%) for 1/N buy-and-hold. It passed both DSR (1.000) and StepM (`candidate`), beating 1/N on Sharpe and slashing max drawdown by 36 percentage points.
