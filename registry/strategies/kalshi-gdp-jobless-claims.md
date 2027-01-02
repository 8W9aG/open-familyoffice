# Buy the side of Kalshi's GDP markets that jobless claims in the quarter favour

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1219090033`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series settle in a day or a month, not a quarter. The `KALSHI-FED` ideas about trading already have units (`kalshi-fed-hike-follow`, `kalshi-fed-doubt-bill-lead`, `kalshi-fed-post-decision-follow`). So this unit trades `KALSHI-GDP`, which the draw also suggests. Its signal is weekly initial claims for unemployment insurance (FRED's `ICSA`), which no Kalshi GDP unit reads yet. This thesis is committed before any code is written and before any backtest is run.

## In brief

- **Claim:** Kalshi's GDP markets give too little weight to weekly jobless claims in the quarter.
- **Rule:** When a quarter's mean claims are 3% from the 13 weeks before it, buy that quarter's GDP markets, yes on a fall and no on a rise, at 15c to 85c, within 90 days of the close, with 3% each.
- **Result:** Sharpe −0.52 and +2.6% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 5.3%; rejected.

## The claim

When initial claims in a quarter run 3% or more below the 13 weeks before it, that quarter's real GDP growth is more likely to beat Kalshi's thresholds than the GDP markets price. When claims run 3% or more above, growth is more likely to fall short. So buying yes after a fall of claims and no after a rise, in each Kalshi GDP market on that quarter that closes within 90 days, at 15c to 85c as a taker, and holding to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **Lay-offs move with output.** Firms lay off workers when sales fall. So a quarter with more new claims is more likely to be a quarter of weak growth.
- **Claims are early.** The Department of Labor publishes each week's claims on the Thursday after it. All 13 weeks of a quarter are public about three weeks before the advance estimate of its GDP.
- **A thin market can be slow.** Wolfers and Zitzewitz (2004) find that a prediction market responded to news with a lag relative to deeper markets (`docs/literature/prediction-markets-survey.md`). The 3,698 requests from `kalshi-gdp-two-year-yield` include repeats, so they cannot establish market depth.
- **Who loses:** Kalshi GDP traders who price a quarter from the last print or a headline forecast, and who give a weekly count of lay-offs too little weight.

**Known risks, stated before the test.**

- Claims count lay-offs only. Trade and inventories move the advance estimate from quarter to quarter, and claims don't see them. In the first quarters of 2022 and 2025, imports pulled GDP down while few workers lost jobs.
- Claims are among the most watched US releases, so the prices may hold them already.
- `kalshi-payrolls-claims` read the same series for Kalshi's payrolls markets and was `rejected` (Sharpe −0.47). That result counts against this thesis. This unit asks a different question: output over a whole quarter, not jobs in one month.

What is new here, against the other Kalshi GDP units: they read the Atlanta Fed's model, share prices, credit spreads, financial conditions, a survey of banks, industrial production and the 2-year yield. None reads the labour market. It is a new idea, not a revision of one of them, so it names no `family`.

## The sources

- **Main source:** Gavin, W. T. and Kliesen, K. L. (2002), "Unemployment insurance claims and economic activity", Federal Reserve Bank of St. Louis *Review* 84(3), 15–28. Its review is open as #2281, and only its abstract was read, for `kalshi-payrolls-claims`. The abstract says that claims "help to predict changes in monthly labor variables". **Sample end:** not known from the abstract, so none is given. **Published:** 2002. All of the backtest is after it, because Kalshi's GDP markets start in 2021.
- The abstract gives no sign, size or window. The sign, the windows and the 3% level are this unit's own choice. The paper doesn't test a prediction market.

## What the dependency graph says

`registry/graphs/all.json` has `fred/ICSA` as a member, but `KALSHI-GDP` is not a member, so the graph has no edge into the GDP markets. There is no research report `docs/tickers/KALSHI-GDP.md` or `docs/tickers/ICSA.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

Each day at the replay's decision time, read `ICSA` as known then (`params["signals"]`), from its vintages. `ICSA` dates each week by its Saturday.

- **The markets:** each open `KALSHI-GDP` market with a numeric threshold in its id (`kalshi_gdp_nowcast.threshold`), with a trade by the decision, that closes within `days_to_close` = 90 days.
- **The quarter:** the quarter that the market resolves on (`kalshi_gdp_nowcast.quarter_of`).
- **The change:** the mean of the weeks known and dated in that quarter, over the mean of the last `base_weeks` = 13 weeks dated before the quarter, less 1. With fewer than `min_weeks` = 4 weeks of the quarter known, or fewer than 13 weeks before it, the market gets no order.
- **The side:** after a change of −`move` = −3% or less, the side is yes. After a change of +3% or more, the side is no. Otherwise there is no order.
- **The order:** when the side's last traded price is from `low` = 15c to `high` = 85c, a taker order of `stake` = 3% of the bankroll on that side. The replay buys each market once, pays Kalshi's taker fee, and holds the contract to its payout. Idle cash earns the bill rate.
- **Benchmark:** `cash`.
- **Parameters, fixed before the test and not tuned:** `days_to_close: 90`, `base_weeks: 13`, `min_weeks: 4`, `move: 0.03`, `low: 0.15`, `high: 0.85`, `stake: 0.03`. The band, the stake and the horizon are those of `kalshi-gdp-stock-quarter`. 13 weeks is one quarter, and four weeks is the average that the Department of Labor reports.

