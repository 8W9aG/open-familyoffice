# Leave high yield when wider spreads coincide with a fund loss

Draw `draw-0101024009` revises `vwehx-baa-wide-widening-exit` in the `hyg-credit-spread-value` family.

## In brief

- **Claim:** Waiting for a fund loss before exiting on wider spreads should preserve income and limit drawdowns.
- **Rule:** Each quarter hold VWEHX unless spreads rose and the fund lost money over 63 observations, then hold bills.
- **Result:** Sharpe +0.41 against VWEHX's +0.35 from 1986 to 2026, with a drawdown of 20% against 31%; rejected.

## Claim and mechanism

The previous exit reduced drawdown but lost income relative to holding the fund. Its advantage depended heavily on 2008. Replace the five-year spread threshold with a test of whether fund losses have already consumed the quarter's income. Mild widening can leave holders ahead. Once income fails to cover losses, redemptions can force funds to sell illiquid bonds over subsequent months. Leaving early avoids some of the discounts later sellers accept. A quick rebound would punish that exit.

## Rule and prediction

At each quarter start hold three-month bills if Moody's Baa yield minus the ten-year Treasury yield (FRED BAA10Y) exceeds its level 63 observations ago and Vanguard High-Yield Corporate Fund (VWEHX) has fallen over 63 trading days with dividends reinvested. Otherwise hold VWEHX, including on ties. Use only available observations.

I expect a higher net Sharpe and smaller maximum drawdown than holding VWEHX, with positive mean excess after 2008. Failure on any measure refutes the claim.

## Evidence

[Greenwood and Hanson](https://www.hbs.edu/ris/Publication%20Files/Issuer%20Quality%20and%20Corporate%20Bond%20Returns_a1e1c28c-be1a-4f56-af50-b00af57508ba.pdf) link weaker issuer quality to lower future credit returns. Their annual US samples end in 2008 and the paper appeared online on 2013-04-14. They study issuance. The quarterly loss test is our own hypothesis.

The VWEHX page has no companion report in docs/tickers. The parent records positive two-day leads from SPY and IVV and a negative three-month lead from CPIAUCSL in the 2020-01-01 graph. It found no usable BAA10Y lead. This trial uses no graph edge.

## Test and result

The family run covered 10,202 daily periods for this trial from 1986-07-02 through 2026-12-30. The strategy earned 5.13% a year net against 5.30% for VWEHX. Maximum drawdown fell to 19.73% from 31.37%. The verdict was **rejected**. The deflated Sharpe score was 0.860 across six trials, below 0.95. StepM could not distinguish alpha from zero at 10%, and the monthly Sharpe difference was negative.

After the source sample ended in 2008, the strategy lost 0.50 basis points per day relative to the fund on average. Sharpe fell behind too, 0.92 against 0.93. The post-2008 loss refutes the thesis even though the full sample shows better risk-adjusted returns.

Baa measures investment-grade debt. The spec requests a longer high-yield spread history to measure stress closer to the holdings. Quarterly decisions can also miss a fall and recovery between trades.

## Literature

Issue #1142 already covers Greenwood and Hanson. No new issue was needed.
