# Cyclical commodities while the 2-year yield rises

Draw `draw-1213121405`: an explore draw in commodities, at a quarterly horizon.

## Thesis

**The claim.** Cyclical commodities (agriculture, base metals and energy) earn more than bills while the market prices a tighter Fed, and lose while it prices cuts. So hold them only while the 2-year Treasury yield is above its level six months before.

**The mechanism.** The 2-year yield follows the expected path of the Fed's policy rate. The Fed raises its rate when demand is strong and inflation is high. These are the conditions in which demand for raw materials is near capacity and inventories are low. The market prices cuts when demand is weak, which is when commodities fall: 2008, 2015 and 2020. Gold and silver are left out, because gold has no yield and a rise in rates makes it cost more to hold. The losers are holders who keep a long-only commodity book through the start of an easing cycle, such as the passive index investors in `docs/literature/commodity-futures-facts.md`.

**The sources.** No paper states this rule. Gorton and Rouwenhorst (2006, `docs/literature/commodity-futures-facts.md`) find a commodity index that moved with inflation and that earned a premium of 5.23% a year from 1959 to 2004. Their sample ends in 2004 and the paper was published in 2006. Their authors' follow-up found only 3.67% a year, with a t-statistic of 0.76, from 2005 to 2014. The rule here is a timing rule on that premium, not a claim in the paper. So the spec sets no `source`, and the whole span is a test of a rule written in 2026 with knowledge of the history. That is hindsight: the three crashes named above were known when I wrote it.

**The dependency graph.** None of the three funds has a ticker report. In the build as of 2020-01-01 (`registry/graphs/suggested-edges.json`), `fred/DGS2` predicts `yahoo-finance/CL` (WTI crude) at a lag of one day with a negative sign. That is a daily edge: a rise in the 2-year yield is followed by a fall in crude the next day. This thesis is about a six-month trend and a quarterly hold, so it does not use that edge, and its sign is against it at the daily horizon. The suggested edges to DBB (the Danish interbank rate, and EZA) and to DBE (euro-area inflation) are not used.

**The rule.**

- Universe: DBA (Invesco DB Agriculture), DBB (Invesco DB Base Metals) and DBE (Invesco DB Energy).
- At the start of each quarter, read FRED's 2-year Treasury constant-maturity yield (DGS2) as it was known then.
- If it is above its value 126 daily observations before (about six months), hold the three funds, a third each.
- Otherwise hold three-month bills.
- Parameter: `days: 126`. It is the only choice, and it is not tuned. Six months is about two Fed meetings either side of the quarter.
- The benchmark is the three funds held in equal parts.

**The result expected.** A Sharpe ratio above the three funds held long, from 2007 to 2026, with a smaller drawdown. The rule should be out in late 2008, in 2015 and in 2020, and in during 2022.

**What refutes it.** A Sharpe ratio not above the benchmark's, or a verdict below `candidate`. The rule is also refuted in spirit if it beats the benchmark only by missing 2008: the years 2010 to 2026 then should show no gain.
