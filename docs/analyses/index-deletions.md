# Do stocks dropped from an S&P index recover? (2026-12-29)

When a stock leaves an index, each fund that tracks the index must sell it, whatever the price. If that pushes the price too low, a buyer is paid to take the other side. Published work reports such a recovery after deletions from large US indexes. The registry's only near rule, `sp100-post-inclusion-fade`, is on additions to the S&P 100, and it never traded. This page was committed before any return after a deletion was computed.

## The rule D1, fixed before the test

- **Events:** the removals from the S&P 500, S&P MidCap 400 and S&P SmallCap 600 in the tables of changes on Wikipedia, with an effective date from 2010.
- **Left out:** a stock that joins another of the three indexes with larger companies within 10 days, because it moved up. A stock whose listed reason is an acquisition, a merger or a sale, because its price follows the deal. A stock with no price, or under USD 1, on the day of the purchase.
- **Moves down stay in,** from the 500 to the 400 or 600, and from the 400 to the 600. The table shows them apart.
- **Buy:** at the close of the first session after the effective date. **Sell:** at the close 252 sessions later, or at the last price if the stock stops trading.
- **Size:** each stock gets 2.5% of the sleeve. If the total is above 100%, all are scaled down. There are no other trades.
- **Hedge:** a short of IWM with the same total value, set again each month and when the total changes by more than 5 points.
- **Costs:** 15 basis points a side for each stock with a minimum of USD 1 on a sleeve of USD 100,000, 2 for IWM, and 0.5% a year to borrow IWM.
- **Pass, all needed:** from 2018, a monthly Sharpe ratio of +0.4 or more and a return above 0 by two standard errors, and a return above 0 from 2023. If it passes, real spreads replace the 15 basis points, and it must pass again.
- **Portfolio:** P18 at 0.75% with D1, if it passes twice. The figure to beat is +1.77.

## Limits known before the test

- Editors keep Wikipedia's tables, so a change can be missing or have a wrong date. The counts by year are reported.
- The purchase is after the forced sales, so a recovery on the day itself is missed.
- A few stocks can carry the result. The result without the best five events is reported.
