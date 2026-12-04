# Four currencies against the dollar in FOMC weeks

Draw `draw-1204041833`: an explore draw for a weekly strategy in the fx market. This thesis is committed before any test.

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
