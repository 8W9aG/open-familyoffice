# Buy the side of Kalshi's GDP markets that industrial production favours, when GDPNow agrees

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1217174554`: a revise draw for a quarterly strategy in the prediction markets market, on `kalshi-gdp-industrial-production`. This unit is a new trial in that unit's family (`family: kalshi-gdp-industrial-production`). The earlier unit's result stays published. This thesis is committed before any code is written and before any backtest is run.

## In brief

- **Claim:** Kalshi's GDP markets lag the change in industrial production in the quarter when GDPNow agrees with its side.
- **Rule:** After the index moves 1% in a quarter, buy its side at 15c to 85c, within 90 days of the close, with 3% each, if GDPNow is past the threshold.
- **Result:** Sharpe +0.15 and +3.8% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 0.2%; rejected.

## What failed in the earlier unit

`kalshi-gdp-industrial-production` bought the side of each Kalshi GDP market that the change of industrial production (FRED's `INDPRO`) in the market's quarter favoured. The harness rejected it: Sharpe −0.41 and +3.5% a year against bills' +3.7%. Its write-up found these faults:

- **The side was wrong in the quarters where output and GDP disagreed.** The side bought won 43% of 49 positions, at a mean price of 56c. The first quarter of 2025 lost more than the whole loss: industrial production rose, but imports came in ahead of the tariffs and the advance estimate was negative. The yes side won 1 of 6. In the first and second quarters of 2022, the index rose and GDP fell, by inventories and trade. The yes side won 0 of 9. The other quarters together made a small profit.
- **Industrial production is a small share of GDP.** The rule read nothing of net exports, inventories or consumption.
- **Few fills.** 49 of 738 orders filled at a later taker trade.

This revision addresses the first two faults. It does not address the fills.

## The claim

The side of a Kalshi GDP market that industrial production in the quarter favours is underpriced when the Atlanta Fed's GDPNow nowcast of the same quarter, as known then, is on the same side of the market's threshold. So buying yes after a rise of the index and no after a fall, only when GDPNow agrees, at 15c to 85c as a taker within 90 days of the close, and holding to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **Hard data on output.** As in the earlier unit: the Federal Reserve publishes industrial production about two weeks after each month, and it is the most cyclical part of output.
- **A fuller model as a check.** GDPNow sums each quarter's monthly data into an estimate of each part of GDP, with net exports and inventories (Higgins, 2014, as `kalshi-gdp-nowcast` describes it). A rise of output that GDPNow does not carry above the threshold is a quarter in which other parts of GDP pull against output. The earlier unit lost most in those quarters. When both measures agree, the side has two independent reads behind it: one on output, one on the whole of GDP.
- **Why the market may lag still.** Wolfers and Zitzewitz (2004) find that a thin prediction market responded to news with a lag relative to deeper markets (`docs/literature/prediction-markets-survey.md`). Kalshi's GDP markets are thin.
- **Who loses:** Kalshi GDP traders who price a quarter from the last print or a headline, and who don't take in the monthly data.

GDPNow alone did not beat bills here: `kalshi-gdp-nowcast` (Sharpe +0.02, rejected) bought the side that GDPNow favoured by 1 point or more. This unit uses GDPNow only as a filter on the side that output chooses, not as the signal.

**Hindsight.** This revision comes from the earlier unit's write-up, which saw the quarters that lost. A filter chosen after those quarters can be fitted to them. The family counts this unit as its second trial, so the deflated Sharpe ratio counts both.

## The sources

- **Higgins (2014)**, "GDPNow: A Model for GDP 'Nowcasting'", Federal Reserve Bank of Atlanta Working Paper 2014-7. It describes the model. As in `kalshi-gdp-nowcast`, no sample end is given, and the spec gives `published: 2014`, the year in the paper's number. Kalshi's GDP markets start in 2021, so the whole test is after the source.
- The bridge from monthly output to GDP has no reviewed paper in `docs/literature/`. Giannone, Reichlin and Small (2008) are in the literature issue #3376, which the earlier unit opened.
- Wolfers and Zitzewitz (2004), in `docs/literature/prediction-markets-survey.md`, for the lag of a thin market. It supports the mechanism, not the signal.

## What the dependency graph says

`registry/graphs/all.json` has `fred/INDPRO` and `fred/GDPNOW` as members, but `KALSHI-GDP` is not a member, so the graph has no edge into the GDP markets. Section 4 of `docs/tickers/GDPNOW.md` (`data_through: 2026-10-01`) says that the latest build has no usable edge for `fred/GDPNOW`, and the build as of 2020-01-01 has none from or to it. There is no research report on `KALSHI-GDP` or `INDPRO`. So the thesis uses no edge of the graph, and none agrees or disagrees with it. The idea does not come from the GDPNow report's ideas.

## The exact rule

Each day at the replay's decision time, read `INDPRO` and `GDPNOW` as known then (`params["signals"]`, the newest vintage of each).

- **The markets:** each open `KALSHI-GDP` market with a numeric threshold in its id, with a trade by the decision, that closes within `days_to_close` = 90 days.
- **The quarter:** the quarter that the market resolves on (`kalshi_gdp_nowcast.quarter_of`).
- **The side from output:** as in the earlier unit. The change is the log of the newest value of `INDPRO` known for a month in that quarter, less the log of the value for the last month before the quarter. After a change of `move` = +1% or more, the side is yes. After a change of −1% or less, the side is no. Otherwise there is no order.
- **The check from GDPNow:** the latest nowcast of that quarter known at the decision. The yes side needs the nowcast at `margin` = 0 points or more above the market's threshold. The no side needs the nowcast at 0 points or more below it. With no nowcast of the quarter known, there is no order.
- **The order:** when the side's last traded price is from `low` = 15c to `high` = 85c, a taker order of `stake` = 3% of the bankroll on that side. The replay buys each market once, pays Kalshi's taker fee, and holds the contract to its payout. Idle cash earns the bill rate.
- **Benchmark:** `cash`.
- **Parameters, fixed before the test and not tuned:** `days_to_close: 90`, `move: 0.01`, `low: 0.15`, `high: 0.85`, `stake: 0.03`, as in the earlier unit, and `margin: 0`, the least check that GDPNow is on the side's side of the threshold.

## The result expected, and what refutes it

- **Expected:** fewer positions than the earlier unit's 49, a win rate of the side above its mean price, and a mean excess over bills above 0 after fees.
- **Refuted by:** a return a year at or below bills', a `rejected` verdict, or a Sharpe ratio over bills at or below 0. With fewer positions than the earlier unit, the test may lack power: an exposure or a count of positions below the harness's least would say that the replay can't judge the claim, not that the claim is false.

## The test

`uv run python scripts/backtest.py kalshi-gdp-industrial-production-nowcast-agree --family`, on 2026-12-17. The contract replay ran on daily decisions from 2021-07-02 to 2026-12-17 (1,995 days). The parameters are the thesis's, fixed before the run. The family now has 2 trials, so the run also wrote the earlier unit's record again with 2 trials. Its verdict stays `rejected`, and its deflated Sharpe ratio falls from 0.169 to 0.102.

## The result

- **Verdict:** `rejected`. A return of +3.8% a year against bills' +3.7% a year, a Sharpe ratio of +0.15, and a drawdown of 0.2% (`backtests/kalshi-gdp-industrial-production-nowcast-agree.json`).
- **The checks that failed:** the deflated Sharpe ratio (0.420 against the level 0.95, over 2 trials) and StepM. The excess after costs passed, by a Sharpe ratio over bills of 0.008 a day. The in-market Sharpe ratio was +0.02 a day, with a PSR of 0.636 over 241 days in the market. The mean gross exposure was 0.02%.
- **Fills:** 28 of 338 orders filled at a later taker trade. The fees were 0.05% of the starting capital.
- **After the source:** all 1,995 days are after Higgins (2014), so the check has no span before it to compare.

The breakdown below comes from the same rule and the same fills, read again with each fill recorded, through the replay of `scripts/gdp_stock_quarter_study.py` with the unit's id (my own diagnostic, not a harness check). It is not a third trial. The same replay of the earlier unit gives its recorded 49 positions and its loss of $1,675, so the breakdown matches the harness.

- **Positions:** 28 positions in 9 quarters, all settled, all on yes. The side won 17 of them, 61%, at a mean cost of 69c a contract with fees. The positions made $193 on a cost of $2,719.
- **What the filter removed:** all 6 positions of the first quarter of 2025, which lost $1,704 in the earlier unit, and 3 of the 5 of the second quarter of 2026. It also removed the 5 positions on no in the fourth quarter of 2022, which made $151: GDPNow was above those thresholds.
- **What it did not remove:** the first and second quarters of 2022, where the yes side won 0 of 5 and lost $507. GDPNow was above the thresholds then too, and the advance estimates were negative, by inventories and trade.
- **The quarters that paid:** the third quarter of 2023 (6 of 6 won, $457) and the fourth of 2021 (2 of 3, $129).

**Did the thesis hold?** No. The verdict is `rejected`, which the thesis named as a refutation. The return a year and the Sharpe ratio over bills are above bills' by a small margin, so the other two tests of refutation are not met. The filter did what the earlier unit's write-up asked: it removed the quarter that lost most. But that quarter was the one that the filter was chosen after, and the side still won less often (61%) than its cost (69c). The two quarters of 2022, in which GDPNow also missed, kept their losses. With 28 bets in 9 quarters, the deflated Sharpe ratio over 2 trials is far from the level.

## What the unit had to do without

- **Fills at the quotes.** The replay fills an order only at a later taker trade on its side. The replay recorded 28 fills from 338 requests. The other 310 requests could include skipped repeats.
- **Net exports and inventories as data.** GDPNow stands in for them. In 2022 it missed them too.
- **Few quarters.** Kalshi's GDP markets start in 2021. The filter leaves 9 quarters, and none on the no side.

## The datasets that would make it better

The earlier unit's `wanted` holds them still: Kalshi's historical order book, for fills at the quotes, and the Census Bureau's advance report on trade in goods, to read net exports directly in place of through GDPNow. The spec gives the order book again.

## The literature issues opened

None. Higgins (2014) is in #1769, and Giannone, Reichlin and Small (2008) are in #3376, both open.
