# Buy the side of Kalshi's GDP markets that the stock market's move in the quarter before favours

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1212113309`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series settle in a day or a month, not a quarter. So this unit trades `KALSHI-GDP`, the draw's quarterly contract series. This thesis is committed before any code is written and before any backtest is run.

This unit is a new trial in the `kalshi-gdp-stock-quarter` family. That unit read the stock market's move in the same quarter that a GDP market resolves on. This unit reads the move in the quarter before it, which is fully known before the resolved quarter starts. The mechanism is close to the first unit's, so the deflated Sharpe ratio must count both trials, and the spec names the family.

## In brief

- **Claim:** Kalshi's GDP markets give too little weight to the stock market's move in the quarter before the quarter that they resolve on.
- **Rule:** After SPY moves 5% in a quarter, buy the next quarter's GDP markets on the side of the move, at 15c to 85c, within 90 days of the close, with 3% each.
- **Result:** +3.1% a year against bills' +3.7% a year (Sharpe −0.22) from 2021 to 2026, with a drawdown of 7.8% and 0.50% exposure; rejected.

## The claim

When the S&P 500 rose 5% or more in a quarter, the next quarter's real GDP growth is more likely to beat Kalshi's thresholds than the GDP markets price. When it fell 5% or more, the next quarter's growth is more likely to fall short. So buying yes after a rise and no after a fall, in each Kalshi GDP market on the next quarter that closes within 90 days, at 15c to 85c as a taker, and holding to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **Stock prices lead output.** Share prices discount firms' future profits, and investors see news about spending and investment before the BEA measures it. So a large move in one quarter tells something about output in the quarters after it. This is the lead that Fama (1990) reports. No page in `docs/literature/` reviews that paper yet; #2526 asks for the review. This unattended run doesn't read the web, so this thesis uses the lead as its own step, not as a cited result.
- **A deep market leads a thin one.** Wolfers and Zitzewitz (2004) find that a prediction market "responded to news about Iraq with a slight lag relative to deeper financial markets" (`docs/literature/prediction-markets-survey.md`). Kalshi's GDP markets are thin, and their traders price a quarter mostly from the last print, surveys and nowcasts of the quarter itself. A move in the quarter before is old news to the stock market, but it is not in a nowcast of the next quarter's own monthly data until those data arrive.
- **Who loses:** Kalshi GDP traders who anchor on the last print and on the current quarter's data, and who give no weight to what the stock market said a quarter earlier.

What is new against `kalshi-gdp-stock-quarter`: that unit's signal and the outcome overlap in time, so part of its edge can be the same shocks hitting both at once. This unit's signal ends before the resolved quarter starts, so only a lead can explain an edge.

## The sources

- **Main source:** Wolfers, J. and Zitzewitz, E. (2004). Prediction markets. NBER Working Paper 10504, May 2004, published in the *Journal of Economic Perspectives* 18(2), 107–126. Reviewed in `docs/literature/prediction-markets-survey.md`. **Sample end:** the paper states none, so none is given. **Published:** 2004, with no day given. Kalshi's GDP markets start in 2021, so all of the backtest is after the source.
- Fama, E. F. (1990), *Stock returns, expected returns, and real activity*, for the lead of stock returns over output. Not reviewed here yet (#2526), so it is named but not relied on for dates.

## What the dependency graph says

`registry/graphs/all.json` and `registry/graphs/suggested-edges.json` have no edge into or out of `KALSHI-GDP`, and there is no research report `docs/tickers/KALSHI-GDP.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

Each day at the replay's decision time, read `yahoo-finance`'s `SPY` daily bars as known then (`params["signals"]`), field `Close`, the same signal as `kalshi-gdp-stock-quarter`.

- **The markets:** each open `KALSHI-GDP` market with a numeric threshold in its id (`kalshi_gdp_nowcast.threshold`), with a trade by the decision, that closes within `days_to_close` = 90 days.
- **The quarter:** the quarter before the quarter that the market resolves on (`kalshi_gdp_nowcast.quarter_of`, then one quarter back).
- **The move:** the log of the last close dated in that earlier quarter, less the log of the last close dated before its first day. When that quarter has not ended by the decision, the newest close known in it is used; for a market within 90 days of its close, the quarter before the resolved quarter has always ended. With either close missing, the market gets no order.
- **The side:** after a move of `move` = +5% or more (as a log return, 0.05), the side is yes. After a move of −5% or less, the side is no. Otherwise there is no order.
- **The order:** when the side's last traded price is from `low` = 15c to `high` = 85c, a taker order of `stake` = 3% of the bankroll on that side. The replay buys each market once, pays Kalshi's taker fee, and holds the contract to its payout. Idle cash earns the bill rate.
- **Benchmark:** `cash`.
- **Parameters, fixed before the test and not tuned:** `days_to_close: 90`, `move: 0.05`, `low: 0.15`, `high: 0.85`, `stake: 0.03`. They are the family's first unit's, so that only the signal's quarter changes.

