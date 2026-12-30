# Cyclical commodities while the real yield falls

Draw `draw-1230164213`: a revise draw in commodities, at a quarterly horizon. It revises `cyclical-commodities-two-year-rising`, in the same family. This thesis was written before any test of this rule.

## In brief

- **Claim:** cyclical commodities earn more than bills after the real yield falls, because holding them then costs less.
- **Rule:** each quarter, hold DBA, DBB and DBE in thirds while the 10-year TIPS yield is below its value six months before, else bills.
- **Result:** Sharpe +0.27 against the three funds' +0.12 from 2007 to 2026, with a drawdown of 52% against 68%; rejected.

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

## Result

**The test.** `uv run python scripts/backtest.py cyclical-commodities-real-yield-falling --family`, the family's second trial, from 2007-04-03 to 2026-12-29 (4,967 daily periods). The record is `backtests/cyclical-commodities-real-yield-falling.json`. The figures in the table are net of costs and before UK tax.

| | The rule | The three funds held |
| --- | --- | --- |
| Return a year | +4.2% | +2.1% |
| Sharpe ratio | +0.27 | +0.12 |
| Maximum drawdown | 52% | 68% |

The verdict is **rejected**. Four checks fail:

- **Deflated Sharpe ratio.** It is 0.710 over the family's two trials, against the level of 0.95.
- **StepM.** It does not reject a zero alpha.
- **Excess after costs and tax.** After UK tax, the monthly Sharpe ratio is 0.008 below the benchmark's (one-sided p 0.56).
- **Maximum drawdown.** It is 52.3%, over the cap of 50%.

**The thesis did not hold.** The daily Sharpe ratio before tax is above the funds', as the thesis expected, but the verdict is below `candidate`, which the thesis said would refute it. The gate also shows no clear skill at timing. The rule was in the market 55% of the time, and its spells there did no better than chance allows (p 0.18 against random spells of the same length). So the higher return may come from holding the funds for less time while they did poorly.

| Span | The rule: Sharpe, return a year | The funds: Sharpe, return a year |
| --- | --- | --- |
| 2007 to 2009 | +0.36, +7.1% | +0.13, +1.6% |
| 2010 to 2019 | -0.05, -0.6% | -0.24, -3.7% |
| 2020 to 2026 | +0.65, +10.3% | +0.55, +11.1% |

The rule has the higher Sharpe ratio in each span, so the gain is not from one span only. But it lost money from 2010 to 2019.

**What the change of signal fixed, and what it did not.**

- **2008: fixed.** The rule held from January to September 2008 and lost 4.1%. It was out for the fourth quarter, the worst of the crash. The funds lost 34% in the year, and the rule lost 6%.
- **2014 and 2015: not fixed.** The thesis expected the rule to be out for most of these years. It held from July to December 2014 (-20.0%) and from April to September 2015 (-14.1%). The 10-year real yield was below its level six months before at both dates, while oil fell. So a falling real yield can go with weak demand, and then commodities fall too.
- **2020 and 2021: partly.** It held from April 2019 to March 2021 (+3.2%), through the crash of March 2020 and the recovery. It was out from April to September 2021, and made 15% in 2021 against the funds' 36%.
- **2022: better than expected.** It held the first quarter of 2022, was out from April, and made 23% in the year against the funds' 9%.

Two spells carry much of the later gain: October 2021 to March 2022 (+23.2%) and July 2025 to March 2026 (+33.9%). Sixteen spells in 20 years are few, so no one of these readings is firm.

**After the source.** All of the test is after Frankel's paper of December 2006, so the `after the source` check passes on the whole span and says nothing more than the table does.

**The first rule's record.** It was run again to count this trial. Its Sharpe ratio is -0.13, its deflated Sharpe ratio falls to 0.118, and it stays rejected.

**What the unit had to do without.** The DB funds start in 2007, so the test sees few cycles in the real yield. The rule reads a 10-year yield, because no shorter real yield is registered. FRED's 5-year TIPS yield (DFII5) would be nearer to the cost of holding inventory, but it would be another trial, and there is no sign that it would fix 2014. The rule cannot tell a real yield that falls because policy is easy from one that falls because growth is weak. That is the main gap that this trial shows.

**Literature.** The thesis cites Frankel, whose review is open as #3824. No new issue was needed.
