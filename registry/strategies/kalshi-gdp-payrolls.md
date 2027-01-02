# Buy the side of Kalshi's GDP markets that payroll growth in the quarter favours

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1227005412`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series settle in a day or a month, not a quarter. The ideas from `docs/tickers/KALSHI-FED.md` already have units. So this unit trades `KALSHI-GDP`, the draw's quarterly contract series. Its signal is nonfarm payrolls (FRED's `PAYEMS`), which no Kalshi GDP unit reads yet. This thesis is committed before any code is written and before any backtest is run.

## In brief

- **Claim:** Kalshi's GDP markets lag the monthly count of jobs, the earliest full count of the quarter.
- **Rule:** When a quarter's payroll growth plus 1.5 points is 1 point above or below a market's threshold, buy yes or no at 15c to 85c, within 90 days of the close, with 3% each.
- **Result:** Sharpe +0.52 and +4.6% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 2.2%; rejected.

## The claim

Output growth is about the growth of employment plus the growth of output per worker. When a quarter's payroll growth plus 1.5 points a year of productivity is at least 1 point above the threshold of a Kalshi GDP market, that quarter's GDP growth is more likely to beat the threshold than the market prices. When the sum is at least 1 point below the threshold, GDP growth is more likely to fall short. So buying the side that payrolls favour, at 15c to 85c as a taker within 90 days of the close, and holding to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **An identity with one slow part.** GDP is employment times output per worker. Employment is counted each month. The rule treats productivity as a constant, because a quarter's productivity isn't known before the GDP print.
- **The earliest full count of the quarter.** The payrolls of a month come out about a week after it ends. So all three months of the quarter are known about three weeks before the advance estimate. Consumer spending, which `kalshi-gdp-consumer-spending` read, comes about a month after its month, so its last month is not known in time.
- **Carry-over.** GDP growth compares the mean of one quarter with the mean of the quarter before. The path of payrolls in the quarter before already sets part of it. A trader who reads only the monthly headline misses this.
- **A thin market can lag a public release.** Wolfers and Zitzewitz (2004) find that a prediction market responded to news with a lag relative to deeper markets (`docs/literature/prediction-markets-survey.md`).
- **Who loses:** Kalshi GDP traders who follow swings in trade and inventories in the nowcasts, and who give too little weight to the count of jobs.

**What is known before the test.** This is the main weakness, so it is stated first.

- I know the published GDP prints of 2021 to 2025 in outline. In the first two quarters of 2022, GDP fell while hiring was strong, so the yes side can lose there. In the third quarter of 2023, GDP grew much faster than payrolls, so the no side can lose there. The rule is not changed to avoid them.
- The write-ups of the other Kalshi GDP units were read. Most are rejected. `kalshi-gdp-consumer-spending` has nearly the same form, and its side won about as often as its price said. So the prior for this rule is low.
- Payroll growth moves less than GDP growth. So the sum stays near 2% to 5% in most quarters, and the rule often sells high thresholds and buys low ones. That is close to a bet on a base rate.

This is a new signal for these markets and not a revision of a unit, so it names no `family`.

## The sources

- **Main source:** none with dates. The identity is textbook growth accounting, and this unattended run does not read the web. So the spec sets no `source`, and the backtest gives no split after a source.
- **Productivity of 1.5% a year** is my own round assumption, not a figure from a source. It was fixed before the test.
- Wolfers, J. and Zitzewitz, E. (2004), reviewed in `docs/literature/prediction-markets-survey.md`, for the lag of a thin market. It supports the mechanism, not the signal, so the spec doesn't cite it.

## What the dependency graph says

`registry/graphs/all.json` (as of 2026-12-15) has `fred/PAYEMS` as a member, but `KALSHI-GDP` is not a member, so the graph has no edge into the GDP markets. There is no research report `docs/tickers/KALSHI-GDP.md` or `docs/tickers/PAYEMS.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

Each day at the replay's decision time, read `PAYEMS` as known then (`params["signals"]`, its newest vintage of each month).

- **The markets:** each open `KALSHI-GDP` market with a numeric threshold in its id (`kalshi_gdp_nowcast.threshold`), with a trade by the decision, that closes within `days_to_close` = 90 days.
- **The quarter:** the quarter that the market resolves on (`kalshi_gdp_nowcast.quarter_of`).
- **The growth of payrolls:** the mean of the quarter's three months over the mean of the three months of the quarter before, to the power 4, less 1, in percent (`kalshi_gdp_consumer_spending.quarter_growth`). A month of the quarter that isn't known yet takes the value of the newest month known in it. With no month of the quarter known, or a month of the quarter before missing, the market gets no order.
- **The implied growth of GDP:** the growth of payrolls plus `productivity` = 1.5 points.
- **The side:** when the implied growth is `margin` = 1 point or more above the threshold, the side is yes. When it is 1 point or more below, the side is no. Otherwise there is no order.
- **The order:** when the side's last traded price is from `low` = 15c to `high` = 85c, a taker order of `stake` = 3% of the bankroll on that side. The replay buys each market once, pays Kalshi's taker fee, and holds the contract to its payout. Idle cash earns the bill rate.
- **Benchmark:** `cash`.
- **Parameters, fixed before the test and not tuned:** `days_to_close: 90`, `productivity: 1.5`, `margin: 1.0`, `low: 0.15`, `high: 0.85`, `stake: 0.03`. All but the productivity are those of `kalshi-gdp-consumer-spending`.

## The result expected, and what refutes it

