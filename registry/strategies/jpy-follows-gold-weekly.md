# The yen follows last week's gold price

Draw `draw-1211153227`: an explore draw for a weekly strategy in the FX market. This thesis was written before any test.

## In brief

- **Claim:** A week of rising gold predicts a stronger yen against the dollar in the next week.
- **Rule:** Each week, hold JPYUSD long after gold's five-day return was above zero, and short after it was below.
- **Result:** Return +0.7% a year against bills' +1.8% from 2012 to 2026, with a drawdown of 37%; rejected.

## The claim

Each week, hold the Japanese yen long against the US dollar (JPYUSD) when gold rose over the last five daily bars, and short when gold fell. Over the whole sample this earns a Sharpe ratio above zero against bills, and the edge stays after 2020-01-01.

## The mechanism

Gold and the yen are both safe havens: in a risk-off week, investors buy gold, and Japanese investors bring money home, so the yen rises (Ranaldo and Söderlind 2010; Baur and Lucey 2010). Gold trades nearly around the clock on COMEX and in London, and macro investors buy or sell it at once when news arrives. The yen's move comes in part from slower flows: Japanese life insurers, pension funds and exporters that change their hedges and repatriate over days, not hours. If the yen's part of a risk-off move takes days to arrive, then a week of rising gold predicts a stronger yen next week. The holders who hedge or repatriate late lose to the rule, because they buy yen after its price has moved.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `yahoo-finance/MGC=F -> yahoo-finance/JPYUSD=X`: lag 2, sign +1, Granger, daily, q 1.4e-06. A rise of the micro gold future predicts a higher JPYUSD two days later. The draw suggested this edge. This build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- Ranaldo and Söderlind (2010), "Safe haven currencies", find that the yen and the franc rise against the dollar when US stocks fall. Open literature issue #1082.
- Baur and Lucey (2010), "Is gold a hedge or a safe haven?", find that gold holds its value in the days of the largest stock falls. Open literature issue #1079.
- Neither paper gives a rule that reads gold to trade the yen. The step from the edge to a rule is this thesis's own. No paper's backtest is evidence here.

## What the dependency graph says

No ticker report covers JPYUSD or MGC, and the latest build's summary (`registry/graphs/all.json`) lists no edges into JPYUSD. The thesis rests on one edge, from the build of 2020-01-01: MGC=F predicts JPYUSD=X at a lag of two days with a positive sign. The thesis agrees with the sign. The rule reads the edge as gold's return over a week, not one day, because the draw's horizon is weekly and a lag of two days falls inside a week. The same build also gives `fred/DEXJPUS -> JPYUSD=X` (lag 5, sign −1), which is likely the gap between the noon New York fix and Yahoo's midnight close, and `MO -> JPYUSD=X`, which has no clear mechanism. The rule uses neither.

## The exact rule

- Ticker: JPYUSD. Benchmark: bills (cash).
- Rebalance: weekly, on daily bars.
- Score: gold's return over its last 5 daily bars, `return(series(yahoo-finance MGC=F Close), 5)`, read only as a signal.
- Hold JPYUSD with the whole book, long when the score is above zero and short when it is below. JPYUSD earns or pays its short-rate gap as carry (#1081), so a long yen mostly pays carry.
- No parameter was tuned. Five daily bars are one week.

## The result expected, and what refutes it

Expected: a small positive Sharpe ratio over bills, about +0.2 to +0.4, from the whole sample, and a positive mean return after 2020-01-01.

Refuted if the net Sharpe ratio over bills is not above zero, or if the mean return after 2020-01-01 is not above zero.

## The test

`uv run python scripts/backtest.py jpy-follows-gold-weekly`, on 2026-12-11. It ran on daily bars from 2010-10-26 to 2026-12-10 (4,198 bars), as the first trial of its family. The sample starts when Yahoo's MGC=F series starts.

## The result

**Note, 2026-12-12: rerun on correct gold bars, still `rejected`.** #2625 removed MGC's daily bars before 2012-04-27 from each read of the store, because Yahoo quotes them at a tenth of their scale. So the rerun starts on 2012-05-08. It returns +0.7% a year against bills' +1.8%, with a Sharpe ratio of −0.07, a drawdown of 34.9% and a DSR of 0.390. Before 2020-01-01 its Sharpe ratio is +0.27, and after it −0.04. The verdict and the reading below do not change. The figures below are the first run's.

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.488 over 1 trial, below the level of 0.95. StepM does not reject a zero alpha, and the mean excess over bills after costs is below zero.

**Protocol version 8 (#2744).** From 2026-12-11, the verdict reads only the 1,806 days after the graph's build of 2020-01-01. The build saw every day before it. On that window, the deflated Sharpe ratio is 0.172 over 1 trial, below the level of 0.95. StepM does not reject a zero alpha. The mean excess after costs and tax is -0.0128% a day. The verdict is `rejected`. The numbers below are for the whole span, as a report.

| | The rule, net | Bills |
| --- | --- | --- |
| Return a year | +1.1% | +1.6% |
| Volatility | 9.2% | 0.1% |
| Sharpe ratio | −0.01 | |
| Max drawdown | −34.8% | 0.0% |

The rule held JPYUSD for 99.9% of the time. Its costs took 11% of its Sharpe ratio before costs. Its alpha on the Fama-French five factors and momentum is +0.4% a year with a standard error of 2.3%.

**The edge did not hold after the source.** The harness splits the sample at the graph build's date, 2020-01-01:

| | Periods | Sharpe ratio | Mean excess a period |
| --- | --- | --- | --- |
| Before 2020-01-01 | 2,392 | +0.33 | +0.009% |
| After 2020-01-01 | 1,806 | −0.04 | −0.013% |

Before 2020, the span that the graph build saw, the rule earned a Sharpe ratio of +0.33, in the range that the thesis expected. After 2020 it earned nothing. So the thesis is refuted by both of its tests: the net Sharpe ratio is not above zero, and the mean return after 2020-01-01 is below zero. The edge looks like an in-sample fit of the build, as `papers/graph-edges-out-of-time/` warns. A cause can also be the change in the yen after 2021: as the gap between US and Japanese rates grew, the yen fell in most weeks whatever gold did, and gold rose strongly from 2023 while the yen fell. Then the rule was long the yen and paid the carry in the weeks that the yen lost most.

## What the unit had to do without

- Gold's price from MGC=F starts in 2010, so the test has no span before it. GC=F starts in 2000 and would give ten more years, but the edge names MGC=F, so the test used it.
- Yahoo stamps JPYUSD at midnight UTC and MGC=F at the COMEX settle, so the two closes are some hours apart. The rule reads a week, so a gap of hours is small against it.
- The rule tested only the sign of gold's move. It did not ask whether the move came in a risk-off week, when stocks also fell, which is when the safe-haven story applies.

## Datasets that would help

One is recorded under `wanted`: the Japanese Ministry of Finance's weekly figures of Japanese investors' purchases of foreign securities. These would test the slow-repatriation mechanism directly, in place of reading it through gold.

## Literature issues

None opened. The two papers that the thesis cites already have open issues: #1082 (Ranaldo and Söderlind 2010) and #1079 (Baur and Lucey 2010).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.88% | +0.68% |
| Sharpe ratio, net | -0.051 | -0.073 |
| Maximum drawdown | -36.0% | -37.2% |
| Costs, of capital | 3.4% | 7.0% |
| Deflated Sharpe ratio | 0.053 | 0.051 |

The verdict does not change.
