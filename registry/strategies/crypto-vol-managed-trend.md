# Quarterly volatility-managed BTC and ETH, only while each coin rose last quarter

Draw `draw-1208174942`: a revise draw for `crypto-vol-managed` (quarterly, crypto). `crypto-vol-managed` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Holding each coin only after a quarter in which it rose cuts the drawdown of a volatility-managed crypto book and lifts its Sharpe ratio.
- **Rule:** Each quarter, hold BTC-USD and ETH-USD if their 90-day return is above zero, by inverse volatility, scaled to 40% volatility, else bills.
- **Result:** Sharpe +0.79 and +27.3% a year, against bills' +2.4% a year, from 2016 to 2026, with a drawdown of 63%; rejected.

## What failed in `crypto-vol-managed`

It holds BTC-USD and ETH-USD at inverse-volatility weights, scaled down to a 40% volatility, and it is a paper trade against bills. Two things failed in its record. Its drawdown was 69%, so the volatility scale did not take it out of the bear markets. It also earned less than BTC-USD held. It held crypto in every period, with a mean gross exposure of 77%. Its own write-up shows a loss of 19% over 2018 and 2019, with a drawdown of 62%.

## The claim

Holding each coin only while its price rose over the last 90 daily bars cuts the drawdown of the volatility-managed book, and raises its Sharpe ratio above `crypto-vol-managed`'s.

## The mechanism

Harvey et al. (2018) trace the gain of volatility targeting in equities and credit to the leverage effect. Volatility rises after losses, so the scaled position falls after losses, which works like momentum. They find no such gain in bonds, currencies or commodities.

Crypto may not have this effect. Baur and Dimpfl (2018) report the opposite for the 20 largest cryptocurrencies: "positive shocks increase the volatility by more than negative shocks". If so, a volatility scale alone cuts the position after rallies and not after falls. It controls risk, but the part that works like momentum is missing. This revision adds that part directly, as a condition on each coin's own past return.

Who loses: holders who keep or add to a falling coin, and buyers who arrive late in a trend. The risk: a rule that acts four times a year is slow. It can miss the first quarter of a recovery, and it can hold through a crash that starts just after a quarter begins.

## The sources

- Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The Impact of Volatility Targeting", *The Journal of Portfolio Management* 45(1). `docs/literature/impact-of-volatility-targeting.md` reviews it. Its samples end in 2017, and it was published in 2018. The backtest is split at the sample end.
- Baur and Dimpfl (2018), "Asymmetric volatility in cryptocurrencies", *Economics Letters* 173, 148–151. Only the abstract was read. It doesn't state the sample's dates.
- `crypto-vol-managed`'s run and write-up.

**Hindsight.** The registry already has weekly and monthly trend rules on these coins, and I read their results before I wrote this. Some cut the drawdown, and some were rejected, such as `crypto-momentum-90d`, a weekly rule on 90 bars. So this thesis is not blind to the sample, and the split at 2017 is not a clean test of it.

## The exact rule

`crypto-vol-managed`'s rule with one change, a condition on each coin.

- **When it acts:** at the start of each quarter.
- **Condition:** hold a coin only if its return over the last 90 daily bars is above zero.
- **Weights:** the coins held are weighted by the inverse of their volatility over the last 90 daily bars. If one coin passes, it takes the whole book before the scale.
- **Volatility target:** scale the book down to 40% a year on the same 90 bars, never up. The rest is in bills. If no coin passes, the book is all in bills.
- **Parameters:** `vol_window: 90`, `target_vol: 0.40`, `lookback: 90`, `zero: 0`. The lookback is the family's own window and the length of the horizon, so it is not tuned. This is the one trial of this rule.
- **Family:** `crypto-vol-managed`. **Benchmark:** `cash`, as for `crypto-vol-managed`, so that the two records compare.

## The result expected, and what refutes it

Expected: a drawdown under 60%, a net Sharpe ratio above `crypto-vol-managed`'s +1.10 in its current record, and a lower return a year, because the book is in bills for part of the time.

Refuted if the net Sharpe ratio is not above `crypto-vol-managed`'s over the same span, or if the drawdown is not smaller. A pass against bills alone does not support the claim, because any rule that held these two coins over this span beat bills.

## The result

The test: `scripts/backtest.py crypto-vol-managed-trend --family`, on Coinbase Exchange's daily BTC-USD and ETH-USD from 2016-01-02 to 2026-12-07 (3,993 periods), with idle cash at the three-month bill rate and costs, before UK tax. The run also renewed `crypto-vol-managed`'s record over the same span, now with 2 trials in the family. Its verdict doesn't change.