- **Expected:** a mean excess over bills above 0 after fees, and the side bought winning more often than its mean price.
- **Refuted by:** a return a year at or below bills', a `rejected` verdict, or a Sharpe ratio over bills at or below 0. If few orders fill, the test has little power, and a rejection then says little about the claim.

## The test

`uv run python scripts/backtest.py kalshi-gdp-payrolls`, on 2026-12-27 (UTC). A second run, after an edit to the code's docstring, gave the same numbers. The contract replay ran on daily decisions from 2021-07-02 to 2026-12-27 (2,005 days). The parameters are the thesis's, fixed before the run. The record counts 1 trial. I refreshed the local Kalshi series from the Volume first, so they run to the day of the test.

## The result

- **Verdict:** `rejected`. A return of +4.6% a year against bills' +3.7% a year, a Sharpe ratio of +0.52, and a drawdown of 2.2% (`backtests/kalshi-gdp-payrolls.json`). The returns are net of costs and before UK tax.
- **The checks that failed:** the deflated Sharpe ratio (0.887 against the level 0.95, over 1 trial), StepM, and the excess after costs and tax (one-sided p = 0.119 over 66 months, against the level 10%).
- **Fills:** 99 of 3,500 orders filled at a later taker trade. The fees were 0.53% of the starting capital, and the mean gross exposure was 0.85%. A market with no fill on a day was ordered again the next day, so the orders count market-days, not markets.

The breakdown below comes from the same rule and the same fills, read again with each fill recorded. My own script did this, not a harness check, and its total return matches the record's. It is not a second trial, and I chose its groups after I saw the result.

| Settled positions | Count | Won | Mean price | Profit | Return on cost |
| --- | --- | --- | --- | --- | --- |
| All | 96 | 69 (72%) | 68c | $5,362 | +21.0% |
| Yes | 64 | 42 (66%) | 63c | $3,653 | +20.2% |
| No | 32 | 27 (84%) | 78c | $1,708 | +22.8% |

- **One quarter made more than the whole profit.** The second quarter of 2025 won 10 of 10 and made $5,963, against $5,362 in all. The first quarter's GDP had just come out below 0. On 3 May 2025, yes on growth above 0.5% filled at 48c and yes on growth above 0% at 61c, while payrolls implied 2.3%. Without that quarter, the other 20 quarters together lost $601, or 3.5% of their cost.
- **Counted by quarter, it is weak.** 15 of 21 quarters made money. The mean profit of a quarter is $255, with a standard error of $323, so its t-statistic is 0.8.
- **Equal stakes would show little.** The mean return of a position is +2.1%, against +21.0% for each dollar paid. Large fills in markets that won make the difference, and the size of a fill comes from the trades in the market, not from the rule.
- **The quarters of trade and inventories.** In the first and second quarters of 2022, hiring was strong and GDP fell. The yes side won 0 of 9 and lost $981. The thesis named these quarters before the test. In the first quarter of 2025, which it didn't name, the yes side won 1 of 5 and lost $2,692, the largest loss of a quarter. In the third quarter of 2023, which it did name, the rule won 2 of 4 and lost $101.
- **By year,** the excess over bills (my own sum of the daily differences): −0.01% in 2021, −0.65% in 2022, +0.36% in 2023, +0.33% in 2024, +3.33% in 2025 and +1.05% in 2026.
- **After the source:** the spec has no `source`, so there is no split.

**One payout came before the print.** Kalshi paid the markets on the third quarter of 2025 on 24 November 2025. The BEA had cancelled that quarter's advance estimate because of the government shutdown, and its first estimate came on 23 December. The contract's terms then use the previous quarter's most recent estimate, which was 3.8% (#4436, [`soundness.md`](../../docs/soundness.md#prediction-markets)). So the second quarter's growth decided these payouts, not the third's 4.3%. The payouts are Kalshi's final ones, and the record stands. The rule's four positions there made $818. One of them, no on growth above 4.0%, made $889, and it would have lost on the BEA's print.

**Did the thesis hold?** No. One of the three tests of refutation is met: the verdict is `rejected`. The other two are not: the return is above bills' and the Sharpe ratio is above 0. The side that payrolls favoured won 72% of the time at a mean price of 68c, which is the expected sign. But one quarter decides the profit, so the test can't tell this result from luck. It has little power: all of a quarter's positions settle on one print, and there are only 21 such quarters.

## What the unit had to do without

- **Fills at the quotes.** The replay fills an order only at a later taker trade on its side, and only up to its size. So the money in one position ranged widely, up to $3,492, and a few large fills decide the return.
- **Hours and productivity.** The rule reads jobs, not hours worked, and assumes that output per worker grows 1.5% a year in every quarter.
- **Trade and inventories.** Payrolls don't show them. The write-up of `kalshi-gdp-industrial-production` says that they made GDP fall in the first two quarters of 2022 and the first of 2025. Those are three of the six quarters that this rule lost.

## The datasets that would make it better

The spec's `wanted` gives these:

- Kalshi's historical order book, for fills at the quotes.
- The index of aggregate weekly hours, through FRED, to count hours in place of jobs. A rule on it is a new trial in this unit's family.

## Literature

- Issue #3376 already asks for a review of Giannone, Reichlin and Small (2008), on nowcasting GDP from monthly data releases, which covers the use of payrolls.
- Wolfers and Zitzewitz (2004) is reviewed in `docs/literature/prediction-markets-survey.md`. So no new literature issue was opened.
