# Buy the side of Kalshi's CPI markets that the Cleveland Fed's nowcast says is too cheap

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1212150450`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, has prices with no size or side, so the contract replay can't fill it (`open_familyoffice/data/markets/polymarket_prices.py`). The two Polymarket Bitcoin series name no strike in their contracts, so a rule can't compare their prices with a model of Bitcoin. This unit uses the draw's last suggestion, `KALSHI-CPI`, whose market ids hold their thresholds. This thesis was committed before any code was written or any test was run. Only the specs and the summaries of the other CPI units were read first: `kalshi-cpi-nowcast-gap`, `kalshi-cpi-nowcast-momentum` and `kalshi-cpi-gasoline-momentum`, all of which follow a week's move, and `kalshi-gdp-nowcast` and `kalshi-payrolls-base-rate`, which are value rules on other releases.

## In brief

- **Claim:** Kalshi's CPI prices don't take in the Cleveland Fed's free daily nowcast, so the side that the nowcast says is cheap earns more than its cost.
- **Rule:** In a market's last 30 days, buy the side whose nowcast chance is 10c or more above its last price, at 15c to 85c, with 3% of the bankroll, and hold it.
- **Result:** With orders cancelled at the next release (#2852), Sharpe +0.56 and +6.4% a year, against bills' +3.7%, 2021 to 2026; rejected.

## The claim

The Cleveland Fed's inflation nowcast is free and out each business day. Kalshi's CPI prices don't take it in fully. So on each day of a market's last 30 days, the side whose chance under the nowcast is well above its last price is cheap, and buying it earns more than its cost after Kalshi's fee.

## The mechanism

- **Why it should earn money.** Each Kalshi CPI market asks whether the month-on-month change of the seasonally adjusted CPI, as the BLS first publishes it to one decimal, is above a threshold. Most of the change that is known before the release comes from gasoline and oil prices, and the nowcast of Knotek and Zaman (2014) reads exactly those, daily. A bettor who trades on a feeling for inflation, or on last month's number, sets prices that the nowcast can correct.
- **Who loses.** The takers and makers who hold the side that the nowcast disfavours: retail bettors on the "inflation is hot" or "inflation is cooling" story of the day.
- **Why it might fail.** Professional traders on Kalshi read the same nowcast, and economists' consensus adds what the nowcast misses (core goods, shelter, seasonal factors). Then a gap from the nowcast is the nowcast's own error, not a mispricing. The write-up of `kalshi-cpi-nowcast-gap` already gives evidence of this: the sides it bought had a mean nowcast chance of 81.2% and won 72.0%. Those were sides chosen after a week's move, not this rule's sides, but they show that an error of 0.14 points may be too narrow. This rule keeps that error, measured before any Kalshi CPI market, and doesn't fit a wider one to the result.

## Sources

- Knotek, E. S. and Zaman, S. (2014), "Nowcasting U.S. headline and core inflation", Federal Reserve Bank of Cleveland working paper 14-03. Published 2014. Its sample end is not stated here, so none is given. Every Kalshi CPI market is after its publication, so the whole test is after the source. Literature issue #1991 covers it.
- Knotek and Zaman (2023) on the nowcast's real-time record: literature issue #2296.
- The nowcast's error of 0.14 points is the root mean square error over the CPI releases for August 2013 to May 2021, as `kalshi-cpi-nowcast-gap` measured it. All of them are before the first Kalshi CPI market of the test.

## What the dependency graph says

There is no research report for `KALSHI-CPI` in `docs/tickers/`, and the graph's suggested edges hold no edge into a Kalshi series. The rule uses no graph edge.

## The rule

- Universe: Kalshi's CPI markets (`KXCPI` and the older `CPI` ids), each one threshold of one month's change. The reference month and the threshold come from the market's id.
- Each day, for each open market that closes within `days_to_close` = 30 days, and whose last trade is at most `fresh` = 1 day old:
  - read the newest Cleveland Fed nowcast of the market's month that was known then;
  - its chance of yes is Φ((nowcast − threshold − 0.05) / `error`), with `error` = 0.14, because the published change is rounded to 0.1;
  - buy the side whose chance is `gap` = 10c or more above its last traded price, when that price is from `low` = 15c to `high` = 85c.
- Each order spends `stake` = 3% of the bankroll, as a taker who pays Kalshi's fee. The replay fills it at later taker trades and buys each market at most once. It holds each contract to its payout.
- Benchmark: cash.

## Result expected, and what refutes it

- **Expected:** the sides bought win more often than their mean cost with the fee. The return on each dollar staked is above 0, and the bankroll earns more than bills, with a Sharpe above 0.5.
- **Refuted:** the sides bought win no more often than their cost (a return on each dollar staked at or below 0), or the harness rejects the unit. A win rate well below the mean nowcast chance would also say that the 0.14-point error is too narrow for decisions up to 30 days before the release.

## The test

`uv run python scripts/backtest.py kalshi-cpi-nowcast-value`, one trial, from 2021-07-02 to 2026-12-12 (1,990 daily periods). The rule is `open_familyoffice/strategies/kalshi/kalshi_cpi_nowcast_value.py`. It used the parameters above, and none were changed after the run.

## The result

**Paper trade.**

| Metric | Strategy, net | Treasury bills |
| --- | --- | --- |
| Total return | +79.5% | +22.1% |
| Return a year | +11.3% | +3.7% |
| Volatility | 9.7% | 0.1% |
| Sharpe ratio | +0.81 | — |
| Sortino ratio | +1.95 | — |
| Max drawdown | −6.1% | 0.0% |

- The deflated Sharpe ratio is 0.970 against the level of 0.95, over 1 trial, and StepM rejects a zero alpha at a family-wise error of 10%.
- The mean excess over bills is +0.021% a period, and the mean gross exposure is 1.77%, above the least of 1%.
- The rule gave 2,770 orders, and 224 of them filled at later taker trades. Fees were 3.52% of the starting capital.
- Two warnings don't change the verdict: the sample holds none of the crisis windows, and the lower tail exponent is 1.22, so errors based on kurtosis may not hold.
- **After the source:** all 1,990 periods are after Knotek and Zaman (2014), with a Sharpe ratio of +1.20 and a mean excess of +0.021% a period.

**The thesis held by the test set before the run, but only narrowly, and its mechanism did not.** The return on each dollar staked is above 0 and the Sharpe ratio is above 0.5. But the profit rests on one fill, and the nowcast's chances were too confident. A replay of the same fills gives 222 positions that settled, in 64 monthly releases. The table gives the profit after fees on the money paid:

| Side | Markets | Won | Mean chance | Mean cost | Paid | Profit | Per dollar |
| --- | --- | --- | --- | --- | --- | --- | --- |
| yes | 103 | 56.3% | 71.1% | 50.1c | $54,617 | +$50,580 | +92.6% |
| no | 119 | 58.8% | 76.1% | 56.6c | $78,464 | +$7,858 | +10.0% |
| both | 222 | 57.7% | 73.8% | 53.6c | $133,081 | +$58,439 | +43.9% |

- **One fill makes most of the profit.** The rule bought yes on `KXCPI-26OCT-T0.2` at 00:00 UTC on 2026-10-14, when the last price was 38c. At 12:45 UTC, when the September CPI came out, the yes price fell from 44c to 9c and 10c for about half an hour. More than 50,000 contracts traded there, and the price was back at about 70c by 13:18. The replay filled the order at a mean of 10.7c, and the market paid $1. That position made +$37,592 of the +$58,439. It was a fill in a dislocation at the release, not the nowcast's edge. Without it, the other 221 positions made +16.2% on each dollar. Without the five best positions, the other 217 made +0.2%.
- **The nowcast's chances were too confident, as the thesis warned.** The sides bought had a mean chance of 73.8% and won 57.7% of the time. The error of 0.14 points was measured on the nowcast's error at the release, but the rule decides up to 30 days before it, when the nowcast knows less. Even so, the sides won more often than their mean cost of 53.6c, so they were cheap, but by about 4 points, not by the 10 points or more that the rule asked for.
- **The years differ.** 2022 lost 10.6% on each dollar, when the nowcast's chances averaged 82.7% and the sides won 58.0%. 2026 made +100.5%, most of it from the October fill.
- **Few releases decide it.** 40 of the 64 releases made money. The mean profit of a release is $913, with a standard error of $643.

**Two positions aren't settled in the data.** The November 2026 markets `KXCPI-26NOV-T0.0` and `KXCPI-26NOV-T0.1` close after the stored trades end, so the test marks them at their last price.

A rule that read the release minute's dislocation, or one with a wider error, would be a new trial in this unit's family. It would have to set `family: kalshi-cpi-nowcast-value`.

## What the unit had to do without

- **An order book.** Orders fill only at later taker trades, so 2,546 of 2,770 orders found no fill, and the one that made most of the profit filled 13 hours after its decision. A quote at the decision would show whether the 10c gaps were there to buy.
- **The nowcast's error by days to the release.** The rule used one error, 0.14 points, for every day of the month. An error that grows with the days left would give less confident chances early in the month.
- **The consensus forecast.** The economists' median forecast adds what the nowcast misses, such as shelter and core goods.

These are recorded under `wanted` in the spec.

## Literature

Knotek and Zaman (2014) is literature issue #1991, and Knotek and Zaman (2023) is #2296. Both are open, so this unit opens no literature issue.
