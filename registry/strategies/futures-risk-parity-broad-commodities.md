# Futures risk parity with a broad commodity class

A revision of `futures-risk-parity-commodities` (draw-1210003152), the seventh trial in the family `futures-risk-parity-vol-target`.

## In brief

- **Claim:** The three-class risk-parity mix keeps its edge when gold and copper are replaced by 15 commodity futures.
- **Rule:** Each week, hold ES, NQ, ZN, ZB and 15 commodity futures long, weighted inverse to their 252-day volatility, at a gross of 1.
- **Result:** Sharpe +0.43 against buy and hold's +0.23 from 1998 to 2026, with a drawdown of 43% against 47%; rejected.

## What failed in the family

`futures-risk-parity-commodities` added gold (GC) and copper (HG) to the family's four equity and Treasury contracts, and weighted all six inverse to their 252-day volatility, at a gross of 1. After #1129 it is a candidate: Sharpe +0.55 against 1/N's +0.52 from 2001 to 2026. But its own write-up found two faults:

- **The gain came from the class, not from risk parity.** 1/N of the same six contracts did about as well. After the source's sample end (2010), the rule's Sharpe ratio was +0.43 against 1/N's +0.44.
- **The class was mostly gold.** Gold rose more than tenfold from 2001 to 2026. The two metals were picked as the commodity class with that history in view, so the result carries hindsight.

The earlier members' faults (leverage charges, roll costs at the range-estimated spread, a poor two-class mix) are recorded in their own write-ups.

## The claim

Asness, Frazzini and Pedersen's broad risk parity holds a commodity class, not two metals. Gorton and Rouwenhorst's commodity premium belongs to a broad, equally weighted basket of commodity futures. So if the three-class mix has a real edge, it survives when gold and copper are replaced by every registered commodity future that has a positive price. If the earlier gain came only from gold's rise, it does not.

## The mechanism

Single commodities have large idiosyncratic shocks (weather, a mine, a pipeline) and low correlations with one another. A broad basket diversifies those shocks away, and keeps the common premium for bearing commodity price risk, which Gorton and Rouwenhorst find near the equity premium from 1959 to 2004. Inverse-volatility weights give each contract the same volatility, so the volatile contracts (natural gas, coffee, lean hogs) do not dominate. Hedgers who sell futures to lock in prices pay the premium. Stock and bond holders who don't hold commodities lose in inflation shocks, such as 2021 and 2022, when stocks and bonds fell together.

A known cost of this design: with one weight per contract, 15 commodity contracts take most of the book's nominal risk budget, against 2 equity and 2 Treasury contracts. Their low correlations with each other make the commodity sleeve's real risk smaller than its count. The grammar has no rule that gives each asset class the same risk, so the test accepts this. It is an honest test of the broad class, not of class-balanced risk parity.

## The sources

- Asness, Frazzini and Pedersen (2012), "Leverage Aversion and Risk Parity", reviewed in `docs/literature/leverage-aversion-risk-parity.md`. Its broad sample ends in 2010, and it was published in 2012, as the family's specs give. This is the spec's `source`, so the after-the-source span is 2011 to 2026.
- Gorton and Rouwenhorst (2006), "Facts and Fantasies about Commodity Futures", reviewed in `docs/literature/commodity-futures-facts.md`. Its sample ends in 2004, and the article was published in 2006. Its own follow-up found the premium not significant from 2005 to 2014 (3.67% a year, t = 0.76).
- `futures-risk-parity-commodities`'s run, for the rule and the faults above.

## What the dependency graph says

Of the contracts, only HO has a ticker report (`docs/tickers/HO.md`, data through 2026-12-07). Its section 4 says that the latest build has no usable edge for HO. The rule uses no edge from the graph.

## The exact rule

`futures-risk-parity-commodities`'s rule with one change of tickers. The book holds ES, NQ, ZN and ZB, and every registered commodity future except two: GC, SI, PL, HG, HO, NG, ZC, ZW, ZS, LE, HE, KC, SB, CT and CC. CL is left out because Yahoo's continuous series went below zero in April 2020, where a price-ratio return isn't defined. MGC is left out because it is the micro contract of GC. Each week, the 19 contracts are held long, weighted inverse to the standard deviation of their last 252 daily changes, at a gross of 1. Nothing is borrowed, and there is no volatility target. `family: futures-risk-parity-vol-target`. The benchmark is 1/N of the 19, held long.

## The result expected, and what refutes it

