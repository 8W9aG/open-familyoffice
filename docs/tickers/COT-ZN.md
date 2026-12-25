---
ticker: COT-ZN
written: 2026-12-24T14:45:00Z
quarter: 2026Q4
data_through: 2026-12-18
driver: ""
summary: >-
  The CFTC's weekly count of 10-year US Treasury note futures positions by type of trader, from
  the legacy Commitments of Traders report. Nobody can trade it, and its profile reads the
  speculators' (non-commercial traders') net position. They have been net short in every report
  since October 2021, but the legacy classes hide much larger positions of asset managers and
  leveraged funds. The one rule here that reads this report was rejected.
sources:
  - "Registry dataset cftc-cot, symbol legacy.ZN (1,816 weekly reports released from 1991-01-29 to 2026-12-18)"
  - "Registry dataset cftc-cot, symbol tff.ZN (1,069 reports released from 2006-06-16 to 2026-12-18, for the comparison in sections 3 and 4)"
  - "Registry dataset fred, series DGS10"
  - "Registry dataset yahoo-finance, series ZN=F"
  - registry/tickers/COT-ZN.yaml
  - registry/tickers/COT-ZN-TFF.yaml
  - registry/tickers/ZN.yaml
  - registry/datasets/cftc-cot.yaml
  - open_familyoffice/data/macro/cot.py
  - open_familyoffice/data/macro/cot_calendar.py
  - open_familyoffice/storage/cot_weeks.py
  - "scripts/ticker_news.py ZN, run on 2026-12-24 for the sessions in section 7"
  - "DGS10.md and TLT.md, section 7, for the quarter's events"
  - registry/strategies/ief-treasury-hedging-pressure.md
  - docs/literature/bond-risk-premia.md
  - docs/literature/carry.md
  - https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm
  - https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm
---

## 1. What it is

`COT-ZN` is the open interest of the 10-year US Treasury note future, split by type of trader (`registry/tickers/COT-ZN.yaml`). It comes from the legacy Commitments of Traders report of the Commodity Futures Trading Commission (CFTC). It is a count of contracts, not an asset, so nobody can trade it. It has no venue, cost or tax. The future that it describes is `ZN`, which trades on CBOT (CME Group), with a multiplier of 1,000. It has contracts in March, June, September and December (`registry/tickers/ZN.yaml`).

**Definition.** The report is futures only (`open_familyoffice/data/macro/cot.py`). It has three groups of traders: commercial (`comm_long`, `comm_short`), non-commercial (`noncomm_long`, `noncomm_short`, `noncomm_spread`) and non-reportable (`nonrept_long`, `nonrept_short`). It also gives `open_interest`. Our fetcher adds two nets, long less short: `noncomm_net` and `comm_net`. `cot.py` calls `noncomm_net` the speculators' net position. The ticker's `value_field` is `noncomm_net`, so the numbers block in section 4 reads that field.

**An identity.** Each long contract has a short on its other side, so the three groups' nets add to zero. On 2026-12-18 they were −673,617 for the non-commercial traders, +593,234 for the commercial traders and +80,383 for the non-reportable traders. The spread positions, a long and a short in two contract months, are not in the net.

**Release.** Up to the report of 2026-12-08, each report gave the positions of a Tuesday. It came out on the Friday after at 15:30 ET, or later in a holiday week (<https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm>). From the report of 2026-12-14, the CFTC publishes two a week. Monday's positions come out on Wednesday, and Wednesday's on Friday (<https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm>, `cot_calendar.py`).

**Revisions.** The values are the CFTC's latest. The dataset says that the CFTC rarely revises a report, and that it lists each revision on its special announcements page. The report has no seasonal adjustment.

## 2. Who runs it

Not applicable. The series is untradable. Its publisher is the Commodity Futures Trading Commission, in its weekly Commitments of Traders report (section 1).

## 3. The data

**Source.** The registered dataset is `cftc-cot`, symbol `legacy.ZN`, from the CFTC's public reporting API. The same dataset gives the Traders in Financial Futures (TFF) report for this future as `COT-ZN-TFF` (`tff.ZN`), from June 2006. It splits the traders into dealers, asset managers, leveraged money and other reportables.

