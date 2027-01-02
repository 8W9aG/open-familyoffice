# Buy the side of Kalshi's GDP markets that ten years of GDP growth favour, before the quarter ends

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1227191255`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series settle in a day or a month, not a quarter. The ideas from `docs/tickers/KALSHI-FED.md` already have units. So this unit trades `KALSHI-GDP`, the draw's quarterly contract series. Its signal is the past of real GDP growth itself (FRED's `GDPC1`), which no unit reads yet. This thesis is committed before any code is written and before any backtest is run. No price of a GDP market was read first.

## In brief

- **Claim:** While a quarter runs, Kalshi's GDP prices stray too far from the base rate of ten years of GDP growth.
- **Rule:** From 120 to 30 days before the close, buy the side whose base rate is 10c or more above its price, at 15c to 85c, with 3% each, and hold it.
- **Result:** Sharpe +0.50 and +5.1% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 5.1%; rejected.

## The claim

While a quarter is still running, the price of a Kalshi GDP market strays too far from the base rate, which is how often growth like that of the last ten years passes the market's threshold. So the side whose base rate is at least 10c above its price, bought at 15c to 85c as a taker and held to its payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **A forecast should start from the base rate.** Kahneman (2011) gives the rule: start from the base rate, and move toward the evidence by the correlation between the evidence and the outcome. He argues that people neglect the base rate and move too far.
- **The evidence is weakest before the quarter ends.** The advance estimate comes about a month after the quarter. Until the quarter ends, most of its monthly data don't exist yet. So the right move away from the base rate is small, and a price far from it should be too far.
- **This is where the rule differs from its two relatives.** `kalshi-payrolls-base-rate` and `kalshi-cpi-base-rate` read a market's last 30 days, when nowcasts and other data are close to complete. Both were rejected. The CPI thesis named the reason in advance: near a release, a price that follows a nowcast is better than a base rate. This rule buys only before that time.
- **Who loses:** traders who bet on a recession or a boom from a headline, or from an early nowcast, and pay too much for thresholds far from normal growth.

**Why it may fail.** Growth persists a little, and an early price can hold real news, such as a surge of imports before a tariff. The base rate can't see it. Money is also tied up for months, so a gap can be the price of waiting.

**What is known before the test.** I know the published GDP prints of 2021 to 2025 in outline. Most quarters of 2023 and 2024 were at or above the ten-year median, and two quarters of 2022 and one of 2025 were negative. The write-ups of the other Kalshi GDP units were read for their summaries, and most are rejected. `kalshi-gdp-payrolls` says that its rule was close to a bet on a base rate, and it made +4.6% a year against bills' +3.7%, which wasn't enough to pass. So the prior for a pass is low. No parameter is set from those results.

It is a new signal on these markets, not a revision of a unit, so it names no `family`.

## The sources

- **Main source:** Kahneman (2011), *Thinking, Fast and Slow* (`docs/literature/thinking-fast-and-slow.md`). It has no sample end that applies here, so the spec gives only the year of publication. It doesn't test this rule. The window, the ten years and the thresholds are this unit's own choices.

It was read through this repo's literature page, because an unattended run reads no external page.

## What the dependency graph says

`KALSHI-GDP` is not a member of `registry/graphs/all.json`, and there is no report `docs/tickers/KALSHI-GDP.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

At 00:00 UTC each day, for each open `KALSHI-GDP` market with a numeric threshold in its id:

