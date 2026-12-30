# Quarterly volatility-managed BTC and ETH, only while each coin rose over the last year

## In brief

- **Claim:** A 12-month trend condition keeps the recoveries that a 90-day condition missed, and lifts a volatility-managed crypto book's Sharpe ratio.
- **Rule:** Each quarter, hold BTC-USD and ETH-USD if their 365-day return is above zero, by inverse volatility, scaled to 40% volatility, else bills.
- **Result:** Sharpe +0.76 and +26.0% a year, against bills' +2.5% a year, from 2016 to 2026, with a drawdown of 73%; rejected.

## What failed in `crypto-vol-managed-trend`

`crypto-vol-managed-trend` held each coin only if its return over the last 90 daily bars was above zero. Its Sharpe ratio fell from `crypto-vol-managed`'s +1.07 to +0.81, and its drawdown stayed at 67%. Its timing earned less than a fixed holding at the same mean exposure. Its write-up gives two causes:

- **It missed recoveries.** The first quarter of a recovery follows a quarter of losses, so a 90-bar condition is false when the recovery starts (2016 Q4, 2017 Q1, 2023 Q4, 2026 Q3).
- **It held through falls that came after a rise** (2018 Q1, 2025 Q1, 2025 Q4).

A 90-bar window is the length of one hold, so one bad quarter turns the condition off. The condition then follows noise from one quarter to the next.

## The claim

If the condition reads each coin's return over the last 365 daily bars, and not 90, it stays true through a short fall inside a rising year, and turns off only in a bear market that has lasted most of a year. Then the volatility-managed book keeps most of the recoveries that the 90-bar rule missed, still avoids most of the long bear markets (2018 to 2019, 2022), and has a higher Sharpe ratio and a smaller drawdown than `crypto-vol-managed`.

## The mechanism

Moskowitz, Ooi and Pedersen (2012) find that a contract's excess return over the last 12 months predicts its next month's return. The 12-month rule has a positive gross Sharpe ratio in each of the 58 futures that they test. The persistence lasts up to 12 months and then partly reverses. The 12-month lookback is their main case. This rule holds for a quarter, not a month, so it uses the first three months of that persistence.

In crypto, the long bear markets (2018, 2022) each lasted about a year. A 12-month condition turns off only after most of a year of losses, so it is slow at the top. But it also stays on through a one-quarter fall inside a bull market, which is where the 90-bar rule lost the most.

The volatility scale stays as in `crypto-vol-managed`. Harvey et al. (2018) find that volatility targeting helps mostly where the leverage effect works like momentum. Baur and Dimpfl (2018) find no significant asymmetry in Bitcoin's and Ether's volatility. So the trend condition gives the momentum, and the volatility scale controls risk.

Who loses: holders of a coin through a year-long bear market, and sellers who leave a bull market after one bad quarter.

The risk: a 12-month condition is late at the top. 2018 Q1 and 2021 Q4 to 2022 Q1 come after a rising year, so the rule holds through their falls. If the losses at the tops are larger than the losses that it avoids in the long bear markets, the claim fails.

## The sources

- **The main source:** Moskowitz, Ooi and Pedersen (2012), "Time series momentum", *Journal of Financial Economics* 104(2), pp. 228–250. `docs/literature/time-series-momentum.md` reviews it. Its sample ends in 2009, and it was published in 2012. Crypto came after the sample, so all of this test is out of sample for the rule.
- Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The Impact of Volatility Targeting" (`docs/literature/impact-of-volatility-targeting.md`), for the volatility scale.
- Baur and Dimpfl (2018), "Asymmetric volatility in cryptocurrencies" (`docs/literature/asymmetric-volatility-cryptocurrencies.md`), for the lack of a leverage effect in BTC and ETH.
- `crypto-vol-managed-trend`'s run and write-up.

**Hindsight.** I read these results before I wrote this thesis:

