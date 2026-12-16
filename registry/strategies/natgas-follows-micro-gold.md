## The claim

The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found that micro gold futures (`yahoo-finance/MGC=F`) predict natural gas futures (`yahoo-finance/NG=F`) two days later with a positive sign, at a q of 3.1e-15. The claim under test: after the build, holding NG long when MGC rose over the past two days and short when it fell earns more than bills.

## The mechanism, and why we expect it to fail

No direct economic link from gold to natural gas is known. A shared factor, such as the dollar or inflation news, could reach gold first and natural gas later. But NG's price comes mostly from weather, storage and LNG demand, so any such factor would be small.

A data defect is a more likely cause of the edge. Yahoo quotes `MGC=F` at a tenth of its scale from 2010-10-04 to 2012-04-25 (#2625). On 2012-04-27 the close jumps from 164.10 to 1,664.80, a return of about +914%. Two trading days later, NG closed up 3.8% (on 2012-05-01), after +4.5% the day before. In a Granger regression on returns, one point of +914% can set the sign and the significance of a lag by itself. The other edges that the build finds from MGC support this. MGC appears as the source of 16 of the 270 suggested edges, onto unrelated targets (cocoa, hogs, cotton, corn, the yen, Intel, Target, Merck and others), each at a different lag. A real gold factor would not reach Intel at lag 4, Merck at lag 1 and Weyerhaeuser at lag 1 with the opposite sign.

The store now leaves out MGC's bars before 2012-04-27 (`open_familyoffice/storage/false_bars.py`, #2777). So this backtest reads only true bars, and the window after the build is clean in any case.

If the edge were real, the loser would be NG traders who are slow to react to the macro news that gold reacts to first.

## Sources

- The dependency graph's build as of 2020-01-01 (`registry/graphs/suggested-edges.json`), edge `MGC=F -> NG=F`, Granger, daily, lag 2, sign +1, q 3.1e-15. Its data ends on 2020-01-01 and it was published (built) as of 2020-01-01. The harness reads the span after 2020-01-01 as out of sample (#1342).
- No paper. An edge from the graph is a hypothesis, not a result (#2437, `docs/soundness.md` O10).

## What the dependency graph says

`MGC=F -> NG=F` is the only edge onto NG in the suggested set. The rule rests on it and names it in `edges`. Neither MGC nor NG has a ticker research report in `docs/tickers/`.

Related units from the same build: `graph-multileg-fixed`, `graph-singleleg-fixed` and the SPRT variants traded the edge `MGC=F -> CC=F` (lag 4, sign −1, q 3.0e-38). All were rejected after 2020-01-01, with Sharpe ratios from −0.84 to −1.44. This unit is a separate edge with a different target, so it is a new trial and not a revision of that family.

## The exact rule

- Ticker: `NG` (Yahoo's front month, back-adjusted by the store, #2836). Signal: `yahoo-finance/MGC=F` `Close`.
- Each day, compute MGC's return over the past 2 daily bars. The lag of 2 is the edge's lag, not tuned.
- Hold NG long with the whole book when that return is positive, and short when it is negative (`side: sign`).
- Benchmark: bills (`cash`), because the rule is long or short.
- Edge and source: `graph: all`, `published: 2020-01-01`, so the verdict reads the span after 2020-01-01.

## The result expected, and what refutes it

Expected: no edge after 2020-01-01. The Sharpe ratio after the build is close to zero or negative, and the unit is `rejected`.

The thesis holds only if the Sharpe ratio after 2020-01-01 is above zero after costs and the deflated Sharpe ratio passes. It is refuted if either check fails.
