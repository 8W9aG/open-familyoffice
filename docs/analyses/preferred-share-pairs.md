# Do the preferred shares of one company return to each other? (2026-12-28)

A company can list many preferred shares. They have the same credit risk, so their returns should be close. Small investors hold most of them, and they trade little. So one can move away from the others for no reason and come back. This is the idea of the closed-end fund rule, in another market.

This page fixes the rule before any price is read.

## The data

- **Shares:** the 854 preferred shares in Alpha Vantage's lists of every March and September since 2010, including those that were called or left the market. The lists hold about 70 to 100 until March 2014, and about 400 after.
- **Prices:** daily closes, adjusted for dividends, and volumes.
- **A check before any return:** a preferred share pays about 1.5% each quarter. A missing payment would look like a fall in price. So a share counts only if its record shows 3 or more payments in each full year, on average.

## The rule R1P

- **Group:** the shares of one issuer, when two or more of them have 90 days of history and a price of USD 15 to 30.
- **Gap:** the logarithm of a share's total-return index, less the mean of its group's others. The signal is the gap less its own mean over the past 60 days.
- **Open:** at a close, buy a share with a signal of -1.5% or less, and short a share with a signal of +1.5% or more. A signal over 10% in size is taken for bad data or a corporate event. The strongest come first, up to 20 long and 20 short, with USD 2,500 in each, on USD 100,000.
- **Close:** when the signal crosses 0, after 60 trading days, or when the share or its group ends.
- **Hedge:** if the two sides differ in size, the fund `PFF` covers the difference, once a day when it is over USD 2,500.
- **Fill:** the next day's close, on a day with volume. An order is at most 5% of the mean volume of the past 20 days.
- **Costs:** 10 basis points a side for the spread (1 for `PFF`), USD 0.005 a share with a minimum of USD 1, and 3% a year to borrow.
- **Test years:** from 2015, when the list is wide. No setting is learned from the data.
- **Pass:** all three of these, with costs: a monthly Sharpe ratio of +0.4 or more from 2018, a return above 0 by two standard errors from 2018, and a return above 0 from 2023.
- **If it passes:** P19 is P18 with R1P, at 0.75% for each source.

## Limits known before the test

- **The last price can be a bid or an offer.** A part of each gap is then not real. The next day's fill removes most of that, not all of it.
- **Borrowing:** a small preferred share is often not there to borrow. The result of the long side with the `PFF` hedge alone is shown too, but it doesn't decide the pass.
- The spread is a guess.
