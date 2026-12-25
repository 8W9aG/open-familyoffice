## In brief

- **Claim:** Combining a 200-day trend gate with a VIX cap avoids `IBB`'s negative-return, high-volatility stress regimes (Moreira and Muir, 2017).
- **Rule:** Weekly, hold `IBB` at 15% target vol when its 200-day return is positive and `VIXCLS` is below 25, else bills.
- **Result:** +2.69%/yr, Sharpe +0.131, DD −33.23%, DSR 0.745 over 6,300 days; rejected.

## Thesis

`IBB` exhibits strong volatility clustering (absolute-return autocorrelation 0.193 at lag 1) and negative average daily returns during elevated VIX conditions. Exiting to Treasury bills whenever `VIXCLS` exceeds 25 or trailing 200-day return turns negative tests whether volatility-managed timing improves risk-adjusted returns.

## Result

From `2001-12-11` to `2026-12-24` (6,300 trading days), `ibb-vix-vol-managed-trend` returned +2.69%/yr at 11.99% volatility (Sharpe +0.131, Sortino +0.182, max drawdown −33.23%, DSR 0.745), receiving a `rejected` verdict. Across 69 trades (60.1% time in market), it reduced maximum drawdown versus buy-and-hold `IBB` (−33.23% vs. −57.07%) but sacrificed 5.7 percentage points of annual return (+2.69% vs. +8.38%) and fell far short on Sharpe (+0.131 vs. +0.387). Post-2015 out-of-sample Sharpe dropped to +0.089 vs. +0.413.

## Caveats

- Exiting when `VIXCLS` crosses 25 forced the rule into cash during sharp post-selloff biotech rebounds, when forward returns were strongest.
- High turnover (69 trades) on a UK non-reporting offshore fund amplified whipsaw and tax drag.
