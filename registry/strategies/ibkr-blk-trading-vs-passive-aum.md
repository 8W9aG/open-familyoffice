## In brief

- **Claim:** Switching monthly between active-turnover broker `IBKR` and passive asset manager `BLK` captures shifts between trading-velocity regimes and passive AUM compounding (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `IBKR` or `BLK` by 126-day return when its 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** +9.78%/yr, Sharpe +0.493, DD -46.57%, DSR 0.994 over 6,639 days; candidate.

## Thesis

`IBKR` monetizes active trading turnover, margin lending, and hard-to-borrow stock loans, whereas `BLK` compounds asset-based fees across passive ETFs. Monthly dual momentum tests whether switching between active-velocity and passive-scale financials improves risk-adjusted returns over holding both.

## Result

From `2000-08-02` to `2026-12-24` (6,639 trading days), `ibkr-blk-trading-vs-passive-aum` returned +9.78%/yr at 19.61% volatility (Sharpe +0.493, Sortino +0.718, max drawdown −46.57%, DSR 0.994), earning a `candidate` verdict. Across 15 trades (83.0% time in market), it trimmed `1/N`'s −60.07% drawdown by 13.5 percentage points, but trailed `1/N` Sharpe (+0.493 vs +0.645; post-2013 OOS +0.508 vs +0.838).

## Caveats

- Pre-2007 returns reflect `BLK` alone before `IBKR`'s IPO.
- Fails StepM, `excess after costs and tax`, and exposure null (`p = 0.952`).
