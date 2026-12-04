# Futures risk parity with a commodity class

Draw `draw-1204064410`: a revise draw for `futures-risk-parity-vol-target` (weekly, futures). The family's three members, `futures-risk-parity-vol-target`, `futures-risk-parity-unlevered` and `futures-risk-parity-slow-weights`, stay published unchanged. This thesis was written before any test.

## What failed in the family

All three members hold ES, NQ, ZN and ZB with weights inverse to their volatility, and all three were rejected.

- `futures-risk-parity-vol-target` borrowed to a gross of 2 and paid the financing charge (#1129).
- `futures-risk-parity-unlevered` borrowed nothing, and its costs took 47% of its Sharpe ratio before costs.
- `futures-risk-parity-slow-weights` used 252-day weights with no target. It halved the turnover, but the costs stayed at 42% of capital, because almost all of them come from the rolls at the range-estimated spread (#1659). Its Sharpe ratio over bills was +0.06 against 1/N's +0.42.

The last write-up concludes that no faster or slower rule on these four contracts escapes the roll charge. That is true, but the cost is not the whole gap. Before costs, the slow-weights book had a Sharpe ratio of about 0.11, against 1/N's 0.42. The mix itself was poor.

## The claim

The family's four contracts are only two asset classes, equities and Treasuries. Asness, Frazzini and Pedersen's broad risk parity spreads risk across stocks, bonds, credit and commodities. A third class with low correlation to the other two adds return for the same risk. So the slow-weights rule with two commodity futures added, gold (GC) and copper (HG), has a higher Sharpe ratio than the slow-weights rule.

## The mechanism

Inverse-volatility weights give each contract about the same risk. With two equity and two Treasury contracts, the book is in effect a two-asset mix that holds mostly Treasuries. Its return came from the bond bull market, which ended in 2020. Gold and copper have low correlations with stocks, bonds and each other, and their risk premia come from other sources: inflation and crisis hedging for gold, and the industrial cycle for copper. With two contracts in each of three classes, each class gets about a third of the risk. Diversification raises the Sharpe ratio when the added class has a positive excess return and a low correlation. The investors who lose to it are those who hold only stocks and bonds and must pay more for a hedge in the years when both fall together, such as 2022.

Gold and copper, not crude oil, are the commodity class. Yahoo's continuous CL series went below zero in April 2020, and a price-ratio return isn't defined there. The two metals are registered commodity futures whose prices stay well above zero.

## The sources

- Asness, Frazzini and Pedersen (2012), "Leverage Aversion and Risk Parity", reviewed in `docs/literature/leverage-aversion-risk-parity.md`. Its broad sample of stocks, bonds, credit and commodities ends in 2010, and it was published in 2012, as the family's specs give.
- `futures-risk-parity-slow-weights`'s run, for the rule and the cost analysis.

## The exact rule

`futures-risk-parity-slow-weights`'s rule with one change: the tickers are ES, NQ, ZN, ZB, GC and HG. Each week, the six contracts are held long, weighted inverse to the standard deviation of their last 252 daily changes, at a gross of 1. Nothing is borrowed, and there is no volatility target. `family: futures-risk-parity-vol-target`. The benchmark is 1/N of the six, held long.

## The result expected, and what refutes it

Expected: a net Sharpe ratio over bills above slow-weights' +0.06, with a maximum drawdown no deeper than its −23%. The rolls still pay the range estimate, and gold and copper have high estimated spreads too, so the costs stay above a third of the Sharpe ratio before costs. The verdict probably stays rejected, until #1659 or #1129 is fixed.

Refuted if the net Sharpe ratio over bills is not above +0.06, or if it is not above +0.06 after the source's sample end (2010-12-31) too. The deflated Sharpe ratio over the family's 4 trials, below the harness's level, rejects the unit as usual.

A warning about hindsight: gold rose more than tenfold from 2001 to 2026. The added class may win for that one reason. The after-the-source span, 2011 to 2026, holds gold's fall from 2011 to 2015, so it is the fairer test.
