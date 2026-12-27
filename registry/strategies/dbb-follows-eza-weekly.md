# Base metals after a rising week for South African stocks

## In brief

- **Claim:** DBB earns more for its risk in the weeks after South African stocks (EZA) rose.
- **Rule:** Each week, hold DBB when EZA's return over the last five bars is above zero, else bills.
- **Result:** Sharpe -0.57 against DBB's +0.08 from 2007 to 2026, with a drawdown of 83% against 61%; rejected.

## The claim

At the start of each week, hold DBB (the Invesco DB Base Metals Fund, of aluminium, zinc and copper futures) when EZA (the iShares MSCI South Africa ETF) rose over the last five daily bars. Hold bills when EZA fell. From 2007 to now, this earns a higher Sharpe ratio than DBB bought and held, with a smaller largest loss, and the edge stays after 2020.

## The mechanism

South Africa's stock market is heavy in miners and in firms that live on the world's demand for raw materials, and the rand moves with the prices of metals. EZA is priced in US dollars, so it carries both the stocks and the rand. Equity and currency traders who follow the demand of China and of the emerging markets act on news about it faster than the holders of a fund of base-metal futures, which is held mostly by slow allocators. So a rise of EZA is a sign of better demand for metals that DBB shows only some days later. The holders who stay long DBB through a week in which the emerging-market demand story turned down lose to the rule.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `yahoo-finance/EZA -> yahoo-finance/DBB`: lag 1, sign +1, Granger, daily, q 8.2e-04. A rise of EZA on a day predicts a higher DBB return on the next day. The draw suggested this edge. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- `slv-follows-eem-hourly` tested a related edge (EEM to SLV) at an hourly horizon, and `dbb-danish-rate-easing` tested another edge to DBB at a monthly horizon. This unit tests a different edge, at a weekly horizon, so it is a new family, not a revision.
- No ticker report covers DBB or EZA. No paper is the source: the step from the edge to a rule is this thesis's own. This run is unattended, so no paper was searched for it.

## What the dependency graph says

The thesis rests on one edge, from the build of 2020-01-01: EZA predicts DBB at a lag of one day with a positive sign. The thesis agrees with the sign. The draw's horizon is weekly, so the rule reads EZA's return over one week (five daily bars), not one day, and holds for one week. This is a stretch of the edge: the edge is for one day, and part of its effect may be gone before the week of the hold starts. The draw also suggested edges from the euro area's CPI to DBE and USO, from Denmark's interbank rate to DBB, and from EEM to SLV; the rule does not use them.

## The exact rule

- Ticker: DBB, with distributions reinvested. EZA is only read, never held. Benchmark: DBB bought and held (the default).
- Rebalance: weekly, on daily bars.
- Signal: `return(ticker(EZA), lookback) > $zero`, with `lookback: 5` and `zero: 0`.
- When the signal holds, hold DBB with the whole book. Else hold bills.
- No parameter was tuned. Five bars is one week, the draw's horizon.

## The result expected, and what refutes it

Expected: a Sharpe ratio above DBB's from 2007, with a smaller largest loss, because the rule is out of DBB in most weeks of the falls of late 2008, 2011, 2015 and 2022, when emerging-market stocks fell with metals or before them. The rule turns over often (it can switch each week), so costs take part of the gain, and it is in DBB about half of the time.

Refuted if the net Sharpe ratio is not above DBB's, or if the largest loss is not smaller, or if the edge does not hold after 2020-01-01 (the Sharpe ratio after the source is not above DBB's).

## The test

`uv run python scripts/backtest.py dbb-follows-eza-weekly`, on 2026-12-16. It ran on daily bars from 2007-01-17 to 2026-12-14 (5,010 bars), as the first trial of its family, with a weekly rebalance. DBB's distributions are reinvested. The DSR, StepM and the excess check read the window after the graph's build of 2020-01-01.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.346 over 1 trial, below the level of 0.95, and StepM does not reject a zero alpha at a family-wise error of 10%. The look-ahead oracle was caught. The Sharpe ratio over bills, after costs and UK tax, is below the benchmark's.

| | The rule, net | DBB bought and held |
| --- | --- | --- |
| Return a year | -5.9% | +0.7% |
| Volatility | 15.9% | 22.6% |
| Sharpe ratio | -0.44 | +0.08 |
| Max drawdown | -77.3% | -60.6% |

**After the source.** Before 2020-01-01, the Sharpe ratio was -0.51 against DBB's +0.00. After it, the Sharpe ratio was +0.07 against DBB's +0.47, with a mean excess of -0.033% a day. So the edge did not hold after the build that found it, and it did not hold before it either at this horizon.

The rule was in DBB for 53% of the time, with a beta of 0.49 to it. It switched often: its costs over the whole span came to 72% of the starting capital, which is most of its loss. But the timing itself was also bad. In the market, its return was -0.020% a day against DBB's +0.012%, its in-market PSR 0.21, and the exposure null's p-value 0.997: random weeks with the same exposure did better in all but 0.3% of draws. The FF5 and momentum alpha is -0.075 ± 0.033, below zero at two standard errors.

**Did the thesis hold?** No, on all three tests: the Sharpe ratio is below DBB's, the largest loss is larger, and the Sharpe ratio after 2020 is below DBB's. A rise of EZA over a week did not lead a rise of DBB over the next week. The one-day edge, if it is real, is gone before a weekly rule can trade it, and a weekly rule that reads it pays for a switch about every two weeks. The negative in-market return hints at a weak reversal at one week, not a continuation, but this test does not measure that, and a test of it would be a new trial.

## What it had to do without

- The edge is for one day. The draw's horizon is weekly, so the rule stretched it to a week. A daily rule on the same edge would be a new trial in this family.
- DBB starts in 2007, and EZA's US close is the same as DBB's, so the rule reads no time zone lead: the edge, if real, is a lead between two US-traded funds.

No dataset is wanted: the data were enough to refute the rule.

## Literature issues opened

None. The source is the dependency graph, not a paper, and this unattended run did not search for one.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBB`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 5 bp. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -7.77% | -7.15% |
| Sharpe ratio, net | -0.567 | -0.522 |
| Maximum drawdown | -82.8% | -82.7% |
| Costs, of capital | 78.6% | 75.8% |
| Deflated Sharpe ratio | 0.247 | 0.374 |

The verdict does not change.
