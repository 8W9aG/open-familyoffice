---
ticker: COT-CL
written: 2026-12-12T03:50:00Z
quarter: 2026Q4
data_through: 2026-12-11
driver: ""
summary: >-
  The CFTC's weekly count of WTI crude oil futures positions by type of trader, from the legacy
  Commitments of Traders report. Nobody can trade it, and its profile reads the speculators'
  (non-commercial traders') net position. The speculators were net long in every report from
  May 2009, with a record of 739,097 contracts in February 2018. In 2026 their net long rose to
  233,620 contracts in March and then fell to 41,910 on 2026-12-11, near its lowest level since 2010.
  The rules in this project that read the crude oil report do so only in sorts or gates across
  eight commodity futures.
sources:
  - "Registry dataset cftc-cot, symbol legacy.CL (1,813 reports released from 1991-01-29 to 2026-12-11)"
  - registry/tickers/COT-CL.yaml
  - registry/tickers/COT-CL-DISAGG.yaml
  - registry/tickers/CL.yaml
  - registry/datasets/cftc-cot.yaml
  - open_familyoffice/data/macro/cot.py
  - open_familyoffice/data/macro/cot_calendar.py
  - "backtests/*.json for the units in section 6"
  - docs/literature/commodity-futures-facts.md
  - docs/literature/goldman-roll.md
  - docs/tickers/COT-LE.md
  - https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm
---

## 1. What it is

`COT-CL` is the open interest of the light sweet crude oil (WTI) future, split by type of trader (`registry/tickers/COT-CL.yaml`). It comes from the legacy Commitments of Traders report of the Commodity Futures Trading Commission (CFTC) (`registry/datasets/cftc-cot.yaml`). It is a count of contracts, not an asset, so nobody can trade it. It has no venue, cost or tax. The future that it describes is `CL`, which trades on NYMEX (CME Group), with a multiplier of 1,000 barrels and a contract in every month (`registry/tickers/CL.yaml`).

**Definition.** Each report gives the positions on a Tuesday, in contracts, futures only (`open_familyoffice/data/macro/cot.py`). The legacy report has three groups of traders: commercial (`comm_long`, `comm_short`), non-commercial (`noncomm_long`, `noncomm_short`, `noncomm_spread`) and non-reportable (`nonrept_long`, `nonrept_short`). It also gives `open_interest`. Our fetcher adds two nets: `noncomm_net`, the non-commercial long less short, and `comm_net`, the commercial long less short. `cot.py` calls `noncomm_net` "the speculators' net position" and "the crowding signal". The ticker's `value_field` is `noncomm_net`, so the numbers block in section 4 reads that field.

**An identity.** Each long contract has a short on its other side. So the three groups' nets add to zero. On 2026-12-11, `noncomm_net` was +41,910, `comm_net` was −58,579, and the non-reportable net was 71,077 − 54,408 = +16,669. So a rise in the speculators' net long is always a fall in the other groups' net, mostly the commercials'. The spread positions (`noncomm_spread`, a long and a short in two months of the same future) are not in the net.

**Release.** The CFTC publishes the report on the Friday after its Tuesday at 15:30 ET, or later in a holiday week (`registry/datasets/cftc-cot.yaml`, <https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm>). The store puts each bar at its release time, and a rule can read it only from then. From December 2009, the release days come from the CFTC's schedule, as `open_familyoffice/data/macro/cot_calendar.py` records them. From 2001 to November 2009 a weekly rule gives the day. From 1991 to 2000 the CFTC published every two weeks and gave no days. So the store takes a report as public 14 days after its date, at 17:00 ET.

**Revisions.** The values are the CFTC's latest. The dataset says that the CFTC rarely revises a report, and that it lists each revision on its special announcements page. Our store keeps no vintages, so a rare revision can be in a past bar.

## 2. Who runs it

Not applicable. The series is untradable. Its publisher is the Commodity Futures Trading Commission, in its weekly Commitments of Traders report (section 1).

## 3. The data

**Source.** The registered dataset is `cftc-cot`, symbol `legacy.CL`, from the CFTC's public reporting API (`registry/datasets/cftc-cot.yaml`). The same dataset gives the disaggregated report for crude oil from June 2006 as `COT-CL-DISAGG` (`disagg.CL`), with producers and merchants, swap dealers, managed money and other reportables. Its `value_field` is `mm_net`, the managed money's net position. This report reads only the legacy report.

**History.** Our copy has 1,813 reports, released from 1991-01-29 to 2026-12-11. Reports before 1991 are not kept: until 1990 the CFTC published only month-end reports (`registry/datasets/cftc-cot.yaml`).

**Point in time.** A bar is at its release, not at its Tuesday. So the "Day of week" table of section 4 shows release days. The 1,256 Friday bars are the usual releases. The 435 Tuesday bars are mostly the 1990s reports, which the store dates 14 days after their Tuesday. The 103 Monday bars are holiday weeks, such as 2026-11-16 and 2026-11-30, which `cot_calendar.MOVED` gives for the Fridays 2026-11-13 and 2026-11-27. The 11 Wednesday and 7 Thursday bars are mostly catch-up releases after a shutdown. For example, `cot_calendar.IRREGULAR` puts the report of Tuesday 2025-10-21 at 2025-12-02 and the report of 2025-11-10 at 2025-12-10.

**Gaps.** The numbers block counts five gaps of more than 21 days. They are 1995-11-14 to 1996-02-06 (84 days), 2013-09-27 to 2013-10-25 (28 days) and 2018-12-21 to 2019-02-01 (42 days). The last two are 2023-01-27 to 2023-02-24 (28 days) and 2025-09-26 to 2025-11-19 (54 days). The dataset names the shutdowns of 1995-96, 2013, 2018-19 and 2025, and the ION incident in 2023, as the causes. After a gap the CFTC published the missed reports in a short time: from 2025-11-19 to 2025-12-23 the store has 12 releases in five weeks. When several reports came out at one time, the bar holds the latest. So a change across a gap can cover more than one week, and a bar in a catch-up can hold positions that are weeks old.

**Changes of spacing.** Until 2000 the reports were two weeks apart, and from 2001 one week apart. So a change before 2001 covers two weeks of trading, and the changes of section 4 mix the two spacings.

**What our copy can't show.**

- **The price.** The report gives positions, not prices. The price of `CL` is Yahoo's continuous front month, which moves to the next contract near expiry on a day that Yahoo doesn't state (#464, `registry/tickers/CL.yaml`).
- **Options.** Every report is futures only, so positions in options on crude oil are not in it.
- **Other WTI contracts.** The report is for one contract. Positions in other WTI contracts, such as swaps or the futures of other exchanges, are not in it.
- **The traders' reasons.** A commercial trader can also speculate, and a non-commercial trader can hedge. The report shows the CFTC's class of each trader, not the purpose of each position. The disaggregated report (`COT-CL-DISAGG`) splits the classes more finely, but only from June 2006.
- **Dependency graph.** `open_familyoffice/graph/graphs.py` reads only a `value` field, so no COT position ticker is in the graph. Section 4 shows no edge for that reason, not because the graph tested the series and found none.
- **Better sources.** Two sources would add what the legacy report leaves out. One is the CFTC's combined futures and options report. The other is the CME's daily volume and open interest by contract month. The registry has neither.

## 4. How it behaves

The numbers block reads `noncomm_net`, the speculators' net position, in contracts. Its "changes" are the change from one report to the next.

**Level.** The series starts on 1991-01-29 at −3,370 contracts. The speculators were net short in 330 of the 1,813 reports. The lowest level was −71,928 on 2001-12-21. The last net short report was released on 2009-05-08, at −11,285. They were net long in every report after that, and the lowest level since 2010 is 10,489 on 2010-09-10. The record net long is 739,097 contracts on 2018-02-09. Then the speculators held 28.5% of the open interest of 2,589,270 contracts net long, and the commercials were net short 761,424. The commercials' record net short was 764,797 a week earlier, on 2018-02-02. The largest share of open interest was 29.4%, on 2018-03-23, and the record open interest was 2,706,454 contracts, on 2018-05-18.

**Largest fall.** The numbers block gives the largest fall as 699,297 contracts, from the record on 2018-02-09 to 39,800 on 2025-12-02. The bar of 2025-12-02 is a catch-up release after the 2025 shutdown, and it holds the positions of Tuesday 2025-10-21 (`cot_calendar.IRREGULAR`). The series has not come back to its record, so the fall is "unrecovered". It is a fall in a count of positions, not a loss of money.

**Changes.** The mean change is +25 contracts a report, and the standard deviation is 17,589 contracts. The distribution has a skew of 0.20 and a kurtosis of 5.28, against 3 for a normal distribution. So large changes are more frequent than for a normal distribution. The Hill tail exponents are 3.41 ± 0.36 for falls and 3.19 ± 0.33 for rises. The largest weekly falls were −79,583 on 2017-09-01, −77,779 on 2007-11-16, −76,860 on 2016-11-14 and −74,725 on 2017-03-17. The largest rises were +89,745 on 2016-12-09, +76,809 on 2016-05-20, +76,511 on 2020-04-24 and +71,330 on 2016-10-07. Four of these eight came in 2016 and 2017.

**Persistence.** The lag-1 autocorrelation of the changes is +0.185, against a standard error of 0.023. So a week in which the speculators bought tends to be followed by another week in which they bought. At lag 5 it is −0.061, and at lag 21 it is 0.000. The autocorrelation of the absolute changes is between 0.156 and 0.187 at all three lags, so large and small weeks come in clusters. The 1990s reports are two weeks apart, so "lag 1" is two weeks there.

**Calendar.** April (+3,077 ± 1,415), May (−2,834 ± 1,368) and June (−2,549 ± 1,300) have month means about two standard errors from zero. The other months are within about 1.6 standard errors. With twelve months, one or two at two standard errors is what chance gives. The day-of-week means show release days, not trading days (section 3).

**Market conditions.** In the four conditions of VIXCLS and T10Y2Y, the mean changes are between −458 and +474 contracts. Each is within one standard error of zero. The changes are smaller in conditions 3 and 4 (standard deviations 11,495 and 13,036) than in conditions 1 and 2 (18,510 and 20,635).

**Benchmarks.** The changes have correlations of −0.005 with SPY, +0.014 with AGG, +0.019 with GLD and +0.030 with BTC-USD. Each beta is smaller than its standard error. The speculators' crude oil positions move with no relation to these assets from week to week.

**Regimes.** The market and the speculators' net long grew over the decades.

- From 1991 to 2000 the net long's mean was 8,436 contracts, net short in 192 of 460 reports. The mean open interest was 420,343.
- From 2001 to 2005 the mean was 6,880, net short in 106 of 262. The open interest was 593,377.
- From 2006 to 2009 the mean was 36,494, net short in 32 of 208. The open interest doubled to 1,233,079.
- From 2010 to 2014 the mean was 218,110, and from 2015 to 2019 400,599. The open interest was 1,526,835 and then 2,043,179. The speculators were net long in every report.
- From 2020 to 2026 the mean is 281,686, with an open interest of 1,920,011.

The speculators' spread positions grew faster than their net. Their mean was 22,264 contracts in the 1990s, 282,314 from 2006 to 2009, and 683,112 from 2020. So since 2010 most non-commercial open interest is in spreads, not in a bet on the price's direction.

**Events.** From 2020-03-20 to 2020-04-24 the net long rose from 440,237 to 587,180, with the week of 2020-04-24 among the largest rises. In that month the front month of `CL` went below zero (`registry/strategies/commodity-hedgers-weekly-trades.yaml`). The registered data gives no other cause for the largest moves, and this unattended run read no external pages, so this report names none.

**The year 2026.** The net long rose from 64,591 on 2026-01-05 to 233,620 on 2026-03-27, the high of the year. Then it fell to 62,683 on 2026-07-17, rose to 141,106 on 2026-09-25, and fell to 41,910 on 2026-12-11.

## 5. What drives it

**Hedging pressure.** The commercial traders are the hedgers. In crude oil the commercials were net long in 355 of the 1,813 reports, the last on 2009-05-08. They were net short in every report after it. The theory of normal backwardation (Keynes 1930, Hicks 1939) says that hedgers pay a premium to speculators to take the other side of their hedges. The write-ups of `soybean-hedging-pressure` and `ief-treasury-hedging-pressure` explain it. So when the hedgers' net short grows, the futures price must be further below the expected spot price. Then the speculators who are long earn more. The project's tests of this theory read the legacy report's commercial positions (section 6). The literature is not reviewed yet: de Roon, Nijman and Veld (2000, #1630), Basu and Miffre (2013, #2193) and Kang, Rouwenhorst and Tang (2020, #1107). Kang, Rouwenhorst and Tang separate two premiums. The slow one comes from the hedgers' positions. The fast one comes from the speculators' trades, which supply liquidity to the hedgers.

**Market interest.** Hong and Yogo (2012, #1792) ask what the open interest of futures markets tells about the macroeconomy and asset prices. `commodity-open-interest-growth` tests their claim that the growth of commodity open interest predicts commodity returns. The crude oil open interest is its energy sector.

**Index money and the roll.** The open interest doubled from 2001-2005 to 2006-2009, and the speculators' spreads grew more than tenfold (section 4). Index investors hold long front months and roll them each month. Mou (2010) shows that the S&P GSCI rolls its energy futures every month, from the fifth to the ninth business day ([goldman-roll](../literature/goldman-roll.md)). The roll moved calendar spreads from 2000 to 2010. Da, Tang, Tao and Yang (2023, #2394) study how this financialization changed the serial dependence of commodity returns. Gorton, Hayashi and Rouwenhorst (2013, #1486) tie futures returns to inventories, which `crude-roll-yield-filter` tests on USO.

**The commodity premium.** Gorton and Rouwenhorst (2006) study a fully collateralised, equal-weighted index of commodity futures ([commodity-futures-facts](../literature/commodity-futures-facts.md)). From 1959 to 2004 it earned about the same risk premium as US stocks. The review notes that the roll yield of oil turned negative after 2008. That premium is what the hedging-pressure theory explains for one market at a time.

Each of these sources has an open literature issue or a review, so this report opens none.

## 6. What the project knows

No strategy or portfolio uses `COT-CL` as a ticker. Three strategies read its series, `legacy.CL` of `cftc-cot`, in a rule across eight commodity futures. All three are rejected (`backtests/`):

- `commodity-open-interest-growth`: holds DBA, DBE, DBB and SLV while the 52-report growth of open interest in eight futures is above its five-year mean. Crude oil is its energy sector. Rejected: Sharpe +0.36 against the benchmark's +0.30 from 2006 to 2026.
- `commodity-hedging-pressure`: holds the two of eight futures with the highest 52-report mean commercial net short over open interest long, and the two with the lowest short. Rejected: −6.0% a year against bills' +1.9% from 2000 to 2026. It is a revision of `soybean-hedging-pressure`.
- `commodity-hedgers-weekly-trades`: each week, it holds long the two of eight futures in which the commercials bought most, over open interest. It holds short the two in which they sold most. Rejected: −42.1% a year against bills' +1.9% from 2000 to 2026. It is a revision of `silver-hedgers-weekly-trades`. Its write-up names Yahoo's roll jumps of `CL`, such as the price below zero in April 2020, as a large part of its gross return.

The future `CL` is held or read by many other strategies, such as the commodity momentum, value and season rules and `crude-roll-yield-filter`, which don't read the report. The `CL` page lists them. No strategy reads the speculators' position in crude oil alone. The only single-market speculator rules read other futures: `es-speculator-sentiment` (ES), `eurusd-speculator-extremes` (6E) and `ief-treasury-hedging-pressure` (ZN).

**Earlier draws.** No earlier draw chose `COT-CL`. The only earlier research draw on a COT ticker is draw-1211064036, on `COT-LE` ([COT-LE](COT-LE.md)). Its report gives the same caveats on release days and gaps.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-11. The store has 11 reports in it, released from 2026-10-02 to 2026-12-11. Two came on a Monday: 2026-11-16 and 2026-11-30, for the holiday weeks of 2026-11-13 and 2026-11-27 (`open_familyoffice/data/macro/cot_calendar.py`). The reports of 2026-12-04 and 2026-12-11 came after the last report that `cot_calendar.CHECKED` checked against a source, 2026-11-24. So they have no known time, and the store counts each as known when the tick saw it.

- The speculators' net long was 109,463 contracts on 2026-10-02 and 41,910 on 2026-12-11. It fell in seven of the ten weeks.
- The low was 41,590 on 2026-12-04, the lowest since the catch-up bar of 2025-12-02 (39,800). Before that bar, no report was lower since 2010.
- Their long positions fell from 361,351 to 287,787 contracts. Their short positions stayed between 237,646 and 255,825. So the fall came from the speculators' sales of longs, not from new shorts.
- The commercials' net short fell from 142,618 to 58,579 contracts, by the identity of section 1.
- The open interest stayed between 1,823,549 and 1,917,473 contracts.

The registered data holds no news on oil markets for the quarter, and this unattended run read no external pages. So this section can't say what moved the positions. `gdelt` has no series for this ticker, so the sentiment is not applicable.

### Ahead

From `data_through` to the end of 2027Q1:

- **Releases.** The schedule in `open_familyoffice/data/macro/cot_calendar.py` gives Friday 2026-12-18 at 15:30 ET, and Monday 2026-12-28 in place of Friday 2026-12-25. The calendar holds no days after 2026-12-25 (`PAST`). A report after `CHECKED` that comes more than a day after its scheduled time has no known time (`registry/datasets/cftc-cot.yaml`).
- **Contracts.** `CL` lists a contract in every month (`registry/tickers/CL.yaml`), so a front month expires in each month of the window, and Yahoo's continuous series rolls with it.
- **Calendar check.** `CHECKED` and `PAST` in `cot_calendar.py` need the CFTC's 2027 schedule, which this run didn't read.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history to `data_through`, so a test counts as a trial in its family and splits at `data_through`.

- **Crowded speculators in crude oil.** Take the speculators' net long over open interest. When its z-score over the last 260 reports is above +1.5, hold `CL` short to the next report. When it is below −1.5, hold `CL` long. Else hold bills. This is the speculators' side of hedging pressure in one market, the rule of `eurusd-speculator-extremes` on crude oil. Source: de Roon, Nijman and Veld (2000, #1630), which this report did not read. Refuted if the net Sharpe ratio is not above zero after roll costs, or if fewer than 20 reports pass the gate. `data_through: 2026-12-11`.
- **Spreads as index pressure.** The speculators' spread positions grew from 22,264 contracts in the 1990s to 683,112 from 2020 (section 4). Score each week by the 52-report change in `noncomm_spread` over open interest. When it is above its five-year mean, hold the calendar trade of Mou (2010). It is short the front month and long the next before the index roll. This needs a second contract month, which the registry doesn't have. So it is a `wanted` dataset first. Source: Mou (2010, [goldman-roll](../literature/goldman-roll.md)). Refuted if the trade's net return in the high-spread weeks is not above that in the low-spread weeks. `data_through: 2026-12-11`.
- **The speculators' trades persist.** The weekly changes of `noncomm_net` have a lag-1 autocorrelation of +0.185 (section 4). Hold `CL` long for a week after a weekly rise of more than one standard deviation of the last 260 changes. Hold it short after a fall of the same size. This tests whether the speculators' flow moves the price for more than one week. Source: Kang, Rouwenhorst and Tang (2020, #1107), on the short-term premium for liquidity. Refuted if the net Sharpe ratio is not above zero, or if the two halves of the sample give results of opposite sign. `data_through: 2026-12-11`.
