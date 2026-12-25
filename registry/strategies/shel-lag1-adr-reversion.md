## In brief

- **Claim:** Buying `SHEL` after 5-day pullbacks inside a 200-day uptrend harvests cross-border ADR liquidity reversals (Lehmann, 1990; Gagnon and Karolyi, 2010).
- **Rule:** Daily, hold `SHEL` at 20% target vol when 5-day `SHEL` return is negative and 200-day `SHEL` return is positive; else bills.
- **Result:** −0.75%/yr, Sharpe −0.337, DD −85.27%, DSR 0.014 over 10,579 days; rejected.

## Thesis

Over the clean 1995–2026 record, `SHEL` exhibits negative lag-1 daily autocorrelation (−0.043). Buying 5-day dips inside a 200-day uptrend tests whether short-horizon ADR mean reversion survives daily turnover, spreads, and UK tax.

## Result

From `1984-12-27` to `2026-12-23` (10,579 trading days), `shel-lag1-adr-reversion` returned −0.75%/yr at 10.48% volatility (Sharpe −0.337, max drawdown −85.27%, DSR 0.014), earning a `rejected` verdict. Although it posted a phantom +2.362 Sharpe in 1985–1986 from Yahoo Finance's pre-1994 monthly-reset artifacts, post-1986 out-of-sample Sharpe collapsed to −0.140 as 11.3% daily turnover compounded costs and tax drag.

## Caveats

- Daily switching on a single stock generates severe spread and tax drag that overwhelms small lag-1 liquidity reversals.
- The 1985–1986 +2.362 Sharpe illustrates how dirty pre-1994 vendor data can fabricate short-term reversal alpha.
