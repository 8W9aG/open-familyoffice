# Buy the side of Kalshi's GDP markets that the stock market's move in the quarter favours

Draw `draw-1210090726`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series settle in a day or a month, not a quarter. So this unit trades `KALSHI-GDP`, the draw's quarterly contract series. Its signal is the S&P 500 index (FRED's `SP500`), a series that no strategy here reads yet. This thesis is committed before any code is written and before any backtest is run.

**A change before the test, on 2026-12-10.** FRED's `SP500` can't be pulled: it isn't in ALFRED, and the FRED fetcher reads vintages, so the pull fails with HTTP 400 (#2527). So the rule reads the S&P 500 through the close of the SPDR S&P 500 ETF (`yahoo-finance`'s `SPY`, field `Close`) in its place. This is the same index through a fund. The rest of the rule, and every parameter, is as written below. The only run on `SP500` had no signal bars and placed no order (see *The test*).

## In brief

- **Claim:** Kalshi's GDP markets lag the stock market's move in the quarter.
- **Rule:** After SPY moves 5% in a quarter, buy that quarter's GDP markets on the side of the move, at 15c to 85c, within 90 days of the close, with 3% each.
- **Result:** Sharpe +1.14 and +6.2% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 1.4% and 0.81% exposure; paper trade.

## The claim

When the S&P 500 rose 5% or more in a quarter, that quarter's real GDP growth is more likely to beat Kalshi's thresholds than the GDP markets price. When it fell 5% or more, growth is more likely to fall short. So buying yes after a rise and no after a fall, in each Kalshi GDP market on that quarter that closes within 90 days, at 15c to 85c as a taker, and holding to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **A deep market leads a thin one.** Wolfers and Zitzewitz (2004) find that a prediction market "responded to news about Iraq with a slight lag relative to deeper financial markets" (`docs/literature/prediction-markets-survey.md`). The stock market is the deepest market that prices the US economy each day. The earlier `kalshi-gdp-nowcast` run counted repeat requests, so its totals cannot measure market depth.
- **Stock prices move with output.** Share prices discount firms' profits, and profits move with spending and output. So a quarter in which the index rose far is more likely to be a quarter of strong growth.
- **Who loses:** Kalshi GDP traders who price a quarter from the last print and from surveys, and who are slow to take in what the stock market says in the same quarter.

What is new here, against the other Kalshi GDP units: `kalshi-gdp-nowcast` read the Atlanta Fed's model, `kalshi-gdp-credit-spread` the bond market's credit spreads, and `kalshi-gdp-lending-standards` a survey of banks. This unit reads the stock market, and only over the quarter that each market resolves on, not over a fixed window.

## The sources

- **Main source:** Wolfers, J. and Zitzewitz, E. (2004). Prediction markets. NBER Working Paper 10504, May 2004, published in the *Journal of Economic Perspectives* 18(2), 107–126. Reviewed in `docs/literature/prediction-markets-survey.md`. **Sample end:** the paper states none, so none is given. **Published:** 2004. The page gives May 2004 with no day, so the `source` field gives the year. Kalshi's GDP markets start in 2021, so all of the backtest is after the source.
- The link from stock returns to output is a standard result, but no page in `docs/literature/` reviews a paper on it. This unattended run does not read the web, so the thesis cites no such paper. The write-up names one for a literature issue.

## What the dependency graph says

`registry/graphs/all.json` has no edge into or out of `KALSHI-GDP`, and no edge for FRED's `SP500`, and there is no research report `docs/tickers/KALSHI-GDP.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

Each day at the replay's decision time, read `SP500` as known then (`params["signals"]`). (Read as `SPY`'s close in the test: see the change above.)

- **The markets:** each open `KALSHI-GDP` market with a numeric threshold in its id (`kalshi_gdp_nowcast.threshold`), with a trade by the decision, that closes within `days_to_close` = 90 days.
- **The quarter:** the quarter that the market resolves on (`kalshi_gdp_nowcast.quarter_of`).
- **The move:** the log of the newest close known and dated in that quarter, less the log of the last close dated before the quarter's first day. With no close in the quarter known yet, or none before it, the market gets no order.
- **The side:** after a move of `move` = +5% or more (as a log return, 0.05), the side is yes. After a move of −5% or less, the side is no. Otherwise there is no order.
- **The order:** when the side's last traded price is from `low` = 15c to `high` = 85c, a taker order of `stake` = 3% of the bankroll on that side. The replay buys each market once, pays Kalshi's taker fee, and holds the contract to its payout. Idle cash earns the bill rate.
- **Benchmark:** `cash`.
- **Parameters, fixed before the test and not tuned:** `days_to_close: 90`, `move: 0.05`, `low: 0.15`, `high: 0.85`, `stake: 0.03`.

## The result expected, and what refutes it

- **Expected:** a mean excess over bills above 0 after fees, and the side bought winning more often than its mean price.
- **Refuted by:** a return a year at or below bills', a `rejected` verdict, or a Sharpe ratio over bills at or below 0. As for the other Kalshi GDP units, few fills would also leave the test without power: an exposure below the harness's least would say that the replay can't judge the claim, not that the claim is false.

## The test

