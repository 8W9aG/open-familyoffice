# The UK's two large warehouse companies as a pair, with the mean fixed for each half year

Draw `draw-0102110425`: a revise draw for a weekly strategy in real estate. It revises [`uk-warehouse-reits-pair-reversion`](uk-warehouse-reits-pair-reversion.md), and it is the second trial of that family. This thesis was written before any test.

## In brief

- **Claim:** The price ratio of the UK's two large warehouse companies comes back within a half year to the mean that it had before the half year.
- **Rule:** Each week, buy the cheap one of `SGRO.L` and `BBOX.L` and sell the dear one short when their spread is two fixed standard deviations out, else hold bills.
- **Result:** A return of -1.9% a year against bills' +2.2% from 2015 to 2026, with a drawdown of 31%; rejected.

## The claim

When the price ratio of Segro (`SGRO.L`) and Tritax Big Box (`BBOX.L`) moves far from the mean that it had in the year before a half year starts, it comes back to that same mean within the half year, often enough to pay for the times that it doesn't. So a rule that buys the cheap company and sells the dear one short, and that keeps the mean fixed, earns more than Treasury bills after costs.

## What failed in the first trial

The first trial read its mean and its standard deviation from a moving window of 252 bars. In a long trade the window filled with the new ratio, so the mean moved to the price. The z-score went back to 0 in 13 of 14 trades, and 6 of those 13 lost money. The two longest of them lasted 21 and 20 months, and they lost 11.6% and 5.9%.

The papers don't do this. They measure the mean and the standard deviation once, over a formation year, and keep them for the six months of trading. Each position closes at the end of those six months at the latest. This trial does the same. It changes two things, and both come from the papers:

- **The mean and the standard deviation are fixed** at the start of each half year.
- **Each position closes when its half year ends,** unless the spread is also past two standard deviations by the new half year's own measure.

**This revision carries hindsight.** I chose it after I read how the first trial lost. The first write-up named the fixed mean as a second trial. The parameters stay as they were, and no other value is tried.

## The mechanism

- **One kind of building.** Rents, building yields and the cost of debt move both companies. So news about warehouses should leave their ratio nearly still.
- **Flows move one share.** A share placing, an index change or a large sale moves one price only. The holder of the pair is paid to wait for the price to come back.
- **Who loses:** the holder who must trade one of the two at once, and the holder who follows a move that has no news behind it.
- **Why the fixed mean should help.** A close at a fixed mean needs the prices to come back, so it is a gain before costs. A ratio that has moved for good costs one loss in the half year. The next half year then measures a new mean, and doesn't keep the old bet.

**The reasons for doubt.**

- **The fixed mean removes false closes, not false opens.** If the ratio moves for good, the position still loses until the half year ends. Do and Faff (2010) find that such pairs explain most of the decline in profits.
- **A fixed standard deviation goes out of date.** After a calm year, two standard deviations is a small move. The rule can then open early, and hold through a large move.
- **A trend can lose twice.** When the ratio moves one way for over a year, the rule can open the same losing side in each new half year.
- **Costs are high.** A purchase of a UK share pays 0.5% stamp duty, and a short pays a borrow fee and the dividends.
- **One pair is little evidence.** The papers hold 20 pairs or more.

## The sources

- [Do and Faff (2010)](../../docs/literature/simple-pairs-trading.md) is the main source. Its data end in June 2009, and it was published in July/August 2010. Its plain rule earned 0.24% a month after 2002, before costs. Within an industry, pairs of financials earned 0.75% a month over the full sample, before costs.
- [Gatev, Goetzmann and Rouwenhorst (2006)](../../docs/literature/pairs-trading.md) gives the rule: 12 months to form, six months to trade, an open at two standard deviations, and a close at the next crossing or at the end of the six months.

Neither source tests UK companies. `BBOX.L` listed in December 2013, so all of this test is after both papers.

## What the dependency graph says

`SGRO.L` and `BBOX.L` have no research report, and the draw suggests no edge. The rule uses no graph edge.

## The exact rule

- **Tickers:** `SGRO.L` and `BBOX.L`, both chosen in 2026. Both still trade, so there is survivorship bias.
- **Horizon:** weekly, on daily bars.
- **The spread:** let r be a company's price over the other's price. The spread is 1/r − r, which is high when the company is cheap. One company's spread is exactly the negative of the other's. It uses prices without dividends.
- **The fixed measure:** at the first bar of each half year (January and July), take the mean and the standard deviation of the spread over the last 252 bars. Keep both until the next half year.
- **The distance:** the spread less the fixed mean, over the fixed standard deviation.
- **Open:** when the distance passes 2 in this half year, buy the cheap company and sell the other short.
- **Close:** when the distance is back at 0, when the half year ends, or 126 bars after the last bar with a distance past 2.
- **Sizing:** half of the capital long and half short. A leg is traded only when it is more than half of its target away from it. With no position, the book is in bills.
- **Benchmark:** Treasury bills, because the book holds as much short as long.