- **Window:** the market closes in more than `min_days: 30` days and at most `days_to_close: 120` days. Its last trade is at most `fresh: 3` days old.
- **Base rate:** take `GDPC1` as known then, from its vintages. Find the growth of each quarter over the one before, at a yearly rate in percent. Keep the last `quarters: 40`. Fit a normal distribution whose mean is their median, and whose standard deviation is 1.4826 times their median absolute deviation. The median and this deviation keep the two extreme quarters of 2020 from setting the width. The chance of yes is the chance that a draw from the distribution is above the threshold.
- **Side:** yes when the chance of yes is above the yes price by `gap: 0.10` or more. No when the chance of no is above the no price by 10c or more. Else nothing.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.03` of the bankroll for each market, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once. A market with no fill is tried again the next day.
- **Benchmark:** cash, as three-month Treasury bills.

The parameters are fixed before the test and not searched. The gap and the freshness are those of `kalshi-payrolls-base-rate`, and the band and the stake are those of the other Kalshi GDP units.

## The result expected, and what refutes it

- **Expected:** a mean excess over bills above 0 after fees, with gains on both sides and from many quarters, not from one.
- **Refuted by:** a mean excess at or below 0 after fees, or a `rejected` verdict. The markets of one quarter share one outcome, so the sample is about 20 independent bets, and the test has little power. A rejection with a positive excess would say little about the claim.

## The test

`uv run python scripts/backtest.py kalshi-gdp-base-rate`, one trial, from 2021-07-02 to 2026-12-27 (2,005 daily periods). The rule is `open_familyoffice/strategies/kalshi/gdp/kalshi_gdp_base_rate.py`, with its tests in `tests/test_kalshi_gdp_base_rate.py`. It used the parameters above, with no other set tried.

The first run read a local copy of Kalshi's trades that ended on 2026-12-25. I copied the trades from the Volume again and ran it once more, and then again after the `wanted` datasets joined the spec. The rule was the same each time. The return, the Sharpe ratio and the verdict did not change.

## The result

**Rejected.** The figures are net of costs and before UK tax (`backtests/kalshi-gdp-base-rate.json`).

| Metric | Strategy, net | Treasury bills |
| --- | --- | --- |
| Total return | +31.4% | +22.3% |
| Return a year | +5.1% | +3.7% |
| Volatility | 2.3% | 0.1% |
| Sharpe ratio | +0.50 | — |
| Max drawdown | -5.1% | 0.0% |

- **It failed the tests of skill.** The deflated Sharpe ratio is 0.878 against the level of 0.95, over 1 trial. StepM doesn't reject a zero alpha at a family-wise error of 10%.
- **It passed the test of the excess,** after costs and UK tax: a one-sided p of 0.056 over 66 months, against the level of 10%.
- **Fills:** 131 of 3,163 orders filled at a later taker trade. A market with no fill was ordered again the next day, so the orders count market-days, not markets. The fees were 0.98% of the starting capital, and the mean gross exposure was 1.8%.
- **After the source:** every period is after 2011, so there is no before side. The mean excess after it is +0.003% a day.

**The thesis did not hold by the test set before the run,** because the verdict is `rejected`. The excess has the expected sign, but it isn't distinct from luck.

The breakdown below replays the same rule with each fill recorded. Its daily returns match the record's. It is not a second trial, but I read its groups after I saw the result.

| Settled positions | Count | Won | Mean price | Paid | Profit | Per dollar |
| --- | --- | --- | --- | --- | --- | --- |
| All | 125 | 81 (65%) | 56c | $40,061 | +$9,022 | +23% |
| Yes | 97 | 62 (64%) | 55c | $37,089 | +$8,736 | +24% |
| No | 28 | 19 (68%) | 59c | $2,972 | +$286 | +10% |
| Without the best 3 of 21 quarters | 96 | 56 (58%) | 57c | $13,855 | -$5,127 | -37% |

- **Two quarters decide the money.** The second and third quarters of 2025 took $25,694 of the $40,061 paid, and made $13,375. The first quarter of 2025 lost $5,249. All other quarters together made $896. The stakes are uneven because an order fills only at later trades, and trading grew in 2025.
- **The count of wins points the same way, but weakly.** The side won 81 times, where its prices gave 69.4. The markets of one quarter share one outcome, so the quarter is the unit. A quarter's mean excess is 0.55 wins, with a standard error of 0.45, a t-statistic of 1.2. Of the 21 quarters, 11 made money.
- **The rule is mostly a bet on normal growth.** 97 of the 125 positions bought yes, on thresholds that the price put in more doubt than ten years of growth do. That paid after the fears of 2022 and of the spring of 2025. It lost when growth did fall short: the second quarter of 2022, the first and fourth quarters of 2025, and the second quarter of 2026.
- **Early did better than late, across different markets.** The payrolls and CPI versions, which read the last 30 days, have Sharpe ratios of -0.12 and -0.36. That agrees with the reason for the early window. But the series differ too, so it doesn't prove it. A late window on GDP would be the clean comparison, and it would be a new trial in this unit's family.

## What the unit had to do without

- **An order book.** The money in one quarter ranged from $9 to $15,136, so the result rests on when others traded.
- **A forecast that moves with the quarter's news.** The base rate stayed near 2.4% to 2.8% throughout. It couldn't see the imports ahead of the tariffs of 2025.
- **A long sample.** It has 21 settled quarters.

The spec's `wanted` gives the first, and the Survey of Professional Forecasters for the second.

## Literature

Kahneman (2011) has a page in `docs/literature/`, so this unit opens no literature issue.
