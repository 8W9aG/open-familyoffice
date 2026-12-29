# The UK's two large warehouse companies, bought and sold short against each other

Draw `draw-1229145737`: an explore draw for a weekly strategy in real estate. This thesis was written before any test.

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
