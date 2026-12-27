# Commodity futures, equal-weighted, only those that rose over the past year

## In brief

- **Claim:** A commodity future earns its premium over bills mainly while stocks are low, and a rise over the past year marks that state.
- **Rule:** At the start of each month, hold each of 15 commodity futures whose 252-day return is above zero, at a fixed fifteenth each, else bills.
- **Result:** Return +3.5% a year against bills' +2.1% from 1998 to 2026, Sharpe +0.19, with a drawdown of 43%; rejected.

## The claim

A commodity future earns its premium over bills mainly while its inventories are low, and a rise over the past year marks that state. So the equal-weighted basket keeps its premium, and loses less in a long fall, when it holds each future only after a positive 252-day return.

## What failed in the unit that it revises

`commodity-futures-equal-weight-index` held 15 commodity futures long at all times. Its record has a Sharpe ratio of +0.14 and is rejected:

- **The drawdown was 62%,** over the cap of 50%. The basket stayed fully invested through each long fall.
- **The deflated Sharpe ratio was 0.77,** against the level of 0.95.
- **Costs took 53% of its Sharpe ratio before costs.** It paid each roll of each contract, also of the contracts that were falling.

This unit makes one change: a condition on each future's own past return. The universe, the monthly rebalance, the equal shares and the benchmark stay the same, so any difference between the two records comes from the condition.

## The mechanism

- **Low inventories raise the premium.** Gorton, Hayashi and Rouwenhorst (2013) find that futures on commodities with low inventories earn higher excess returns. When stocks are low, they give less protection against a shortage, so the price is more volatile and hedgers pay more for insurance.
- **A past return shows the state of inventories.** The paper reports that prior returns and the futures basis track inventories. A shortage takes more than a month to end, because a new crop, mine or well takes time. The repo has no stocks for 15 commodities, and no second contract to compute a basis. It does have the past return.
- **Who loses.** Hedgers who buy insurance while stocks are low pay the premium. A fund that must always hold the index also pays: it holds each contract through a glut, when the curve is usually in contango and the roll costs the long side.

## The sources

- **Main source:** Gorton, G. B., Hayashi, F. and Rouwenhorst, K. G. (2013), "The Fundamentals of Commodity Futures Returns", *Review of Finance* 17(1), 35–105 (`docs/literature/commodity-futures-fundamentals.md`). It was published in January 2013. The literature page was read from the abstract and a summary, and it gives no end date for the sample. So the backtest is split at the publication only.
- **The basket:** Gorton and Rouwenhorst (2006) (`docs/literature/commodity-futures-facts.md`), with a sample to 2004.
- **The window:** Moskowitz, Ooi and Pedersen (2012) (`docs/literature/time-series-momentum.md`) use the sign of the past 12 months' excess return, held for one month. The window of 252 days comes from them, not from a search.

## What was known before the test

This is not a blind test. Other families already hold commodities by their own 252-day return, and I read their results first:

| Unit | How it differs | Sharpe ratio | Drawdown |
| --- | --- | ---: | ---: |
| `commodity-momentum-tsmom` | 7 futures, quarterly, inverse volatility, a volatility target | +0.50 | 37% |
| `commodity-momentum-long-fifteen` | the same 15 futures, but the top five, quarterly, a volatility target | +0.35 | 57% |
| `time-series-momentum-long-commodities` | five funds, monthly, inverse volatility | +0.25 | 38% |

So a Sharpe ratio above the first unit's would be no surprise. The deflated Sharpe ratio counts only this family's two trials, and not those units. It is therefore too kind to this one.

## What the dependency graph says

The rule uses no edge. The ticker reports for CC, HE, HO, NG, PL, SB and ZC each say that the latest build has no usable edge for that contract. The other eight futures have no report. The thesis neither agrees nor disagrees with the graph.

## The rule

- **Universe:** the same 15 futures: GC, SI, PL, HG, HO, NG, ZC, ZW, ZS, LE, HE, KC, SB, CT and CC.
- **Condition:** at the start of each month, hold a future long only when its return over the last 252 bars is above zero. The series are back-adjusted, so this return is an excess return, as in the paper on time series momentum.
- **Weights:** equal shares, each at most 0.0667, which is one fifteenth. The share of a future that is not held stays in bills. It does not go to the other futures. So the exposure falls as more commodities fall.
- **Benchmark:** cash (DTB3).
- **Parameters:** `lookback: 252`, `zero: 0`, `slot: 0.0667`. None is searched.