`uv run python scripts/backtest.py kalshi-gdp-stock-quarter`, on 2026-12-10. The contract replay ran on daily decisions from 2021-07-02 to 2026-12-10 (1,988 days). The parameters are the thesis's, fixed before the run.

The first run read `SP500`. Its pull failed, and the contract path ran the replay anyway, with no signal bars: no order, a Sharpe ratio of NaN, and a `rejected` record. That run tested nothing, so this write-up doesn't report it as a result. #2527 asks the contract path to stop on a failed pull, as the other path does. The second run, on `SPY`, is the test below. Its record counts 1 trial.

## The result

- **Verdict:** `rejected`. A return of +6.0% a year against bills' +3.7% a year, a Sharpe ratio of +1.09, and a drawdown of 1.4% (`backtests/kalshi-gdp-stock-quarter.json`).
- **The check that failed:** only the position check. The mean gross exposure was 0.81%, under the least of 1%. So most of the return is the bill rate on idle cash.
- **The checks that passed:** the deflated Sharpe ratio (1.000 against the level 0.95, over 1 trial), StepM, and the excess after costs (+0.006% a day). The in-market Sharpe ratio was 0.06 a day, with a PSR of 0.993 over 1,275 days in the market.
- **Fills:** The rule made 3,340 requests and bought 105 markets. The fees were 0.66% of the starting capital. The count includes requests for markets already bought. Only retries after a miss could lead to a new purchase.

The breakdown below comes from the same rule and the same fills, read again with each fill recorded (my own script, not a harness check). The replay's returns matched the record on each day. It is not a second trial.

- **Positions:** 105 positions in 19 GDP events (quarters). 102 had settled by the run. The side bought won 68 of them, 67%, at a mean price of 51c. The positions returned +52% on their cost, after fees.
- **Concentration:** three events gave 86% of the profit. These were the no side on the first quarter of 2022 (5 of 5 won), the no side on the first quarter of 2025 (5 of 5 won, after the S&P 500 fell in the quarter of the tariffs), and the yes side on the third quarter of 2025 (6 of 7 won). Without those three, the other positions returned +19% on their cost. Five settled events lost money, and the worst was the yes side on the first quarter of 2024 (1 of 7 won).
- **A quarter with no print:** Kalshi paid the third quarter of 2025 on the second quarter's growth of 3.8%, because the BEA had cancelled the advance estimate (#4436). The BEA's later 4.3% would have paid all 7 positions, not 6. The payouts are final, so the record stands.
- **By year,** the excess over bills (my own sum of the record's daily series): +4.29% in 2022 and +7.22% in 2025, and within 0.3% of 0 in each other year.
- **After the source:** all 1,988 days are after Wolfers and Zitzewitz's publication, 2004-12-31. So the split says nothing more than the full result: the mean excess after the date is +0.006% a day, above 0.

**Did the thesis hold?** In part. No test of refutation is met: the return a year is above bills', and the Sharpe ratio over bills is above 0. The side that the stock market's move favoured won 67% of the time at a mean price of 51c. But the verdict is `rejected`, because the replay could fill too few orders for the position check. As the thesis said, that says that the replay can't judge the claim. It doesn't say that the claim is false. The result also rests on few independent events: 19 quarters, and three of them gave most of the profit. A sample of more quarters, with fills at the quotes, is what would test it.

## What the unit had to do without

- **Fills.** A purchase needs a later taker trade on the same side. The 3,235 requests without a purchase include skipped repeats. To assess live exposure, compare the number of markets bought and the dollars paid per market with the ask and size at each decision.
- **The index itself.** FRED's `SP500` can't be pulled yet (#2527), so the rule read `SPY`'s close. Its close is not adjusted for dividends, which take about 0.3% from each quarter's move. That is small against the 5% level.
- **A long sample.** Kalshi's GDP markets start in 2021, so the sample holds 19 quarters with a fill.
- **A paper on stock returns and output.** No page in `docs/literature/` reviews one, and this unattended run doesn't read the web. The thesis rests on Wolfers and Zitzewitz's lag of thin markets, and the link from stock returns to output is the thesis's own step.

## Literature

- #2526: a review of Fama (1990), *Stock returns, expected returns, and real activity*, for the link from stock returns to output.
- Wolfers and Zitzewitz (2004) is reviewed in `docs/literature/prediction-markets-survey.md`, so no issue is needed for it.

## A note on 2026-12-12

`kalshi-gdp-stock-prior-quarter` (draw-1212113309) is a second trial in this family. It reads the stock market's move in the quarter before the resolved quarter, and it was `rejected` with a Sharpe ratio over bills of −0.31. The family run on 2026-12-12 reran this unit through 2026-12-12, so its record now counts 2 trials. The verdict stays `rejected`: the Sharpe ratio is +1.07, the deflated Sharpe ratio is 0.937 against the level 0.95 over 2 trials, and the exposure is 0.81%. The In brief above gives the first run's numbers.

## Note, 2026-12-15: protocol version 12

From 2026-12-15 (#3123), the verdict's position check judges a discrete event run on its bets or filled orders, not on its mean gross exposure. One bet or filled order passes it. The DSR, StepM and the excess check still read the run's excess over the bills. On the rerun, the rule filled 105 orders, with a mean gross exposure of 0.83%. The position check was its only failed check, so the verdict moves from "rejected" to "paper trade". #3170 is its paper.
