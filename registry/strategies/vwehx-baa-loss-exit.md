# Leave high yield when wider spreads coincide with a fund loss

Draw `draw-0101024009` revises `vwehx-baa-wide-widening-exit` in the `hyg-credit-spread-value` family.

## Claim and mechanism

The previous exit reduced drawdown but lost income relative to holding the fund. Its advantage depended heavily on 2008. Replace the five-year spread threshold with a test of whether fund losses have already consumed the quarter's income. Mild widening can leave holders ahead. Once income fails to cover losses, redemptions can force funds to sell illiquid bonds over subsequent months. Leaving early avoids some of the discounts later sellers accept. A quick rebound would punish that exit.

## Rule and prediction

At each quarter start hold three-month bills if Moody's Baa yield minus the ten-year Treasury yield (FRED BAA10Y) exceeds its level 63 observations ago and Vanguard High-Yield Corporate Fund (VWEHX) has fallen over 63 trading days with dividends reinvested. Otherwise hold VWEHX, including on ties. Use only available observations.

I expect a higher net Sharpe and smaller maximum drawdown than holding VWEHX, with positive mean excess after 2008. Failure on any measure refutes the claim.

## Evidence

[Greenwood and Hanson](https://www.hbs.edu/ris/Publication%20Files/Issuer%20Quality%20and%20Corporate%20Bond%20Returns_a1e1c28c-be1a-4f56-af50-b00af57508ba.pdf) link weaker issuer quality to lower future credit returns. Their annual US samples end in 2008 and the paper appeared online on 2013-04-14. They study issuance. The quarterly loss test is our own hypothesis.

The VWEHX page has no companion report in docs/tickers. The parent records positive two-day leads from SPY and IVV and a negative three-month lead from CPIAUCSL in the 2020-01-01 graph. It found no usable BAA10Y lead. This trial uses no graph edge.
