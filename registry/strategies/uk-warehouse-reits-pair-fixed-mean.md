# The UK's two large warehouse companies as a pair, with the mean fixed for each half year

Draw `draw-0102110425`: a revise draw for a weekly strategy in real estate. It revises [`uk-warehouse-reits-pair-reversion`](uk-warehouse-reits-pair-reversion.md), and it is the second trial of that family. This thesis was written before any test.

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
