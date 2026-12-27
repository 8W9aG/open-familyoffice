# Buy the side of Kalshi's GDP markets that payroll growth in the quarter favours

Draw `draw-1227005412`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series settle in a day or a month, not a quarter. The ideas from `docs/tickers/KALSHI-FED.md` already have units. So this unit trades `KALSHI-GDP`, the draw's quarterly contract series. Its signal is nonfarm payrolls (FRED's `PAYEMS`), which no Kalshi GDP unit reads yet. This thesis is committed before any code is written and before any backtest is run.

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
