# Buy the side of Kalshi's GDP markets that the 2-year Treasury yield's move in the quarter favours

Draw `draw-1217114729`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series settle in a day or a month, not a quarter. Each idea in section 8 of `docs/tickers/KALSHI-FED.md` already has a unit (`kalshi-fed-hike-follow`, `kalshi-fed-doubt-bill-lead`, `kalshi-fed-post-decision-follow`). So this unit trades `KALSHI-GDP`, the draw's other quarterly contract series. Its signal is the 2-year Treasury yield (FRED's `DGS2`), which no Kalshi GDP unit reads yet. This thesis is committed before any code is written and before any backtest is run.

## The claim

When the 2-year Treasury yield rose 0.25 points or more in a quarter, as far as its daily closes show it, that quarter's real GDP growth is more likely to beat Kalshi's thresholds than the GDP markets price. When it fell 0.25 points or more, growth is more likely to fall short. So buying yes after a rise and no after a fall, in each Kalshi GDP market on that quarter that closes within 90 days, at 15c to 85c as a taker, and holding to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **The bond market's running forecast.** The 2-year yield is the market's expected path of the policy rate over two years. It rises on news of strong demand and falls on news of weakness, each day, from a market much deeper than Kalshi's.
- **A thin market can lag a deep one.** Wolfers and Zitzewitz (2004) find that a prediction market responded to news with a lag relative to deeper markets (`docs/literature/prediction-markets-survey.md`). Kalshi's GDP markets are thin: `kalshi-gdp-stock-quarter` found no later taker trade for 3,235 of its 3,340 orders.
- **The same signal worked on another release.** `kalshi-payrolls-two-year-yield`, which reads the yield's move over 28 days for Kalshi's payrolls markets, has the verdict `paper trade`. This unit asks if the yield carries news about output, not only about jobs.
- **Who loses:** Kalshi GDP traders who price a quarter from the last print or a survey, and who don't take in the bond market's move.

**A known risk, stated before the test.** The 2-year yield also moves with inflation and the Fed's reaction to it. In the first half of 2022 the yield rose by more than 2 points, while the advance estimates of GDP were negative. If the market priced that correctly, the rule loses on yes in those quarters. A rule that wins only outside 2022 is not the claim.

What is new here, against the other Kalshi GDP units: `kalshi-gdp-nowcast` read the Atlanta Fed's model, `kalshi-gdp-stock-quarter` the stock market, `kalshi-gdp-credit-spread` credit spreads, `kalshi-gdp-financial-conditions-downside` the NFCI, `kalshi-gdp-lending-standards` a survey of banks and `kalshi-gdp-industrial-production` the index of output. None reads Treasury yields. It is the same shape of rule as `kalshi-gdp-stock-quarter`, with the 2-year yield in place of share prices. It is a new idea, not a revision of that unit, so it names no `family`.

## The sources

- **Main source:** none with dates. No page in `docs/literature/` reviews a paper on the 2-year yield as a forecast of GDP, and this unattended run does not read the web. So the spec sets no `source`, and the backtest gives no split after a source.
- Wolfers, J. and Zitzewitz, E. (2004), reviewed in `docs/literature/prediction-markets-survey.md`, for the lag of a thin market. It supports the mechanism, not the signal, so the spec doesn't cite it.

## What the dependency graph says

`registry/graphs/all.json` (as of 2026-12-15) has `fred/DGS2` as a member, but `KALSHI-GDP` is not a member, so the graph has no edge into the GDP markets. There is no research report `docs/tickers/KALSHI-GDP.md` or `docs/tickers/DGS2.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

Each day at the replay's decision time, read `DGS2` as known then (`params["signals"]`).

- **The markets:** each open `KALSHI-GDP` market with a numeric threshold in its id (`kalshi_gdp_nowcast.threshold`), with a trade by the decision, that closes within `days_to_close` = 90 days.
- **The quarter:** the quarter that the market resolves on (`kalshi_gdp_nowcast.quarter_of`).
- **The change:** the newest yield known for a day in that quarter, less the yield of the last day before the quarter, in percentage points. With no day of the quarter known yet, or no day before it, the market gets no order.
- **The side:** after a change of `move` = +0.25 points or more, the side is yes. After a change of −0.25 points or less, the side is no. Otherwise there is no order.
- **The order:** when the side's last traded price is from `low` = 15c to `high` = 85c, a taker order of `stake` = 3% of the bankroll on that side. The replay buys each market once, pays Kalshi's taker fee, and holds the contract to its payout. Idle cash earns the bill rate.
- **Benchmark:** `cash`.
- **Parameters, fixed before the test and not tuned:** `days_to_close: 90`, `move: 0.25`, `low: 0.15`, `high: 0.85`, `stake: 0.03`. The band, the stake and the horizon are those of `kalshi-gdp-stock-quarter`. The move of 0.25 points in a quarter is one step of the policy rate.

## The result expected, and what refutes it

- **Expected:** a mean excess over bills above 0 after fees, and the side bought winning more often than its mean price.
- **Refuted by:** a return a year at or below bills', a `rejected` verdict, or a Sharpe ratio over bills at or below 0. Also refuted if the gain comes from one quarter alone. As for the other Kalshi GDP units, few fills would also leave the test without power: an exposure below the harness's least would say that the replay can't judge the claim, not that the claim is false.