Expected: the claim fails. Long-only commodity futures earned little after 2008 because the curves were often in contango, and the follow-up to Gorton and Rouwenhorst found no significant premium from 2005 to 2014. The roll costs also grow, because agricultural contracts have wide range-estimated spreads (#1659). So I expect a lower Sharpe ratio than `futures-risk-parity-commodities`' +0.55, and the verdict rejected. That would say the family's candidate rests on gold.

The claim holds if the net Sharpe ratio over bills is at least +0.55, and the Sharpe ratio after the source's sample end (2010-12-31) is above 1/N's of the same 19 contracts. Either one failing refutes it. The deflated Sharpe ratio over the family's 7 trials, below the harness's level, rejects the unit as usual.

## The result

The test: `scripts/backtest.py futures-risk-parity-broad-commodities --family`, on Yahoo's daily continuous futures for the 19 contracts, from 1998-11-03 to 2026-12-09 (7,099 periods), with idle cash at the three-month bill rate and UK tax. The run starts in 1998 because PL lists first. The other contracts join as they list, from 2000 to 2001. The run also reran the family's six other members, so each counts 7 trials. Their verdicts did not change: `futures-risk-parity-commodities` and `futures-risk-parity-commodities-vol-target` stay candidates, and the other four stay rejected. Their records are committed with this one.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.872 against the level 0.95, over the family's 7 trials. StepM rejects a zero alpha, but the mean excess over buy and hold after costs and tax is −0.016% a period.

**Note, 2026-12-24 (#4138): the benchmark was levered, and the verdict stays "rejected".** Buy and hold set each future back to an old, larger share after a later listing. Without that error, it returns +223.1%, not +444.3%, with a drawdown of 46.8%, not 82.2%. This rule's own returns did not change. It now beats buy and hold on the monthly Sharpe ratio after costs and tax (one-sided p 0.035). The deflated Sharpe ratio, 0.890, is still under the level of 0.95. The text above gives the record before the fix.

| Metric | This revision, net | `futures-risk-parity-commodities`, net, this rerun |
| --- | --- | --- |
| Span | 1998-11-03 to 2026-12-09 | 2001-09-05 to 2026-12-09 |
| A year | +7.2% | +5.4% |
| Volatility | 15.4% | 6.8% |
| Sharpe ratio over bills | +0.40 | +0.55 |
| Max drawdown | −43.5% | −20.6% |
| 1/N of its own tickers: a year, Sharpe, drawdown | +5.5%, +0.32, −47.4% | +6.8%, +0.52, −30.5% |
| Costs, share of the Sharpe ratio before costs | 27% | 23% |
| DSR, over 7 trials | 0.872 | 0.973 |

The after-the-source check gives Sharpe ratios on its own basis, not over bills. After the source's sample end (2010-12-31), this revision's Sharpe ratio is +0.50, against +0.68 for `futures-risk-parity-commodities` in the same rerun. Before it, +0.65 against +1.00. The check compares with the verdict's benchmark, buy and hold, which here holds only PL (#1184's warning): +0.13 after the source and +0.66 before it. The record has no 1/N series, so the second test of the claim (above 1/N of the same 19 after the source) can't be read from it.

**The thesis was refuted, as expected.** The net Sharpe ratio over bills is +0.40, below the +0.55 that the claim needed. It is lower than the gold-and-copper member's both before and after the source's sample end. So the family's two candidates rest on the choice of gold and copper, not on a broad commodity class. A broad, long-only commodity sleeve earned little after 2010, as the Gorton and Rouwenhorst follow-up found for 2005 to 2014.

**What the broad class did do.** The rule beat 1/N of the same 19 contracts by a wide margin (+0.40 against +0.32), with a slightly smaller drawdown. Inverse-volatility weights probably helped here, because the 19 contracts' volatilities differ more than the six metals and financials' did. But the book's volatility more than doubled, to 15.4%, and its drawdown to −43.5%. The 15 commodity contracts take most of the risk budget, so the book became a commodity index with a little equity and Treasury risk, not a three-class mix.

**What stays in the way.** A fair test of broad risk parity needs each asset class to take the same risk, whatever the number of contracts in it. The sizing grammar has no rule for that: `inverse_volatility` gives each contract the same risk. A further revision should add class-level weights to the grammar first, with tests, and then test this book with each class at a third of the risk.

A correction to the thesis above: it first said that this is the fifth trial over 5 trials. The family has seven members with this one, as the run counted. The claim, the rule and the refutation test did not change.

**Note (2026-12-26, #4282):** The old exposure null shifted an almost constant gross exposure, so it only said whether the rule beat its benchmark's mean (p = 0.001). Circular shifts of the weights put the rule's timing at the 29th percentile (p = 0.709). So the pool-candidate check changes from pass to fail. The verdict stays `rejected`.

## What it did without

- **Weights by asset class.** The grammar gives each contract the same risk, so the commodity class took most of it (see above).
- **Crude oil.** CL is left out, because its series went below zero in 2020. HO and NG stand in for energy.
- **Quoted futures spreads.** Each roll pays the range estimate (#1659). Recorded `databento-cme-globex` under `wanted`.
- **Adjusted futures.** Yahoo's continuous series are unadjusted, so each roll is a price jump in the returns (#464's warning). LE and HE show runs of equal closes and many suspect moves in the data-quality check.
- **A 1/N series in the record,** for the after-the-source comparison with 1/N.

## Literature issues opened

None. Both sources are reviewed already, in `docs/literature/leverage-aversion-risk-parity.md` and `docs/literature/commodity-futures-facts.md`.
