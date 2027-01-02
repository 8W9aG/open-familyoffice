# The UK's two large warehouse companies, bought and sold short against each other

Draw `draw-1229145737`: an explore draw for a weekly strategy in real estate. This thesis was written before any test.

## In brief

- **Claim:** The price ratio of the UK's two large warehouse companies comes back to its mean of the last year.
- **Rule:** Each week, buy the cheap one of `SGRO.L` and `BBOX.L` and sell the dear one short when their spread is two standard deviations out, else hold bills.
- **Result:** A return of -2.4% a year against bills' +2.2% from 2014 to 2026, with a drawdown of 36%; rejected.

## The claim

Segro (`SGRO.L`) and Tritax Big Box (`BBOX.L`) are the two large listed owners of UK warehouses. When their price ratio moves far from its mean of the last year, it comes back. So a rule that buys the cheap one, and sells short the dear one for the same amount, earns more than Treasury bills after costs.

## The mechanism

- **One kind of building.** Both companies let warehouses to retailers and delivery firms. Rents, building yields and the cost of debt move both. So news about warehouses should move both prices, and leave their ratio nearly still.
- **Flows move one share.** A share placing, an index change or a large sale by one holder moves one price only. The seller pays for a fast trade. The holder of the pair earns that payment by waiting.
- **Who loses:** the holder who must trade one of the two at once, and the holder who follows a move that has no news behind it.

**The reasons for doubt.**

- **The two are not the same company.** Segro also owns warehouses in Europe and near cities, and data centres. Tritax lets very large UK buildings on long leases. News about one of these can move the ratio for good.
- **Pairs that never come back are the main loss.** Do and Faff (2010) find that this explains most of the decline in the profits of pairs trading.
- **Warehouses boomed and then fell in these years.** A year's mean is a weak guide when both companies are valued anew.
- **Costs are high.** A purchase of a UK share pays 0.5% stamp duty, and a short pays a borrow fee and the dividends.
- **One pair is little evidence.** The papers hold 20 pairs or more at a time. Here one bad divergence can decide the result.
- **Near rules failed here.** `ko-pep-cola-pairs-reversion` and `xom-cvx-pairs-reversion` were rejected. They held one share only, with no short leg and no threshold in standard deviations, so they kept the market's risk.

## The sources

- [Do and Faff (2010)](../../docs/literature/simple-pairs-trading.md) is the main source. Matching pairs within an industry improved the profit, and pairs of financials earned 0.75% a month before costs. Our page on the paper doesn't say whether its financials include property companies. Its data end in June 2009, and it was published in July/August 2010. After 2002, its plain rule earned 0.24% a month before costs.
- [Gatev, Goetzmann and Rouwenhorst (2006)](../../docs/literature/pairs-trading.md) gives the rule: one year to set the mean, a threshold of two standard deviations, a close when the prices meet, and six months at most.

Neither source tests UK companies. `BBOX.L` listed in December 2013, so all of this test is after both papers.

**A result seen before.** The write-up of [`uk-reits-strongest-squeeze-exit-vol-target`](uk-reits-strongest-squeeze-exit-vol-target.md) found that the stronger of Land Securities and British Land did worse in the next quarter. That is a pattern of reversal found after a test. I had read it before I chose this rule. So I don't test it on those two companies, where it would carry hindsight. `BBOX.L` is in no other strategy.

## What the dependency graph says

`SGRO.L` and `BBOX.L` have no research report, and the draw suggests no edge. The rule uses no graph edge.

## The exact rule

- **Tickers:** `SGRO.L` and `BBOX.L`, both chosen in 2026. Both still trade, so there is survivorship bias.
- **Horizon:** weekly, on daily bars.
- **The spread:** let r be a company's price over the other's price. The spread is 1/r − r, which is high when the company is cheap. One company's spread is exactly the negative of the other's, so the two legs open and close together. It uses prices without dividends.
- **The signal:** the spread's z-score over the last 252 bars.
- **Open:** buy the company whose z-score is above 2, and sell the other short.
- **Close:** when the z-score is back at 0, or 126 bars after the last bar with a z-score past 2.
- **Sizing:** half of the capital long and half short. A leg is traded only when it is more than half of its target away from it. With no position, the book is in bills.
- **Benchmark:** Treasury bills, because the book holds as much short as long.

Each number is from Gatev, Goetzmann and Rouwenhorst (2006), apart from the trading buffer of 0.5, which `closed-end-fund-discounts-within-type` uses. No other value is tried.

## The result expected, and what refutes it

