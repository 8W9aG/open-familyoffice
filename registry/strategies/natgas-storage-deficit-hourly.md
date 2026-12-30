# Hold natural gas futures by their storage deficit, from each weekly report

Draw `draw-1211053440`: an explore draw for an hourly strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** Natural gas futures earn more while US gas storage is below its five-year mean for the week than while it is above it.
- **Rule:** Hold NG long while storage is below the mean of the same week in the five years before, else short, changing side after each weekly report.
- **Result:** Return -42.2% a year against bills' +4.2% from 2024 to 2026, Sharpe -0.65, with a drawdown of 84%; rejected.

## The claim

When US working gas in storage is below its mean for the same week of the five years before, Henry Hub natural gas futures (NG) earn more than when storage is above it. A rule that holds NG long while storage is in deficit and short while it is in surplus, and changes side in the hour after each weekly report, beats bills after costs.

## The mechanism

The theory of storage says that a long futures position earns a larger premium when inventories are low. A low stock leaves less buffer against a shock to demand or supply, such as a cold week. So holders of the physical good value it more, and hedgers pay more to move price risk to speculators. When stocks are high, the buffer is large and the premium is small or negative.

Natural gas suits the test. Its stocks follow a strong season: they are injected from April to October and withdrawn in winter. So the level alone says little, and the deficit against the same week of past years is the usual measure. The EIA prints that comparison in each weekly report.

Who loses: hedgers who pay a premium to sell forward when stocks are low, and longs, such as index funds, that hold through a surplus.

## The sources

- Gorton, G. B., Hayashi, F. and Rouwenhorst, K. G. (2012). *The Fundamentals of Commodity Futures Returns.* Hitotsubashi ICS-FS Working Paper FS-2012-E-002, version of January 2012. The repo already reads it in `crude-stocks-momentum-uso-weekly`, which gives its sample as 31 commodity futures from January 1971 to December 2010, with the last excess return to the end of January 2011. So the spec gives the sample end as 2011-01-31 and the publication as 2012. Issue #1486 asks for its review. This run is unattended, so I didn't read the paper again (#1528). I don't claim that its result holds for natural gas in particular.
- The data: the EIA's Weekly Natural Gas Storage Report, registered as `macro-calendar` `ngs.storage` (#1397).

The whole sample of this test, from about December 2024, is after the source's sample end. So all of it is out of sample.

## What the dependency graph says

NG has no research report in `docs/tickers/`. `registry/graphs/all.json` lists `yahoo-finance/NG=F` as a member but commits no edges, and the storage series isn't a member. The rule rests on the theory of storage, not on a graph edge, so the spec has no `edges`.

## The exact rule

- Ticker: NG, NYMEX Henry Hub natural gas futures, Yahoo's continuous front month (`NG=F`) with unadjusted rolls (#464).
- Horizon: hourly. The hourly bars come from Yahoo, which keeps about 730 days of them.
- Signal: S is Lower 48 working gas in storage (`ngs.storage`, field `stocks`, in Bcf) in the last report visible at the bar. M is the mean of S at 52, 104, 156, 208 and 260 reports before (`lag` on the series counts its own weekly values). The score is M − S, the storage deficit.
- Position: long NG while the score is above 0, short while it is below 0 (`side: sign`). So the side can change only at a report, usually Thursday 10:30 ET. The first hourly bar that can see a report acts on it.
- Benchmark: cash (three-month bills, DTB3). Out of the position, the capital earns bills.
- Parameters: `year1` to `year5` = 52, 104, 156, 208, 260 reports; `years` = 5. They are the EIA's own five-year comparison, not fitted.

## The result expected, and what refutes it

I expect a small positive edge with no power to prove it. Two years of hourly bars hold about 100 reports, and the side may change only a few times. So the test is close to one or two long or short holds of NG, a very volatile market. The unadjusted rolls also add a false return at each monthly roll, against a short in contango.

The thesis is refuted if the rule's Sharpe ratio is not above 0 after costs, or if it doesn't beat bills. A positive result that fails the deflated Sharpe ratio doesn't support it.

## The result

The harness ran the spec on NG's hourly bars from 19 July 2024 to 11 December 2026, 13,588 bars (`backtests/natgas-storage-deficit-hourly.json`). The verdict is **rejected**.

| | The rule | Bills (DTB3) |
| --- | --- | --- |
| Return a year | −67.7% | +4.2% |
| Sharpe ratio | −1.18 | — |
| Largest drawdown | −94.0% | 0% |
| Costs, in total | 19.3% of capital | — |

The deflated Sharpe ratio is 0.04, and the in-market PSR is 0.04 against the 0.95 required. The thesis is refuted: the Sharpe ratio is below 0, and the rule lost to bills.

