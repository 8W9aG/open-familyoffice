# Buy the side of Kalshi's GDP markets that the stock market's move in the quarter before favours

Draw `draw-1212113309`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series settle in a day or a month, not a quarter. So this unit trades `KALSHI-GDP`, the draw's quarterly contract series. This thesis is committed before any code is written and before any backtest is run.

This unit is a new trial in the `kalshi-gdp-stock-quarter` family. That unit read the stock market's move in the same quarter that a GDP market resolves on. This unit reads the move in the quarter before it, which is fully known before the resolved quarter starts. The mechanism is close to the first unit's, so the deflated Sharpe ratio must count both trials, and the spec names the family.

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