- `crypto-vol-managed-trend`'s quarter-by-quarter table, which names the quarters that the 90-bar rule missed.
- `time-series-momentum-crypto`, a monthly 365-day rule on the same two coins, long or short. It was rejected, with a Sharpe ratio of +0.42 and a drawdown of 89%. Its short leg is the main difference from this rule, which holds bills in place of a short.
- `time-series-momentum-crypto-blend`, a monthly vote of 30-, 91- and 365-day returns, long or short. It was rejected too.

So this thesis is not blind to the sample. It is a new trial in the `crypto-vol-managed` family, and the deflated Sharpe ratio counts it.

## The exact rule

- **When it acts:** at the start of each quarter.
- **Condition:** hold a coin only if its return over the last 365 daily bars is above zero.
- **Weights:** the coins held are weighted by the inverse of their volatility over the last 90 daily bars. If one coin passes, it takes the whole book before the scale.
- **Volatility target:** scale the book down to 40% a year on the same 90 bars, never up. The rest is in three-month Treasury bills. If no coin passes, the book is all in bills.
- **Parameters:** `vol_window: 90`, `target_vol: 0.40`, `lookback: 365`, `zero: 0`. The lookback is the source's main window (12 months, and crypto trades every day). The volatility window and the target are `crypto-vol-managed`'s. This is the one trial of this rule.
- **Family:** `crypto-vol-managed`. **Benchmark:** `cash`, as for the other members, so that the records compare.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above `crypto-vol-managed`'s (+1.07 in its record of 2026-12-09) and above `crypto-vol-managed-trend`'s +0.81, and a maximum drawdown under 60%, against `crypto-vol-managed`'s 69%.

Refuted if the net Sharpe ratio is not above `crypto-vol-managed`'s over the same span, or if the drawdown is not smaller. A pass against bills alone does not support the claim, because any rule that held these two coins over this span beat bills.

## The result

The test: `scripts/backtest.py crypto-vol-managed-trend-12m --family`, on Coinbase Exchange's daily BTC-USD and ETH-USD from 2016-10-02 to 2026-12-08 (3,720 periods), with idle cash at the three-month bill rate and costs, before UK tax. The 365-bar window delays the start by nine months against `crypto-vol-managed`'s 2016-01-02. The run renewed the records of the three other members of the family, which now has 4 trials. Each member keeps its verdict, `paper trade`, and only its count of trials and its deflated Sharpe ratio change.

**The thesis is refuted.** On the same span, from 2016-10-02, the Sharpe ratio is +0.72 against `crypto-vol-managed`'s +1.10, and the drawdown is 73% against 61%. Both are worse than `crypto-vol-managed`'s, and the Sharpe ratio is also below `crypto-vol-managed-trend`'s +0.85 on the same span (+0.79 over its own span, from 2016-01-02).

**A correction to the thesis.** The thesis gave `crypto-vol-managed`'s record as a Sharpe ratio of +1.07 and a drawdown of 69%. Those are the numbers in `crypto-vol-managed-trend`'s write-up. The record on `main` when I wrote the thesis, run on 2026-12-09, already gave +1.10 and 61%. The thesis's test compares with the record over the same span, so the verdict on the thesis does not change.

**Verdict label: paper trade.** The label is against bills, and the thesis said before the test that a pass against bills does not support the claim. The deflated Sharpe ratio is 0.955 against the level 0.95, over 4 trials, and StepM rejects a zero alpha. In its time in the market, its return does not beat random entries at the same exposure (null p-value 0.80), so it does not qualify for the shared pool.

| Metric, net, 2016-10-02 to 2026-12-08 | This revision | `crypto-vol-managed` |
| --- | --- | --- |
| A year | +26.1% | +54.1% |
| Volatility | 39.7% | 46.6% |
| Sharpe ratio | +0.72 | +1.10 |
| Max drawdown | −72.9% | −61.0% |
| Deflated Sharpe ratio, 4 trials | 0.955 | 0.999 |
| Mean gross exposure | 50.8% | 66.3% |
| Time in market | 76.1% | 100% |
| Mean excess a period over buy and hold at the same exposure | −0.00037 | |

