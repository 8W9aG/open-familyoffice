# Buy the side of Kalshi's GDP markets that industrial production in the quarter favours

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1217111052`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series settle in a day or a month, not a quarter. So this unit trades `KALSHI-GDP`, the draw's quarterly contract series. Its signal is the Federal Reserve's index of industrial production (FRED's `INDPRO`), which no Kalshi strategy here reads yet. This thesis is committed before any code is written and before any backtest is run.

## In brief

- **Claim:** Kalshi's GDP markets lag the change in industrial production over the quarter.
- **Rule:** After the index moves 1% in a quarter, buy that quarter's GDP markets on the side of the move, at 15c to 85c, within 90 days of the close, with 3% each.
- **Result:** Sharpe −0.41 and +3.5% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 1.2%; rejected.

## The claim

When US industrial production rose 1% or more in a quarter, as far as its monthly releases show it, that quarter's real GDP growth is more likely to beat Kalshi's thresholds than the GDP markets price. When it fell 1% or more, growth is more likely to fall short. So buying yes after a rise and no after a fall, in each Kalshi GDP market on that quarter that closes within 90 days, at 15c to 85c as a taker, and holding to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **Hard data on output in the quarter.** The Federal Reserve publishes industrial production about two weeks after each month. Manufacturing, mining and utilities are a small share of GDP, but they are its most cyclical part. So the index's change in the quarter, from one to three months of it, tells something about the quarter's output before the BEA's advance estimate.
- **A thin market can lag a public release.** Wolfers and Zitzewitz (2004) find that a prediction market responded to news with a lag relative to deeper markets (`docs/literature/prediction-markets-survey.md`). The 3,340 requests from `kalshi-gdp-stock-quarter` include repeats, so they cannot establish market depth.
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

## The test

`uv run python scripts/backtest.py kalshi-gdp-industrial-production`, on 2026-12-17. The contract replay ran on daily decisions from 2021-07-02 to 2026-12-17 (1,995 days). The parameters are the thesis's, fixed before the run. The record counts 1 trial.

## The result

- **Verdict:** `rejected`. A return of +3.5% a year against bills' +3.7% a year, a Sharpe ratio of −0.41, and a drawdown of 1.2% (`backtests/kalshi-gdp-industrial-production.json`).
- **The checks that failed:** the deflated Sharpe ratio (0.169 against the level 0.95, over 1 trial), StepM, and the excess after costs (−0.0007% a day). The in-market Sharpe ratio was −0.06 a day, with a PSR of 0.170 over 399 days in the market.
- **Fills:** 49 of 738 orders filled at a later taker trade. The fees were 0.13% of the starting capital. A market with no fill on a day was ordered again the next day, so the orders count market-days, not markets.

The breakdown below comes from the same rule and the same fills, read again with each fill recorded, through the replay of `scripts/gdp_stock_quarter_study.py` (my own script, not a harness check). It is not a second trial.

- **Positions:** 49 positions in 12 GDP events (quarters), all settled. The side bought won 21 of them, 43%, at a mean price of 56c. The positions lost 29% of their cost, after fees.
- **The side:** 44 positions were yes, after a rise of the index, and lost money. Only one quarter, the fourth of 2022, gave a fall of 1% or more: 5 positions on no, which made a small profit.
- **The worst quarters:** the first quarter of 2025 lost $1,704, more than the whole loss of $1,675: the other quarters together made a small profit. Industrial production rose in the quarter, but the advance estimate of GDP was negative: imports came in ahead of the tariffs. The yes side won 1 of 6. In the first and second quarters of 2022, the index rose and GDP fell, by inventories and trade. The yes side won 0 of 9.
- **The quarters that paid:** the third quarter of 2023 (6 of 6 won) and the fourth quarter of 2021 (3 of 4 won).
- **After the source:** the spec has no `source`, so there is no split.

**Did the thesis hold?** No. Two tests of refutation are met: the return a year is below bills', and the Sharpe ratio over bills is below 0. The side that industrial production favoured won less often (43%) than its mean price (56c). It passes the position check, so the replay judged it on its 49 bets, and the test has some power. In the quarters where the change of output and the GDP print disagreed, trade and inventories made the difference, and the market priced them better than this rule.

## What the unit had to do without

- **Fills at the quotes.** The replay fills an order only at a later taker trade on its side. The replay recorded 49 fills from 738 requests. The other 689 requests could include skipped repeats.
- **The other parts of GDP.** Industrial production is a small share of GDP. The quarters that lost were quarters of large moves in net exports and inventories, which the rule doesn't read.
- **Few quarters.** Kalshi's GDP markets start in 2021, so the test has 12 events. Only one gave the no side.

## The datasets that would make it better

The spec's `wanted` gives these:

- Kalshi's historical order book, for fills at the quotes.
- The Census Bureau's advance report on international trade in goods, through FRED, to read net exports beside output.

## The literature issues opened

- Giannone, Reichlin and Small (2008), on nowcasting GDP from monthly data releases, for the bridge from monthly output to the quarter: #3376.
