---
ticker: COT-LE
written: 2026-12-11T07:00:00Z
quarter: 2026Q4
data_through: 2026-12-04
driver: ""
summary: >-
  The CFTC's weekly count of live cattle futures positions by type of trader, from the legacy
  Commitments of Traders report. Nobody can trade it, and its profile reads the speculators'
  (non-commercial traders') net position. The speculators were net long in every report from
  February 2016, with a record of 165,138 contracts in April 2019, and in 2026 their net long
  fell from 97,152 contracts in late June to 28,285 on 2026-12-04. The rules in this project
  that read the live cattle report do so only in a sort of eight commodities by the hedgers'
  positions, or in a gate on open interest.
sources:
  - "Registry dataset cftc-cot, symbol legacy.LE (1,814 reports released from 1991-01-29 to 2026-12-04)"
  - registry/tickers/COT-LE.yaml
  - registry/tickers/COT-LE-DISAGG.yaml
  - registry/tickers/LE.yaml
  - registry/datasets/cftc-cot.yaml
  - open_familyoffice/data/macro/cot.py
  - open_familyoffice/data/macro/cot_calendar.py
  - "backtests/*.json for the units in section 6"
  - docs/literature/commodity-futures-facts.md
  - https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm
  - https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm
---

## 1. What it is

`COT-LE` is the open interest of the live cattle future, split by type of trader (`registry/tickers/COT-LE.yaml`). It comes from the legacy Commitments of Traders report of the Commodity Futures Trading Commission (CFTC) (`registry/datasets/cftc-cot.yaml`). It is a count of contracts, not an asset, so nobody can trade it. It has no venue, cost or tax. The future that it describes is `LE`, which trades on CME (`registry/tickers/LE.yaml`).

**Definition.** Each report gives the positions on a Tuesday, in contracts, futures only (`open_familyoffice/data/macro/cot.py`). The legacy report has three groups of traders: commercial (`comm_long`, `comm_short`), non-commercial (`noncomm_long`, `noncomm_short`, `noncomm_spread`) and non-reportable (`nonrept_long`, `nonrept_short`). It also gives `open_interest`. Our fetcher adds two nets: `noncomm_net`, the non-commercial long less short, and `comm_net`, the commercial long less short. `cot.py` calls `noncomm_net` "the speculators' net position" and "the crowding signal". The ticker's `value_field` is `noncomm_net`, so the numbers block in section 4 reads that field.

**An identity.** Each long contract has a short on its other side. So the three groups' nets add to zero: on 2026-12-04, `noncomm_net` was +28,285, `comm_net` was −19,541, and the non-reportable net was 25,932 − 34,676 = −8,744. So a rise in the speculators' net long is always a fall in the other groups' net, mostly the commercials'.

**Release.** The CFTC publishes the report on the Friday after its Tuesday at 15:30 ET, or later in a holiday week (`registry/datasets/cftc-cot.yaml`, <https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm>). The store puts each bar at its release time, and a rule can read it only from then. From December 2009, the release days come from the CFTC's schedule page (<https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm>), as `open_familyoffice/data/macro/cot_calendar.py` records them. From 2001 to November 2009 a weekly rule gives the day. From 1991 to 2000 the CFTC published every two weeks and gave no days. So the store takes a report as public 14 days after its date, at 17:00 ET.

**Revisions.** The values are the CFTC's latest. The dataset says that the CFTC rarely revises a report, and that it lists each revision on its special announcements page. Our store keeps no vintages, so a rare revision can be in a past bar.

## 2. Who runs it

Not applicable. The series is untradable. Its publisher is the Commodity Futures Trading Commission, in its weekly Commitments of Traders report (section 1).

## 3. The data

**Source.** The registered dataset is `cftc-cot`, symbol `legacy.LE`, from the CFTC's public reporting API (`registry/datasets/cftc-cot.yaml`). The same dataset gives the disaggregated report for live cattle from June 2006 as `COT-LE-DISAGG` (`disagg.LE`), with producers and merchants, swap dealers, managed money and other reportables. Its `value_field` is `mm_net`, the managed money's net position.

**History.** Our copy has 1,814 reports, released from 1991-01-29 to 2026-12-04. Reports before 1991 are not kept: until 1990 the CFTC published only month-end reports (`registry/datasets/cftc-cot.yaml`).

**Point in time.** A bar is at its release, not at its Tuesday. So the "Day of week" table of section 4 shows release days. The 1,257 Friday bars are the usual releases. The 435 Tuesday bars are mostly the 1990s reports, which the store dates 14 days after their Tuesday. The 103 Monday bars are holiday weeks, such as 2026-11-16 and 2026-11-30, which `cot_calendar.MOVED` gives for the Fridays 2026-11-13 and 2026-11-27.

**Gaps.** The numbers block counts five gaps of more than 21 days. They are 1995-11-14 to 1996-02-06 (84 days), 2013-09-27 to 2013-10-25 (28 days) and 2018-12-21 to 2019-02-01 (42 days). The last two are 2023-01-27 to 2023-02-24 (28 days) and 2025-09-26 to 2025-11-19 (54 days). The dataset names the shutdowns of 1995-96, 2013, 2018-19 and 2025, and the ION incident in 2023, as the causes. After a gap the CFTC published the missed reports in a short time: from 2025-11-19 to 2025-12-23 the store has 12 releases in five weeks. When several reports came out at one time, the bar holds the latest. So a change across a gap covers more than one week.

**Changes of spacing.** Until 2000 the reports were two weeks apart, and from 2001 one week apart. So a change before 2001 covers two weeks of trading, and the changes of section 4 mix the two spacings.

**What our copy can't show.**

- **The price.** The report gives positions, not prices. The price of `LE` is Yahoo's continuous front month, with roll jumps (#464, `registry/tickers/LE.yaml`).
- **Options.** Every report is futures only, so positions in options on live cattle are not in it.
- **The traders' reasons.** A commercial trader can also speculate, and a non-commercial trader can hedge. The report shows the CFTC's class of each trader, not the purpose of each position. The disaggregated report (`COT-LE-DISAGG`) splits the classes more finely, but only from June 2006.
- **Dependency graph.** `open_familyoffice/graph/graphs.py` reads only a `value` field, so no COT position ticker is in the graph. Section 4 shows no edge for that reason, not because the graph tested the series and found none.
- **Better sources.** Two sources would add what the legacy report leaves out. One is the CFTC's combined futures and options report. The other is the CME's daily volume and open interest by contract month. The registry has neither.

## 4. How it behaves

The numbers block reads `noncomm_net`, the speculators' net position, in contracts. Its "changes" are the change from one report to the next.

**Level.** The series starts on 1991-01-29 at −2,563 contracts. The speculators were net short in 239 of the 1,814 reports. The last net short report was released on 2016-02-05, and the lowest level was −20,554 on 2015-10-16. They were net long in every report after that. The record net long is 165,138 contracts on 2019-04-26. The same report has the record open interest, 451,531 contracts, and the record commercial net short, −130,837. Then the speculators held 37% of the open interest net long, the largest share in the history.

**Largest fall.** The numbers block gives the largest fall as 148,694 contracts, from the record on 2019-04-26 to 2020-03-20. That report holds the positions of Tuesday 2020-03-17. The series has not come back to its record, so the fall is "unrecovered". It is a fall in a count of positions, not a loss of money.

**Changes.** The mean change is +17 contracts a report, and the standard deviation is 5,735 contracts. The distribution has a skew of −0.03 and a kurtosis of 4.95, against 3 for a normal distribution. So large changes are more frequent than for a normal distribution. The Hill tail exponents are 3.15 ± 0.33 for falls and 3.52 ± 0.37 for rises. The largest weekly falls were −25,773 on 2023-03-24, −23,485 on 2014-12-30 and −23,204 on 2022-03-04. The largest rises were +26,236 on 2013-11-01, +24,131 on 2012-11-30 and +23,075 on 2021-01-29. The rise of 2013-11-01 is the first report after the 2013 shutdown's catch-up, so it can cover more than one week (section 3).

**Persistence.** The lag-1 autocorrelation of the changes is +0.31, against a standard error of 0.023. So a week in which the speculators bought tends to be followed by another week in which they bought. At lags 5 and 21 the autocorrelation is +0.04 and −0.07. The 1990s reports are two weeks apart, so "lag 1" is two weeks there.

**Calendar.** The month means of the changes are mostly within about two standard errors of zero. May (−992 ± 435) and November (+1,006 ± 504) are the largest. The day-of-week means show release days, not trading days (section 3).

**Market conditions.** In the four conditions of VIXCLS and T10Y2Y, the mean changes are between −97 and +108 contracts. Each is within one standard error of zero. The changes are smaller in conditions 3 and 4 (standard deviations 3,840 and 4,904) than in conditions 1 and 2 (6,260 and 6,236).

**Benchmarks.** The changes have correlations of −0.005 with SPY, −0.002 with AGG, −0.021 with GLD and +0.017 with BTC-USD. Each beta is smaller than its standard error. The positions of the cattle speculators move with no relation to these assets from week to week.

**Regimes.** The speculators' net long grew over the decades. From 1991 to 2000 its mean was 4,944 contracts, and it was net short in 143 of 461 reports. From 2001 to 2009 the mean was about 18,600, net short in 67 of 471. From 2010 to 2015 it was 55,040, net short in 23 of 311, most of them in 2015. From 2016 the mean is 68,727, net short in only the first 6 reports of 2016, and the record came in April 2019. In 2026 the net long fell from 97,152 on 2026-06-26 to 27,380 on 2026-09-04, and it stayed between 17,125 and 35,168 to 2026-12-04. Their long positions fell from 153,100 to 85,810 contracts in that time, and their short positions stayed between about 48,000 and 66,000. So the fall came from the speculators' sales of longs, not from new shorts. The open interest fell from 328,903 to 295,861.

## 5. What drives it

**Hedging pressure.** The commercial traders are the hedgers. In live cattle they were net long in 457 of the 1,814 reports, and net short in every report after 2016-03-04. The theory of normal backwardation (Keynes 1930, Hicks 1939) says that hedgers pay a premium to speculators to take the other side of their hedges. The write-ups of `soybean-hedging-pressure` and `ief-treasury-hedging-pressure` explain it. So when the hedgers' net short grows, the futures price must be further below the expected spot price. Then the speculators who are long earn more. The project's tests of this theory read the legacy report's commercial positions (section 6). The literature is not reviewed yet: de Roon, Nijman and Veld (2000, #1630), Basu and Miffre (2013, #2193) and Kang, Rouwenhorst and Tang (2020, #1107). Kang, Rouwenhorst and Tang separate two premiums. The slow one comes from the hedgers' positions. The fast one comes from the speculators' trades, which supply liquidity to the hedgers.

**Market interest.** Hong and Yogo (2012, #1792) ask what the open interest of futures markets tells about the macroeconomy and asset prices. `commodity-open-interest-growth` tests their claim that the growth of commodity open interest predicts commodity returns. The live cattle open interest is one of the four sectors in `commodity-open-interest-growth`.

**The commodity premium.** Gorton and Rouwenhorst (2006) study a fully collateralised, equal-weighted index of commodity futures ([commodity-futures-facts](../literature/commodity-futures-facts.md)). From 1959 to 2004 it earned about the same risk premium as US stocks. That premium is what the hedging-pressure theory explains for one market at a time.

Each of these sources has an open literature issue, so this report opens none.

## 6. What the project knows

No strategy or portfolio uses `COT-LE` as a ticker. Three strategies read its series, `legacy.LE` of `cftc-cot`, in a rule across eight commodity futures. All three are rejected (`backtests/`):

- `commodity-open-interest-growth`: holds DBA, DBE, DBB and SLV while the 52-report growth of open interest in eight futures is above its five-year mean. Live cattle is its livestock sector. Rejected: Sharpe +0.36 against the benchmark's +0.30 from 2006 to 2026.
- `commodity-hedging-pressure`: holds the two of eight futures with the highest 52-report mean commercial net short over open interest long, and the two with the lowest short. Rejected: −6.0% a year against bills' +1.9%. It is a revision of `soybean-hedging-pressure`.
- `commodity-hedgers-weekly-trades`: each week, it holds long the two of eight futures in which the commercials bought most, over open interest. It holds short the two in which they sold most. Rejected: −42.1% a year against bills' +1.9%. It is a revision of `silver-hedgers-weekly-trades`.

The futures `LE` is held by other commodity strategies, such as the momentum, value and season rules, which don't read the report. The `LE` page lists them.

**Earlier draws.** No earlier draw chose `COT-LE`. This is the first research draw on a COT ticker. `scripts/ticker_profile.py` could not read a COT series until #2663 added `value_field`. Before that, it found no `value` field and printed "no usable bars".

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-04. The store has 10 reports in it, released from 2026-10-02 to 2026-12-04. Two came on a Monday: 2026-11-16 and 2026-11-30, for the holiday weeks of 2026-11-13 and 2026-11-27 (`open_familyoffice/data/macro/cot_calendar.py`). The last report, of 2026-12-04, came after the last report that `cot_calendar.CHECKED` checked against a source, 2026-11-24. So it has no known time, and the store counts it as known when the tick saw it.

- The speculators' net long was 35,168 contracts on 2026-10-02 and 28,285 on 2026-12-04.
- The low was 17,125 on 2026-11-16, the lowest since 16,444 on 2020-03-20. That report shows a fall of 13,716 from 2026-11-06, and the next report, 2026-11-20, shows a rise of 9,276.
- The open interest stayed between 287,478 and 295,861 contracts.

The registered data holds no news on cattle markets for the quarter, and this unattended run read no external pages. So this section can't say what moved the positions. `gdelt` has no series for this ticker, so the sentiment is not applicable.

### Ahead

From `data_through` to the end of 2027Q1:

- **Releases.** The schedule in `open_familyoffice/data/macro/cot_calendar.py` gives the Fridays 2026-12-11 and 2026-12-18 at 15:30 ET, and Monday 2026-12-28 in place of Friday 2026-12-25. The calendar holds no days after 2026-12-25. A report after `CHECKED` that comes more than a day after its scheduled time has no known time (`registry/datasets/cftc-cot.yaml`).
- **Contracts.** Live cattle futures expire in February, April, June, August, October and December (`registry/tickers/LE.yaml`). So the December contract expires in this window, and the open interest moves to the later months. Yahoo's continuous series of `LE` rolls with it.
- **Calendar check.** `CHECKED` and `PAST` in `cot_calendar.py` need the CFTC's 2027 schedule, which this run didn't read.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history to `data_through`, so a test counts as a trial in its family and splits at `data_through`.

- **Crowded speculators in live cattle.** Take the speculators' net long over open interest. When it is above its 90th percentile of the last 260 reports, hold `LE` short to the next report, and else bills. This is the speculators' side of hedging pressure in one market. Source: de Roon, Nijman and Veld (2000, #1630), which this report did not read. Refuted if the net Sharpe ratio is not above zero after roll costs, or if fewer than 20 reports pass the gate. `data_through: 2026-12-04`.
- **Managed money in place of non-commercials.** Rerun the sort of `commodity-hedging-pressure` on the disaggregated report (`COT-LE-DISAGG` and the seven other `-DISAGG` tickers), with the managed money's net position over open interest as the score. This is trial 3 of the family of `soybean-hedging-pressure`. Source: Kang, Rouwenhorst and Tang (2020, #1107), which this report did not read. Refuted if the net Sharpe ratio is not above that of `commodity-hedging-pressure` from June 2006, or if the deflated Sharpe ratio fails. `data_through: 2026-12-04`.
- **The speculators' trades persist.** The weekly changes of `noncomm_net` have a lag-1 autocorrelation of +0.31 (section 4). Hold `LE` long for a week after a weekly rise of more than one standard deviation, and short after a fall of the same size. This tests whether the speculators' flow moves the price for more than one week. Source: Kang, Rouwenhorst and Tang (2020, #1107), on the short-term premium for liquidity. Refuted if the net Sharpe ratio is not above zero, or if the two halves of the sample give results of opposite sign. `data_through: 2026-12-04`.