Expected: one to two round trips a year, a position in about half of the weeks, and a Sharpe ratio over bills between 0 and +0.3. The deflated Sharpe ratio will probably stay below 0.95, because one pair over 11 years is a small sample.

The thesis is refuted if one of these is true:

- The net Sharpe ratio over bills is at or below 0.
- Fewer than half of the round trips close at the mean. The others end at the time limit.

## The result

The harness says **rejected**. It ran on 2014-12-09 to 2026-12-24, 3,044 daily periods, as the first trial of its family. The figures are in US dollars, net of costs and before UK tax. The tax rules here don't cover short positions.

| Metric | Strategy, net | Treasury bills |
| --- | --- | --- |
| Total | -22.3% | +29.5% |
| A year | -2.1% | +2.2% |
| Volatility | 7.3% | 0.2% |
| Sharpe ratio | -0.56 | none |
| Max drawdown | -35.5% | 0.0% |

Three deciding checks failed:

- **Deflated Sharpe ratio:** 0.026, against the level of 0.95.
- **StepM:** it does not reject zero alpha at a family-wise error of 10%.
- **Excess after costs:** the monthly Sharpe ratio over bills is -0.20, with a one-sided p of 0.99.

The book was neutral, as planned: its beta to the market is 0.01. It had a position 67% of the time. The costs sum to 19% of the starting capital over the 12 years.

### The spread came back, and the money did not

A scratch script read the z-score at the start and end of each trade. There were 14 completed round trips, and one that is still open.

| How it ended | Trades | Gained, net | Lost, net |
| --- | --- | --- | --- |
| The z-score crossed 0 | 13 | 7 | 6 |
| The limit of 126 bars | 1 | 0 | 1 |
| Still open on 2026-12-24 | 1 | 0 | 1 |

- **The mean moved to the price.** The z-score crossed 0 in 13 of 14 trades, but 6 of those 13 lost money. In a long trade, the last year's mean drifts to the new ratio. The z-score then goes to 0 with no return of the prices. Segro's price was 3.1 times Tritax's in December 2013, and 6.5 times in December 2026.
- **The two long trades that crossed 0 lost most.** Each bought Tritax and sold Segro short. The one from December 2016 to October 2018 lost 11.6%. The one from December 2018 to August 2020 lost 5.9%.
- **The short trades gained a little.** The seven trades from June 2022 to July 2024 each gained between 0.9% and 3.3%.
- **The open trade lost 13.0%.** It was short of Segro on 24 June 2026, when Segro rose 17% in one day and Tritax rose 6%. I didn't look for the news behind that day. Without this trade the result is still a loss: the total to 2 June 2026 is -10.8%.

### Whether the thesis held

**The thesis is refuted,** by the first of its two conditions:

- **The Sharpe ratio over bills** is below 0.
- **The round trips** did mostly close at the mean, so the second condition does not refute it. But that condition was a weak test. It counted the return of the z-score, and not the return of the prices.

I expected one to two round trips a year, and there were about 1.2. I expected a position half of the time, and it was 67%.

All of the test is after the source's data end in June 2009. The harness's check after the source fails, with a mean excess over bills of -0.016% a day.

A rule that keeps the mean fixed from the open of the trade, as the papers do, would close fewer losing trades as if they had come back. I found that after the test, so it would be a second trial in this family. I haven't tested whether it earns more.

## What it had to do without

- **More pairs.** The papers spread the risk over 20 pairs or more. One pair in one sector can't show whether the rule works in general.
- **A fixed mean.** The grammar's z-score reads a moving year. The papers set the mean before the trade and keep it.
- **Dividends in the spread.** The grammar's `ticker` reads prices only. The harness does pay and charge the dividends.
- **The true borrow fee.** The short leg pays a default of 0.20% a year.
- **The news.** The rule can't tell a move by one seller from a move with news behind it.

I opened no literature issue, because both sources are already in `docs/literature/`.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from -2.07% to -2.45%, and the daily Sharpe ratio over bills went from -0.559 to -0.614. The figures above, other than those in the summary, are from earlier runs.

## The second trial of 2027-01-02

[`uk-warehouse-reits-pair-fixed-mean`](uk-warehouse-reits-pair-fixed-mean.md) keeps the mean fixed for each half year, as the papers do. It was also **rejected**, with the same Sharpe ratio over bills of -0.61. So the moving mean was not the cause of the losses here: the ratio moved for good. With two trials in the family, this rule's deflated Sharpe ratio went from 0.017 to 0.016, and its verdict is the same.
