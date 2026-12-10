# Commodity ETFs while financial conditions loosen

Draw `draw-1210011601`: explore, commodities, weekly. The draw suggested DBA, DBE, DBB, USO and SLV, and Yahoo Finance.

## Thesis

Written on 2026-12-10, before any test.

**Claim.** A basket of commodity ETFs earns more per unit of risk when it is held only in the weeks after the Chicago Fed's National Financial Conditions Index (NFCI) fell over the last four weeks, and is in bills in the other weeks.

**Mechanism.** Commodity futures are held by leveraged and financial investors as well as by hedgers. When financial conditions tighten, credit spreads widen, funding costs rise, the dollar usually gains, and leveraged holders cut risk. Commodity prices then fall on those sales and on lower expected demand. When conditions loosen, the reverse happens. The NFCI sums 105 measures of risk, credit and leverage in money, debt and equity markets, so it sees a tightening that is not yet in commodity prices. The ones who lose to the rule are the holders who sell in a tightening after the price has fallen, and the index funds that hold the full basket through every tightening.

**Sources.**

- No paper in `docs/literature/` tests the NFCI against commodities. This is an explore draw built from registered data and the literature already reviewed here, with no web search (an unattended run, #1528). So the spec sets no `source`, and there is no sample end or publication date to split at.
- `docs/literature/commodity-futures-facts.md` (Gorton and Rouwenhorst 2006) finds that commodity futures returns are procyclical. Its follow-up finds that the monthly correlation of commodities with stocks rose to 0.52 from 2005 to 2014. This is the base of the claim that commodities move with financial risk.
- `docs/literature/value-momentum-everywhere.md` (Asness, Moskowitz and Pedersen 2013) finds that funding-liquidity shocks move the returns of commodity strategies. It is about the cross-section, not about the level of the basket, so it supports the mechanism only in part.

**What the dependency graph says.** No ticker report (`docs/tickers/<TICKER>.md`) exists for DBA, DBB, DBE, GLD or SLV, and the NFCI is not a registered ticker, so the graph (build of 2026-12-08) has no edge from it. The thesis uses no edge of the graph, and the spec names none.

**The exact rule.**

- Tickers: DBA (agriculture), DBB (base metals), DBE (energy), GLD (gold) and SLV (silver). They are one fund for each sector, so energy is not counted twice, as it would be with both DBE and USO.
- Signal: FRED's `NFCI`, weekly, as known at each decision from its vintages. Its change over the last `weeks` = 4 weekly values: the newest value less the value 4 weeks before it. A negative NFCI change is a loosening.
- When the change is below `zero` = 0, hold the five ETFs in equal weights. Otherwise hold bills.
- Rebalance weekly. The benchmark is the default: buy-and-hold of the five ETFs in equal weights.

**The result expected.** A higher Sharpe ratio than the buy-and-hold basket over 2007 to 2026, with a lower maximum drawdown, because the rule should be in bills for most of the second half of 2008, early 2020 and 2022.

**What would refute it.** A Sharpe ratio at or below the buy-and-hold basket's, or a verdict of `rejected`. A rule that avoids the large drawdowns but misses the rebounds that start while conditions are still tight would also show the mechanism is too slow to use.
