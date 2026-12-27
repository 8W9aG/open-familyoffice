## In brief

- **Claim:** Gold's return over its last two days predicts the yen's next day against the dollar, as the dependency graph's edge says.
- **Rule:** Each day, hold JPYUSD long after gold's two-day return was above zero, and short after it was below.
- **Result:** Return +4.6% a year against bills' +1.8% from 2012 to 2026, with a Sharpe of +0.35 and a drawdown of 15%; rejected.

## The claim

Each day, hold the Japanese yen long against the US dollar (JPYUSD) when gold rose over its last two daily bars, and short when gold fell. This is the dependency graph's edge at its own lag. Over the whole sample this earns a Sharpe ratio above zero against bills, after costs and carry, and the edge stays after 2020-01-01.

## Why this is a revision

`jpy-follows-gold-weekly` tested the same edge as a weekly rule, reading gold's last five daily bars. Its verdict was `rejected`. Its write-up gave three gaps between the rule and the edge. The rule read a week, but the edge is at a lag of two days. The closes of MGC=F and JPYUSD are hours apart, and a week hides that. The rule did not trade until a week had passed. This revision tests the edge as the graph found it: daily, with gold's last two daily bars. So it is a new trial in the family `jpy-follows-gold-weekly`, and the family's DSR counts both trials (#1217).

I read the weekly unit's result before writing this thesis. I saw its summary line and its before/after split: a Sharpe ratio of +0.33 before 2020-01-01 and −0.04 after. So the hypothesis is not blind to how the edge did after its build in weekly form. A daily form is a different test of the same edge, but my prior from that result is that the edge did not last.

## The mechanism

Gold and the yen are both safe havens. In a risk-off spell, investors buy gold and Japanese investors bring money home, so the yen rises (Ranaldo and Söderlind 2010; Baur and Lucey 2010). Gold trades nearly around the clock, and macro investors buy or sell it at once when news arrives. Part of the yen's move comes from slower flows: Japanese insurers, pension funds and exporters change their hedges over days. If the yen's part of the move comes a day or two later, then gold's last two days predict the yen's next day. The holders who hedge or repatriate late lose to the rule, because they buy the yen after its price has moved.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `yahoo-finance/MGC=F -> yahoo-finance/JPYUSD=X`: lag 2, sign +1, Granger, daily, q 1.4e-06. The draw suggested it. A Granger test at lag 2 regresses JPYUSD's daily return on its own two lags and on gold's two lags (`open_familyoffice/graph/graph.py`, `_design`). The sign is the sign of the sum of gold's two coefficients. So the closest rule is the sign of gold's return over its last two daily bars. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample. The spec gives `source` with `published: 2020-01-01`.
- Ranaldo and Söderlind (2010), "Safe haven currencies". Open literature issue #1082.
- Baur and Lucey (2010), "Is gold a hedge or a safe haven?". Open literature issue #1079.
- Neither paper gives a rule that reads gold to trade the yen. The step from the edge to a rule is this thesis's own.

## What the dependency graph says

No ticker report covers JPYUSD or MGC (`docs/tickers/` has neither). The thesis rests on one edge, from the build of 2020-01-01: MGC=F predicts JPYUSD=X at a lag of two days with a positive sign. The thesis agrees with that sign and uses that lag. The same build gives `fred/DEXJPUS -> JPYUSD=X` (lag 5, sign −1). That edge is likely the gap between the noon New York fix and Yahoo's midnight close, and the rule does not use it.

## The exact rule