**Why it failed.** These are the quarters with the largest differences, net:

| Quarter | This revision | `crypto-vol-managed` |
| --- | --- | --- |
| 2017 Q1 | +11.9% | +186.5% |
| 2019 Q2 | +0.6% | +97.9% |
| 2017 Q2 | +61.8% | +114.8% |
| 2026 Q3 | +1.4% | +50.0% |
| 2023 Q1 | +1.2% | +41.4% |
| 2016 Q4 | +56.5% | +25.1% |
| 2026 Q4, to 2026-12-08 | +0.8% | −40.6% |
| 2026 Q1 | +0.8% | −19.7% |

- **It still missed recoveries.** The thesis said that a 12-month window keeps the recoveries. It does not: 2019 Q2 and 2023 Q1 each began after a year of losses, so the 12-month condition was false at their start, as the 90-bar condition was. A recovery after a long bear market starts when the past year is still negative. A longer window only moves the miss to a different set of quarters.
- **2017 Q1 and Q2 are partly a data effect.** Coinbase Exchange's ETH-USD starts on 2016-05-18, so ETH has no 365-bar return before 2017-05-18. In these two quarters, the rule could hold only BTC, and ETH's large rise was not in the book.
- **It held through the falls at the tops.** 2018 Q1 (−23.2%), 2018 Q4 (−32.4%), 2022 Q2 (−34.2%) and 2025 Q4 (−25.7%) came after a rising year, so it lost as much as `crypto-vol-managed`, or more. The thesis named this risk. In 2022 Q2, ETH's 12-month return was still positive on 2022-04-01, so the rule held it.
- **Its worst drawdown is longer.** It runs from 2018-01-13 to 2020-03-12. The rule was in bills for most of 2019's rally, so it did not recover before the Covid fall. `crypto-vol-managed`'s worst drawdown ended on 2018-12-15.
- **It avoided the 2026 fall.** In 2026 Q1 and Q4, the 12-month condition was false, and the book was in bills. That is the one part of the claim that held.

**After the source.** All of the span is after Moskowitz, Ooi and Pedersen's sample, which ends in 2009, so the `after the source` check uses all of it. The mean excess over bills is above zero, at +0.078% a period, so the check passes. From 2018 on, after the effect of ETH's short history, the Sharpe ratio is +0.29 against `crypto-vol-managed`'s +0.58.

**Warnings that don't change the verdict:** the mean excess over BTC-USD held is −0.00104 a period, the lower tail exponent is 2.41 ± 0.18, and the data have suspect moves.

## What this does not show

The test does not refute time-series momentum in crypto. It shows only that a 12-month sign, read four times a year and held long or in bills, does not improve on a volatility scale alone for these two coins. There are only 41 quarters, and a few of them decide the result. Two trend windows have now been tried in this family, 90 and 365 bars, and both lowered the Sharpe ratio. A third window would be one more trial, with less reason to expect a gain.

## What it did without

Nothing that a new dataset would fix. A longer ETH history would add two quarters, from a venue that is not regulated. I did not try another lookback after the result: each one would be a new trial in the family.

## Literature issues opened

None. `docs/literature/time-series-momentum.md`, `docs/literature/impact-of-volatility-targeting.md` and `docs/literature/asymmetric-volatility-cryptocurrencies.md` review the three sources.

**2026-12-10 (draw-1210055751):** `crypto-vol-managed-variance` added a fifth trial to the family. The family rerun gives this unit a DSR of 0.941, under the level of 0.95, so its verdict changes from paper trade to rejected. Its returns did not change: Sharpe +0.72 and a drawdown of 73%.

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 2 of 3,727 days change by more than 0.02 points, and the largest change is 0.11 points. The Sharpe ratio stays +0.758, the return a year goes from 25.9% to 26.0%, and the largest drawdown goes from 73.0% to 72.9%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
