# Four currencies against the dollar in FOMC weeks

Draw `draw-1204041833`: an explore draw for a weekly strategy in the fx market. This thesis is committed before any test.

## In brief

- **Claim:** The dollar falls in the weeks of scheduled FOMC statements, so a basket of four currencies against it earns more than bills in those weeks.
- **Rule:** Hold EURUSD, GBPUSD, AUDUSD and NZDUSD long in weeks with a scheduled FOMC statement from Tuesday to Thursday, else bills.
- **Result:** Sharpe -0.17 and +1.0% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 10%; rejected.

## The claim

A basket that is long the euro, the pound, the Australian dollar and the New Zealand dollar against the US dollar earns more than three-month bills when the strategy holds it only in the weeks that contain a scheduled FOMC statement.

## The mechanism

Mueller, Tahbaz-Salehi and Vedolin (2017) find that the dollar falls against other currencies on scheduled FOMC announcement days. Their explanation is a premium for monetary-policy uncertainty. Constrained intermediaries hold the currency risk while the Fed's decision is not known, and the investors who take the risk from them get paid when the uncertainty resolves. The people who pay the premium are hedgers who must keep dollar exposure flat through the announcement.

The earlier test of this premium, `fomc-eurusd-dollar-short`, held only EURUSD for 27 hours around each statement. Yahoo keeps only about two years of hourly bars, so that test had 23 meetings. This unit asks a coarser question that daily bars can answer from 2003: does the premium show in the week of the statement? A week holds the announcement day and the days on each side of it. So the unit also catches any drift before or after the day, and it pays one round trip for each meeting.

## Sources

- Mueller, P., Tahbaz-Salehi, A. and Vedolin, A. (2017). Exchange rates and monetary policy uncertainty. *Journal of Finance*, 72(3), 1213–1252 (<https://doi.org/10.1111/jofi.12499>). It was published in June 2017. Its sample end was not read here: the open copies that were tried refused the fetch or were not found. So the spec gives only the year of publication, and the backtest is split at 31 December 2017. A full review is open as #1234.

## The rule

- **Universe:** EURUSD, GBPUSD, AUDUSD and NZDUSD. Each is quoted as foreign currency in dollars, so holding each one long is short the dollar. USDJPY, USDCAD and USDCHF are left out because the grammar can't hold a pair short only when a condition is true and long otherwise in one rule.
- **When:** the strategy acts once each ISO week, at the first daily bar of the week (Monday, 00:00 UTC). It reads `macro-calendar` `fomc.ahead` `days`, which is the number of weekdays to the next scheduled statement. At that time, the newest visible value is Friday's. The strategy holds the basket when that count is from 2 to 4, which means a statement on the Tuesday, Wednesday or Thursday of the coming week. The fill is at Monday's close, so the holding runs from Tuesday 00:00 UTC to the next Tuesday 00:00 UTC. Each of those statements falls in that span. A statement on a Monday comes before the fill, so the lower bound of 2 leaves it out.
- **Sizing:** equal shares, long only. Otherwise the strategy holds three-month bills.
- **Parameters:** `near: 2`, `far: 4`. These come from the calendar arithmetic above. They were not tuned.
- **Benchmark:** cash (three-month bills). The claim is that the FOMC weeks earn a premium over bills.

## The result expected, and what refutes it

The expected result is a mean excess return over bills above 0 across about 185 FOMC weeks from 2003 to 2026, with a Sharpe ratio above the basket's own Sharpe ratio when it is held all the time. These results refute the thesis: an excess return over bills of 0 or less, or an excess return that is positive before 2018 and 0 or less after the publication.

## The test

`scripts/backtest.py fomc-week-dollar-short` ran the spec on Yahoo's daily bars from 9 December 2003 to 3 December 2026 (5,982 bars). The strategy held the basket 14.1% of the time, about seven to eight weeks a year. The holdings start on the Tuesday bar and stop after the Monday bar, so each statement on a Tuesday, Wednesday or Thursday falls inside the holding. For example, the strategy held from 9 to 16 December 2003, around the statement on Tuesday 9 December.

| | Value |
| --- | --- |
| Return a year, net | -1.2% |
| Bills a year | +1.8% |
| Sharpe ratio, net | -0.76 |
| Maximum drawdown | 44% |
| DSR | 0.000 |
| Costs | 67% of starting capital over the span |
| Verdict | rejected |

The strategy failed the deflated Sharpe ratio, StepM, and the excess after costs and tax. The trading-speed warning says that the costs take 162% of the Sharpe ratio before costs.

**The signal before costs.** The basket's mean daily price return, with no carry and no costs, was +0.05 bp on the 930 held days and -0.10 bp on the other 4,396 days. So the FOMC weeks gave almost no premium. The split at the source's publication shows a change of sign: +3.7 bp a day in the FOMC weeks before 2018, and -4.3 bp a day after it. The harness's out-of-sample check gives the same result: the mean excess over bills was below 0 on both sides of 31 December 2017, and lower after the date.

**The thesis did not hold.** The net excess over bills was below 0, and the edge before costs was not there after the publication. The week before 2018 had some premium, but the costs of a round trip each meeting were larger than it, and after 2018 the sign changed. This agrees with `fomc-eurusd-dollar-short`, which found no premium in the hours around the statement from 2024 to 2026.

## What it had to do without

- **The short side of the other pairs.** USDJPY, USDCAD and USDCHF are quoted with the dollar as base. To hold them short of the dollar, the rule needs a fixed short side for each ticker, and the grammar has no such field. So the basket has four currencies, not the paper's G10 set.
- **The source's own sample.** The open copies of the paper that were tried were not found or refused the fetch. So the spec has no sample end, and the split is at the year of publication.
- **The paper's cross-section.** Mueller, Tahbaz-Salehi and Vedolin find the premium largest in high-rate currencies. An equal-weight basket doesn't test that. A carry-sorted basket in FOMC weeks is a possible revision.

## Literature

The main source is already open for review as #1234. No other source was cited.

## Note of 2026-12-17

The family's rerun for `fomc-week-carry-dollar-short` (draw `draw-1216221447`) gives this unit +1.1% a year against bills' +1.8%, a Sharpe ratio of -0.15, a drawdown of 9.7%, and costs of 19% of starting capital, from 9 December 2003 to 15 December 2026, over 2 trials. The figures above come from the first run, before later changes to the harness's costs and data, such as the pairs' quoted spreads from 2024. The verdict is still rejected.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.11% | +1.03% |
| Sharpe ratio, net | -0.149 | -0.169 |
| Maximum drawdown | -9.7% | -10.3% |
| Costs, of capital | 19.0% | 21.1% |
| Deflated Sharpe ratio | 0.237 | 0.207 |

The verdict does not change.