## The result expected, and what refutes it

- **Expected:** a mean excess over bills above 0 after fees, and the side bought winning more often than its mean price.
- **Refuted by:** a return a year at or below bills', a `rejected` verdict, or a Sharpe ratio over bills at or below 0. As for the other Kalshi GDP units, few fills would also leave the test without power: an exposure below the harness's least would say that the replay can't judge the claim, not that the claim is false.

## The test

`uv run python scripts/backtest.py kalshi-gdp-stock-prior-quarter --family`, on 2026-12-12. The contract replay ran on daily decisions from 2021-07-02 to 2026-12-12 (1,990 days). The parameters are the thesis's, fixed before the run. The family run also reran `kalshi-gdp-stock-quarter`, so each record counts the family's 2 trials.

## The result

- **Verdict:** `rejected`. A return of +2.8% a year against bills' +3.7% a year, a Sharpe ratio over bills of −0.31, and a drawdown of 7.9% (`backtests/kalshi-gdp-stock-prior-quarter.json`).
- **The checks that failed:** the deflated Sharpe ratio (0.055 against the level 0.95, over 2 trials), StepM, the excess after costs (−0.002% a day), and the position check (a mean gross exposure of 0.50%, under the least of 1%). In the market, the Sharpe ratio was −0.003 a day, with a PSR of 0.45 over 1,265 days.
- **Fills:** 95 of 4,611 orders filled at a later taker trade. The fees were 0.43% of the starting capital. A market with no fill on a day was ordered again the next day, so the orders count market-days, not markets.
- **The signal, quarter by quarter** (my own reading of `SPY`'s closes with the rule's `quarter_move`, not a harness check): the S&P 500 moved 5% or more in 17 of the 24 quarters from 2021 to 2026, up in 13 and down in 4. Three of the 4 falls were in a row: the first three quarters of 2022, when the index fell as the Federal Reserve raised rates. The BEA's advance estimates for the third and fourth quarters of 2022 were positive, so the no side bought on those two quarters bet against growth that came. The fall of the first quarter of 2025 (−4.7%), when the lead might have paid, was just short of the level.
- **After the source:** all 1,990 days are after Wolfers and Zitzewitz's publication, 2004-12-31, and the mean excess after that date is −0.002% a day, below 0. So the edge did not hold after the source.

**Did the thesis hold?** No. Each test of refutation is met: the return a year is below bills', the Sharpe ratio over bills is below 0, and the verdict is `rejected`. Unlike the family's first unit, the result fails on its returns, not only on the position check. The stock market's move in the quarter before gave the wrong side in 2022, when stocks fell on interest rates rather than on output. With the same rule on the same quarter's move, `kalshi-gdp-stock-quarter` earned +6.0% a year. So whatever edge the family has is in the shocks that hit stocks and output in the same quarter, not in a lead of one quarter.

## What the unit had to do without

- **Fills.** Kalshi's GDP markets trade little, and the replay fills an order only at a later taker trade on its side. The replay recorded 95 fills from 4,611 requests. The other 4,516 requests could include skipped repeats. The historical order book, in `wanted`, would fill at the quotes.
- **A long sample.** Kalshi's GDP markets start in 2021, so the sample holds about 20 quarters, and 4 falls of the signal, 3 of them in one year.
- **The index itself.** The rule reads `SPY`'s close, which isn't adjusted for dividends (#2527). That takes about 0.3% from each quarter's move, small against the 5% level.
- **A review of Fama (1990).** The lead of stock returns over output is the thesis's own step, as no page in `docs/literature/` reviews the paper yet.

## Literature

- #2526, already open: a review of Fama (1990), *Stock returns, expected returns, and real activity*. No new issue is needed.
- Wolfers and Zitzewitz (2004) is reviewed in `docs/literature/prediction-markets-survey.md`.
