# BTC and ETH out of quarters that start in a bubble

Draw `draw-1204154548`: an explore draw (`strategies`, `crypto`, `quarterly`). This thesis is committed before any test.

## In brief

- **Claim:** A coin that starts a quarter 2.4 times above its 200-day mean earns less that quarter, so leaving it out beats holding it.
- **Rule:** At the start of each quarter, hold each of BTC-USD and ETH-USD in equal shares unless its close is 2.4 times its 200-day mean or more.
- **Result:** Sharpe +1.06 against +1.04 for BTC-USD and ETH-USD reset each quarter, from 2016 to 2026, with a drawdown of 88% against 88%; candidate.

## The claim

At the start of each quarter, hold each of `BTC-USD` and `ETH-USD`, in equal shares, unless its close is 2.4 times its mean close over the last 200 daily bars or more. Hold three-month Treasury bills in place of a coin that is that far above its mean. The claim is that a coin that starts a quarter far above its 200-day mean earns less in that quarter than at other times, by enough that leaving it out beats `1/N` buy-and-hold of the two coins after costs and tax.

No unit in the registry reads how far a coin is above its long mean. `crypto-trend-ma` reads a 20-day mean each day, and it holds a coin above its mean, not one below a cap.

## The mechanism

Crypto has no cash flows, so its price rests on the flow of new buyers. A price far above its long mean shows a run of buying that the flow of new money can't keep up, as in the bubble episodes that Phillips, Shi and Yu's tests date in bitcoin and ether (Corbet, Lucey and Yarovaya, 2018). When the run stops, the fall is large. So the rule gives up the end of a run to miss most of the fall after it.

The losers are buyers who come late to a run and hold through its fall. The gain to the rule comes from the bills that it holds in those quarters.

## The sources

- Trace Mayer's "Mayer Multiple", a practitioner's indicator: bitcoin's price over its 200-day moving average. It is widely reported that buying when the multiple was above 2.4 gave worse long-run results than buying at other times. Its page, mayermultiple.info, now redirects to a chart, so this thesis couldn't read the rule, the sample or the dates in the source. It states no sample end or publication date that this thesis could read, so the spec gets no `source` and the backtest no split by it. The 200-bar window and the 2.4 cap are the reported values, fixed before the test, with no sweep.
- Corbet, S., Lucey, B. and Yarovaya, L. (2018). Datestamping the Bitcoin and Ethereum bubbles. *Finance Research Letters* 26, 81–88. The bubble episodes in the two coins.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Coinbase Exchange.
- Horizon: `quarterly`.
- Parameters: `window: 200`, `cap: 2.4`.
- Score: `price`.
- When: `ratio(price, mean(price, window)) < $cap`.
- Sizing: `weights: equal`, `side: long`. Each coin is held at half the book or not at all; a coin left out is bills.

## The result expected, and what refutes it

The gate closes on few quarter starts: for bitcoin perhaps only the start of 2018, and for ether some quarters of 2017 and 2021. So the rule holds almost what `1/N` holds, and its result rests on a few quarters. Expected: a Sharpe ratio a little above `1/N`'s and a smaller drawdown, from missing the falls of 2018.

Refuted if the rule's Sharpe ratio after costs isn't above `1/N`'s, or if the quarters that it leaves out earn more than bills. With so few closed quarters, a pass is weak evidence too.

## The test

`uv run python scripts/backtest.py crypto-mayer-multiple`, on Coinbase Exchange's daily closes, from 2016-04-02 to 2026-12-03 (3,898 days). The rule acts on the first daily bar of each quarter. This is the family's first trial.

## The result

**Correction (2026-12-10, #1422).** Buy and hold now buys ETH-USD when it lists, with an equal share of the book. Before, it held BTC-USD alone. The verdict now reads the quarterly reset of both coins, and the mean excess over it after costs and tax is −0.000026 a day. So the label is now candidate. The paragraphs below give the first run's numbers.

**Verdict label: paper trade.** Net of costs and before UK tax, it earned 70.9% a year with a Sharpe ratio of +1.07 and a drawdown of 88%. 1/N earned 55.2% a year with a Sharpe ratio of +0.97 and a drawdown of 89%. Bitcoin alone earned 57.2% a year, Sharpe +0.98, with a drawdown of 84%. The deflated Sharpe ratio is 1.000 over 1 trial, StepM rejects a zero alpha at a family-wise error of 10%, and the mean excess over the benchmark after costs and tax is 0.000205 a day. Costs take 2% of its Sharpe ratio before costs.

**The thesis did not hold, although the label is a paper trade.** The cap closed on two quarter starts only, both for ether: 2017-04-01, at 3.48 times its 200-day mean, and 2017-07-01, at 3.42. Bitcoin's multiple at a quarter start was never 2.4 or more; its highest was 2.24, on 2018-01-01. So the rule did not miss the falls of 2018 for either coin.

- In 2017 Q2, ether rose 458%. The rule left it out and held bitcoin alone, and earned 118% against 292% for a 50/50 book reset each quarter.
- In 2017 Q3, ether rose 8%. The rule held bitcoin alone, and earned 77% against 42%.
- Over the two quarters together, the rule earned 286% against 457%. The quarters that the cap left out earned much more than bills, which the thesis named as a refutation.

The rule's excess over the harness's 1/N comes from elsewhere. The harness's 1/N holds each coin from its listing, so it holds ether from May 2016. The rule can't read ether's 200-day mean before December 2016, so it held bitcoin alone in 2016 Q3 and Q4, when bitcoin earned much more than ether. Against a 50/50 book reset each quarter, which this write-up computed from the same closes, the rule ends at 305 times its start against 382 times.

The thesis also said that a coin left out is held as bills. That was wrong: `weights: equal` divides the book among the coins that are held, so when ether was out, bitcoin had the whole book. Mean gross exposure is 99.97%.

There is no `source` with dates, so there is no `after the source` check.

## What it had to do without

- The source itself. mayermultiple.info now redirects to a chart, so this thesis could not read the rule, the sample or the dates in the source. The 200-day window and the 2.4 cap are the values that are reported for it.
- Episodes. Two coins over ten years give two quarter starts above the cap, both in one year. The test can't tell a rule that fails from bad luck in one quarter.
- A clean benchmark. The harness's 1/N holds ether before the rule can read it, which gives the rule an excess that has nothing to do with the cap.

## Wanted

More coins from a regulated venue, such as Coinbase Exchange's LTC-USD, SOL-USD and others, would give more bubble episodes to count. They are under `wanted` in the spec.

## Literature

- #2009: Corbet, Lucey and Yarovaya (2018), *Datestamping the Bitcoin and Ethereum bubbles*.
- The Mayer Multiple's page can't be read, so no issue was opened for it.
