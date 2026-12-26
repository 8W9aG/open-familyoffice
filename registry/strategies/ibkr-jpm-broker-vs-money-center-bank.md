## In brief

- **Claim:** Switching monthly between zero-branch broker `IBKR` and money-center bank `JPM` separates rate-driven brokerage upside from commercial credit cycles (Drechsler, Savov and Schnabl, 2017).
- **Rule:** Monthly, hold the stronger of `IBKR` or `JPM` by 126-day return when its 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** +7.91%/yr, Sharpe +0.305, DD -59.48%, DSR 0.981 over 11,588 days; candidate.

## Thesis

Both `IBKR` and `JPM` profit from the deposits channel when short-term rates rise, but `IBKR` holds short-duration Treasuries and collateralized margin loans while `JPM` carries commercial and consumer credit risk. Monthly dual momentum tests whether switching improves risk-adjusted return over holding both.

## Result

From `1981-01-05` to `2026-12-24` (11,588 trading days), `ibkr-jpm-broker-vs-money-center-bank` returned +7.91%/yr at 17.36% volatility (Sharpe +0.305, Sortino +0.434, max drawdown −59.48%, DSR 0.981), earning a `candidate` verdict. Across 38 trades (66.4% time in market), it reduced `1/N`'s −74.92% drawdown by 15.4 percentage points, but trailed `1/N` Sharpe (+0.305 vs +0.422; post-2013 OOS +0.651 vs +0.906).

## Caveats

- Over half the backtest (1981–2007) predates `IBKR`'s IPO and reflects `JPM` trend timing alone.
- Fails StepM, `excess after costs and tax`, and exposure null (`p = 0.865`).