## The result expected, and what refutes it

I expect a Sharpe ratio over bills of 0.25 to 0.5, a mean gross exposure of about half, and a drawdown of 25% to 40%. I still expect a verdict of rejected, because a Sharpe ratio in that range is hard to tell from zero in 27 years.

Each of these results refutes the claim:

- the Sharpe ratio is not above the +0.14 of the unit that it revises,
- the drawdown is not below 50%, or
- the mean excess over bills after the source's publication is not above zero.

## The test

`uv run python scripts/backtest.py commodity-futures-equal-weight-rising --family` ran the spec from 1998-11-03 to 2026-12-23, with 7,089 daily bars. It also ran the first unit again, so that its record counts two trials. That unit's verdict did not change. This was one trial, with no search.

The returns are net of costs and before UK tax.

| Measure | This unit | `commodity-futures-equal-weight-index` |
| --- | ---: | ---: |
| Start | 1998-11-03 | 1997-11-04 |
| Return a year | +3.6% | +3.3% |
| Bills' return a year | +2.1% | +2.2% |
| Volatility | 8.6% | 14.6% |
| Sharpe ratio | +0.20 | +0.14 |
| Maximum drawdown | 43.9% | 62.2% |
| Mean gross exposure | 48% | 100% |
| Deflated Sharpe ratio, 2 trials | 0.85 | 0.73 |
| Costs, as a share of the Sharpe ratio before costs | 40% | 52% |

The verdict is **rejected**. The deflated Sharpe ratio (0.85 against 0.95), StepM, and the excess after costs and tax (one-sided p of 0.17 against 0.10) failed. The maximum drawdown now passes the cap of 50%.

**After the source.** After the paper's publication, over 3,265 bars, the mean excess over bills was +0.006% a bar, against +0.008% before. It stayed above zero.

**The paper that counts this trial.** `options-weekly-put-write-half-fixed-weights-buffer` holds the first unit, and its paper counts every trial of its members' families. That count goes from 16 to 17. The portfolio's deflated Sharpe ratio under it is now 0.52 at the recorded costs and 0.79 at three price steps. Both still fail the level of 0.95, so the paper's conclusion stays.

## Did the thesis hold?

None of the three results that I named as a refutation happened. The Sharpe ratio is above +0.14, the drawdown is below 50%, and the excess after publication is above zero. But those tests were too easy, and the thesis is not supported:

- **The gain came from holding less, not from holding at the right time.** I compared the two records on the same 7,089 days, after the backtest. I scaled the first unit's excess return over bills down to this unit's volatility, with a factor of 0.61 that is known only afterwards. The scaled basket's drawdown was 41%, against this unit's 44%. The mean difference between the two has a t-statistic of 0.11.
- **Part of the higher Sharpe ratio is the later start.** On the same days, the Sharpe ratios are +0.21 and +0.20. This calculation reads the daily returns in the two records, so its figures differ from the records' in the second decimal.
- **The harness agrees.** Its exposure-matched null holds the basket at random times for the same exposure. This rule is at the 42nd percentile of it. A rule that chose its times well would be near the top.
- **The result is below my expectation.** I expected a Sharpe ratio of 0.25 to 0.5 and a drawdown of 25% to 40%. Both are worse. The mean exposure of 48% is what I expected.

The largest drawdown ran from March 2008 to March 2020. The condition cut the exposure to a mean of 26% in 2009 and 16% in 2015, but the unit still lost in the slow fall between them. A past return of 252 days changes sign late, and a commodity that has just risen can fall as fast as the others.

The next revision should not add another filter on past prices. The refutation test for a rule that is out of the market for half of the time should be a basket with the same exposure, and not the full basket.

## What it had to do without

- **Stocks and the basis.** The paper measures inventories directly. The past return is only a proxy, so this result does not test the paper's main finding. `norgate-futures` is under `wanted`, because its contract months give the basis.
- **A longer history.** The rule holds nothing until a future has 252 bars, so its first position is in October 1999. Most of the futures start in 2000, and the mean exposure is below 16% until 2002.
- **Yahoo's continuous series.** They roll on the provider's day, and the harness estimates the spread of each roll from the daily range. The data-quality and bad-tick checks gave warnings only.

## Literature issues

None. `docs/literature/` already reviews the three sources. This run was unattended, so it read no new ones.
