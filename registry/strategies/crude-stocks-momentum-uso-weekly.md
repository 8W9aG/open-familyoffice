# Hold crude oil while its stocks are low and its price has risen over a year

Draw `draw-1209013018`: a revise draw for a weekly strategy in the commodities market. It revises `crude-stocks-yoy-uso-weekly`, and it is a new trial in the family of `crude-draw-uso-weekly`. This thesis was written before any test.

## What failed in the unit it revises

`crude-stocks-yoy-uso-weekly` held USO while US commercial crude stocks were below their level 52 reports before. It was rejected: Sharpe −0.31 against USO's +0.02. Its write-up names two faults:

- **The level alone was a poor signal.** USO fell 11.9% a year on the days that the rule held it, and rose 14.9% a year on the other days.
- **It held USO into a crash.** Stocks were below the year before for most of 2014, and the rule stayed in USO through the fall of late 2014.

The rule read one noisy measure of scarcity. US stocks can be low while oil is plentiful elsewhere, or while demand falls. This revision keeps the inventory signal and asks the price to confirm it.

## The claim

Low US crude stocks mark a period when USO pays a premium only if USO's price has also risen over the last 12 months. A rule that holds USO only when both are true, and bills otherwise, beats USO bought and held after costs.

## The mechanism

The Theory of Storage says that a long futures position earns a larger premium when inventories are low. Gorton, Hayashi and Rouwenhorst write that "the level of inventories is a noisy measure of the true state of inventories because of demand shocks". They use price signals, such as the return over the 12 months before, as other measures of that state. When true inventories are low, past returns tend to be high.

So the two signals measure one state with different errors. When stocks are low and the price has fallen over a year, the price says that oil isn't scarce. That was the case in late 2014, and the rule then holds bills. The losers are the hedgers who pay for insurance while oil is scarce.

USO's own return is a fair price signal here, because it includes the roll. A fund that rolls front months loses in contango, so its 12-month return is lower when the curve says that oil is plentiful.

## The sources

Gorton, G. B., Hayashi, F. and Rouwenhorst, K. G. (2012). *The Fundamentals of Commodity Futures Returns.* Hitotsubashi ICS-FS Working Paper FS-2012-E-002, version of January 2012. The sample is 31 commodity futures from January 1971 to December 2010. The last excess return runs to the end of January 2011, so the spec gives the sample end as 2011-01-31, and the publication as 2012.

- Portfolios with low inventories earned 8.93% a year over cash, and those with high inventories 2.03% (Table 5).
- Portfolios with high returns over the prior 12 months beat those with low returns by 11.94% a year (t = 4.40, Table 7).

The paper sorts many commodities against each other on one signal at a time. It doesn't test the two signals together, and it doesn't time one commodity. Both steps are this unit's own. Issue #1486 asks for a full review.

## The exact rule

- Ticker: USO.
- Stocks: the `stocks` field of `macro-calendar`'s `wpsr.crude`, the last release visible when the rule acts, is below the same field 52 releases before. This is the earlier unit's signal, unchanged.
- Price: USO's return over its last 252 daily bars is above zero.
- Sizing: hold USO fully when both are true, else bills. Rebalance weekly.
- Parameters: `year: 52` (releases), `lookback: 252` (trading days, the paper's 12 months) and `zero: 0`. They are set here, before the test, and not tuned.
- Family: `crude-draw-uso-weekly`.
- Benchmark: USO bought and held.

**Hindsight.** The price condition was chosen after the earlier unit's loss in 2014 was known, on the same data. The family's trial count covers part of that, not all of it. An improvement over the earlier unit in 2014 is therefore no evidence for the claim.

## The result expected, and what refutes it

Expected: the rule is in USO for about a quarter of the time, mostly in 2018, 2021 and 2022. Its drawdown is far smaller than the 78% of the earlier unit, and its Sharpe ratio is above USO's. The trend lags, so it still gives back part of each rise.

Refuted if its mean excess return over USO after costs is at or below zero, or if its mean return after costs is at or below the bill rate. The harness's deflated Sharpe ratio, over the family's three trials, decides the verdict label.