## The result expected, and what refutes it

- **Expected:** a mean excess over bills above 0 after fees, and the side bought winning more often than its mean price.
- **Refuted by:** a return a year at or below bills', a `rejected` verdict, or a Sharpe ratio over bills at or below 0. Also refuted if the gain comes from one quarter alone. Each quarter's markets win or lose together, so the test has about 20 independent bets and little power.

## The test

`uv run python scripts/backtest.py kalshi-gdp-jobless-claims`, on 2026-12-19. The contract replay ran on daily decisions from 2021-07-02 to 2026-12-19 (1,997 days). The parameters are the thesis's, fixed before the run. The record counts 1 trial. The run used a private copy of the local cache, because another run held the lock on the bill rate's pull. The rule is `open_familyoffice/strategies/kalshi/gdp/kalshi_gdp_jobless_claims.py`.

## The result

- **Verdict:** `rejected`. A return of +2.6% a year against bills' +3.7% a year, a Sharpe ratio of −0.51, and a drawdown of 5.3% (`backtests/kalshi-gdp-jobless-claims.json`).
- **The checks that failed:** the deflated Sharpe ratio (0.117 against the level 0.95, over 1 trial), StepM, and the excess after costs (−0.000030 a day). The in-market Sharpe ratio was −0.03 a day, with a PSR of 0.118 over 1,537 days in the market.
- **Fills:** 126 of 5,201 orders filled at a later taker trade. The fees were 0.50% of the starting capital. A market with no fill on a day was ordered again the next day, so the orders count market-days, not markets.

The breakdown below comes from the same rule and the same fills, read again with each fill recorded (my own script outside the repo, not a harness check). Its total return matches the record. It is not a second trial.

| Settled positions | Markets | Won | Mean price | Paid | Profit | Per dollar |
| --- | --- | --- | --- | --- | --- | --- |
| yes, after a fall of claims | 86 | 43 | 52c | $12,545 | −$3,164 | −25% |
| no, after a rise of claims | 34 | 12 | 51c | $4,290 | −$3,475 | −81% |
| all | 120 | 55 | 52c | $16,836 | −$6,639 | −39% |

- **Positions:** 126 positions in 20 GDP events (quarters). 120 in 19 events had settled by the run, and the 6 open ones are all on the fourth quarter of 2026.
- **Both sides lost.** Each side won less often than its mean price. So the loss isn't one side's bad luck in a period of steady growth.
- **Two quarters gave most of the loss.** The yes side lost $3,207 on the fourth quarter of 2025 (0 of 10 won) and $2,807 on the first quarter of 2025 (1 of 9 won). Without them, the other 17 quarters still lost $625.
- **The quarters that paid:** the third quarter of 2023 (yes, 7 of 7 won, +$1,133), the fourth of 2023 (yes, 8 of 9, +$841) and the fourth of 2022 (yes, 7 of 9, +$654).
- **The risk named before the test.** In the first quarters of 2022 and 2025, claims fell and GDP came in weak. The yes side won 1 of 14 in those two quarters.
- **After the source:** all 1,997 days are after Gavin and Kliesen's publication. The mean excess is below 0, so the edge did not hold after the source.

**Did the thesis hold?** No. Three tests of refutation are met: the verdict is `rejected`, the return a year is below bills', and the Sharpe ratio over bills is below 0. The side that claims favoured won 46% of the time at a mean price of 52c. This agrees with `kalshi-payrolls-claims`, which lost with the same series on payrolls. The test has 19 settled quarters, so it can't show that claims hold no news about GDP. It shows no sign that Kalshi's prices miss it.

## What the unit had to do without

- **Fills at the quotes.** The replay fills an order only at a later taker trade on its side. The replay recorded 126 fills from 5,201 requests. The other 5,075 requests could include skipped repeats.
- **The parts of GDP that claims don't see.** Trade and inventories move the advance estimate, and no series in the registry gives them before the release.
- **Few quarters.** Kalshi's GDP markets start in 2021, and each quarter's positions mostly win or lose together.
- **The source's text.** Only the abstract of Gavin and Kliesen (2002) was read, so the windows and the 3% level are not theirs.

## The datasets that would make it better

The spec's `wanted` gives these:

- Kalshi's historical order book, for fills at the quotes.
- The Census Bureau's advance goods trade and inventories, to skip the quarters where they decide the GDP print. A rule with them is a new trial in this family, not a fix of this one.

## Literature

The thesis cites Gavin and Kliesen (2002), whose review is open as #2281, and Wolfers and Zitzewitz (2004), which `docs/literature/prediction-markets-survey.md` covers. So this run opened no new issue.
