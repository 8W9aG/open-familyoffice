# Buy the side of Kalshi's GDP markets that copper's move in the quarter favours

Draw `draw-1219103610`: an explore draw for a daily strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin ideas in `docs/tickers/POLYMARKET-BTC-MONTHLY.md` need each market's strike, which the store doesn't keep, or were tested already. `KALSHI-GDP` is among the draw's suggested tickers. Its signal is copper, the COMEX front-month future (`yahoo-finance`'s `HG=F`), which no prediction-market strategy reads yet. The draw's suggested signal `norgate-futures` is a paid dataset that the project doesn't hold, so the rule reads Yahoo's front month in its place. The rule decides each day and holds each contract to its payout, as `kalshi-payrolls-two-year-yield` does at the daily horizon. This thesis is committed before any code is written and before any backtest is run.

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