**The after-the-source check.** The source's sample ends on 2011-01-31, so the whole test is after it. The Sharpe ratio after it is −1.12. The edge did not hold out of sample.

**What the rule held.** I rebuilt the signal from the same stored data, outside the harness. Storage was in surplus for most of the span, so the rule held NG short for 11,254 of the 13,588 hours (83%), and long for 2,334. It changed side 10 times, all near the turns of the season, when the deficit was close to 0: in early 2025 (four changes), in February and March 2026 (four), and in October and November 2026 (two). Over the same span NG rose from $2.10 to $4.04, a log return of +0.66. So the short side lost.

**Why the loss is so large.** Before costs and bills, the rule kept 12% of its capital. Three things caused it:

- **Roll jumps.** Yahoo's continuous series moves to the next contract near expiry with no adjustment (#464), and NG's curve usually rises into winter. Jumps of more than 6% in the 06:00 and 07:00 UTC bars, such as +20% on 30 October 2024, took about 0.62 of log return from the short. They are changes of contract, not returns.
- **Bad bars.** From 23 to 26 September 2025, NG's hourly closes alternate by about ±9% from one bar to the next, which looks like a mix of two contracts. Those 19 bars cost the short about 0.10 of log return.
- **The rest of the moves.** Without those bars, the signed moves still lose about 0.2 of log return. At a volatility of 75% a year, the drag of compounding adds a large loss on top. The harness also sets the position back to its target weight each hour, so the turnover follows NG's hourly moves, and the costs reach 19%.

So the test says that a storage surplus did not mark a fall in NG front-month futures from 2024 to 2026. With 10 changes of side and corrupt rolls, it can't say much more.

## What it did without

- **Clean futures.** Yahoo's continuous series has unadjusted rolls and some corrupt bars. The rolls alone decided much of the loss. A test of the thesis needs each contract's bars with a stated roll.
- **A long sample.** Yahoo keeps about 730 days of hourly bars, so the test held about 100 reports and 10 changes of side. The theory of storage is about months and years, and daily bars of each contract would test it better than hourly bars.
- **The storage as first published.** In the first runs, `ngs.storage` held EIA's latest values (#1502 changed that), so a revised week showed its revision from the first report. The revisions are small against the deficit.
- **The market's own measure of scarcity.** The theory reads the futures curve's slope as well as the stock. A rule on NG's calendar spread would need a second contract's prices, which no registered dataset has.

The datasets that would help are under `wanted` in the spec.

## Literature issues opened

None. Issue #1486 already asks for a review of Gorton, Hayashi and Rouwenhorst.

## Rerun with the values as first published (2026-12-27, #1502)

`ngs.storage` now holds each week as its report printed it, and each revision from the report that it came out with. The earlier runs read EIA's latest values from the start. The rule and its parameters are the same. The figures above, except *In brief*, are of the earlier runs.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -44.51% | -44.51% |
| Sharpe ratio, net | -0.723 | -0.723 |
| Maximum drawdown | -84.3% | -84.3% |
| Deflated Sharpe ratio | 0.110 | 0.104 |

The verdict does not change.

## Rerun as of 2026-12-30 (#4928)

The earlier record (`2026-12-27T08:29Z`) predated the Volume's `seen_at` timestamps (`09:07` and `10:07Z`) for the corrected `ngs.storage` rows from #1502 and #4478, so a replay as of its own time could not see them. Rerunning as of 2026-12-30 extends the span to `2026-12-30` (13,289 bars): net return moves from −44.6% to −42.2% a year and net Sharpe from −0.72 to −0.65 (max drawdown −84.3%). The verdict stays rejected.

## Rerun with two release times corrected (2026-12-27, #4478)

Two times in `ngs.storage` were too early. The report of February 2010 came out on Friday the 12th, after a snowstorm. EIA first gave the totals of five regions on 16 November 2015, not on the 13th. This test starts in July 2024, and its five-year mean reads no report from before 2019. So these two corrections don't change it.

The figures change for another reason. The rerun for #1502, above, read EIA's latest values by mistake, so its two columns show the same return. This run reads the values as first published. From 12 March 2026, one report's sign is different: storage was 5 Bcf below the mean on the latest values, and 5 Bcf above it as published. So the rule holds `NG` short for that week, not long.

| | Latest values | As first published |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -44.51% | -44.57% |
| Sharpe ratio, net | -0.723 | -0.724 |
| Maximum drawdown | -84.3% | -84.3% |
| Deflated Sharpe ratio | 0.104 | 0.103 |

The verdict does not change.
