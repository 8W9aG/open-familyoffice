# Commodity futures, equal-weighted, only those that rose over the past year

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
