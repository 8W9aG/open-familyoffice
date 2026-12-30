# Cyclical commodities while the 2-year yield rises

Draw `draw-1213121405`: an explore draw in commodities, at a quarterly horizon.

## In brief

- **Claim:** cyclical commodities earn more than bills while the 2-year Treasury yield rises, as the market prices a tighter Fed.
- **Rule:** each quarter, hold DBA, DBB and DBE in thirds while the 2-year yield is above its value six months before, else bills.
- **Result:** Sharpe -0.13 against the three funds' +0.12 from 2007 to 2026, with a drawdown of 53% against 68%; rejected.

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

## Result

**The test.** `uv run python scripts/backtest.py cyclical-commodities-two-year-rising`, one trial, from 2007-04-03 to 2026-12-11 (4,956 daily periods). The record is `backtests/cyclical-commodities-two-year-rising.json`.

| | The rule, net | The three funds held |
| --- | --- | --- |
| Return a year | -0.6% | +2.3% |
| Sharpe ratio | -0.11 | +0.13 |
| Maximum drawdown | 52% | 68% |

The verdict is **rejected**. The deflated Sharpe ratio is 0.31 against the level of 0.95, StepM does not reject a zero alpha, and the mean excess over the benchmark after costs and tax is below zero. The rule was in the market 53% of the time. In the market, its return was no better than the funds' (null p-value 0.87 against random spells of the same length). Costs took 70% of its Sharpe ratio before costs.

**The thesis did not hold.** It failed in each part of the sample, not only in 2008:

| Span | The rule: Sharpe, return a year | The funds: Sharpe, return a year |
| --- | --- | --- |
| 2007 to 2009 | -0.27, -4.8% | +0.14, +1.7% |
| 2010 to 2019 | -0.33, -3.3% | -0.24, -3.7% |
| 2020 to 2026 | +0.23, +5.2% | +0.58, +11.8% |

The expected timing went wrong in each of the three crashes named in the thesis:

- **2008.** The 2-year yield rose from its low of March 2008 to September 2008. So the rule held the funds in the fourth quarter of 2008, the worst quarter of the crash. It was out for the rally from October 2007 to mid-2008.
- **2014 to 2015.** The 2-year yield rose from 2013, when the Fed spoke of the end of its bond purchases. So the rule held from July 2013 to April 2015, through the fall in oil from mid-2014.
- **2020 to 2021.** The yield fell after the Fed's cuts in 2020. So the rule was out for the recovery in commodities from mid-2020 to March 2021. It was in from April 2021 to April 2023, which caught 2022 as the thesis expected.

A six-month change in the 2-year yield, read once a quarter, lags the turns in demand. The yield rises late in a recovery, and it can rise when the Fed is about to stop, not start. The daily edge from `fred/DGS2` to crude in the graph, with a negative sign, also argues against the thesis's direction.

**What the unit had to do without.** The DB funds start in 2007, so the test sees only two tightening cycles that ran their full course (2015 to 2018 and 2022 to 2023). The rule reads the market's yield, not the Fed's announced rate path. No `source` was set: the rule was written in 2026, with the history known, so the whole span carries hindsight.

**Literature.** The thesis cites only `docs/literature/commodity-futures-facts.md`, which the repo has. No literature issue was opened.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -0.75% | -0.68% |
| Sharpe ratio, net | -0.123 | -0.118 |
| Maximum drawdown | -52.7% | -52.7% |
| Costs, of capital | 8.8% | 7.7% |
| Deflated Sharpe ratio | 0.293 | 0.301 |

The verdict does not change.
