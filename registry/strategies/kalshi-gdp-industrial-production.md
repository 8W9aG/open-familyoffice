# Buy the side of Kalshi's GDP markets that industrial production in the quarter favours

Draw `draw-1217111052`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series settle in a day or a month, not a quarter. So this unit trades `KALSHI-GDP`, the draw's quarterly contract series. Its signal is the Federal Reserve's index of industrial production (FRED's `INDPRO`), which no Kalshi strategy here reads yet. This thesis is committed before any code is written and before any backtest is run.

## The claim

When US industrial production rose 1% or more in a quarter, as far as its monthly releases show it, that quarter's real GDP growth is more likely to beat Kalshi's thresholds than the GDP markets price. When it fell 1% or more, growth is more likely to fall short. So buying yes after a rise and no after a fall, in each Kalshi GDP market on that quarter that closes within 90 days, at 15c to 85c as a taker, and holding to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **Hard data on output in the quarter.** The Federal Reserve publishes industrial production about two weeks after each month. Manufacturing, mining and utilities are a small share of GDP, but they are its most cyclical part. So the index's change in the quarter, from one to three months of it, tells something about the quarter's output before the BEA's advance estimate.
- **A thin market can lag a public release.** Wolfers and Zitzewitz (2004) find that a prediction market responded to news with a lag relative to deeper markets (`docs/literature/prediction-markets-survey.md`). Kalshi's GDP markets are thin: `kalshi-gdp-stock-quarter` found no later taker trade for 3,235 of its 3,340 orders.
- **Who loses:** Kalshi GDP traders who price a quarter from the last print, from surveys or from a headline nowcast, and who don't take in the monthly data on output.

What is new here, against the other Kalshi GDP units: `kalshi-gdp-nowcast` read the Atlanta Fed's model, `kalshi-gdp-stock-quarter` the stock market, `kalshi-gdp-credit-spread` credit spreads, `kalshi-gdp-financial-conditions-downside` the NFCI and `kalshi-gdp-lending-standards` a survey of banks. This unit reads one hard monthly measure of output, over the quarter that each market resolves on. It is the same shape of rule as `kalshi-gdp-stock-quarter`, the one Kalshi GDP unit with a `paper trade` verdict, with output in place of share prices. It is a new idea, not a revision of that unit, so it names no `family`.

## The sources

- **Main source:** none with dates. Bridge equations, which map monthly industrial production into quarterly GDP, are a standard method of nowcasting. But no page in `docs/literature/` reviews a paper on them, and this unattended run does not read the web. So the spec sets no `source`, and the backtest gives no split after a source. The write-up names a paper for a literature issue.
- Wolfers, J. and Zitzewitz, E. (2004), reviewed in `docs/literature/prediction-markets-survey.md`, for the lag of a thin market. It supports the mechanism, not the signal, so the spec doesn't cite it.

## What the dependency graph says

`registry/graphs/all.json` (as of 2026-12-15) has `fred/INDPRO` as a member, but `KALSHI-GDP` is not a member, so the graph has no edge into the GDP markets. There is no research report `docs/tickers/KALSHI-GDP.md` or `docs/tickers/INDPRO.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

Each day at the replay's decision time, read `INDPRO` as known then (`params["signals"]`, its newest vintage of each month).

- **The markets:** each open `KALSHI-GDP` market with a numeric threshold in its id (`kalshi_gdp_nowcast.threshold`), with a trade by the decision, that closes within `days_to_close` = 90 days.
- **The quarter:** the quarter that the market resolves on (`kalshi_gdp_nowcast.quarter_of`).
- **The change:** the log of the newest value known for a month in that quarter, less the log of the value for the last month before the quarter. With no month of the quarter known yet, or no month before it, the market gets no order.
- **The side:** after a change of `move` = +1% or more (as a log change, 0.01), the side is yes. After a change of −1% or less, the side is no. Otherwise there is no order.
- **The order:** when the side's last traded price is from `low` = 15c to `high` = 85c, a taker order of `stake` = 3% of the bankroll on that side. The replay buys each market once, pays Kalshi's taker fee, and holds the contract to its payout. Idle cash earns the bill rate.
- **Benchmark:** `cash`.
- **Parameters, fixed before the test and not tuned:** `days_to_close: 90`, `move: 0.01`, `low: 0.15`, `high: 0.85`, `stake: 0.03`. The band, the stake and the horizon are those of `kalshi-gdp-stock-quarter`. The move of 1% in a quarter is about 4% a year, a large change for this index outside 2020.

## The result expected, and what refutes it

- **Expected:** a mean excess over bills above 0 after fees, and the side bought winning more often than its mean price.
- **Refuted by:** a return a year at or below bills', a `rejected` verdict, or a Sharpe ratio over bills at or below 0. As for the other Kalshi GDP units, few fills would also leave the test without power: an exposure below the harness's least would say that the replay can't judge the claim, not that the claim is false.
