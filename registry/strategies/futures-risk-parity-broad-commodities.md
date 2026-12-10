# Futures risk parity with a broad commodity class

A revision of `futures-risk-parity-commodities` (draw-1210003152), the fifth trial in the family `futures-risk-parity-vol-target`.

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

Of the contracts, only HO has a ticker report (`docs/tickers/HO.md`, data through 2026-12-07). Its section 3 says that the latest build has no usable edge for HO. The rule uses no edge from the graph.

## The exact rule

`futures-risk-parity-commodities`'s rule with one change of tickers. The book holds ES, NQ, ZN and ZB, and every registered commodity future except two: GC, SI, PL, HG, HO, NG, ZC, ZW, ZS, LE, HE, KC, SB, CT and CC. CL is left out because Yahoo's continuous series went below zero in April 2020, where a price-ratio return isn't defined. MGC is left out because it is the micro contract of GC. Each week, the 19 contracts are held long, weighted inverse to the standard deviation of their last 252 daily changes, at a gross of 1. Nothing is borrowed, and there is no volatility target. `family: futures-risk-parity-vol-target`. The benchmark is 1/N of the 19, held long.

## The result expected, and what refutes it

Expected: the claim fails. Long-only commodity futures earned little after 2008 because the curves were often in contango, and the follow-up to Gorton and Rouwenhorst found no significant premium from 2005 to 2014. The roll costs also grow, because agricultural contracts have wide range-estimated spreads (#1659). So I expect a lower Sharpe ratio than `futures-risk-parity-commodities`' +0.55, and the verdict rejected. That would say the family's candidate rests on gold.

The claim holds if the net Sharpe ratio over bills is at least +0.55, and the Sharpe ratio after the source's sample end (2010-12-31) is above 1/N's of the same 19 contracts. Either one failing refutes it. The deflated Sharpe ratio over the family's 5 trials, below the harness's level, rejects the unit as usual.
