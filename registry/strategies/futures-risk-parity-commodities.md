# Futures risk parity with a commodity class

Draw `draw-1204064410`: a revise draw for `futures-risk-parity-vol-target` (weekly, futures). The family's three members, `futures-risk-parity-vol-target`, `futures-risk-parity-unlevered` and `futures-risk-parity-slow-weights`, stay published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Adding gold and copper as a third asset class raises the Sharpe ratio of unlevered risk parity in equity and Treasury futures.
- **Rule:** Each week, hold ES, NQ, ZN, ZB, GC and HG long, weighted inverse to their 252-day volatility, at a gross of 1, with no volatility target.
- **Result:** Sharpe +0.68 against the benchmark's +0.64 from 2001 to 2026, with a drawdown of 21% against 29%; candidate.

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

## The result

The test: `scripts/backtest.py futures-risk-parity-commodities --family`, on Yahoo's daily continuous ES, NQ, ZN, ZB, GC and HG futures from 2001-09-05 to 2026-12-03 (6,381 periods), with idle cash at the three-month bill rate and UK tax. The run also reran the family's three other members, so each counts 4 trials. All three stay rejected, and their records are committed with this one.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.753 against the level 0.95, over the family's 4 trials. StepM doesn't reject a zero alpha, and the mean excess over 1/N of the six after costs and tax is −0.016% a period.

| Metric | This revision, net | `futures-risk-parity-slow-weights`, net | 1/N of the six, this run |
| --- | --- | --- | --- |
| Span | 2001-09-05 to 2026-12-03 | 2001-09-25 to 2026-12-03 | 2001-09-05 to 2026-12-03 |
| A year | +3.5% | +2.0% | +4.8% |
| Volatility | 6.8% | 6.7% | |
| Sharpe ratio over bills | +0.28 | +0.07 | +0.51 |
| Max drawdown | −21.6% | −23.2% | −31.0% |
| Turnover a year | 85% | 67% | |
| Costs, share of capital | 70.6% | 41.5% | |
| Costs, share of the Sharpe ratio before costs | 43% | 43% | |
| DSR, over 4 trials | 0.753 | 0.365 | |

The after-the-source check gives Sharpe ratios on its own basis, not over bills. After the source's sample end (2010-12-31), the Sharpe ratio is +0.43 against 1/N's +0.44. Before it, +0.72 against +0.65. On the same basis, `futures-risk-parity-slow-weights` had +0.39 after the source. So the edge over 1/N that the rule had before the source didn't hold after it.

**The thesis held against its own test.** The Sharpe ratio over bills rose from +0.07 to +0.28, and the drawdown was shallower, at −21.6% against −23.2%. After the source, the Sharpe ratio was also above slow-weights' (+0.43 against +0.39). Neither stated refutation happened. Costs took the same 43% of the Sharpe ratio before costs. They grew as a share of capital because the book grew more and the metals pay wide range-estimated spreads, but not faster than the return.

**But the gain came from the class, not from risk parity.** 1/N of the same six contracts did better again, at +0.51, and its Sharpe ratio rose from 1/N of four's +0.42 too. So most of the rise is what gold and copper added to any mix over these 25 years, and gold rose more than tenfold in them. Equal risk in place of equal notional added nothing after 2010. Risk parity held its edge only in the source's own sample, where it beat 1/N, +0.72 against +0.65.

**What stays in the way.** The roll costs at the range-estimated spread (#1659), and the bill rate that a future's notional doesn't earn here (#1129), still take most of the book's return. The second costs a low-volatility book more Sharpe ratio than a high-volatility one, so it is a bias against risk parity in particular. A further revision of this family should wait for one of them to be fixed.

**Update (#1129).** After the harness stopped funding futures from cash, the 2001-09-05 to 2026-12-08 rerun moved this revision to **candidate** (DSR 0.984 over 4 trials): +5.4% a year, Sharpe +0.55 and −20.6% max drawdown against 1/N's +6.7% a year, Sharpe +0.52 and −30.5% max drawdown.

## What it did without

- **Quoted futures spreads.** Each roll pays the range estimate (#1659). Recorded `databento-cme-globex` under `wanted`.
- **The bill rate on the futures' notional.** The harness funds a future from cash (#1129).
- **Adjusted futures.** Yahoo's continuous series are unadjusted, so each roll is a price jump in the returns (#464's warning).
- **A broad commodity class and credit.** Gold and copper stand in for the source's commodity index. Crude oil is left out, because its series went below zero in 2020. No credit future is registered.

## Literature issues opened

None. Its source is reviewed already, in `docs/literature/leverage-aversion-risk-parity.md`.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, after costs and tax, less the benchmark's. It read the mean excess return before. On the rerun, the rule's Sharpe ratio beats its benchmark's by 0.0029 a period, and its mean excess is -0.000056 a period. The returns are the same as before, apart from new data at the end. The verdict moves from "candidate" to "paper trade".
