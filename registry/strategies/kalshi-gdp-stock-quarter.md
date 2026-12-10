# Buy the side of Kalshi's GDP markets that the stock market's move in the quarter favours

Draw `draw-1210090726`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series settle in a day or a month, not a quarter. So this unit trades `KALSHI-GDP`, the draw's quarterly contract series. Its signal is the S&P 500 index (FRED's `SP500`), a series that no strategy here reads yet. This thesis is committed before any code is written and before any backtest is run.

## The claim

When the S&P 500 rose 5% or more in a quarter, that quarter's real GDP growth is more likely to beat Kalshi's thresholds than the GDP markets price. When it fell 5% or more, growth is more likely to fall short. So buying yes after a rise and no after a fall, in each Kalshi GDP market on that quarter that closes within 90 days, at 15c to 85c as a taker, and holding to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **A deep market leads a thin one.** Wolfers and Zitzewitz (2004) find that a prediction market "responded to news about Iraq with a slight lag relative to deeper financial markets" (`docs/literature/prediction-markets-survey.md`). The stock market is the deepest market that prices the US economy each day. Kalshi's GDP markets are thin: `kalshi-gdp-nowcast` found no later taker trade for 3,020 of 3,138 orders.
- **Stock prices move with output.** Share prices discount firms' profits, and profits move with spending and output. So a quarter in which the index rose far is more likely to be a quarter of strong growth.
- **Who loses:** Kalshi GDP traders who price a quarter from the last print and from surveys, and who are slow to take in what the stock market says in the same quarter.

What is new here, against the other Kalshi GDP units: `kalshi-gdp-nowcast` read the Atlanta Fed's model, `kalshi-gdp-credit-spread` the bond market's credit spreads, and `kalshi-gdp-lending-standards` a survey of banks. This unit reads the stock market, and only over the quarter that each market resolves on, not over a fixed window.

## The sources

- **Main source:** Wolfers, J. and Zitzewitz, E. (2004). Prediction markets. NBER Working Paper 10504, May 2004, published in the *Journal of Economic Perspectives* 18(2), 107–126. Reviewed in `docs/literature/prediction-markets-survey.md`. **Sample end:** the paper states none, so none is given. **Published:** 2004. The page gives May 2004 with no day, so the `source` field gives the year. Kalshi's GDP markets start in 2021, so all of the backtest is after the source.
- The link from stock returns to output is a standard result, but no page in `docs/literature/` reviews a paper on it. This unattended run does not read the web, so the thesis cites no such paper. The write-up names one for a literature issue.

## What the dependency graph says

`registry/graphs/all.json` has no edge into or out of `KALSHI-GDP`, and no edge for FRED's `SP500`, and there is no research report `docs/tickers/KALSHI-GDP.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

Each day at the replay's decision time, read `SP500` as known then (`params["signals"]`).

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
