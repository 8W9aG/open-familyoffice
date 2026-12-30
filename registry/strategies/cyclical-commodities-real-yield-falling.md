# Cyclical commodities while the real yield falls

Draw `draw-1230164213`: a revise draw in commodities, at a quarterly horizon. It revises `cyclical-commodities-two-year-rising`, in the same family. This thesis was written before any test of this rule.

## Thesis

**What failed.** The first rule held DBA, DBB and DBE while the nominal 2-year Treasury yield was above its value six months before. It lost money in each part of the sample. Its write-up gives the reason. The nominal yield rises late in a recovery, so the rule bought after the gain. It held through late 2008 and through the fall in oil from mid-2014, and it was out for the recovery from mid-2020. A rise in a nominal yield mixes two things: more expected inflation, which goes with dearer commodities, and a higher real yield, which makes them dearer to hold. The first rule bought both.

**The claim.** Cyclical commodities (agriculture, base metals and energy) earn more than bills after the *real* yield has fallen, and lose after it has risen. So hold them only while the 10-year TIPS yield is below its level six months before.

**The mechanism.** The real interest rate is the cost of holding a stock of a commodity. When it falls, firms keep more inventory, producers leave more in the ground, and investors move from bills to real assets. Each raises demand or cuts supply, and the price rises. When the real rate rises, each one reverses. The rule needs one more claim, which the model does not make: that the change in the real yield goes on, or that commodity prices respond over quarters and not at once. Policy moves in long cycles, and inventories and drilling adjust slowly, so either can hold. The losers are holders who keep a long-only commodity book while real yields rise, such as passive index investors.

**The sources.**

- Frankel, "The Effect of Monetary Policy on Real Commodity Prices", NBER Working Paper 12713 (December 2006), printed in *Asset Prices and Monetary Policy* (2008). It gives the model in which a lower real rate raises real commodity prices. The repo knows it only from its open literature issue (#3824). This was an unattended run, so I did not read the paper, and I quote none of its results. The issue says that the annual data start in 1950 and gives no end date. So the spec sets `published: 2006` and no `sample_end`. All of the backtest is after that date.
- Barsky, Epstein, Lafont-Mueller and Yoo (2021), as read for `gold-real-yield`, find that gold falls as the 10-year real yield rises. That is about gold, which this rule does not hold.
- The six-month window and the timing rule are this family's own choices, not a paper's.

**Hindsight.** The rule was written in 2026, after the first rule's failure was seen, and with the history of yields and commodities known. I expected that real yields rose in 2014 and 2015 and fell in 2020. So a pass here is weaker evidence than the record alone suggests. The family's deflated Sharpe ratio counts both trials.

**The dependency graph.** None of the three funds has a ticker report. The thesis uses no edge. `registry/graphs/suggested-edges.json` now suggests none, because none beat its control (#4088). The first write-up names a daily edge from `fred/DGS2` to WTI crude with a negative sign, from an older version of that file. It is no longer suggested, so it supports neither rule.

**The rule.**

- Universe: DBA (Invesco DB Agriculture), DBB (Invesco DB Base Metals) and DBE (Invesco DB Energy), as before.
- At the start of each quarter, read FRED's 10-year TIPS yield (DFII10) as it was known then.
- If it is below its value 126 daily observations before (about six months), hold the three funds, a third each.
- Otherwise hold three-month bills.
- Parameter: `days: 126`, kept from the first rule. It is not tuned. The series and the sign are the only changes.
- DFII10 is used because the registry has it and other strategies read it. A shorter real yield would be nearer to the first rule's two years, but no such series is registered.
- The benchmark is the three funds held in equal parts.

**The result expected.** A Sharpe ratio above the three funds held long, from 2007 to 2026, with a smaller drawdown. The rule should be in from late 2007 to mid-2008, out for most of 2014 and 2015, in from mid-2020 to 2021, and out for most of 2022 and 2023. It gives up the rise of early 2022.

**What refutes it.** A Sharpe ratio not above the benchmark's, or a verdict below `candidate`. It is also refuted if its spells in the market do no better than random spells of the same length, or if the gain comes from one of the spans 2007 to 2009, 2010 to 2019 and 2020 to 2026 only.
