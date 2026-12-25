## In brief

- **Claim:** Owning `SHEL` when retail gasoline outpaces WTI crude captures expanding refining margins (Driesprong, Jacobsen, and Maat, 2008).
- **Rule:** Weekly, hold `SHEL` at 20% target vol when 13-week `GASREGW` return exceeds 63-day `DCOILWTICO` return and 126-day `SHEL` is positive; else bills.
- **Result:** −0.19%/yr, Sharpe −0.227, DD −47.43%, DSR 0.086 over 9,084 days; rejected.

## Thesis

Shell's Chemicals and Products division earns outsized cash flow when refined fuel prices outrun crude feedstock costs. Comparing weekly US retail gasoline (`GASREGW`) against WTI spot crude (`DCOILWTICO`) tests whether a simple refining-crack proxy times `SHEL` profitably.

## Result

From `1990-11-27` to `2026-12-23` (9,084 trading days), `shel-oil-crack-refining-proxy` returned −0.19%/yr at 10.37% volatility (Sharpe −0.227, max drawdown −47.43%, DSR 0.086), earning a `rejected` verdict. Invested 29.4% of days, it lagged buy-and-hold `SHEL` (+8.61%/yr, Sharpe +0.355, max drawdown −67.76%) across both pre-2003 and post-2003 windows.

## Caveats

- Retail pump prices (`GASREGW`) lag wholesale crude collapses, so the ratio often rises during early oil bear markets when Shell's upstream earnings fall.
- Exposure-null testing (`p = 0.999`) confirms no timing alpha.
