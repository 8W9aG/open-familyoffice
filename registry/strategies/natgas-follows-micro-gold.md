## In brief

- **Claim:** A graph edge says natural gas futures follow micro gold's two-day return with a positive sign.
- **Rule:** Each day, hold NG long when MGC rose over the past two daily bars, and short when it fell.
- **Result:** Return −92.5% a year against bills' +1.8% from 2012 to 2026, with a drawdown of 100%, as range-estimated costs swamp a gross edge near zero; rejected.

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

## The test

`uv run python scripts/backtest.py natgas-follows-micro-gold` on 2026-12-16, over 3,678 daily bars from 2012-05-03 to 2026-12-14. MGC's bars start on 2012-04-27, because the store leaves out the bars before that day (#2777). The edge window holds the 1,752 periods after 2020-01-01.

## The result

**Verdict: `rejected`.** The harness caught its planted look-ahead oracle. The checks read only the 1,752 periods after the build. In those periods, the Sharpe ratio is −5.03 and the mean excess over bills is −1.377% a period. The deflated Sharpe ratio is 0.000 over 1 trial (level 0.95), and StepM does not reject zero alpha. Over the full sample, the net return is −92.5% a year with volatility 60.9%, a Sharpe ratio of −4.08 and a maximum drawdown of 100%. Mean gross exposure is 99.7%, and turnover is 0.70 of the book a day. Bills returned +1.8% a year.

**The thesis held: the edge did not survive its build.** Costs cause most of the size of the loss. They do not cause the verdict:

- The rule flips side on about 35% of days. Each flip trades two units of the book. NG has no quoted spread in `registry/tickers/NG.yaml`, so the harness estimates one from the daily range (Abdi and Ranaldo's CHL, `open_familyoffice/costs/spreads.py`). That estimate is about 1% to 2% of the price in most years (2.2% in 2022). One NYMEX tick is USD 0.001, about 0.03% of a price near USD 3. Flip days show a cost of about 2.1% of capital each, for example on 2025-03-11 and 2025-03-13. The harness's trading-speed check says costs take 2,030% of the Sharpe ratio before costs. This is #1659 on daily bars.
- Before costs, the edge is near zero after the build. A check outside the harness on Yahoo's unadjusted closes, with days of a move over 15% left out, gave a Sharpe ratio before costs of −0.09 after 2020-01-01 with the signal at the edge's own timing. With the signal one day later, nearer the harness's timing, it gave +0.26. Before 2020 the same check gave +0.42 and +0.19, but the graph saw those years. Neither figure after the build is significant over 1,732 days. So with a true spread, the unit would still fail the deflated Sharpe ratio.
- The likely source of the edge is in the thesis. MGC's bar of 2012-04-27 jumped +914% on Yahoo's scale break (#2625), and NG rose 4.5% and 3.8% on the next two trading days. The other 15 edges from MGC in the suggested set, onto unrelated stocks, currencies and commodities at different lags, support this. They are most likely the same artifact, so a draw should treat an edge from `MGC=F` in `registry/graphs/suggested-edges.json` as suspect.

## What it did without

- A quoted spread for NG. The range estimate charges about 30 to 70 times one tick (#1659).
- Back-adjusted contract prices from a data vendor. The store back-adjusts Yahoo's front month by ratio at each roll (#2836), which is close to the truth but not exact.
- A graph build without MGC's false bars. The edge comes from a build that read them.

## Literature issues

None opened. The unit rests on a graph edge, not a paper.
