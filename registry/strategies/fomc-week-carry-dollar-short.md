# The three highest-rate currencies against the dollar in FOMC weeks

Draw `draw-1216221447`: a revise draw for a weekly strategy in the fx market. It revises `fomc-week-dollar-short`, and it is a new trial in that family. This thesis is committed before any test.

## The claim

In the weeks that contain a scheduled FOMC statement, the three currencies with the highest short rates against the dollar, chosen from seven, earn more than three-month bills, with their carry and after costs.

## What failed before, and what this revision changes

`fomc-week-dollar-short` held an equal basket of EURUSD, GBPUSD, AUDUSD and NZDUSD in FOMC weeks. It was rejected: -1.2% a year against bills' +1.8%, with a Sharpe ratio of -0.76. Before costs, the basket earned +0.05 bp a day in FOMC weeks, so the weeks gave almost no premium. Its write-up named two things that it had to do without:

- **The other G10 currencies against the dollar.** USDJPY, USDCAD and USDCHF have the dollar as base, and the grammar can't hold a pair short only in some weeks. The registry now has JPYUSD, CADUSD and CHFUSD, which are quoted as foreign currency in dollars. Held long, each is short the dollar. So this revision can choose from seven currencies, not four.
- **The paper's cross-section.** Mueller, Tahbaz-Salehi and Vedolin (2017), as the earlier write-up reports them, find the premium largest in high-rate currencies. An equal basket of four doesn't test that. This revision ranks the seven by their carry against the dollar at each decision and holds only the top three.

The costs of a round trip each meeting stay. Holding three pairs in place of four doesn't change the turnover per meeting. So the revision needs a larger premium before costs than its parent found, and the carry sort is where the source says to find it.

## The mechanism

Mueller, Tahbaz-Salehi and Vedolin (2017) explain the dollar's fall on FOMC days as a premium for monetary-policy uncertainty. Constrained intermediaries carry currency risk while the Fed's decision is not known, and they are paid when it resolves. The premium is larger for the currencies that are riskier to hold over the announcement. High-rate currencies are the ones that fall most when risk appetite falls (the carry trade's crash risk), so the intermediaries ask most to hold them through the statement. The people who pay are hedgers who must keep their dollar exposure flat through the announcement.

## Sources

- Mueller, P., Tahbaz-Salehi, A. and Vedolin, A. (2017). Exchange rates and monetary policy uncertainty. *Journal of Finance*, 72(3), 1213–1252 (<https://doi.org/10.1111/jofi.12499>). It was published in June 2017. Its sample end was not read: this is an unattended run with no web reads, and the earlier run could not open a copy. So the spec gives only the year of publication, and the backtest is split at 31 December 2017. A full review is open as #1234.

## What the dependency graph says

The only ticker report among the seven pairs is `docs/tickers/CADUSD.md` (`data_through` 2026-12-11). Its section 4 says the latest build has no usable edge into `CADUSD`. The other pairs have no report. The rule uses no graph edge, so it neither agrees nor disagrees with one.

## The rule

- **Universe:** EURUSD, GBPUSD, AUDUSD, NZDUSD, JPYUSD, CADUSD and CHFUSD. Each is quoted as foreign currency in dollars, so each long holding is short the dollar.
- **When:** as in the parent. The strategy acts once each ISO week, at the first daily bar of the week. It reads `macro-calendar` `fomc.ahead` `days`, the number of weekdays to the next scheduled statement, as known on Friday. It holds when that count is from 2 to 4, which is a statement on the Tuesday, Wednesday or Thursday of the coming week. Else it holds three-month bills.
- **Score:** `carry`, each pair's foreign short rate less the US short rate, in percent a year, as known at the decision (the rates that the pair's `rates` names).
- **Sizing:** equal shares, long only, in the three pairs of highest carry (`top: 3`).
- **Parameters:** `near: 2` and `far: 4`, from the calendar as in the parent, and `holdings: 3`. Three of seven is the top tercile, rounded up. It was chosen before the test, and it was not tuned.
- **Benchmark:** cash (three-month bills), as in the parent.

## The result expected, and what refutes it

The expected result is a mean excess return over bills above 0 across about 185 FOMC weeks from 2003 to 2026, and above the parent's. These results refute the thesis: an excess return over bills of 0 or less, or a premium before costs that is not larger than the parent's +0.05 bp a day, or an excess that is positive before 2018 and 0 or less after it.
