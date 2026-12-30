# Company accounts and dividend changes on a wide set of US stocks (2026-12-31)

On `main`, the rules on company accounts hold only the S&P 100. Published effects of this kind are larger in small companies. This page tests them on all US stocks that trade enough, with the stocks that later left the market. Both rules are fixed before a return is computed for them.

## The rule FA1: five figures from the annual report

- **Accounts:** each 10-K in the SEC's bulk file of company facts, from its filing date. Later corrections aren't used. A report counts from the session after its filing, and for 15 months.
- **Stocks:** a price of USD 3 or more, a median dollar volume over 60 days of USD 1 million or more, and 60 sessions of history. A company with several shares has only its most traded one.
- **Five figures,** each a rank from 0 to 1 among the stocks of the month:
  1. **Gross profit over assets.** High is good.
  2. **Net income less operating cash flow, over assets.** Low is good.
  3. **Growth of assets over the year.** Low is good.
  4. **Growth of the diluted shares over the year,** with both years from the same report, so a split doesn't count. Low is good.
  5. **Operating cash flow over market value.** High is good. The market value is the cover page's share count times the price at the filing, moved by the return since then.
- **Score:** the plain mean of the five ranks. A missing figure gets 0.5, and a stock needs three figures.
- **Hold:** the 50 highest long and the 50 lowest short, with 1% of the capital in each. The rule trades at the close of the first session of each month. A stock stays until it leaves the best 150 on its side.
- **Hedge:** `IWM` and `SPY` for each stock, from a regression on the past 252 sessions, as in `filing-events.md`.
- **Costs:** the fitted half spread and 5 basis points a trade. A short pays 3% a year to borrow the stock.
- **A stock whose prices end** under USD 2, or after a fall of 30% in 60 sessions, loses 30% more.

## The rule DV1: dividends that start and stop

- **Start:** the first cash dividend of a stock after 500 sessions of prices with none. Buy at the close of the session after the ex-dividend day.
- **Stop:** a stock paid at least four dividends in a row, 50 to 75 sessions apart, and then none for 85 sessions. Sell it short at the next close.
- **Hold:** 250 sessions, with 2% of the capital in each, or an equal share of 100% on a side with more than 50.
- **Stocks, hedge and costs:** as for FA1. A stop has no announcement date in our data, so the rule is late by some weeks.

## A pass, for each rule

All of these, after costs, on monthly returns:

- a Sharpe ratio of +0.5 or more from 2018.
- a t-statistic of 2 or more over all years.
- a ratio above 0 before 2018, and above 0 from 2023.

A rule that passes is tested again with each stock's own borrow fee. FA1's years start in 2011, because small companies tag their accounts only from then. The long and the short side are also reported alone, but neither can pass on its own.

## Limits known before the test

- **All of these effects are published,** and several have been weaker since.
- **The fee of 3% is a guess.** The worst companies often cost more to borrow.
- **Banks and insurers have no gross profit,** so they have three or four figures.
