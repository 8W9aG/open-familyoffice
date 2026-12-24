## In brief

- **Claim:** Holding `SCHD` only when 10-year Treasury yields fall captures behavioral search-for-yield demand (Hartzmark and Solomon, 2019).
- **Rule:** Weekly, hold `SCHD` at 15% target vol when its 200-day return is positive and `DGS10` is below its 63-day mean, else bills.
- **Result:** +3.07%/yr, Sharpe +0.206, DD −21.12%, DSR 0.782 over 3,612 days; rejected.

## Thesis

Hartzmark and Solomon (2019) show that investor demand for dividend payers intensifies during low or falling interest rates. Holding `SCHD` only when `DGS10` sits below its 63-day average inside a 200-day uptrend tests whether that demand channel produces tradable net alpha.

## Result

From `2012-08-14` to `2026-12-24` (3,612 trading days), `schd-falling-rates-yield-demand` returned +3.07%/yr at 7.50% volatility (Sharpe +0.206, Sortino +0.269, max drawdown −21.12%, DSR 0.782), earning a `rejected` verdict. While it posted a +1.225 Sharpe before 2016, its post-2015 out-of-sample Sharpe collapsed to +0.232 versus +0.912 for buy-and-hold across 55 trades while invested only 33.3% of days.

## Caveats

- `SCHD` rallied strongly during rising-rate value rotations, so exiting whenever 10-year yields rose missed major gains.
- High turnover (55 trades) on a non-reporting offshore fund created severe UK tax drag.
