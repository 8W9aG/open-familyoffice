# Buy the side of Kalshi's GDP markets that copper's move in the quarter favours

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1219103610`: an explore draw for a daily strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin ideas in `docs/tickers/POLYMARKET-BTC-MONTHLY.md` need each market's strike, which the store doesn't keep, or were tested already. `KALSHI-GDP` is among the draw's suggested tickers. Its signal is copper, the COMEX front-month future (`yahoo-finance`'s `HG=F`), which no prediction-market strategy reads yet. The draw's suggested signal `norgate-futures` is a paid dataset that the project doesn't hold, so the rule reads Yahoo's front month in its place. The rule decides each day and holds each contract to its payout, as `kalshi-payrolls-two-year-yield` does at the daily horizon. This thesis is committed before any code is written and before any backtest is run.

## In brief

- **Claim:** Kalshi's GDP markets lag copper's move in the quarter that they resolve on.
- **Rule:** After copper moves 7.5% in a quarter, buy that quarter's GDP markets on the side of the move, at 15c to 85c, within 90 days of the close, with 3% each.
- **Result:** Sharpe −0.60 and +1.5% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 11.6%; rejected.

## The claim

When copper rose 7.5% or more in a quarter, that quarter's US real GDP growth is more likely to beat Kalshi's thresholds than the GDP markets price. When it fell 7.5% or more, growth is more likely to fall short. So buying yes after a rise and no after a fall, in each Kalshi GDP market on that quarter that closes within 90 days, at 15c to 85c as a taker, and holding to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **A deep market leads a thin one.** Wolfers and Zitzewitz (2004) find that a prediction market "responded to news about Iraq with a slight lag relative to deeper financial markets" (`docs/literature/prediction-markets-survey.md`). COMEX copper trades about 24 hours a day and prices industrial demand each day. Kalshi's GDP markets are thin: `kalshi-gdp-nowcast` found no later taker trade for 3,020 of 3,138 orders.
- **Copper moves with output.** Copper goes into building, wiring, machines and cars. Buyers of copper buy more when factories and builders are busy, so its price rises with the demand for goods. Traders call it "Dr. Copper" for this reason. Copper also moves with China's demand and with the dollar, so it is a noisy reading of US output.
- **Who loses:** Kalshi GDP traders who price a quarter from the last print and from surveys, and who are slow to take in what the commodity market says in the same quarter.

What is new here, against the other Kalshi GDP units: `kalshi-gdp-stock-quarter` read the stock market over the resolved quarter, `kalshi-gdp-industrial-production` the Fed's index of output, and `kalshi-gdp-credit-spread` the bond market. This unit reads a commodity, a market that prices the demand for goods and not firms' profits. Copper and stocks often move together, so its trades may overlap with `kalshi-gdp-stock-quarter`'s. The write-up compares the two.

## The sources

- **Main source:** Wolfers, J. and Zitzewitz, E. (2004). Prediction markets. NBER Working Paper 10504, May 2004, published in the *Journal of Economic Perspectives* 18(2), 107–126. Reviewed in `docs/literature/prediction-markets-survey.md`. **Sample end:** the paper states none, so none is given. **Published:** 2004. The page gives no day, so the `source` field gives the year. Kalshi's GDP markets start in 2021, so all of the backtest is after the source.
- The link from copper's price to output is a practitioners' rule of thumb. No page in `docs/literature/` reviews a paper on it. This unattended run does not read the web, so the thesis cites no such paper. The write-up names one for a literature issue.

## What the dependency graph says

`registry/graphs/all.json` has no edge into or out of `KALSHI-GDP`, and there is no research report `docs/tickers/KALSHI-GDP.md`. The graph has `yahoo-finance/HG=F` as a member. `registry/graphs/suggested-edges.json` has only edges into copper, from stocks such as FCX and LRCX at a lag of one day, and none from copper to a GDP series. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

Each day at the replay's decision time, read the daily close of `HG=F` (field `Close`) as known then (`params["signals"]`).

- **The markets:** each open `KALSHI-GDP` market with a numeric threshold in its id (`kalshi_gdp_nowcast.threshold`), with a trade by the decision, that closes within `days_to_close` = 90 days.
- **The quarter:** the quarter that the market resolves on (`kalshi_gdp_nowcast.quarter_of`).
- **The move:** the log of the newest close known and dated in that quarter, less the log of the last close dated before the quarter's first day (`kalshi_gdp_stock_quarter.quarter_move`). With no close in the quarter known yet, or none before it, the market gets no order.
- **The side:** after a move of `move` = +7.5% or more (as a log return, 0.075), the side is yes. After a move of −7.5% or less, the side is no. Otherwise there is no order. The level is set before the test from the stock unit's 5%: copper's daily moves are about 1.5 times as large as the S&P 500's, so 1.5 × 5% = 7.5%.
- **The order:** when the side's last traded price is from `low` = 15c to `high` = 85c, a taker order of `stake` = 3% of the bankroll on that side. The replay buys each market once, pays Kalshi's taker fee, and holds the contract to its payout. Idle cash earns the bill rate.
- **Benchmark:** `cash`.
- **Parameters, fixed before the test and not tuned:** `days_to_close: 90`, `move: 0.075`, `low: 0.15`, `high: 0.85`, `stake: 0.03`.

## The result expected, and what refutes it

- **Expected:** a mean excess over bills above 0 after fees, and the side bought winning more often than its mean price.
- **Refuted by:** a return a year at or below bills', a `rejected` verdict, or a Sharpe ratio over bills at or below 0. Few fills would leave the test without power: fewer than 40 filled orders says that the replay can't judge the claim, not that the claim is false.

## The test

`uv run python scripts/backtest.py kalshi-gdp-copper-quarter`, on 2026-12-19. The contract replay ran on daily decisions from 2021-07-02 to 2026-12-19 (1,997 days). The parameters are the thesis's, fixed before the run. The record counts 1 trial.

## The result

- **Verdict:** `rejected`. A return of +1.5% a year against bills' +3.7% a year, a Sharpe ratio of −0.60, and a drawdown of 11.6% (`backtests/kalshi-gdp-copper-quarter.json`).
- **The checks that failed:** the deflated Sharpe ratio (0.081 against the level 0.95, over 1 trial), StepM, and the excess after costs (−0.000059 a day). The in-market Sharpe ratio was −0.04 a day, with a PSR of 0.081 over 1,431 days in the market. The position check passed, with 109 filled orders.
- **Fills:** 109 of 3,653 orders filled at a later taker trade. The fees were 0.96% of the starting capital. A market with no fill on a day was ordered again the next day, so the orders count market-days, not markets.

The breakdown below comes from the same rule and the same fills. A scratch script outside the repo replayed them again and recorded each settlement. It is not a second trial.

- **Positions:** 104 positions settled, in 17 GDP quarters. The side bought won 39 of them, 38%. The mean return on each position's cost was −44%. The settled positions lost $13,256 after fees, from a bankroll of $100,000. Idle cash earned the bill rate, so the bankroll still gained 8.3% in total, against bills' 22.2%.
- **The side:** in the 10 quarters where copper rose, the rule bought yes: 62 positions, 26 won, −$4,138. In the 7 quarters where it fell, it bought no: 42 positions, 13 won, −$9,119. Both sides lost.
- **The worst quarters are in 2025 and 2026.** The second quarter of 2025 (no, 3 of 12 won) lost $9,747. Copper fell in that quarter, but the advance estimate of GDP was strong. The fourth quarter of 2025 (yes, 2 of 12 won) lost $3,735, and the first quarter of 2025 (yes, 1 of 9 won) lost $2,710: copper rose and growth fell short. Without the second quarter of 2025, the other 16 quarters still lost $3,509. So the loss isn't one quarter's alone.
- **The quarters that paid:** the second quarter of 2022 (no, 4 of 4 won, +$1,779), the third quarter of 2026 (yes, 4 of 6, +$1,799) and the fourth of 2022 (yes, 6 of 8, +$841). In the quarters up to the end of 2024, the rule made $2,825 in total. In the quarters from 2025, it lost $16,082.
- **Against the stock market.** `kalshi-gdp-stock-quarter` uses the same rule on SPY's move, and it made +6.0% a year with a Sharpe ratio of +1.09. This write-up doesn't compare the two rules' sides quarter by quarter.
- **After the source:** the source was published in 2004, so all 1,997 days are after it. There, the Sharpe ratio was +0.42 against bills' +3.38, and the mean excess was −0.006% a day. The edge didn't hold after the source.

**Did the thesis hold?** No. All three tests of refutation are met: the verdict is `rejected`, the return a year is below bills', and the Sharpe ratio over bills is below 0. The side that copper favoured won only 38% of the time. Copper moves with China's demand, with the dollar and with US trade policy, and from 2025 these moves didn't match US output. A possible cause, not tested here: COMEX copper traded at a premium to world prices while traders expected a US tariff on copper in 2025, so the US future moved on trade policy more than on demand. A rule that left out 2025 would be a choice after the test.

## What the unit had to do without

- **A world copper price.** The rule reads Yahoo's COMEX front month (`HG=F`). Its roll is not adjusted in the signal, but the roll gaps are small against a 7.5% move. COMEX is a US market. The London Metal Exchange's price is the world benchmark, and it is less affected by US tariffs.
- **The order book.** As for the other Kalshi GDP units, 3,544 of 3,653 orders found no later taker trade on their side. So the test reads 109 fills, not the market's full book.
- **A paid futures history.** The draw suggested `norgate-futures`, which the project doesn't hold.

## Literature

No literature issue is opened. The main source, Wolfers and Zitzewitz (2004), is reviewed in `docs/literature/prediction-markets-survey.md`. The link from copper's price to output is cited here as a rule of thumb, with no paper. This unattended run does not read the web, so it names no paper for a review.
