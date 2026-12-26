# Buy the side of Kalshi's GDP markets that real consumer spending in the quarter favours

Draw `draw-1226194609`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series settle in a day or a month, not a quarter. So this unit trades `KALSHI-GDP`, the draw's quarterly contract series. Its signal is the BEA's monthly real consumer spending (FRED's `PCEC96`), which no strategy here reads yet. This thesis is committed before any code is written and before any backtest is run.

## In brief

- **Claim:** Kalshi's GDP markets lag consumer spending, the largest part of GDP, which the BEA publishes each month before the quarter's print.
- **Rule:** When a quarter's real spending grows 1 point faster or slower than a market's threshold, buy yes or no at 15c to 85c, within 90 days of the close, with 3% each.
- **Result:** Sharpe −0.38 and +3.1% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 3.2%; rejected.

## The claim

When US real consumer spending in a quarter, as far as its monthly releases show it, grows at least 1 point a year faster than the threshold of a Kalshi GDP market, the GDP growth of that quarter is more likely to beat the threshold than the market prices. When spending grows at least 1 point slower than the threshold, GDP growth is more likely to fall short. So buying the side that spending favours, in each Kalshi GDP market on that quarter that closes within 90 days, at 15c to 85c as a taker, and holding to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **The largest part of GDP, published early.** Consumer spending is about two thirds of GDP. The BEA publishes it each month, about a month after the month ends. The three months' mean of this series is the quarter's consumption in the national accounts. So one or two of the quarter's three months are known before the advance estimate.
- **The arithmetic of a quarter's mean helps.** GDP growth compares one quarter's mean with the mean of the quarter before. The path of spending in the quarter before, and the first month of the quarter, already set most of that comparison. A trader who reads only the monthly change in the headline misses this carry-over.
- **A thin market can lag a public release.** Wolfers and Zitzewitz (2004) find that a prediction market responded to news with a lag relative to deeper markets (`docs/literature/prediction-markets-survey.md`).
- **Who loses:** Kalshi GDP traders who follow the headline nowcast, or the last GDP print, through its swings in trade and inventories, and who give too little weight to spending.

What is new here: `kalshi-gdp-nowcast` read the Atlanta Fed's model, which adds up every part of GDP. `kalshi-gdp-industrial-production` read the output of factories, mines and utilities. The other Kalshi GDP units read market prices, jobless claims or banks' surveys. This unit reads the largest part of GDP, and compares it with each market's own threshold. It is a new idea, not a revision, so it names no `family`.

**What is known before the test.** The write-up of `kalshi-gdp-industrial-production` says that in the first and second quarters of 2022, and in the first quarter of 2025, trade and inventories made GDP fall while output rose. Spending doesn't show those parts either, so this rule can lose in the same quarters. The rule is not changed to avoid them.

## The sources

- **Main source:** none with dates. Bridge equations, which map monthly series into quarterly GDP, are a standard method of nowcasting. #3376 is the literature issue for Giannone, Reichlin and Small (2008), a paper on them. No page in `docs/literature/` reviews it yet, and this unattended run does not read the web. So the spec sets no `source`, and the backtest gives no split after a source.
- Wolfers, J. and Zitzewitz, E. (2004), reviewed in `docs/literature/prediction-markets-survey.md`, for the lag of a thin market. It supports the mechanism, not the signal, so the spec doesn't cite it.

## What the dependency graph says

`registry/graphs/all.json` has neither `KALSHI-GDP` nor `fred/PCEC96` as a member, and there is no research report `docs/tickers/KALSHI-GDP.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

Each day at the replay's decision time, read `PCEC96` as known then (`params["signals"]`, its newest vintage of each month).

- **The markets:** each open `KALSHI-GDP` market with a numeric threshold in its id (`kalshi_gdp_nowcast.threshold`), with a trade by the decision, that closes within `days_to_close` = 90 days.
- **The quarter:** the quarter that the market resolves on (`kalshi_gdp_nowcast.quarter_of`).
- **The growth:** the mean of the quarter's three months over the mean of the three months of the quarter before, to the power 4, less 1, in percent. Each month of the quarter that isn't known yet takes the value of the newest month known in it. With no month of the quarter known, or a month of the quarter before missing, the market gets no order.
- **The side:** when the growth is `margin` = 1 point or more above the threshold, the side is yes. When it is 1 point or more below, the side is no. Otherwise there is no order.
- **The order:** when the side's last traded price is from `low` = 15c to `high` = 85c, a taker order of `stake` = 3% of the bankroll on that side. The replay buys each market once, pays Kalshi's taker fee, and holds the contract to its payout. Idle cash earns the bill rate.
- **Benchmark:** `cash`.
- **Parameters, fixed before the test and not tuned:** `days_to_close: 90`, `margin: 1.0`, `low: 0.15`, `high: 0.85`, `stake: 0.03`. The margin and the horizon are those of `kalshi-gdp-nowcast`. The band and the stake are those of `kalshi-gdp-stock-quarter`.

## The result expected, and what refutes it

- **Expected:** a mean excess over bills above 0 after fees, and the side bought winning more often than its mean price.
- **Refuted by:** a return a year at or below bills', a `rejected` verdict, or a Sharpe ratio over bills at or below 0. If few orders fill, the test has little power, and a rejection then says little about the claim.

## The test

`uv run python scripts/backtest.py kalshi-gdp-consumer-spending`, on 2026-12-26 (UTC). The contract replay ran on daily decisions from 2021-07-02 to 2026-12-26 (2,004 days). The parameters are the thesis's, fixed before the run. The record counts 1 trial. The rule ran only after I refreshed the local Kalshi GDP series from the Volume, because the harness refused series that ended on 3 December.

This PR registers `PCEC96` as an untradable ticker. Its values are read from their ALFRED vintages, so each day reads only what the BEA had published by then.

## The result

- **Verdict:** `rejected`. A return of +3.1% a year against bills' +3.7% a year, a Sharpe ratio of −0.38, and a drawdown of 3.2% (`backtests/kalshi-gdp-consumer-spending.json`). The returns are net of costs and before UK tax.
- **The checks that failed:** the deflated Sharpe ratio (0.185 against the level 0.95, over 1 trial), StepM, and the excess after costs and tax (one-sided p = 0.91 over 66 months).
- **Fills:** 83 of 1,856 orders filled at a later taker trade. The fees were 0.30% of the starting capital, and the mean gross exposure was 0.39%. A market with no fill on a day was ordered again the next day, so the orders count market-days, not markets.

The breakdown below comes from the same rule and the same fills, read again with each fill recorded (my own script, not a harness check). It is not a second trial, and I chose its groups after I saw the result.

| Settled positions | Count | Won | Mean price | Return on cost |
| --- | --- | --- | --- | --- |
| All | 79 | 56 (71%) | 72c | −17.6% |
| Yes | 35 | 22 (63%) | 71c | −17.3% |
| No | 44 | 34 (77%) | 72c | −18.6% |

- **The prices were about right.** The side that spending favoured won 71% of the time, at a mean price of 72c. So the signal picks the likely side, but the market already charges for it.
- **One position made most of the loss.** Yes on growth above 1.5% in the fourth quarter of 2025 filled at 90c, and lost $3,542 of the total loss of $3,731. Spending grew at 2.7% in that quarter, and GDP growth came in under 1.5%. The other 78 positions together lost $189, which is about 1% of their cost. So even without that position the rule shows no gain.
- **The quarters of trade and inventories.** In the first and second quarters of 2022, spending grew at about 4% and GDP fell. The yes side won 0 of 8. The thesis named these quarters before the test. In the first quarter of 2025, which it also named, spending was weak too, and the rule won 5 of 5.
- **A quarter's first month misled it.** In the third quarter of 2025, July's spending alone gave a growth of 1.3%, so the rule bought no at the end of August. GDP growth passed all three thresholds, and it won 0 of 3 and lost $1,089.
- **By year,** the excess over bills (my own sum of the daily differences): +0.30% in 2021, −1.02% in 2022, +0.42% in 2023, +0.38% in 2024, −0.91% in 2025 and −2.30% in 2026.
- **After the source:** the spec has no `source`, so there is no split.

**Did the thesis hold?** No. All three tests of refutation are met: the return a year is below bills', the verdict is `rejected`, and the Sharpe ratio is below 0. The test has modest power: 79 settled positions, but only 22 quarters, and all of a quarter's positions settle on one print. So it can't exclude a small edge. It gives no sign that Kalshi's GDP markets price consumer spending late.

## What the unit had to do without

- **Fills at the quotes.** The replay fills an order only at a later taker trade on its side, and only up to its size. So the stakes differed widely, from about $2 to $3,542, and the few large fills decide the return.
- **The other parts of GDP.** Trade, inventories, investment and government spending are about a third of GDP and most of its swings. The rule doesn't read them.
- **Few quarters.** Kalshi's GDP markets start in 2021, so the test has 22 settled events.

## The datasets that would make it better

The spec's `wanted` gives these:

- Kalshi's historical order book, for fills at the quotes.
- The Census Bureau's advance report on international trade in goods, through FRED, to read net exports beside spending.

## Literature

- Issue #3376 already asks for a review of Giannone, Reichlin and Small (2008), on nowcasting GDP from monthly data releases.
- Wolfers and Zitzewitz (2004) is reviewed in `docs/literature/prediction-markets-survey.md`. So no new literature issue was opened.
