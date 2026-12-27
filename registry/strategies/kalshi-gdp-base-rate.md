# Buy the side of Kalshi's GDP markets that ten years of GDP growth favour, before the quarter ends

Draw `draw-1227191255`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series settle in a day or a month, not a quarter. The ideas from `docs/tickers/KALSHI-FED.md` already have units. So this unit trades `KALSHI-GDP`, the draw's quarterly contract series. Its signal is the past of real GDP growth itself (FRED's `GDPC1`), which no unit reads yet. This thesis is committed before any code is written and before any backtest is run. No price of a GDP market was read first.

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
