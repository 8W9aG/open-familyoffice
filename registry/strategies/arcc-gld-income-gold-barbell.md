# ARCC and GLD private-credit gold barbell

## In brief

- **Claim:** Pairing `ARCC` with orthogonal gold (`GLD`, `-0.002` correlation) preserves high income while cutting crisis drawdowns in half.
- **Rule:** Monthly, hold each of `ARCC` and `GLD` with positive 200-day return, inverse-volatility weighted to 12% volatility, else T-bills.
- **Result:** Net +7.40%/yr, Sharpe +0.55, max drawdown -27.7%; candidate.

## Thesis

Grounded in Erel, Flanagan, and Weisbach (2024) and [ARCC.md](../../docs/tickers/ARCC.md) (`data_through: 2026-12-28`). Over 22 years of daily data, `ARCC` exhibits `-0.002` correlation (`β = 0.00`) with `GLD`. Combining floating-rate private-credit carry with gold under a 200-day trend filter tests whether true cross-asset orthogonality outperforms credit-only timing.

## Result

Over 2005-08-02 to 2026-12-28 (5,385 bars), net return was +7.40%/yr at 11.42% volatility (Sharpe +0.545, Sortino +0.760, max drawdown -27.67%) versus +10.69%/yr (Sharpe +0.567, max drawdown -49.60%) for 1/N buy-and-hold. It posted the highest net Sharpe and Sortino of all ten `arcc-*` strategies, passed the deflated Sharpe ratio gate (`candidate`), and cut max drawdown nearly in half versus 1/N, though it did not pass StepM.
