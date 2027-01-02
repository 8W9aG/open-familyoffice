# Buy the side of Kalshi's GDP markets that the 2-year Treasury yield's move in the quarter favours

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1217114729`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series settle in a day or a month, not a quarter. Each idea in section 8 of `docs/tickers/KALSHI-FED.md` already has a unit (`kalshi-fed-hike-follow`, `kalshi-fed-doubt-bill-lead`, `kalshi-fed-post-decision-follow`). So this unit trades `KALSHI-GDP`, the draw's other quarterly contract series. Its signal is the 2-year Treasury yield (FRED's `DGS2`), which no Kalshi GDP unit reads yet. This thesis is committed before any code is written and before any backtest is run.

## In brief

- **Claim:** Kalshi's GDP markets lag the 2-year Treasury yield's move over the quarter.
- **Rule:** After the yield moves 0.25 points in a quarter, buy that quarter's GDP markets on the side of the move, at 15c to 85c, within 90 days of the close, with 3% each.
- **Result:** Sharpe −0.46 and +2.6% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 7.2%; rejected.

## The claim

When the 2-year Treasury yield rose 0.25 points or more in a quarter, as far as its daily closes show it, that quarter's real GDP growth is more likely to beat Kalshi's thresholds than the GDP markets price. When it fell 0.25 points or more, growth is more likely to fall short. So buying yes after a rise and no after a fall, in each Kalshi GDP market on that quarter that closes within 90 days, at 15c to 85c as a taker, and holding to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **The bond market's running forecast.** The 2-year yield is the market's expected path of the policy rate over two years. It rises on news of strong demand and falls on news of weakness, each day, from a market much deeper than Kalshi's.
- **A thin market can lag a deep one.** Wolfers and Zitzewitz (2004) find that a prediction market responded to news with a lag relative to deeper markets (`docs/literature/prediction-markets-survey.md`). The 3,340 requests from `kalshi-gdp-stock-quarter` include repeats, so they cannot establish market depth.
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

## The test

`uv run python scripts/backtest.py kalshi-gdp-two-year-yield`, on 2026-12-17. The contract replay ran on daily decisions from 2021-07-02 to 2026-12-17 (1,995 days). The parameters are the thesis's, fixed before the run. The record counts 1 trial.

## The result

- **Verdict:** `rejected`. A return of +2.6% a year against bills' +3.7% a year, a Sharpe ratio of −0.46, and a drawdown of 7.2% (`backtests/kalshi-gdp-two-year-yield.json`).
- **The checks that failed:** the deflated Sharpe ratio (0.143 against the level 0.95, over 1 trial), StepM, and the excess after costs (−0.000029 a day). The in-market Sharpe ratio was −0.03 a day, with a PSR of 0.142 over 1,373 days in the market.
- **Fills:** 116 of 3,698 orders filled at a later taker trade. The fees were 0.77% of the starting capital. A market with no fill on a day was ordered again the next day, so the orders count market-days, not markets.

The breakdown below comes from the same rule and the same fills, read again with each fill recorded, through the replay of `scripts/gdp_stock_quarter_study.py` (my own script outside the repo, not a harness check). It is not a second trial.

- **Positions:** 116 positions in 18 GDP events (quarters), 110 settled. The side bought won 50 of the settled ones, 45%, at a mean price of 52c. The settled positions lost $6,611 on $28,603 paid, after fees, from a bankroll of $100,000.
- **The side:** 77 positions were yes, after a rise of the yield, and made $2,600. 33 were no, after a fall, and lost $9,211.
- **One quarter decides the loss.** The second quarter of 2025 lost $9,635, more than the whole loss. The yield fell after the April tariff announcement, so the rule bought no, but the advance estimate of GDP was strong, as imports fell back after the first quarter. The no side won 0 of 8. Without that quarter, the other 17 made $3,024.
- **The quarters that paid:** the first quarter of 2025 (no, 6 of 7 won, +$2,871), the third quarter of 2022 (yes, 3 of 4, +$1,754) and the fourth of 2022 (yes, 7 of 8, +$963). The worst after the second quarter of 2025 was the fourth quarter of 2023 (no, 1 of 8 won, −$2,106): the yield fell late in the quarter and growth was strong.
- **The risk named before the test.** In the first and second quarters of 2022, the yield rose and GDP fell. The yes side won 0 of 9 and lost $474, a small part of the loss, because few orders filled then.
- **After the source:** the spec has no `source`, so there is no split.

**Did the thesis hold?** No. Three tests of refutation are met: the verdict is `rejected`, the return a year is below bills', and the Sharpe ratio over bills is below 0. The side that the yield favoured won less often (45%) than its mean price (52c). The yes side made a small profit, but in quarters where the yield moved on trade policy or the Fed and not on demand, the market priced GDP better than the rule. A rule that dropped the second quarter of 2025 would be a choice after the test.

## What the unit had to do without

- **Fills at the quotes.** The replay fills an order only at a later taker trade on its side. The replay recorded 116 fills from 3,698 requests. The other 3,582 requests could include skipped repeats.
- **A split of the yield's move.** The 2-year yield moves on growth, inflation and the Fed's reaction. The rule can't tell which, and the quarters that lost were those where the move was not about demand.
- **Few quarters.** Kalshi's GDP markets start in 2021, so the test has 18 events with a settled position. Each quarter's positions win or lose together.

## The datasets that would make it better

The spec's `wanted` gives these:

- Kalshi's historical order book, for fills at the quotes.
- Breakeven inflation (FRED's `T5YIE`) to take the inflation part out of the yield's move, as a real yield. This is a new trial in a family, not a fix of this one.

## Literature

The thesis cites only Wolfers and Zitzewitz (2004), which `docs/literature/prediction-markets-survey.md` covers. The literature on the yield curve as a forecast of output is open as #1802 (Estrella and Mishkin, 1998), so this run opened no new issue.
