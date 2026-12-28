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

## The data

- **Companies:** 1,439 companies whose trust was 80% or more of their assets in at least one or two quarters, from the SEC's filings of 2010 to 2026. Dead companies are in the list.
- **Trust value of a share:** the trust divided by the public shares, from each 10-Q and 10-K. Before December 2021, SPACs counted only a part of the public shares as redeemable. So the lowest valid figure is used there. 1,198 companies have a value.
- **Prices:** daily closes and volumes from Alpha Vantage. A price history counts only when it covers the company's own filing dates, with a median price of USD 9 to 13.5. That stops a reused symbol from giving another company's prices.

## The rule S1, fixed before any return is computed

- **Trust value on a day:** the value in the latest filing, from the day after it was filed. It grows from the end of the period at 80% of the bill rate, because tax and expenses take a part. The first value of a company is at most USD 10.35. A later value is at most 4% above the one before. A value more than 200 days after its filing isn't used.
- **Time left:** 24 months from the first trading day, and never less than 6 months. The real deadline is in the text of each filing, and this rule doesn't read it.
- **Yield over bills:** the yearly gain from the price to the trust value over the time left, less 20% of the bill rate.
- **Buy:** at the last close of each week, rank the shares with a yield over bills of 2% or more and a price at most 6% below the trust value. Hold up to 40, with USD 2,500 in each, on USD 100,000. A larger discount is taken for a data error.
- **Sell** when the first of these is true, checked daily:
  - The price is at or above the trust value.
  - 10 trading days have passed since the merger proxy (DEFM14A) or the merger prospectus (424B3, 180 days or more after the first trading day).
  - An 8-K reports a completed merger (item 2.01).
  - The price is more than 10% below the trust value.
  - The trust value is out of date.
- **Fill:** the close of the next day with volume. A purchase needs a price within the same limits on that day.
- **Volume cap:** an order is at most 5% of the mean volume of the past 20 days. The rest waits for the next week for a purchase, and for the next day for a sale.
- **Costs:** USD 0.02 a share for the spread, on each side, and the broker's fee of USD 0.005 a share with a minimum of USD 1.
- **No redemption:** the rule always sells in the market. A real holder can also redeem at the trust value, so this is the careful choice.
- **End of a price history:** the last close is the final price, with the cost of a sale.
- **Cash:** money not in shares earns the bill rate. The return is over bills.
- **Pass:** all three of these, with costs: a monthly Sharpe ratio of +0.4 or more from 2018, a return above 0 by two standard errors from 2018, and a return above 0 from 2023, after the boom.
- **P19, the headline:** P18 with S1 at 0.75% for each source, if S1 passes. S1 counts in the capital like every other source, and may be used from 2018.

## Limits known before the test

- **The spread is a guess.** No free source has the old quotes.
- **One boom:** about half of the companies listed in 2020 and 2021. So most of the result comes from 2021 to 2023.
- **Missing companies:** a company with no trust value or no matched price isn't in the test. The result gives the count.

## Result: fails

These are monthly results over bills, with costs unless the column says otherwise.

| Period | Sharpe ratio | t | Return a year | Before costs |
| --- | --- | --- | --- | --- |
| **From 2018** | **+0.58** | **1.7** | **0.69%** | +0.91 |
| 2018 to 2020 | +0.93 | 1.6 | 1.22% | +1.04 |
| 2021 and 2022 | +0.04 | 0.1 | 0.04% | +0.45 |
| **From 2023** | **+0.52** | **1.0** | **0.62%** | +1.01 |
| 2011 to 2017 | -0.54 | -1.4 | -0.08% | -0.38 |

- **One of the three conditions fails.** The ratio from 2018 is above +0.4, and the return from 2023 is above 0. But the return from 2018 is 1.7 standard errors above 0, and the pass needs 2.
- **The return is small.** It is 0.69% a year on the full capital. The largest drawdown is 2.2%.
- **The best years for the idea gave nothing.** In 2022, 162 shares a week met the rule, and it was almost fully invested. The return was 0.02%. Bill rates rose fast, and the discounts grew with them.
- **Costs take about 40% of the gain from 2018.** The spread in the costs is a guess.
- **One share gives a large part.** GNOG gave 1.7 points in 2020, when its price rose on a merger. That isn't the discount closing.
- **Missing companies:** 969 of the 1,198 companies with a trust value were priced.

**The data was repaired once.** The first run gave a return of 813% in 2025, which was an error in the data. PMVC wound up, but its symbol traded on and had reverse splits. Also, 141 histories were of units, which hold a warrant too. The second run ends each history 210 days after the company's last trust filing. It uses the share for 96 of the 141, and drops the other 45. No part of the rule changed. The table shows the second run.

P19 is not built. P18 at 0.75% stands at +1.77.
