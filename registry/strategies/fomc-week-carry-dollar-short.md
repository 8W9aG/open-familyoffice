# The three highest-rate currencies against the dollar in FOMC weeks

Draw `draw-1216221447`: a revise draw for a weekly strategy in the fx market. It revises `fomc-week-dollar-short`, and it is a new trial in that family. This thesis is committed before any test.

## In brief

- **Claim:** In FOMC weeks, the three highest-rate currencies against the dollar earn more than bills, with their carry and after costs.
- **Rule:** In weeks with a scheduled FOMC statement from Tuesday to Thursday, hold the three of seven dollar pairs with the highest carry, long the foreign currency, else bills.
- **Result:** Sharpe -0.20 and +0.8% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 14%; rejected.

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

## The test

`scripts/backtest.py fomc-week-carry-dollar-short` ran the spec on Yahoo's daily bars from 18 June 2002 to 15 December 2026 (6,377 bars). The strategy held three pairs 15.3% of the time, about eight weeks a year, in 975 bars. `--family` then reran both members of the family, so each record counts 2 trials.

| | This revision | `fomc-week-dollar-short` (rerun) |
| --- | --- | --- |
| Return a year, net | +1.0% | +1.1% |
| Bills a year | +1.8% | +1.8% |
| Sharpe ratio over bills, net | -0.15 | -0.15 |
| Maximum drawdown | 13.0% | 9.7% |
| DSR (2 trials) | 0.220 | 0.237 |
| Costs, share of starting capital | 22% | 19% |
| Mean excess over bills in held bars | -0.64 bp | -0.59 bp |
| Mean excess a bar, before 2018 | +0.05 bp | +0.10 bp |
| Mean excess a bar, after 2017 | -0.79 bp | -0.77 bp |
| Verdict | rejected | rejected |

The revision failed the deflated Sharpe ratio, StepM, and the excess after costs and tax. Its in-market return was below 0, and its exposure null's p-value was 0.93: a strategy that held the same pairs in random weeks of the same count did better in 93% of draws. The trading-speed warning says that costs take 43% of the Sharpe ratio before costs, against 39% for the parent.

**The thesis did not hold.** The excess over bills was below 0. The carry sort didn't make the premium larger: before costs, the revision earned about what the parent earned (each about +1.5 bp a held bar, when the costs are spread over the held bars), and after costs it earned slightly less. The split at the source's publication shows the same change as the parent's: a mean excess near 0 before 2018 and below 0 after it. So the high-rate currencies did not earn more over FOMC weeks than an equal basket, at the weekly grain that daily bars allow.

**The parent's record moved.** The rerun of `fomc-week-dollar-short` gives +1.1% a year and a drawdown of 9.7%, where its write-up reports -1.2% and 44%, with costs of 19% of starting capital where it reported 67%. The harness's costs and data changed after that run, such as the quoted spreads that the pairs have from 2024. Its verdict is still rejected, and a dated note in its write-up says so.

## What it had to do without

- **The full G10.** The registry has no tradable Swedish krona or Norwegian krone pair with short rates, so the sort is over seven currencies, not nine. These are recorded under `wanted`.
- **The announcement day.** The source measures the dollar on the day of the statement. Yahoo's hourly currency bars go back only about two years, so a test from 2003 must hold the whole week, with the noise of the other days. This is recorded under `wanted`.
- **The source's own sample and its sort.** This unattended run read no web pages, so the source's sample end and its exact portfolio sort were not read. The spec gives only the year of publication, and three of seven was chosen before the test as the top tercile.
- **Quoted spreads before 2010-09.** The pairs have quoted spreads only from 2010-09-01 (#1358). Before that, the harness estimates spreads from daily ranges, which probably makes the costs too high. So the net result is probably too low. But the premium before costs was no larger than the parent's, so this limit doesn't change the answer to the thesis.

## Literature

The main source is open for review as #1234. No other source was cited, so no new literature issue was opened.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.02% | +0.92% |
| Sharpe ratio, net | -0.153 | -0.176 |
| Maximum drawdown | -13.0% | -13.8% |
| Costs, of capital | 21.8% | 24.6% |
| Deflated Sharpe ratio | 0.220 | 0.187 |

The verdict does not change.