**History.** Our copy has 1,816 weekly reports, released from 1991-01-29 to 2026-12-18. The reports are about two weeks apart until October 1992, and one week apart after that. So the first changes in section 4 cover two weeks of trading.

**Two reports a week.** The store's files keep both reports of a week from December 2026. A read keeps only the Friday one, so a window of 52 reports is still a year (`open_familyoffice/storage/cot_weeks.py`, #3979). The Friday report now holds Wednesday's positions, not Tuesday's. So the change to 2026-12-18 covers eight days of positions.

**Point in time.** A bar is at its release, not at the day of its positions. From December 2009 the release days come from the CFTC's schedule, and from 2001 to November 2009 a weekly rule gives them. The CFTC gives no days before 2001. So the store takes a report of those years as public 14 days after its date, at 17:00 ET. That is why most of the Tuesdays in the "Day of week" table of section 4 are reports from before 2001.

**Gaps.** The numbers block counts five gaps of more than 21 days:

- 1995-11-14 to 1996-02-06, 84 days
- 2013-09-27 to 2013-10-25, 28 days
- 2018-12-21 to 2019-02-01, 42 days
- 2023-01-27 to 2023-02-24, 28 days
- 2025-09-26 to 2025-11-19, 54 days

The dataset names the shutdowns of 1995-96, 2013, 2018-19 and 2025, and the ION incident of 2023, as the causes. After a gap, the missed reports came out in a short time. When several came out at one time, the bar holds the latest. So a change across a gap can cover more than one week.

**One bar out of order.** The store takes the reports of the 1995-96 shutdowns as public on 1996-03-01, which is an assumption (`cot_calendar.py`). That bar holds older positions than the four bars before it. So the changes into it and out of it are not real weekly changes.

**What our copy can't show.**

- **Caveat:** the legacy classes don't separate hedgers from speculators in this market. On 2026-12-18 leveraged money was net short 2,539,222 contracts in the TFF report. All the non-commercial shorts and spreads together were only 1,767,652 contracts. So the legacy report must count some leveraged money as commercial. The same is true of 186 of the 1,069 reports that we can compare: nine in 2010, and the rest from 2023.
- **The cash market.** A fund that is short futures can hold Treasury notes against them. The report shows only the futures.
- **Options.** Every report is futures only, so options on the note are not in it.
- **The price.** The report gives positions, not prices. The price of `ZN` is Yahoo's continuous front month (`registry/tickers/ZN.yaml`).
- **Dependency graph.** `open_familyoffice/graph/graphs.py` reads only a `value` field, so no COT position ticker is in the graph. Section 4 shows no edge for that reason, not because the graph tested the series and found none.
- **Better sources.** `COT-ZN-TFF` is already registered, and it is the better split from December 2010, when its history came out. The CFTC's combined futures and options report would add the options. Hedge funds' holdings of cash Treasuries would show how much of the short is hedged. The registry has neither.

## 4. How it behaves

The numbers block reads `noncomm_net`, the speculators' net position, in contracts. Its "changes" are the change from one report to the next.

**Level.** The speculators were net short in 1,095 of the 1,816 reports. The record net long is 608,492 contracts, on 2007-08-17. The record net short is 1,143,889, on 2024-10-04. The last net long report is that of 2021-10-15.

**The market grew.** The mean open interest was 86,067 contracts in 1991 and 5,601,228 in 2026. So a level means little without the open interest. As a share of it, the extremes are +23.2% on 2006-10-06 and −23.0% on 2024-10-04. The share on 2026-12-18 was −10.7%.

**Largest fall.** The numbers block gives 1,752,381 contracts, from 2007-08-17 to 2024-10-04, and the series has not come back to its high. It is a fall in a count of positions, not a loss of money.

**Changes.** The mean change is −372 contracts a report, and the standard deviation is 49,233. The skew is 0.03 and the kurtosis is 6.42, against 3 for a normal distribution. The Hill tail exponents are 3.36 ± 0.35 for falls and 2.72 ± 0.29 for rises. The standard deviation was 9,360 contracts up to 2000 and 77,036 from 2023. So much of the fat tail comes from the growth of the market.

