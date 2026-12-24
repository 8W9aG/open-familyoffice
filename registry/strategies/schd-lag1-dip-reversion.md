## In brief

- **Claim:** Buying sharp 5-day dips in `SCHD` during uptrends harvests its negative lag-1 autocorrelation (Hartzmark and Solomon, 2013).
- **Rule:** Daily, hold `SCHD` at 15% target vol when its 200-day return is positive and its 5-day return is below −2%, else bills.
- **Result:** +1.64%/yr, Sharpe −0.019, DD −7.48%, DSR 0.471 over 3,615 days; rejected.

## Thesis

`SCHD` displays statistically significant negative lag-1 daily autocorrelation (−0.098, −6.1 SE), consistent with temporary ETF flow and ex-dividend pressure. Buying 5-day pullbacks exceeding 2% inside a positive 200-day trend tests whether short-horizon mean reversion survives spreads and taxes.

## Result

From `2012-08-09` to `2026-12-24` (3,615 trading days), `schd-lag1-dip-reversion` returned +1.64%/yr at 4.41% volatility (Sharpe −0.019, Sortino −0.027, max drawdown −7.48%, DSR 0.471), earning a `rejected` verdict. Invested only 5.6% of days across 86 trades, the rule failed to beat Treasury bills after spreads, dividend withholding, and UK offshore income tax.

## Caveats

- High-frequency dip buying on a non-reporting US ETF converts small gross rebounds into taxed offshore income.
- Negative lag-1 autocorrelation at the daily close does not guarantee a tradable 5-day mean-reversion edge after costs.