The papers start a new set of pairs each month, and run six at once. This rule has one pair and one start each half year. The trading buffer of 0.5 is the first trial's.

## The result expected, and what refutes it

Expected: one to two round trips a year, a position in a third to a half of the weeks, and a Sharpe ratio over bills between −0.3 and +0.2. That is better than the first trial's −0.61, but the deflated Sharpe ratio will probably stay below 0.95. So I expect the harness to reject it.

The thesis is refuted if one of these is true:

- The net Sharpe ratio over bills is at or below 0.
- The round trips that close at the fixed mean gain less, in total and after costs, than the other round trips lose.

## The result

The harness says **rejected**. It ran on 2015-01-13 to 2026-12-31, 3,025 daily periods, as the second trial of its family. The figures are in US dollars, net of costs and before UK tax. The tax rules here don't cover short positions.

| Metric | Strategy, net | Treasury bills |
| --- | --- | --- |
| Total | -20.6% | +29.6% |
| A year | -1.9% | +2.2% |
| Volatility | 6.4% | 0.2% |
| Sharpe ratio over bills | -0.61 | none |
| Max drawdown | -31.3% | 0.0% |

Three deciding checks failed:

- **Deflated Sharpe ratio:** 0.016, against the level of 0.95, over two trials.
- **StepM:** it does not reject zero alpha at a family-wise error of 10%.
- **Excess after costs:** the monthly Sharpe ratio over bills is -0.15, with a one-sided p of 0.78.

The first trial's Sharpe ratio over bills is also -0.61, from December 2014 to December 2026. So the fixed mean made the rule no better.

### The false closes went, and the losses stayed

A scratch script added up the record's daily returns over each trade, with the cost of its close. A second script worked out the rule again from the stored prices, without the harness. It found the same 17 trades.

| How it ended | Trades | Gained, net | Lost, net | Sum of returns |
| --- | --- | --- | --- | --- |
| The spread was back at the fixed mean | 4 | 4 | 0 | +2.9% |
| The half year ended | 12 | 1 | 11 | -29.5% |
| Still open on 2026-12-31 | 1 | 0 | 1 | -7.7% |

- **A close at a fixed mean was a gain each time,** as the mechanism says. But it was a small gain, between 0.4% and 1.0% after costs. All four were between January and July 2023, after a year when the ratio had moved little.
- **The prices mostly didn't come back.** In 13 of 17 trades the spread didn't reach the fixed mean while the trade was open. Do and Faff (2010) name this as the main cause of the decline in pairs trading. They give a share of 39% for 1989 to 2002, and here it is 76%.
- **The rule took the same losing side again and again.** From January 2017 to July 2020 it sold Segro short in six trades in a row, and each one lost. They lost 21.3% in sum. Segro's price went from 3.2 times Tritax's to 6.3 times. Each new half year measured a new mean, and the ratio left that mean in the same direction.
- **The last trade lost 7.7%.** It sold Segro short on 30 June 2026, after Segro's rise of 17% on 24 June. Without this trade the result is still a loss: the total before it is -14.0%.
- **Costs are a large part, but not all of it.** They sum to 20.4% of the starting capital. Without them the book would have about kept its capital, while bills earned 29.6%.

### Whether the thesis held

**The thesis is refuted,** by both of its conditions:

- **The Sharpe ratio over bills** is below 0.
- **The trades that closed at the fixed mean** gained 2.9% in sum, and the others lost 37.2%.

I expected one to two round trips a year, and there were 1.4. I expected a position in a third to a half of the weeks, and it was 52% of the days. I expected a Sharpe ratio between -0.3 and +0.2, and it was worse.

All of the test is after the source's data end in June 2009. The harness's check after the source fails, with a mean excess over bills of -0.015% a day.

### What it means for the family

The first trial blamed the moving mean for its losses. That was the wrong cause. The moving mean only hid that the ratio had moved for good. These two companies are not close substitutes: the ratio followed a trend for three and a half years. A third trial on the same pair, with another window or threshold, would fit the rule to these 12 years. I don't suggest one. A fair test needs many pairs, with the companies that were bought or closed.

## What it had to do without

- **More pairs.** One pair can't show whether the rule works in general. The papers hold 20 or more.
- **Cohorts that start each month.** The rule has one start each half year, so its result depends on January and July as the dates.
- **Dividends in the spread.** The grammar's `ticker` reads prices only. The harness does pay and charge the dividends.
- **The true borrow fee.** The short leg pays a default of 0.20% a year.
- **The news.** The rule can't tell a move by one seller from a move with news behind it.

I opened no literature issue, because both sources are already in `docs/literature/`.