| Largest falls | Contracts | Largest rises | Contracts |
| --- | ---: | --- | ---: |
| 2016-12-02 | −268,915 | 2017-04-28 | +255,942 |
| 2024-07-19 | −219,582 | 2026-12-04 | +216,536 |
| 2025-04-11 | −215,207 | 2026-01-23 | +214,865 |
| 2022-04-01 | −212,723 | 2022-04-29 | +214,460 |

The registered data gives no cause for these moves, so this report names none.

**Reversal.** The lag-1 autocorrelation of the changes is −0.106, against a standard error of 0.023. So a week of buying tends to be followed by some selling. The sibling reports found the opposite sign: +0.185 in crude oil ([COT-CL](COT-CL.md)) and +0.271 in soybeans ([COT-ZS](COT-ZS.md)). The reversal is from after 2009: −0.17 from 2010 to 2019 and −0.15 from 2020 to 2022. From 1991 to 2009 no span is far from zero. At lag 5 it is −0.006, and at lag 21 it is −0.115. The absolute changes have +0.31, +0.31 and +0.30 at the three lags. That persistence is partly the growth of the market.

**Calendar.** No month's mean change is more than about 1.2 standard errors from zero. The day-of-week means show release days, not trading days. Wednesday's +19,546 is 2.0 standard errors above zero, but it rests on 11 catch-up releases.

**The roll.** The spread positions jump as a contract nears its end. From 2018 their mean is 226,629 contracts in February, 225,739 in May, 185,801 in August and 169,756 in November. The other months are between 111,009 and 139,183. The record is 691,193, on 2026-05-29. The spreads are in the open interest, so a share of open interest falls in those weeks with no change in the net position.

**Market conditions.** In the four conditions of VIXCLS and T10Y2Y, no mean change is more than about one standard error from zero. The changes are larger in conditions 1 and 2 (standard deviations 50,964 and 62,910) than in conditions 3 and 4 (25,670 and 25,481).

**Benchmarks.** The correlations of the changes are −0.047 with SPY, −0.016 with AGG, +0.002 with GLD and +0.011 with BTC-USD. The beta to SPY is 2.2 standard errors below zero, but the correlation is very small.

**The yield.** We matched each Friday report's Tuesday with `DGS10`. The change in the speculators' share had a correlation of −0.20 with the change in the yield from 2001 to 2009. It was −0.10 from 2010 to 2017, and +0.11 from 2018 to 2026. So the speculators once bought notes as yields fell. Now the link is weak and has the other sign.

**Who is behind the net.** From one report to the next, the changes of `noncomm_net` have a correlation of +0.57 with those of leveraged money's net. With the asset managers' net it is −0.41, and with the dealers' net −0.25.

**Regimes.**

- **1991 to 2005:** near balance. The mean net was +3,088 contracts up to 2000, and −1,689 from 2001 to 2005.
- **2006 and 2007:** a large net long, with means of 231,271 and 354,597. Only one of 104 reports was net short.
- **2008 to 2017:** near balance again. The yearly means are between −100,026 and +56,093.
- **2018 and 2019:** net short in all 104 reports, with a mean of −424,113 in 2018. Leveraged money's mean net was about −639,000, and the asset managers' about +829,000.
- **2020 and 2021:** near balance, with means of −52,803 and −9,313.
- **2022 to 2026:** net short in all 260 reports. The yearly mean went from −280,346 to −841,409. In 2026 the asset managers' mean net long was about 2,483,000 contracts, and leveraged money's net short about 2,112,000.

## 5. What drives it

