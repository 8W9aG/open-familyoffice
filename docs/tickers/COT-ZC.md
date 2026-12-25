---
ticker: COT-ZC
written: 2026-12-25T13:36:00Z
quarter: 2026Q4
data_through: 2026-12-18
driver: ""
summary: >-
  The CFTC's weekly count of CBOT corn futures positions by type of trader, from the legacy
  Commitments of Traders report. Nobody can trade it, and its profile reads the speculators'
  (non-commercial traders') net position, which has a strong habit: a week of buying tends to
  follow a week of buying. In 2026 the speculators came close to their record net long in
  September, and they were net short by December.
sources:
  - "Registry dataset cftc-cot, symbol legacy.ZC (1,509 weekly reports released from 1998-01-20 to 2026-12-18)"
  - "Registry dataset cftc-cot, symbol disagg.ZC (1,069 reports released from 2006-06-16 to 2026-12-18, for the comparison in sections 4 and 7)"
  - "Registry dataset yahoo-finance, series ZC=F, raw closes"
  - registry/tickers/COT-ZC.yaml
  - registry/tickers/COT-ZC-DISAGG.yaml
  - registry/tickers/ZC.yaml
  - registry/datasets/cftc-cot.yaml
  - open_familyoffice/data/macro/cot.py
  - open_familyoffice/data/macro/cot_calendar.py
  - open_familyoffice/storage/cot_weeks.py
  - "scripts/ticker_news.py ZC, run on 2026-12-25 for the sessions in section 7"
  - "backtests/*.json for the units in section 6"
  - registry/strategies/soybean-hedging-pressure.md
  - docs/literature/commodity-futures-fundamentals.md
  - docs/literature/commodity-futures-facts.md
  - docs/literature/goldman-roll.md
  - https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm
  - https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm
---

## 1. What it is

`COT-ZC` is the open interest of the CBOT corn future, split by type of trader (`registry/tickers/COT-ZC.yaml`). It comes from the legacy Commitments of Traders report of the Commodity Futures Trading Commission (CFTC). It is a count of contracts, not an asset, so nobody can trade it. It has no venue, cost or tax. The future that it describes is `ZC`, which trades on CBOT (CME Group), with a multiplier of 50. It has contracts in March, May, July, September and December (`registry/tickers/ZC.yaml`).

**Definition.** The report is futures only (`open_familyoffice/data/macro/cot.py`). It has three groups of traders: commercial (`comm_long`, `comm_short`), non-commercial (`noncomm_long`, `noncomm_short`, `noncomm_spread`) and non-reportable (`nonrept_long`, `nonrept_short`). It also gives `open_interest`. Our fetcher adds two nets, long less short: `noncomm_net` and `comm_net`. `cot.py` calls `noncomm_net` the speculators' net position. The ticker's `value_field` is `noncomm_net`, so the numbers block in section 4 reads that field.

**An identity.** Each long contract has a short on its other side, so the three groups' nets add to zero. On 2026-12-18 they were −79,595 for the non-commercial traders, +50,324 for the commercial traders and +29,271 for the non-reportable traders. The spread positions, a long and a short in two contract months, are not in the net.

**Release.** Up to the report of 2026-12-08, each report gave the positions of a Tuesday. It came out on the Friday after at 15:30 ET, or later in a holiday week (<https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm>). From the report of 2026-12-14, the CFTC publishes two a week. Monday's positions come out on Wednesday, and Wednesday's on Friday (<https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm>, `cot_calendar.py`).

**Revisions.** The values are the CFTC's latest. The dataset says that the CFTC rarely revises a report, and that it lists each revision on its special announcements page. The report has no seasonal adjustment.

## 2. Who runs it

Not applicable. The series is untradable. Its publisher is the Commodity Futures Trading Commission, in its weekly Commitments of Traders report (section 1).

## 3. The data

**Source.** The registered dataset is `cftc-cot`, symbol `legacy.ZC`, from the CFTC's public reporting API. The same dataset gives the disaggregated report for corn as `COT-ZC-DISAGG` (`disagg.ZC`), from June 2006. It splits the traders into producers and merchants, swap dealers, managed money and other reportables.

**History.** Our copy has 1,509 weekly reports, released from 1998-01-20 to 2026-12-18. The dataset gives the CBOT grains from 1998 under their codes.

**Two reports a week.** The store's files keep both reports of a week from December 2026. A read keeps only the Friday one, so a window of 52 reports is still a year (`open_familyoffice/storage/cot_weeks.py`, #3979). The Friday report now holds Wednesday's positions, not Tuesday's. So the change to 2026-12-18 covers eight days of positions.

**Point in time.** A bar is at its release, not at the day of its positions. From December 2009 the release days come from the CFTC's schedule, and from 2001 to November 2009 a weekly rule gives them. The CFTC gives no days before 2001. So the store takes a report of those years as public 14 days after its date, at 17:00 ET. That is why most of the Tuesdays in the "Day of week" table of section 4 are reports from before 2001.

**Gaps.** The numbers block counts four gaps of more than 21 days:

- 2013-09-27 to 2013-10-25, 28 days
- 2018-12-21 to 2019-02-01, 42 days
- 2023-01-27 to 2023-02-24, 28 days
- 2025-09-26 to 2025-11-19, 54 days

The dataset names the shutdowns of 2013, 2018-19 and 2025, and the ION incident of 2023, as the causes. After a gap, the missed reports came out in a short time. From 2025-11-19 to 2025-12-29 the store has 13 releases in six weeks. When several came out at one time, the bar holds the latest. So a change across a gap can cover more than one week, and a bar in a catch-up can hold positions that are weeks old.

**What our copy can't show.**

- **The price.** The report gives positions, not prices. The price of `ZC` is Yahoo's continuous front month, which jumps when it moves to the next contract. The harness back-adjusts those jumps (`registry/tickers/ZC.yaml`, #2836).
- **Options.** Every report is futures only, so options on corn are not in it.
- **The traders' reasons.** The report shows the CFTC's class of each trader, not the purpose of each position. The legacy commercial class joins producers and swap dealers, who are often on opposite sides (section 4).
- **The crop.** The registry has no crop report, so the project can't date the news behind a change in positions. #1402 asks for the reports of the US Department of Agriculture (USDA).
- **Dependency graph.** `open_familyoffice/graph/graphs.py` reads only a `value` field, so no COT position ticker is in the graph. Section 4 shows no edge for that reason, not because the graph tested the series and found none.
- **Better sources.** `COT-ZC-DISAGG` is already registered, and it is the better split from May 2010, when its history came out. The CFTC's combined futures and options report would add the options. The registry doesn't have it.

## 4. How it behaves

The numbers block reads `noncomm_net`, the speculators' net position, in contracts. Its "changes" are the change from one report to the next. The figures that are not in the block come from the same stored reports.

**Level.** The speculators were net short in 445 of the 1,509 reports. The record net long is 547,677 contracts, on 2021-01-29, which was 28.5% of the open interest. The commercials' record net short, 505,016, is in the same report. The record net short is 266,067, on 2024-02-23, and the commercials' record net long, 282,468, is in that report. As a share of open interest, the extremes are +34.0% on 2022-03-25 and −20.7% on 1999-07-27. The record open interest is 2,071,614 contracts, on 2025-02-21.

**Largest fall.** The numbers block gives 813,744 contracts, from 2021-01-29 to 2024-02-23. The series has not come back to its record, so the fall is "unrecovered". The report of 2026-09-11 (542,999) came within 4,678 contracts. It is a fall in a count of positions, not a loss of money.

**Changes.** The mean change is −44 contracts a report, and the standard deviation is 31,343. The skew is 0.50 and the kurtosis is 6.34, against 3 for a normal distribution. The Hill tail exponents are 2.80 ± 0.32 for falls and 2.56 ± 0.30 for rises. The standard deviation was 16,091 contracts from 1998 to 2000 and 39,344 from 2020. So part of the fat tail comes from the growth of the market.

| Largest rises | Contracts | Largest falls | Contracts |
| --- | ---: | --- | ---: |
| 2019-05-24 | +187,134 | 2023-03-14 | −139,892 |
| 2026-03-13 | +167,722 | 2025-03-07 | −105,723 |
| 2015-07-06 | +156,882 | 2026-06-05 | −102,060 |
| 2026-08-28 | +138,773 | 2025-05-16 | −97,793 |

The fall of 2023-03-14 is a catch-up bar after the ION incident, so it can cover more than one week. The registered data gives no cause for the other moves, so this report names none.

**Persistence.** The lag-1 autocorrelation of the changes is +0.374, against a standard error of 0.026. That is higher than in soybeans (+0.271, [COT-ZS](COT-ZS.md)) and crude oil (+0.185, [COT-CL](COT-CL.md)). In the 10-year note it is negative (−0.106, [COT-ZN](COT-ZN.md)). It is between 0.23 and 0.41 in each of the six spans of the table below, so no single period makes it. As a share of open interest it is +0.295. At lags 5 and 21 it is −0.004 and +0.009, so the habit is gone after a few weeks. The absolute changes have +0.324, +0.151 and +0.099 at the three lags, so large weeks come in clusters.

**Calendar.** February (+4,536 ± 2,455) is about 1.8 standard errors above zero, and June (−5,068 ± 3,170) about 1.6 below. The other months are within about 1.4. With twelve months, that is what chance can give. The day-of-week means show release days, not trading days.

**Market conditions.** In the four conditions of VIXCLS and T10Y2Y, each mean change is within about 1.2 standard errors of zero. The changes are larger in conditions 1 and 2 (standard deviations 29,606 and 36,593) than in conditions 3 and 4 (18,013 and 23,399).

**Benchmarks.** The correlations of the changes are −0.013 with SPY, +0.019 with AGG, +0.039 with GLD and +0.041 with BTC-USD. No beta is more than about 1.3 standard errors from zero.

**Corn's own price.** We matched the change in the speculators' share of open interest with the return of Yahoo's raw `ZC` close over the same Tuesday-to-Tuesday week. The correlation was +0.51 from 2001 to 2009, +0.46 from 2010 to 2019 and +0.49 from 2020 to 2026. So the speculators buy in the weeks in which corn rises. This is a link in the same week, and the report comes out three days after that week ends. It is not a forecast. The raw close carries roll jumps, which add noise.

**Who is behind the net.** From one report to the next, the changes of `noncomm_net` have a correlation of +0.94 with those of managed money's net. With the producers' net it is −0.95, and with the swap dealers' net +0.06. So in corn the legacy class is a good measure of managed money, unlike in the 10-year note. The swap dealers were net long in all 1,069 disaggregated reports, and the producers were net short in all but 17.

**Regimes.** The means are in contracts.

| Years | Reports | Mean net | Net short in | Mean open interest | Mean spreads | Lag-1 autocorrelation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1998-2000 | 154 | +5,107 | 85 | 374,686 | 26,419 | +0.30 |
| 2001-2005 | 263 | +19,660 | 119 | 524,864 | 43,590 | +0.23 |
| 2006-2009 | 208 | +193,062 | 0 | 1,156,540 | 160,011 | +0.30 |
| 2010-2014 | 259 | +212,528 | 28 | 1,283,368 | 166,600 | +0.37 |
| 2015-2019 | 261 | +77,842 | 90 | 1,507,686 | 249,511 | +0.38 |
| 2020-2026 | 364 | +150,011 | 123 | 1,554,569 | 305,567 | +0.41 |

The market more than doubled between 2001-2005 and 2006-2009. The speculators turned from a balance to a large net long in the same years, and they were never net short in them. The yearly means have moved far since: +418,661 in 2021, −90,754 in 2024 and +207,700 in 2026.

## 5. What drives it

- **The price itself.** The speculators' trades and corn's return go together in the same week (section 4). The report can't say which one moves the other.
- **Hedging pressure.** The write-up of `soybean-hedging-pressure` explains the theory: producers sell futures to hedge, and speculators must be paid to take the other side. The producers' steady net short in corn fits the first half of it. The reviews of de Roon, Nijman and Veld (2000, #1630) and of Basu and Miffre (2013, #2193) are open.
- **The evidence against it.** Gorton, Hayashi and Rouwenhorst (2013) study 31 commodity futures ([commodity-futures-fundamentals](../literature/commodity-futures-fundamentals.md)). They find that low inventories predict higher returns, and that traders' positions do not. The four rules on positions in section 6 are all rejected, which agrees with them.
- **Two premiums.** Kang, Rouwenhorst and Tang (2020, #1107) separate a slow premium from the hedgers' positions and a fast one from the speculators' trades. The persistence of section 4 is about those trades. Their review is open.
- **Market interest.** Hong and Yogo (2012, #1792) ask what the open interest of futures tells about asset prices. `commodity-open-interest-growth` tests their claim, with corn in its grains sector.
- **Index money.** Mou (2010) shows how the S&P GSCI rolls its futures over a fixed window of business days ([goldman-roll](../literature/goldman-roll.md)). The swap dealers' constant net long is where the index investors' hedges would show, but the report doesn't name them.
- **The commodity premium.** Gorton and Rouwenhorst (2006) find a long-run premium in an equal-weighted index of commodity futures ([commodity-futures-facts](../literature/commodity-futures-facts.md)).
- **The crop.** Open issues ask about two kinds of news on the crop. One is the USDA's crop reports (#1402, with Adjemian 2012 in #1380). The other is forecasts of heat and dry weather in the corn belt (#3399). The project has no result on either.

Each paper here has a review or an open literature issue, so this report opens none.

## 6. What the project knows

No strategy or portfolio uses `COT-ZC` as a ticker, and no rule reads the corn speculators' position alone. Four strategies read its series, `legacy.ZC`. The figures are from their records in `backtests/`. The returns and Sharpe ratios are net of costs and before UK tax.

- `commodity-open-interest-growth` holds DBA, DBE, DBB and SLV while the 52-report growth of open interest in eight futures is above its five-year mean, and else bills. Rejected: Sharpe +0.35 against the benchmark's +0.22 from 2006 to 2026.
- `commodity-open-interest-growth-or-treasuries` is its revision, which holds IEF in place of bills. **Candidate:** Sharpe +0.37 against the benchmark's +0.20 from 2004 to 2026, with a drawdown of 42% against 50%. It is not a paper trade, because StepM and the excess after costs and tax both fail.
- `commodity-hedging-pressure` holds the two of eight futures with the highest hedgers' net short over open interest, and is short the two with the lowest. Rejected: −3.2% a year against bills' +1.9% from 2000 to 2026.
- `commodity-hedgers-weekly-trades` ranks the same eight each week by the change in the hedgers' net position. Rejected: −42.3% a year against bills' +1.9% from 2000 to 2026.

The two rules on open interest read corn as a third of one sector in four. The two rules on positions read it as one market of eight. So none of them is a test of corn's report.

**Portfolios.** Two hold one of these strategies, and both are rejected: `commodities-weekly-drawn-rules-invvol` (`commodity-open-interest-growth`) and `fx-daily-cross-asset-invvol` (`commodity-hedging-pressure`).

**The same idea in other markets.** `soybean-hedging-pressure` is the nearest: it times one grain by the hedgers' pressure. Rejected: Sharpe −0.14 against ZS's +0.32 from 2000 to 2026. `pbr-cot-crude-positioning`, which reads the crude oil speculators, is rejected as well.

**The future.** The [ZC](ZC.md) report lists the strategies that hold corn. No strategy that holds it as a large share has passed.

**Earlier draws.** This is the first research draw on `COT-ZC`. The earlier ones on COT tickers took `COT-LE`, `COT-CL`, `COT-ZS`, `COT-6E-TFF` and `COT-ZN`.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-18. The store has 12 weekly reports in it. Those of 2026-11-16 and 2026-11-30 came on a Monday, after a holiday.

- **The speculators sold their whole net long.** It was 509,501 contracts on 2026-10-02 and 5,291 on 2026-11-30. The net fell in 11 reports in a row, from 2026-09-18 to 2026-11-30. It turned negative on 2026-12-11, for the first time since 2026-02-20, and was −79,595 on 2026-12-18.
- **The peak came just before.** The net long of 2026-09-11 was the largest since 2021-04-16. The managed money net long of 2026-09-18, 414,460 contracts, is the record of the disaggregated report. On 2026-12-18 managed money was net short 186,190.
- **More new shorts than closed longs.** From 2026-10-02 to 2026-12-18 the speculators' shorts rose from 123,351 to 459,000 contracts. Their longs fell from 632,852 to 379,405.
- **The producers took the other side.** Their net short fell from 732,985 to 238,663 contracts. The swap dealers' net long changed little, from 284,477 to 288,987. In the legacy report the commercials turned net long on 2026-12-18, for the first time since 2026-02-27.
- **The market didn't shrink.** The open interest was 1,857,317 contracts on 2026-10-02 and 1,850,368 on 2026-12-18. Its high of the quarter was 1,979,758, on 2026-11-16.

The raw front-month close of `ZC` fell from 500.75 on 2026-09-30 to 441.25 on 2026-12-18. Its high close was 508.00 on 2026-10-06, and its low 425.25 on 2026-12-14. The largest sessions come from `scripts/ticker_news.py ZC`:

| Session | `ZC` | Less `SPY` |
| --- | ---: | ---: |
| 2026-10-06 | +2.16% | +1.61% |
| 2026-10-09 | −4.10% | −4.70% |
| 2026-11-10 | +2.22% | +2.59% |
| 2026-11-18 | −2.52% | −2.21% |
| 2026-12-15 | +4.35% | +5.62% |

The session of 2026-12-15 is the first after the December contract's last trading day by the rule in `registry/tickers/ZC.yaml`. So its rise includes the jump from the December to the March contract. The raw closes are not the return of a trader who held `ZC`.

The registered data holds no crop news, and this unattended run read no external pages. So this report names no cause for the sales. `gdelt` has no series for `COT-ZC` or `ZC`, so the sentiment is not applicable.

### Ahead

From `data_through` to the end of 2027Q1:

- **Releases.** `cot_calendar.py` gives releases on 2026-12-23, 2026-12-28 (in place of 2026-12-25) and 2026-12-30. The CFTC's schedule page lists both days of each week through 2027.
- **The roll.** `ZC` has a March 2027 contract. By the rule in `registry/tickers/ZC.yaml`, Yahoo's series moves to May after the business day before 2027-03-15.
- **Crop reports.** The registry has no dates for them (#1402).

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history to `data_through`, so a test counts as a trial in its family and splits at `data_through`.

- **The speculators' trades persist.** Take the weekly change of `noncomm_net` over the open interest of the report before. When it is above one standard deviation of the last 156 changes, hold `ZC` long to the next report. When it is below minus one, hold it short. Else hold bills. The positions persist (section 4), and this asks whether the price does. Source: Kang, Rouwenhorst and Tang (2020, #1107), which this report did not read. Refuted if the net Sharpe ratio is not above zero, or if the two halves of the sample give results of opposite sign. `data_through: 2026-12-18`.
- **The level of the producers' pressure.** Take the producers' net short in `disagg.ZC` over open interest. Hold `ZC` long while it is above its mean of the last 156 reports, and else bills. The legacy commercial class mixes in the swap dealers, who are always net long, so this is a cleaner measure than that of `soybean-hedging-pressure`. It is a trial in that family. Source: Basu and Miffre (2013, #2193), which this report did not read. The history is known only from 2010-05-07, so the test starts after that. Refuted if the net Sharpe ratio is not above that of `ZC` held long. `data_through: 2026-12-18`.
- **A crowded side that has started to leave.** Take the z-score of the speculators' share of open interest over 260 reports. The gate opens when the z-score was above +1.5 in the last 13 reports and the share fell in the last two. Then hold `ZC` short until the share is below its mean. Do the same on the other side for longs. The autumn of 2026 suggested this idea, so that span can't count for it. Source: section 7. Refuted if the net Sharpe ratio is not above zero without 2026, or if fewer than 20 separate spells pass the gate. `data_through: 2026-12-18`.
- **Positions as a control, not a signal.** Gorton, Hayashi and Rouwenhorst find that inventories predict returns and positions don't. When the USDA's stock reports are in the registry (#1402), test a rule on corn stocks with and without the speculators' share. Source: [commodity-futures-fundamentals](../literature/commodity-futures-fundamentals.md). Refuted if the net Sharpe ratio of the rule on stocks alone is not above that of `ZC` held long. Also refuted if the share improves that rule after 2013. `data_through: 2026-12-18`.
