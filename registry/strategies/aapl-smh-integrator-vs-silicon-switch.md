# AAPL versus SMH hardware integrator and semiconductor supply-chain switch

## In brief

- **Claim:** Rotating monthly between `AAPL` and `SMH` captures cyclical handoffs between consumer hardware integration and upstream semiconductor suppliers.
- **Rule:** Monthly, hold the stronger of `AAPL` or `SMH` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** Net Sharpe +0.63 vs +0.49 for 1/N (1981–2026), +12.09%/yr, max drawdown −29.75% vs −84.82%, OOS Sharpe +1.006 vs +1.009, DSR 1.000, StepM passed; candidate.

## The claim and mechanism

Apple is a major customer of semiconductor and memory makers, creating economic links along the supply chain (Cohen and Frazzini, 2008). When memory or AI-silicon pricing surges—as management flagged on the 2026-11-02 earnings call—upstream chipmakers in `SMH` can lead while Apple's hardware gross margins face pressure.

## Results (1981-10-02 to 2026-12-24, 11,399 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +12.09% | +16.68% |
| Annualized volatility | 14.03% | — |
| Net Sharpe | +0.626 | +0.486 |
| Net Sortino | +0.906 | — |
| Max drawdown | −29.75% | −84.82% |
| Trades / Time in market | 26 / 69.7% | — |
| DSR / StepM | 1.0000 / Passed | — |
| Post-2004 OOS Sharpe | +1.006 | +1.009 |

## Caveats

- **Drawdown compression:** Cutting max drawdown by 55.1 percentage points (the largest drawdown reduction of all ten strategies) while matching 1/N's post-2004 OOS Sharpe (+1.006 vs +1.009) makes this an effective risk-control wrapper, though it fails the strict excess-return test.
- **Listing date:** `SMH` listed in May 2000, so pre-2000 bars trade `AAPL` versus bills.