- **Hedging pressure.** Hedgers pay speculators to take the other side. De Roon, Nijman and Veld (2000, #1630) test this across futures markets, and their review is open. In this market the class names don't fit the idea well. The commercial traders have been net long for years, and some leveraged money is among them (section 3).
- **The basis trade.** A leveraged fund can buy a Treasury note and sell the future against it. The write-up of `ief-treasury-hedging-pressure` gives this as a reading of the large short from about 2018. The opposite positions of asset managers and leveraged money in section 4 fit it, but the report has no cash positions to confirm it. Barth and Kahn (2021) on hedge funds and the Treasury cash-futures market is a source to review (#4135).
- **The term premium.** One combination of forward rates forecasts the excess return of Treasuries ([bond-risk-premia](../literature/bond-risk-premia.md)). A speculator who expects that pay would hold more notes when it is high.
- **Carry.** Koijen, Moskowitz, Pedersen and Vrugt measure a bond's carry by the yield spread over the short rate plus the roll-down ([carry](../literature/carry.md)). A flat curve makes a long position cost more to hold.
- **Monetary policy.** Hanson and Stein (2015, #3773) study how policy moves long real rates. Their review is open.
- **Sentiment.** Wang (2003, #1830) uses the report's classes as a measure of sentiment in S&P 500 futures. `es-speculator-sentiment` tests that idea on stocks. No unit tests it on this future.

## 6. What the project knows

No strategy or portfolio uses `COT-ZN` as a ticker. One strategy reads its series, `legacy.ZN`:

- `ief-treasury-hedging-pressure` holds `IEF` each week while the speculators' share of open interest is above its 52-report mean, and else bills. Rejected: Sharpe +0.14 against IEF's +0.19 from 2002 to 2026, with a drawdown of 12% against 25%. Its write-up says that the later years may measure the basis trade more than hedging pressure.

Two portfolios hold that strategy next to `football-relegation-sensitive-games`:

- `bonds-weekly-hedging-pressure-relegation-invvol`: rejected, with +2.5% a year against bills' +1.9% from 2000 to 2026.
- `bonds-weekly-hedging-pressure-relegation-minvar`: rejected, with +2.4% a year against bills' +1.9% over the same span.

A revision of the strategy on the dealers' positions in `tff.ZN` is in an open draft PR (#3069). It has no result on the main branch.

`zn-payroll-week-trend` trades `ZN` and doesn't read the report. Its write-up considered a filter on the TFF positions and rejected the idea, because the rule had no gross trend to filter.

**The same idea in other markets.** `es-speculator-sentiment`, `eurusd-speculator-extremes`, `euro-futures-speculator-extremes-weekly` and `gold-managed-money-uncrowded-weekly` are rejected. `nasdaq-futures-leveraged-funds-short`, which holds `NQ` while leveraged funds are shorter than usual, is a candidate.

**Earlier draws.** This is the first research draw on `COT-ZN`. The earlier ones on COT tickers took `COT-LE`, `COT-CL`, `COT-ZS` and `COT-6E-TFF`.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-18. The store has 12 weekly reports in it. Those of 2026-11-16 and 2026-11-30 came on a Monday, after a holiday.

- **The net short grew until the end of November.** It went from 900,615 contracts on 2026-10-02 to 1,096,582 on 2026-11-30, the largest since the record of 2024-10-04. The speculators' shorts rose from 1,579,722 to 1,768,663, and their longs changed little.
- **Then it shrank fast.** The report of 2026-12-04 has a rise of 216,536 contracts, the second largest in the history. By 2026-12-18 the net short was 673,617, the smallest since 2026-03-27.
- **Mostly new longs.** From 2026-11-30 to 2026-12-18 the speculators' longs rose from 672,081 to 962,533 contracts. Their shorts fell from 1,768,663 to 1,636,150.
- **Leveraged money didn't cover.** In the TFF report its net short was 2,566,916 contracts on 2026-11-30 and 2,539,222 on 2026-12-18. It set a record of 2,617,385 on 2026-12-11. So the fall in the legacy net short was not a close of the leveraged funds' short.
- **The open interest set a record** of 6,595,402 contracts on 2026-11-30, near the end of the roll out of the December contract. It was 6,315,217 on 2026-12-18.

The sessions below come from `scripts/ticker_news.py ZN`. The events come from section 7 of [DGS10](DGS10.md) and of [TLT](TLT.md). Each event fell inside the session that the table names.

| Session | Event | `ZN` | Less `SPY` |
| --- | --- | ---: | ---: |
| 2026-10-28 | FOMC holds the range at 3-3/4 to 4% (14:00 ET) | −0.24% | −0.58% |
| 2026-11-06 | October payrolls (08:30 ET) | −0.20% | −0.52% |
| 2026-11-10 | October CPI (08:30 ET) and 10-year auction (13:00 ET) | −0.76% | −0.39% |
| 2026-11-12 | New 30-year bond auction (13:00 ET) | −0.55% | −0.19% |
| 2026-12-01 | No scheduled event in `macro-calendar` | −0.73% | −1.57% |
| 2026-12-04 | November payrolls (08:30 ET) | +0.35% | +1.86% |
| 2026-12-09 | FOMC raises the range to 4 to 4-1/4% (14:00 ET) | +0.40% | +0.34% |
| 2026-12-10 | November CPI (08:30 ET) | +0.03% | +2.96% |

- **The yield.** `DGS10` fell from 5.29% on 2026-09-30 to 4.98% on 2026-12-18. Its low in the quarter was 4.84%.
- **The buying of early December** is in the report with positions of 2026-12-01, a day on which `ZN` fell 0.73%. The report of 2026-12-18 is the first weekly one with positions from after the FOMC's rise of 2026-12-09.

No source that this run read gives the traders' reasons. `gdelt` has no series for `COT-ZN` or `ZN`, so the sentiment is not applicable.

### Ahead

From `data_through` to the end of 2027Q1:

- **Releases.** `cot_calendar.py` gives releases on 2026-12-23, 2026-12-28 (in place of 2026-12-25) and 2026-12-30. The CFTC's schedule page lists both days of each week through 2027.
- **The roll.** The March 2027 contract is next. In past years the spread positions jumped in late February (section 4).
- **The FOMC.** The next scheduled statements are on 2027-01-27 and 2027-03-17 ([DGS10](DGS10.md), section 7).
- **The one rule.** The speculators' share went above its 52-report mean on 2026-12-04 and stayed there. So the gate of `ief-treasury-hedging-pressure` is open. The strategy is rejected, so this is a description and not a signal.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history to `data_through`, so a test counts as a trial in its family and splits at `data_through`. The first three belong to the family of `ief-treasury-hedging-pressure`.

- **Only the extremes.** Take the speculators' share of open interest and its z-score over 156 reports. Hold `ZN` long while the z-score is below −1.5, and else bills. This is the contrarian side, which `ief-treasury-hedging-pressure` names but doesn't test. Source: Wang (2003, #1830), which this report did not read. Refuted if the net Sharpe ratio is not above that of `ZN` held long, or if fewer than 20 separate spells pass the gate. `data_through: 2026-12-18`.
- **The week after a large trade.** The weekly changes reverse a little (section 4). After a fall in the share of more than one standard deviation of the last 156 changes, hold `ZN` long for a week. After a rise of that size, hold it short. Else hold bills. This asks whether the price reverses with the positions. Source: Kang, Rouwenhorst and Tang (2020, #1107), on the premium for liquidity, which this report did not read. Refuted if the net Sharpe ratio is not above zero, or if the two halves of the sample give results of opposite sign. `data_through: 2026-12-18`.
- **Speculators without the leveraged funds.** Regress the weekly change of the speculators' share on that of leveraged money's share, over the last 156 reports. Hold `IEF` while the sum of the last four residuals is above zero, and else bills. This removes much of what may be the basis trade. Source: the write-up of `ief-treasury-hedging-pressure` and the comparison in section 4. The TFF history is known only from 2010-12-03, so the test starts after that. Refuted if the net Sharpe ratio is not above that of `IEF`, or not above that of the first rule over the same span. `data_through: 2026-12-18`.
- **A crowded basis trade as a risk gate.** Take leveraged money's net short in `tff.ZN` over open interest. When it is above its 90th percentile of the last 156 reports and VIXCLS is above its own, hold bills in place of `IEF`. This asks whether a forced close of the trade hurts Treasuries. Source: Barth and Kahn (2021, #4135), which this report did not read. Refuted if the drawdown is not smaller than that of `IEF`, or if March 2020 alone gives the gain. `data_through: 2026-12-18`.
