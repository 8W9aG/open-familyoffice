# Do SPAC shares below their trust value add a source? (2026-12-28)

A blank-cheque company (SPAC) holds its cash in a trust until it merges. A holder can redeem a share for its part of the trust. So a share that costs less than that part has a return that depends little on the market.

This page fixes the portfolio's risk first. The rule for the shares follows in its own commit, before any return of the rule is computed.

## The risk of each source, fixed before the test

Each source of the portfolio had a target volatility of 1% a year. From here it is **0.75%**. The maintainer agreed to this on 2026-12-28. The reason is capital, not the ratio.

| Target for each source | Monthly Sharpe ratio from 2018 | Return over bills, a year | Mean capital used |
| --- | --- | --- | --- |
| 1% | +1.76 | 6.3% | 98% |
| 0.75% | +1.77 | 5.0% | 74% |
| 0.5% | +1.75 | 3.4% | 49% |

At 1%, the sources ask for more than the full capital on 55% of the days. At 0.75%, they do so on 3% of the days. The table leaves out one cost: a smaller position pays more of the broker's minimum fee. That matters most for the closed-end funds.

So the figure to beat is P18 at 0.75%, which has +1.77.