- Ticker: JPYUSD. Benchmark: bills (cash).
- Rebalance: daily, on daily bars.
- Score: gold's return over its last 2 daily bars, `return(series(yahoo-finance MGC=F Close), 2)`, read only as a signal.
- Hold JPYUSD with the whole book, long when the score is above zero and short when it is below. JPYUSD earns or pays its short-rate gap as carry (#1081).
- No parameter was tuned. The window of 2 is the edge's lag.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills near zero after costs. The sign flips on about half of the days, and each flip trades twice the book at JPYUSD's spread of 1 basis point. Before costs, a Sharpe ratio of about +0.2 to +0.4 before 2020, as the weekly form earned.

Refuted if the net Sharpe ratio over bills is not above zero, or if the mean return after 2020-01-01 is not above zero.

## The test

`uv run python scripts/backtest.py jpy-follows-gold-daily --family`, on 2026-12-17. It ran on daily bars from 2012-05-06 to 2026-12-16 (3,805 bars), as the second trial of the family `jpy-follows-gold-weekly`. The sample starts when MGC=F's bars are on the correct scale (#2625). The same command reran `jpy-follows-gold-weekly`, so its record now counts 2 trials. Its verdict stays `rejected` (+0.9% a year, a Sharpe ratio of −0.05, a drawdown of 36.0%).

Yahoo's FX bars are dated on the day that their close was struck, 00:00 UTC (`open_familyoffice/data/markets/yahoo_fx.py`). The COMEX close of gold comes some hours before that. So the rule reads gold's close before the yen's close at which it trades, and the harness caught its planted look-ahead oracle.

## The result

**Verdict: `rejected`.** The verdict reads only the 1,810 days after the graph's build of 2020-01-01, because the build saw every day before it (#2744). On that window, the deflated Sharpe ratio is 0.465 over 2 trials, below the level of 0.95. StepM at a family-wise error of 10% does not reject a zero alpha. The mean excess over bills after costs is above zero, so that check passes. The figures below are for the whole span.

| | The rule, net | Bills |
| --- | --- | --- |
| Return a year | +5.1% | +1.8% |
| Volatility | 9.2% | 0.2% |
| Sharpe ratio | +0.40 | |
| Max drawdown | −15.0% | 0.0% |

The rule held JPYUSD, long or short, on 99.8% of days. Its turnover was 0.46 of the book a day, and its costs took 10% of its Sharpe ratio before costs, within Carver's limit of a third. Its alpha on the Fama-French five factors and momentum is +3.7% a year with a standard error of 2.4%. Its beta to the market is 0.01. It was not a pool candidate: its in-market PSR is 0.938, below 0.95.

**The edge held after the source, but more weakly.** The harness splits the sample at the graph build's date, 2020-01-01:

| | Periods | Sharpe ratio | Mean excess a period |
| --- | --- | --- | --- |
| Before 2020-01-01 | 1,995 | +0.67 | +0.020% |
| After 2020-01-01 | 1,810 | +0.52 | +0.007% |

**Did the thesis hold?** By the two tests that the thesis set, yes. The net Sharpe ratio over bills is above zero, and the mean return after 2020-01-01 is above zero. The result is also better than the thesis expected: a Sharpe ratio of +0.40 after costs, not near zero. But the evidence is not strong enough for the protocol. After 2020 the mean excess is a third of what it was before, and a DSR of 0.465 over two trials is far from 0.95. So the edge has not been shown to be real, and the verdict is `rejected`.

The daily form did much better than the weekly form, which earned nothing after 2020. So most of what the edge holds is in the first day or two after gold moves, and a week dilutes it with days on which gold says nothing. This agrees with the slow-hedging mechanism only in part. A lead that lasts one or two days could also come from the hours between gold's COMEX close and the yen's 00:00 UTC close. In those hours the yen can catch up with gold, and the rule then trades a move that has in part already happened. That alone would give a lead of one day, not two.

## What the unit had to do without

- Gold's and the yen's closes are some hours apart: gold's at the COMEX close, the yen's at 00:00 UTC. Hourly bars of both, struck at the same time, would show how much of the lead is that gap. Yahoo keeps only about two years of hourly FX bars. This is recorded under `wanted`.
- Gold's price from MGC=F has correct bars only from 2012, so the test has no span before it. GC=F starts in 2000, but the edge names MGC=F.
- The tax model does not cover short positions, so the figures are before tax.

## Datasets that would help

One is recorded under `wanted`: Dukascopy's hourly XAUUSD and USDJPY from their ticks, so that both closes can be struck at the same hour.

## Literature issues

None opened. The two papers that the thesis cites already have open issues: #1082 (Ranaldo and Söderlind 2010) and #1079 (Baur and Lucey 2010). The rule rests on the graph's edge, which is not a paper.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.10% | +4.57% |
| Sharpe ratio, net | +0.402 | +0.346 |
| Maximum drawdown | -15.0% | -15.0% |
| Costs, of capital | 15.0% | 24.2% |
| Deflated Sharpe ratio | 0.465 | 0.432 |

The verdict does not change.
