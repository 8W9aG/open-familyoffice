# Company accounts and dividend changes on a wide set of US stocks (2026-12-31)

On `main`, the rules on company accounts hold only the S&P 100. Published effects of this kind are larger in small companies. This page tests them on all US stocks that trade enough, with the stocks that later left the market. Both rules are fixed before a return is computed for them.

## The rule FA1: five figures from the annual report

- **Accounts:** each 10-K in the SEC's bulk file of company facts, from its filing date. Later corrections aren't used. A report counts from the session after its filing. It lasts for 15 months.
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

## Result: both rules fail (2026-12-31)

FA1 has 1,593 stocks a month in 2013 and 2,543 in 2025. It trades from February 2011. DV1 has 872 starts and 727 stops from 2009.

| Rule | All years | t | Before 2018 | From 2018 | From July 2021 | From 2023 | Before costs, from 2018 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **FA1, company accounts** | **-0.08** | **-0.3** | **-0.33** | **+0.02** | +0.29 | **-0.24** | +0.24 |
| Long side alone | -0.02 | -0.1 | -0.19 | +0.06 | +0.04 | -0.57 | +0.11 |
| Short side alone | -0.10 | -0.4 | -0.30 | -0.02 | +0.38 | +0.06 | +0.25 |
| **DV1, dividends that start and stop** | **-0.40** | **-1.7** | **-0.43** | **-0.37** | +0.12 | **-0.10** | -0.00 |

- **FA1 has almost nothing before costs.** Its ratio was +0.19 over all years. It lost 24% in 2020 and 25% in 2025, and gained 25% in 2021.
- **DV1 has the wrong sign on one side.** A stock that stops its dividend gained 4.6% over the hedge in the next 250 sessions, with a standard error of 1.7%. By the time the rule sees the missed payment, the bad news is in the price.
- **The reverse isn't a new rule.** To buy the stocks that stop paying is an idea from this result, so these years can't prove it.
- **The figures are the second run.** In the first run, a missing hedge size made the costs of some days blank. It gave +0.21 and -0.13 from 2018. The rules didn't change, and they failed in both runs.