**The thesis is refuted.** The Sharpe ratio fell from +1.07 to +0.81. The drawdown is 67% against 69%, not under 60% as expected.

**Verdict label: paper trade.** The label is against bills, and the thesis said before the test that a pass against bills doesn't support the claim. The deflated Sharpe ratio is 0.990 against the level 0.95, over 2 trials, and StepM rejects a zero alpha. A unit with this label gets a paper (#1846), and #2228 asks for it.

| Metric | This revision, net | `crypto-vol-managed`, net |
| --- | --- | --- |
| A year | +31.7% | +57.3% |
| Volatility | 42.3% | 53.3% |
| Sharpe ratio | +0.81 | +1.07 |
| Sortino ratio | +1.18 | +1.59 |
| Max drawdown | −67.3% | −69.0% |
| Deflated Sharpe ratio | 0.990 | 0.999 |
| Mean gross exposure | 48.3% | 76.6% |
| Time in market | 65.7% | 100% |
| Mean excess a period over buy and hold at the same exposure | −0.000053 | +0.000095 |

The last row says that the condition's timing did not pay: the book earned less than a fixed holding with the same mean exposure.

**Why it failed.** The condition avoided some bad quarters and missed more of the good ones. These are the quarters with the largest differences, net:

| Quarter | This revision | `crypto-vol-managed` |
| --- | --- | --- |
| 2022 Q2 | +2.6% | −41.0% |
| 2018 Q4 | −0.3% | −32.2% |
| 2026 Q1 | +0.8% | −24.1% |
| 2017 Q1 | +7.8% | +186.8% |
| 2026 Q3 | +1.0% | +52.9% |
| 2016 Q2 | −0.5% | +50.7% |
| 2016 Q4 | −17.7% | +31.3% |
| 2023 Q1 | +0.6% | +49.6% |
| 2023 Q4 | +4.0% | +46.8% |

- **It missed recoveries.** The first quarter of a recovery follows a quarter of losses, so the condition is false when the recovery starts. The thesis named this risk.
- **It held through falls that came after a rise.** 2018 Q1 lost 27.9%, 2025 Q1 24.5%, 2025 Q4 25.3% and 2026 Q4 so far 45.9%. In each, the revision lost about as much as `crypto-vol-managed`. Its worst drawdown runs from 2024-12-17 to 2026-12-05, two days before the data end, so it may not be over.

**After the source.** From 2018 on, after Harvey et al.'s sample, the Sharpe ratio is +0.64 (3,263 periods), against +1.62 in 2016 and 2017 (730 periods). The mean excess over bills after the source is above zero, at +0.062% a period, so the `after the source` check passes.

**Warnings that don't change the verdict:** the mean excess over BTC-USD held is −0.000911 a period, the lower tail exponent is 2.27 ± 0.16, and the data have suspect moves and bad ticks.

## The record, renewed (2026-12-11)

The family gained a seventh trial, `crypto-vol-managed-altcoins-hourly`, the same volatility target on XRP-USD and XLM-USD, hourly, which earned a Sharpe ratio of −0.04. The family's run renewed this record. The deflated Sharpe ratio fell from 0.965 over 6 trials to 0.789 over 7, below the level 0.95, so the verdict changes from paper trade to rejected. The rule doesn't change, and the Sharpe ratio is +0.79.

## What this does not show

The test doesn't measure whether crypto's volatility rises more after gains than after losses. So it doesn't refute Baur and Dimpfl (2018). It shows only that a 90-bar trend condition, read four times a year, is not a good replacement for the momentum that the leverage effect gives in equities. There are only 44 quarters, and a few of them decide the result.

**Added on 2026-12-08, after the full text was read (#2224).** Baur and Dimpfl's abstract covers the 20 largest coins, but their text exempts Bitcoin and Ether. Neither has a significant asymmetry in their sample, from 2013 to August 2018. So the paper supports the premise that these two coins lack the leverage effect. It doesn't support the stronger statement above, that a volatility scale cuts the position after rallies and not after falls. The thesis and the result stay as written. `docs/literature/asymmetric-volatility-cryptocurrencies.md` is the review.

## What it did without

Nothing that a new dataset would fix. The lag comes from the rule's horizon, not from its data. I did not try another lookback after the result: each one would be a new trial in the family.

## Literature issues opened

One: #2224, for Baur and Dimpfl (2018). Harvey et al. (2018) is reviewed already.

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 4 of 4,001 days change by more than 0.02 points, and the largest change is 0.11 points. The Sharpe ratio stays +0.787, the return a year goes from 27.2% to 27.3%, and the largest drawdown stays 63.3%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
