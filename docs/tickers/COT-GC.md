---
ticker: COT-GC
written: 2026-12-27T00:25:00Z
quarter: 2026Q4
data_through: 2026-12-18
driver: ""
summary: >-
  The CFTC's weekly count of COMEX gold futures positions by type of trader, from the legacy
  Commitments of Traders report. Nobody can trade it, and its profile reads the speculators'
  (non-commercial traders') net position, which has been net long in every report since
  November 2018. In 2026 the speculators' net long fell from a January high of 251,238
  contracts to 151,238 in early December, then rose to 168,557 on 2026-12-18.
sources:
  - "Registry dataset cftc-cot, symbol legacy.GC (1,815 weekly reports released from 1991-01-29 to 2026-12-18)"
  - "Registry dataset cftc-cot, symbol disagg.GC (1,069 reports released from 2006-06-16 to 2026-12-18, for the comparison in sections 4 and 7)"
  - "Registry dataset yahoo-finance, series GC=F, raw closes"
  - registry/tickers/COT-GC.yaml
  - registry/tickers/COT-GC-DISAGG.yaml
  - registry/tickers/GC.yaml
  - registry/datasets/cftc-cot.yaml
  - open_familyoffice/data/macro/cot.py
  - open_familyoffice/data/macro/cot_calendar.py
  - open_familyoffice/storage/cot_weeks.py
  - "scripts/ticker_news.py COT-GC and scripts/ticker_news.py GC, run on 2026-12-27 for section 7"
  - "backtests/*.json and backtests/portfolios/*.json for the units in section 6"
  - docs/literature/commodity-futures-fundamentals.md
  - docs/literature/commodity-futures-facts.md
  - docs/literature/goldman-roll.md
  - docs/tickers/GLD.md
  - docs/tickers/COT-CL.md
  - docs/tickers/COT-ZC.md
  - https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm
  - https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
---

## 1. What it is

`COT-GC` is the open interest of the COMEX gold future, split by type of trader (`registry/tickers/COT-GC.yaml`). It comes from the legacy Commitments of Traders report of the Commodity Futures Trading Commission (CFTC). It is a count of contracts, not an asset, so nobody can trade it. It has no venue, cost or tax. The future that it describes is `GC`, which trades on COMEX (CME Group), with a multiplier of 100 troy ounces. It lists active contracts in February, April, June, August, October and December (`registry/tickers/GC.yaml`).

**Definition.** The report is futures only (`open_familyoffice/data/macro/cot.py`). It has three groups of traders: commercial (`comm_long`, `comm_short`), non-commercial (`noncomm_long`, `noncomm_short`, `noncomm_spread`) and non-reportable (`nonrept_long`, `nonrept_short`). It also gives `open_interest`. Our fetcher adds two nets, long less short: `noncomm_net` and `comm_net`. `cot.py` calls `noncomm_net` the speculators' net position. The ticker's `value_field` is `noncomm_net`, so the numbers block in section 4 reads that field.

**An identity.** Each long contract has a short on its other side, so the three groups' nets add to zero. On 2026-12-18 they were +168,557 for the non-commercial traders, −190,375 for the commercial traders and +21,818 for the non-reportable traders. Spread positions (`noncomm_spread`, a long and a short in two contract months) are not in the net.

**Release.** Up to the report of 2026-12-08, each report gave the positions of a Tuesday. It came out on the Friday after at 15:30 ET, or later in a holiday week (<https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm>). From the report of 2026-12-14, the CFTC publishes two reports a week at 15:30 ET. Monday's positions come out on Wednesday, and Wednesday's positions come out on Friday (<https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm>, `open_familyoffice/data/macro/cot_calendar.py`).

**Revisions.** The values are the CFTC's latest. The dataset says that the CFTC rarely revises a report, and that it lists each revision on its special announcements page. Our store keeps no vintages, so a rare revision can appear in a past bar. The report has no seasonal adjustment.

## 2. Who runs it

Not applicable. The series is untradable. Its publisher is the Commodity Futures Trading Commission, in its Commitments of Traders report (section 1).

## 3. The data

**Source.** The registered dataset is `cftc-cot`, symbol `legacy.GC`, from the CFTC's public reporting API (`registry/datasets/cftc-cot.yaml`). The same dataset gives the disaggregated report for gold as `COT-GC-DISAGG` (`disagg.GC`), from June 2006. It splits the traders into producers and merchants, swap dealers, managed money and other reportables. Its `value_field` is `mm_net`.

**History.** Our copy has 1,815 weekly reports, released from 1991-01-29 to 2026-12-18. Reports before 1991 are not kept: until 1990 the CFTC published only month-end reports (`registry/datasets/cftc-cot.yaml`).

**Two reports a week.** The store's files keep both reports of a week from December 2026. A read keeps only the Friday one, so a window of 52 reports is still a year (`open_familyoffice/storage/cot_weeks.py`, #3979). The Friday report now holds Wednesday's positions, not Tuesday's. So the change to 2026-12-18 covers eight days of positions.

**Point in time.** A bar is at its release, not at the day of its positions. From December 2009 the release days come from the CFTC's schedule, and from 2001 to November 2009 a weekly rule gives them (`open_familyoffice/data/macro/cot_calendar.py`). The CFTC gives no release days before 2001. So the store dates a report of those years 14 days after its position day, at 17:00 ET. That is why most of the 435 Tuesdays in the "Day of week" table of section 4 are reports from before 2001.

**Gaps.** The numbers block counts five gaps of more than 21 days:

- 1995-11-14 to 1996-02-06, 84 days
- 2013-09-27 to 2013-10-25, 28 days
- 2018-12-21 to 2019-02-01, 42 days
- 2023-01-27 to 2023-02-24, 28 days
- 2025-09-26 to 2025-11-19, 54 days

The dataset names the shutdowns of 1995-96, 2013, 2018-19 and 2025, and the ION incident of 2023, as the causes. After a gap, the missed reports came out in a short time. When several reports came out at one time, the bar holds the latest. So a change across a gap can cover more than one week, and a catch-up bar can hold positions that are weeks old.

**Changes of spacing.** Until 2000 the reports were two weeks apart, and from 2001 one week apart. So a change before 2001 covers two weeks of trading, and the changes in section 4 mix the two spacings.

**What our copy cannot show.**

- **The price.** The report gives positions, not prices. The price of `GC` is Yahoo's continuous front month, which rolls near expiry on a day that Yahoo does not state (#464, `registry/tickers/GC.yaml`). The harness back-adjusts those roll bars (#2836).
- **Options.** Every report is futures only, so positions in options on gold futures are not in it.
- **Other gold venues.** The report covers COMEX gold futures only. It omits London OTC bullion, gold ETFs such as `GLD` and other exchanges.
- **The traders' reasons.** The report shows the CFTC's class of each trader, not the purpose of each position. The legacy commercial class joins producers and swap dealers, though in gold both groups are usually net short (section 4).
- **Dependency graph.** `open_familyoffice/graph/graphs.py` reads only a `value` field, so no COT position ticker is in the graph. Section 4 shows no edge for that reason, not because the graph tested the series and found none.
- **Better sources.** `COT-GC-DISAGG` is already registered and separates managed money from swap dealers and producers, with history known from 2010-05-07. The CFTC's combined futures and options report (free, medium impact) would add options positions. Daily gold ETF holdings (free, high impact, [GLD](GLD.md)) would add physical fund flows. The registry has neither.

## 4. How it behaves

The numbers block reads `noncomm_net`, the speculators' net position, in contracts. Its "changes" are the change from one report to the next. Figures outside the block come from the same stored reports.

**Level.** The series starts on 1991-01-29 at +11,526 contracts. The speculators were net short in 353 of the 1,815 reports, mostly in the 1990s (312 reports). The record net short is −88,363 contracts on 1999-04-20 (−45.1% of open interest), when the commercials reached their record net long of +91,690. The last net short report came on 2018-11-16 at −9,247 contracts. The speculators were net long in every report after that. The record net long is +353,649 contracts on 2020-02-21, or 49.4% of open interest (715,317). The commercials hit their record net short of −385,612 in the same report. The largest share of open interest was 57.7% on 2024-09-20 (+310,066 of 537,627). The record open interest is 796,883 contracts on 2020-01-17.

**Largest fall.** The numbers block gives the largest fall as 354,138 contracts, from +315,963 on 2016-07-08 to −38,175 on 2018-10-12. The series recovered in 451 days, passing the 2016 peak on 2020-01-06 (+327,925). This is a fall in a count of positions, not a loss of money.

**Changes.** The mean change is +87 contracts a report, and the standard deviation is 15,767 contracts. The skew is 0.24 and the kurtosis is 5.42, against 3 for a normal distribution. The Hill tail exponents are 3.46 ± 0.36 for falls and 3.39 ± 0.36 for rises.

| Largest rises | Contracts | Largest falls | Contracts |
| --- | ---: | --- | ---: |
| 1996-02-06 | +107,968 | 2017-12-15 | −66,261 |
| 2019-06-07 | +69,427 | 2004-04-23 | −65,420 |
| 1999-03-23 | +55,942 | 2016-05-27 | −59,656 |
| 2018-10-19 | +55,842 | 2017-12-08 | −51,088 |

The rise of 1996-02-06 is the catch-up bar after the 84-day shutdown gap from 1995-11-14, so it spans nearly three months.

**Persistence.** The lag-1 autocorrelation of the changes is +0.176, against a standard error of 0.023. That is close to crude oil (+0.185, [COT-CL](COT-CL.md)) and below corn (+0.374, [COT-ZC](COT-ZC.md)). It is positive in all six spans of the table below, from +0.12 to +0.24. As a share of open interest it is +0.146. At lag 5 it turns slightly negative (−0.070), and at lag 21 it is +0.048. The absolute changes have autocorrelations of +0.142, +0.082 and +0.072 at the three lags, so large weeks cluster.

**Calendar.** Every month mean is within 1.8 standard errors of zero. November is the lowest (−2,332 ± 1,306) and August is the highest (+1,265 ± 1,388). With twelve months, this is consistent with noise. The day-of-week table shows release days, not trading days (section 3).

**Market conditions.** In the four conditions of `VIXCLS` and `T10Y2Y`, every mean change is within 0.6 standard errors of zero. Changes have larger standard deviations in conditions 1 and 2 (16,552 and 17,150) than in conditions 3 and 4 (12,095 and 13,995).

**Benchmarks.** The correlations of the changes are −0.048 with `SPY`, −0.024 with `AGG`, +0.010 with `GLD` and +0.061 with `BTC-USD`. Only `SPY` has a beta more than two standard errors from zero (−67,551 ± 28,014). The others are within 1.4 standard errors.

**Gold's own price.** We matched the change in the speculators' share of open interest with Yahoo's raw `GC=F` return. We used the same Tuesday-to-Tuesday week for standard Friday releases. The correlation was +0.45 from 2001 to 2009, +0.50 from 2010 to 2019 and +0.39 from 2020 to 2026. Speculators buy in the weeks in which gold rises. This is a same-week link, and the report comes out three days after that week ends, so it is not a forecast.

**Who is behind the net.** We matched 1,068 weekly reports of `disagg.GC` from 2006-06-16 to 2026-12-18. Changes in `noncomm_net` correlate +0.93 with managed money (`mm_net`), −0.89 with swap dealers (`swap_net`), −0.77 with producers (`prod_net`) and +0.13 with other reportables (`other_net`). Unlike corn, where swap dealers are always net long ([COT-ZC](COT-ZC.md)), both groups are usually net short in gold. Producers were net short in 1,058 of 1,068 reports, and swap dealers in 1,010.

**Regimes.** Means and standard deviations are in contracts.

| Years | Reports | Mean net | Net short in | Mean open interest | Mean spreads | Lag-1 autocorrelation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1991-2000 | 460 | −14,164 | 312 | 163,776 | 12,852 | +0.12 |
| 2001-2005 | 263 | +53,362 | 31 | 215,024 | 18,178 | +0.24 |
| 2006-2009 | 208 | +139,449 | 0 | 388,068 | 69,479 | +0.15 |
| 2010-2014 | 259 | +144,918 | 0 | 458,023 | 36,416 | +0.15 |
| 2015-2019 | 261 | +144,923 | 10 | 491,207 | 59,062 | +0.20 |
| 2020-2026 | 364 | +204,223 | 0 | 489,119 | 55,537 | +0.17 |

In the 1990s the speculators were net short in more than two thirds of reports. After 2001 the gold bull market lifted open interest and turned the speculators structurally net long. In 2026 the mean net long across 51 weekly reports was +187,394. It peaked at +251,238 on 2026-01-16, fell to a year low of +151,238 on 2026-12-04 and ended at +168,557 on 2026-12-18.

## 5. What drives it

- **Gold's price and macro drivers.** Speculators' positions move with gold's same-week return (section 4). Gold responds to real interest rates (Erb and Harvey 2013, #1075), the US dollar and safe-haven demand during equity stress (Baur and Lucey 2010, #1079). [GLD](GLD.md) covers these channels.
- **Hedging pressure.** In normal backwardation, producers sell futures to hedge and speculators earn a premium to take the long side. In gold, both producers and bullion-bank swap dealers sit on the short side of the legacy commercial class (section 4). The reviews of de Roon, Nijman and Veld (2000, #1630) and Basu and Miffre (2013, #2193) are open.
- **The evidence against positions.** Gorton, Hayashi and Rouwenhorst (2013) study 31 commodity futures ([commodity-futures-fundamentals](../literature/commodity-futures-fundamentals.md)). They find that fundamentals predict returns and that traders' positions do not.
- **Two premiums.** Kang, Rouwenhorst and Tang (2020, #1107) separate a slow premium from hedgers' positions and a fast premium from speculators' weekly trades. The lag-1 persistence in section 4 relates to those trades. Its review is open.
- **Market interest.** Hong and Yogo (2012, #1792) study whether growth in futures open interest predicts commodity and bond returns. `commodity-open-interest-growth` and `commodity-open-interest-growth-or-treasuries` test that claim with gold in their metals sector.
- **Commodity index rolls.** Gorton and Rouwenhorst (2006) study the long-run commodity futures risk premium ([commodity-futures-facts](../literature/commodity-futures-facts.md)). Mou (2010) documents calendar-spread pressure around the S&P GSCI roll window ([goldman-roll](../literature/goldman-roll.md)).

Every paper cited here has a review in `docs/literature/` or an open literature issue, so this report opens none.

## 6. What the project knows

No strategy or portfolio uses `COT-GC` as a ticker. Five strategies read its series, `legacy.GC` of `cftc-cot`, alongside other futures (`backtests/`):

- `commodity-open-interest-growth`: holds DBA, DBE, DBB and SLV while 52-report open-interest growth across eight commodity futures is above its five-year mean, else bills. Rejected: Sharpe +0.35 against the benchmark's +0.22 from 2006 to 2026.
- `commodity-open-interest-growth-or-treasuries`: revises the rule above by holding IEF in place of bills. **Candidate:** Sharpe +0.37 against the benchmark's +0.20 from 2004 to 2026, with a drawdown of 42% against 50%.
- `commodity-hedging-pressure`: holds the top two of eight futures by 52-report mean commercial short pressure long and the bottom two short. Rejected: −3.2% a year against bills' +1.9% from 2000 to 2026.
- `commodity-hedgers-weekly-trades`: ranks the same eight futures each week by the weekly change in commercial net position over open interest. Rejected: −42.3% a year against bills' +1.9% from 2000 to 2026.
- `metals-weekly-reversal-speculators`: holds the worst of `GC`, `SI` and `HG` by 5-day return when it fell and speculators cut their net long, else bills. Rejected: −9.2% a year against bills' +1.9% from 2000 to 2026.

One single-market gold rule reads the disaggregated series `disagg.GC`:

- `gold-managed-money-uncrowded-weekly`: holds micro gold futures (`MGC`) when managed money's net share of open interest is below its 156-report mean, else bills. Rejected: Sharpe +0.05 against `MGC`'s +0.25 from 2012 to 2026.

**Portfolios.** Five portfolios include one of the `legacy.GC` strategies (`backtests/portfolios/`). Three are **candidates**: `commodities-monthly-four-signals-minvar` (uses `commodity-open-interest-growth`), `cross-asset-daily-invvol-earning-sleeves` and `futures-monthly-trend-crypto-equity-invvol` (both use `commodity-hedging-pressure`). Two are **rejected**: `commodities-weekly-drawn-rules-invvol` (`commodity-open-interest-growth`) and `fx-daily-cross-asset-invvol` (`commodity-hedging-pressure`).

**Earlier draws.** This is the first research draw on `COT-GC`. Six earlier research draws covered `COT-LE`, `COT-CL`, `COT-ZS`, `COT-6E-TFF`, `COT-ZN` and `COT-ZC`.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-18. Our weekly view has 12 reports in it. Holiday delays moved two Friday releases to Monday: 2026-11-16 and 2026-11-30 (`open_familyoffice/data/macro/cot_calendar.py`). From 2026-12-14 the CFTC switched to twice-weekly publication, releasing Monday's positions on Wednesday and Wednesday's positions on Friday (<https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm>). Our weekly read keeps the Friday 2026-12-18 bar, which covers eight days of positions from 2026-12-08 to 2026-12-16 (`open_familyoffice/storage/cot_weeks.py`).

- **Speculators cut their net long through early December.** `noncomm_net` fell from +218,632 on 2026-10-02 to a 2026 low of +151,238 on 2026-12-04, falling in eight of the first nine weeks. It then rebounded to +160,260 on 2026-12-11 and +168,557 on 2026-12-18.
- **Both closed longs and new shorts drove the drop.** From 2026-10-02 to 2026-12-04, speculators cut longs from 249,736 to 205,002 and raised shorts from 31,104 to 53,764. By 2026-12-18 longs stood at 217,323 and shorts at 48,766.
- **Swap dealers and producers reduced shorts.** In `disagg.GC`, swap dealers' net short fell from −229,704 on 2026-10-02 to −190,223 on 2026-12-18. Producers cut their net short from −21,263 to −152, turning briefly net long (+521) on 2026-12-11. Managed money fell from +120,318 to +92,294 on 2026-12-04, then recovered to +106,910 on 2026-12-18.
- **Open interest shrank.** Total open interest fell from 406,456 on 2026-10-02 to 349,733 on 2026-12-04, then rose to 365,321 on 2026-12-18.

**Macro events and `GC` sessions.** The quarter's two Federal Reserve policy decisions fell during regular US sessions:

- **2026-10-28 (during session):** the FOMC held its target range at 3.75% to 4.00% by a 10–2 vote, with two members dissenting for a 25-basis-point increase (<https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm>). The session of 2026-10-28 took the news.
- **2026-12-09 (during session):** the FOMC raised its target range by 25 basis points to 4.00% to 4.25% by a 12–0 vote (<https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm>). The session of 2026-12-09 took the news.

Across the quarter, raw front-month `GC=F` closes fell from 4,186.70 on 2026-09-30 to 3,677.90 on 2026-12-18. The high close was 4,216.30 on 2026-10-09, and the low close was 3,515.40 on 2026-11-20. The two FOMC sessions and the largest `GC` daily moves come from `scripts/ticker_news.py GC`:

| Session | `GC` | Less `SPY` |
| --- | ---: | ---: |
| 2026-10-28 | −0.56% | −0.91% |
| 2026-10-30 | −3.29% | −1.51% |
| 2026-11-04 | +3.37% | +1.71% |
| 2026-11-18 | −3.16% | −2.86% |
| 2026-11-20 | −4.62% | −0.98% |
| 2026-11-23 | +3.87% | −0.84% |
| 2026-12-09 | +0.12% | +0.07% |
| 2026-12-10 | −1.47% | +1.46% |
| 2026-12-16 | −2.66% | −3.76% |

**Sentiment:** not applicable. `gdelt` has no series for `COT-GC` or `GC`.

### Ahead

From `data_through` (2026-12-18) to the end of 2027Q1:

- **Releases.** The CFTC's official schedule lists releases at 15:30 ET on 2026-12-23 and 2026-12-30, then every Wednesday and Friday through 2027Q1 (<https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm>). Monday 2027-01-04 takes the holiday-delayed New Year's release. In `open_familyoffice/data/macro/cot_calendar.py`, `PAST` ends at 2026-12-25, so 2027 dates rely on the live schedule page.
- **Contract rolls.** `GC` lists active contracts in February (`G`) and April (`J`) 2027 (`registry/tickers/GC.yaml`). By the harness roll rule, `GC=F` rolls on the last business day of January and March 2027.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after reading the full history through `data_through`, so any test counts as a trial in its family and splits at `data_through`.

- **Speculator flow persistence in gold.** Weekly changes in `noncomm_net` have a lag-1 autocorrelation of +0.176 (section 4). Compute the weekly change in `noncomm_net` divided by prior-report `open_interest`. Hold `GC` long for one week when that flow exceeds +1 standard deviation of its trailing 156-report window, short below −1, else bills. Source: Kang, Rouwenhorst and Tang (2020, #1107). Refuted if the net Sharpe ratio after roll costs is not above zero. Also refuted if the two halves of the sample have opposite signs. `data_through: 2026-12-18`.
- **Swap-dealer short pressure versus producer hedging.** In `disagg.GC`, swap dealers and producers are both usually net short, and swap dealers correlate more strongly (−0.89 vs −0.77) with speculator flows (section 4). Test `GC` held long when `swap_net / open_interest` is more negative than its trailing 156-report mean against the same rule on `prod_net / open_interest`, else bills. This is a trial in the `gold-managed-money-uncrowded-weekly` family. Source: Basu and Miffre (2013, #2193). Refuted if neither signal beats buy-and-hold `GC` on net Sharpe ratio from 2010-05-07 onward. `data_through: 2026-12-18`.
- **Crowded speculator unwind gate.** Compute the 260-report z-score of `noncomm_net / open_interest`. Exit `GC` to bills when the z-score exceeded +1.5 within the last 13 reports and fell for two straight weeks. Re-enter once the z-score returns below zero. Source: section 7 (2026Q4 positioning unwind) and de Roon, Nijman and Veld (2000, #1630). Refuted if the net Sharpe ratio without 2026 does not exceed buy-and-hold `GC`, or if fewer than 15 distinct exits occur. `data_through: 2026-12-18`.
- **Gold open-interest growth as a standalone macro filter.** `commodity-open-interest-growth-or-treasuries` is a candidate using eight futures together (section 6). Test the same 52-report open-interest growth rule using `legacy.GC` open interest alone to rotate between `GLD` and `IEF` quarterly. Source: Hong and Yogo (2012, #1792). Refuted if its net Sharpe ratio from 2004 onward does not beat a 50/50 `GLD`/`IEF` benchmark or falls below `commodity-open-interest-growth-or-treasuries`. `data_through: 2026-12-18`.
