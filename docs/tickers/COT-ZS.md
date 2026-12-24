---
ticker: COT-ZS
written: 2026-12-13T04:45:00Z
quarter: 2026Q4
data_through: 2026-12-11
driver: ""
summary: >-
  The CFTC's weekly count of CBOT soybean futures positions by type of trader, from the legacy
  Commitments of Traders report. Nobody can trade it, and its profile reads the speculators'
  (non-commercial traders') net position. Unlike in crude oil, the soybean speculators often turn
  net short: their record net long was 282,075 contracts in November 2020, and their record net
  short was 197,241 contracts in March 2024. In 2026 their net long came back to 281,581 contracts
  in September, near the record, and then fell to 154,013 on 2026-12-11.
sources:
  - "Registry dataset cftc-cot, symbol legacy.ZS (1,508 reports released from 1998-01-20 to 2026-12-11)"
  - registry/tickers/COT-ZS.yaml
  - registry/tickers/ZS.yaml
  - registry/datasets/cftc-cot.yaml
  - open_familyoffice/data/macro/cot.py
  - open_familyoffice/data/macro/cot_calendar.py
  - "backtests/*.json for the units in section 6"
  - registry/strategies/soybean-hedging-pressure.md
  - docs/literature/commodity-futures-facts.md
  - docs/literature/goldman-roll.md
  - docs/tickers/COT-CL.md
  - docs/tickers/COT-LE.md
  - https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm
---

## 1. What it is

`COT-ZS` is the open interest of the CBOT soybean future, split by type of trader (`registry/tickers/COT-ZS.yaml`). It comes from the legacy Commitments of Traders report of the Commodity Futures Trading Commission (CFTC) (`registry/datasets/cftc-cot.yaml`). It is a count of contracts, not an asset, so nobody can trade it. It has no venue, cost or tax. The future that it describes is `ZS`, which trades on CBOT (CME Group), with a multiplier of 50. It has contracts in January, March, May, July, August, September and November (`registry/tickers/ZS.yaml`).

**Definition.** Each report gives the positions on a Tuesday, in contracts, futures only (`open_familyoffice/data/macro/cot.py`). The legacy report has three groups of traders: commercial (`comm_long`, `comm_short`), non-commercial (`noncomm_long`, `noncomm_short`, `noncomm_spread`) and non-reportable (`nonrept_long`, `nonrept_short`). It also gives `open_interest`. Our fetcher adds two nets: `noncomm_net`, the non-commercial long less short, and `comm_net`, the commercial long less short. `cot.py` calls `noncomm_net` "the speculators' net position". The ticker's `value_field` is `noncomm_net`, so the numbers block in section 4 reads that field.

**An identity.** Each long contract has a short on its other side. So the three groups' nets add to zero. On 2026-12-11, `noncomm_net` was +154,013, `comm_net` was −140,719, and the non-reportable net was 51,067 − 64,361 = −13,294. So a rise in the speculators' net long is always a fall in the other groups' net, mostly the commercials'. The spread positions (`noncomm_spread`, a long and a short in two months of the same future) are not in the net.

**Release.** The CFTC publishes the report on the Friday after its Tuesday at 15:30 ET, or later in a holiday week (`registry/datasets/cftc-cot.yaml`, <https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm>). The store puts each bar at its release time, and a rule can read it only from then. From December 2009, the release days come from the CFTC's schedule, as `open_familyoffice/data/macro/cot_calendar.py` records them. From 2001 to November 2009 a weekly rule gives the day. Before 2001 the CFTC gave no release days, so the store takes a report as public 14 days after its date, at 17:00 ET.

**Revisions.** The values are the CFTC's latest. The dataset says that the CFTC rarely revises a report, and that it lists each revision on its special announcements page. Our store keeps no vintages, so a rare revision can be in a past bar.

## 2. Who runs it

Not applicable. The series is untradable. Its publisher is the Commodity Futures Trading Commission, in its weekly Commitments of Traders report (section 1).

## 3. The data

**Source.** The registered dataset is `cftc-cot`, symbol `legacy.ZS`, from the CFTC's public reporting API (`registry/datasets/cftc-cot.yaml`). The dataset also has a disaggregated report for the eight physical commodities from June 2006. It splits the traders into producers and merchants, swap dealers, managed money and other reportables. No ticker in the registry reads the soybean disaggregated report yet. This report reads only the legacy report.

**History.** Our copy has 1,508 reports, released from 1998-01-20 to 2026-12-11. The dataset gives the CBOT grains from 1998 under their codes, so the soybean history is seven years shorter than that of crude oil ([COT-CL](COT-CL.md)). The reports are one week apart from the start.

**Point in time.** A bar is at its release, not at its Tuesday. So the "Day of week" table of section 4 shows release days. The 1,239 Friday changes are the usual releases. The 166 Tuesday changes are mostly the reports from 1998 to 2000, which the store dates 14 days after their Tuesday. The 96 Monday changes are holiday weeks, such as 2026-11-16 and 2026-11-30, which `cot_calendar.MOVED` gives for the Fridays 2026-11-13 and 2026-11-27. The 5 Wednesday changes and the one Thursday change are mostly catch-up releases after a shutdown.

**Gaps.** The numbers block counts four gaps of more than 21 days. They are 2013-09-27 to 2013-10-25 (28 days), 2018-12-21 to 2019-02-01 (42 days), 2023-01-27 to 2023-02-24 (28 days) and 2025-09-26 to 2025-11-19 (54 days). The dataset names the shutdowns of 2013, 2018-19 and 2025, and the ION incident in 2023, as the causes. After the 2025 gap the CFTC published the missed reports in a short time. From 2025-11-19 to 2025-12-29 the store has 13 releases in six weeks. When several reports came out at one time, the bar holds the latest. So a change across a gap can cover more than one week, and a bar in a catch-up can hold positions that are weeks old.

**What our copy can't show.**

- **The price.** The report gives positions, not prices. The price of `ZS` is Yahoo's continuous front month, which moves to the next contract near expiry on a day that Yahoo doesn't state (#464, `registry/tickers/ZS.yaml`).
- **Options.** Every report is futures only, so positions in options on soybeans are not in it.
- **The traders' reasons.** A commercial trader can also speculate, and a non-commercial trader can hedge. The report shows the CFTC's class of each trader, not the purpose of each position. The disaggregated report splits the classes more finely, but only from June 2006, and no registered ticker reads it for soybeans.
- **Soybean products.** The registry has no soybean meal or soybean oil future, and no report for either. So this series can't show positions in the products of soybeans.
- **Dependency graph.** `open_familyoffice/graph/graphs.py` reads only a `value` field, so no COT position ticker is in the graph. Section 4 shows no edge for that reason, not because the graph tested the series and found none.
- **Better sources.** Three sources would each add what this series leaves out. They are the CFTC's combined futures and options report, a `COT-ZS-DISAGG` ticker on the registered disaggregated report, and the reports for soybean meal and oil.

## 4. How it behaves

The numbers block reads `noncomm_net`, the speculators' net position, in contracts. Its "changes" are the change from one report to the next.

**Level.** The series starts on 1998-01-20 at −11,980 contracts. The speculators were net short in 396 of the 1,508 reports, the last on 2025-11-19, at −8,333. The record net long is 282,075 contracts, on 2020-11-16. Then the speculators held 30.5% of the open interest of 925,282 contracts net long, and the commercials were net short 277,497. The commercials' record net short was 279,751 two weeks later, on 2020-11-30. The record net short is −197,241, on 2024-03-08. The largest share of open interest net long was 35.3%, on 2011-01-14, and the largest share net short was 30.0%, on 2005-01-21. The record open interest was 1,121,298 contracts, on 2026-10-09.

**Largest fall.** The numbers block gives the largest fall as 479,316 contracts, from the record net long on 2020-11-16 to the record net short on 2024-03-08. The series has not come back to its record, so the fall is "unrecovered", though the report of 2026-09-25 (281,581) came within 494 contracts. It is a fall in a count of positions, not a loss of money.

**Changes.** The mean change is +110 contracts a report, and the standard deviation is 16,409 contracts. The distribution has a skew of 0.58 and a kurtosis of 6.29, against 3 for a normal distribution. So large changes are more frequent than for a normal distribution, and large rises more than large falls. The Hill tail exponents are 3.22 ± 0.37 for falls and 2.44 ± 0.28 for rises: the upper tail is heavier. The largest weekly rises were +102,295 on 2024-05-10, +82,167 on 2026-02-13, +79,577 on 2025-12-05 and +77,429 on 2017-07-14. The largest falls were −73,414 on 2023-04-28, −56,894 on 2018-06-29, −55,619 on 2024-01-19 and −48,614 on 2016-03-04. The rise of 2025-12-05 is a catch-up bar after the 2025 shutdown, so it can cover more than a week (section 3).

**Persistence.** The lag-1 autocorrelation of the changes is +0.271, against a standard error of 0.026. That is higher than crude oil's +0.185 ([COT-CL](COT-CL.md)). So a week in which the soybean speculators bought tends to be followed by another week in which they bought. At lag 5 it is −0.024, and at lag 21 it is −0.006. The autocorrelation of the absolute changes is 0.306 at lag 1 and about 0.155 at lags 5 and 21. So large and small weeks come in clusters.

**Calendar.** February (+3,861 ± 1,595) is about 2.4 standard errors above zero, and August (−2,381 ± 1,414) and June (−2,113 ± 1,456) are about 1.5 to 1.7 below. The other months are within about 1.4 standard errors. With twelve months, one at two standard errors is what chance gives. The day-of-week means show release days, not trading days (section 3).

**Market conditions.** In the four conditions of VIXCLS and T10Y2Y, the mean changes are between −728 and +1,172 contracts. Each is within about 1.4 standard errors of zero. The changes are smaller in conditions 3 and 4 (standard deviations 8,430 and 11,785) than in conditions 1 and 2 (15,629 and 19,244).

**Benchmarks.** The changes have correlations of +0.020 with SPY, +0.013 with AGG, +0.037 with GLD and +0.072 with BTC-USD. The BTC-USD beta is about 1.9 standard errors from zero, on 595 weeks. The others are within 1.2 standard errors. The speculators' soybean positions move with little relation to these assets from week to week.

**Regimes.** The market grew, but the speculators' net long didn't grow with it as it did in crude oil.

- From 1998 to 2000 the net long's mean was 1,245 contracts, net short in 77 of 154 reports. The mean open interest was 156,816.
- From 2001 to 2005 the mean was 15,467, net short in 82 of 263. The open interest was 215,533.
- From 2006 to 2009 the mean was 67,283, net short in 37 of 208. The open interest doubled to 429,564.
- From 2010 to 2014 the mean was 119,323, net short in only 14 of 259. The open interest was 601,268.
- From 2015 to 2019 the mean fell to 38,624, net short in 114 of 261, with an open interest of 729,646.
- From 2020 to 2026 the mean is 90,175, net short in 72 of 363, with an open interest of 809,992. This span holds both the record net long (2020) and the record net short (2024).

The speculators' spread positions grew from a mean of 19,711 contracts in 1998-2000 to 150,286 from 2020. That is less than crude oil's growth, but the soybean spreads were larger than the net long in 2015-2019 and from 2020.

**Events.** The registered data gives no cause for the largest moves, and this unattended run read no external pages, so this report names none.

**The year 2026.** The net long was 121,811 on 2026-01-05 and fell to 57,431 on 2026-01-30, the low of the year. It rose to 230,268 on 2026-03-13, stayed near 200,000 to 230,000 to the end of May, and fell to 76,627 on 2026-07-06. Then it rose to 281,581 on 2026-09-25, the high of the year, and fell to 154,013 on 2026-12-11.

## 5. What drives it

**Hedging pressure.** The commercial traders are the hedgers. In soybeans the commercials were net long in 484 of the 1,508 reports, the last on 2025-11-19. So their side turns more often than in crude oil. The theory of normal backwardation (Keynes 1930, Hicks 1939) says that hedgers pay a premium to speculators to take the other side of their hedges. The write-up of `soybean-hedging-pressure` explains it for this market. So when the hedgers' net short grows, the futures price must be further below the expected spot price. The literature is not reviewed yet: de Roon, Nijman and Veld (2000, #1630), Basu and Miffre (2013, #2193) and Kang, Rouwenhorst and Tang (2020, #1107). Kang, Rouwenhorst and Tang separate two premiums. The slow one comes from the hedgers' positions. The fast one comes from the speculators' trades, which supply liquidity to the hedgers.

**Market interest.** Hong and Yogo (2012, #1792) ask what the open interest of futures markets tells about the macroeconomy and asset prices. `commodity-open-interest-growth` tests their claim that the growth of commodity open interest predicts commodity returns. Soybeans are part of its agricultural sector.

**Index money and the roll.** The open interest doubled from 2001-2005 to 2006-2009, and the speculators' spreads tripled (section 4). Index investors hold long near months and roll them. Mou (2010) shows how the S&P GSCI rolls its futures over a fixed window of business days. The roll moved calendar spreads from 2000 to 2010 ([goldman-roll](../literature/goldman-roll.md)).

**The commodity premium.** Gorton and Rouwenhorst (2006) study a fully collateralised, equal-weighted index of commodity futures ([commodity-futures-facts](../literature/commodity-futures-facts.md)). From 1959 to 2004 it earned about the same risk premium as US stocks. That premium is what the hedging-pressure theory explains for one market at a time.

Each of these sources has an open literature issue or a review, so this report opens none.

## 6. What the project knows

No strategy or portfolio uses `COT-ZS` as a ticker. Four strategies read its series, `legacy.ZS` of `cftc-cot`. All four are rejected (`backtests/`):

- `soybean-hedging-pressure`: holds `ZS` long while the commercials' short-to-long ratio is above its 52-report mean, and short while below. Rejected: Sharpe +0.02 against ZS's +0.05 from 2000 to 2026. Its write-up notes that the deviation from a trailing mean was the rule's choice, not the paper's. It adds that the strongest use of hedging pressure ranks markets against each other.
- `commodity-hedging-pressure`: holds the two of eight futures with the highest 52-report mean commercial net short over open interest long, and the two with the lowest short. Rejected: −6.0% a year against bills' +1.9% from 2000 to 2026. It is a revision of `soybean-hedging-pressure`.
- `commodity-hedgers-weekly-trades`: each week, it holds long the two of eight futures in which the commercials bought most, over open interest. It holds short the two in which they sold most. Rejected: −42.1% a year against bills' +1.9% from 2000 to 2026.
- `commodity-open-interest-growth`: holds DBA, DBE, DBB and SLV while the 52-report growth of open interest in eight futures is above its five-year mean. Rejected: Sharpe +0.36 against the benchmark's +0.30 from 2006 to 2026.

The future `ZS` is held by many other strategies that don't read the report, such as the commodity momentum, value and season rules. All are rejected, and the `ZS` page lists them. No strategy reads the soybean speculators' position alone.

**Earlier draws.** No earlier draw chose `COT-ZS`. The earlier research draws on COT tickers are on `COT-LE` ([COT-LE](COT-LE.md)) and `COT-CL` ([COT-CL](COT-CL.md)). Their reports give the same caveats on release days and gaps.

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-11. The store has 11 reports in it, released from 2026-10-02 to 2026-12-11. Two came on a Monday: 2026-11-16 and 2026-11-30, for the holiday weeks of 2026-11-13 and 2026-11-27 (`open_familyoffice/data/macro/cot_calendar.py`). The reports of 2026-12-04 and 2026-12-11 came after the last report that `cot_calendar.CHECKED` checked against a source, 2026-11-24. So they have no known time, and the store counts each as known when the tick saw it.

- The speculators' net long was 256,872 contracts on 2026-10-02 and 273,896 on 2026-10-09. Then it fell in five reports in a row, to 146,550 on 2026-11-16, and stayed between 145,816 and 167,992 to 154,013 on 2026-12-11.
- Their long positions fell from 360,967 on 2026-10-09 to 225,413 on 2026-12-11. Their short positions stayed between 64,653 and 93,218. So the fall came from the speculators' sales of longs, not from new shorts.
- The commercials' net short fell from 249,997 to 140,719 contracts, by the identity of section 1.
- The open interest reached its record, 1,121,298 contracts, on 2026-10-09, and was 998,929 on 2026-12-11.
- The front month of `ZS` in the registered Yahoo series closed at 1,293.00 on 2026-09-30 and 1,264.75 on 2026-12-11. Its quarter's high close was 1,303.00 on 2026-10-06, and its low close was 1,181.00 on 2026-11-05, the week of the speculators' largest sales. This is a description, and the series carries Yahoo's roll from the November to the January contract (#464).

The registered data holds no news on soybean markets for the quarter, and this unattended run read no external pages. So this section can't say what moved the positions or the price. `gdelt` has no series for this ticker, so the sentiment is not applicable.

### Ahead

From `data_through` to the end of 2027Q1:

- **Releases.** The schedule in `open_familyoffice/data/macro/cot_calendar.py` gives Friday 2026-12-18 at 15:30 ET, and Monday 2026-12-28 in place of Friday 2026-12-25. The calendar holds no days after 2026-12-25 (`PAST`). A report after `CHECKED` that comes more than a day after its scheduled time has no known time (`registry/datasets/cftc-cot.yaml`).
- **Contracts.** `ZS` lists January and March contracts in the window (`registry/tickers/ZS.yaml`), so Yahoo's continuous series rolls from January to March and from March to May near their expiries.
- **Calendar check.** `CHECKED` and `PAST` in `cot_calendar.py` need the CFTC's 2027 schedule, which this run didn't read.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history to `data_through`, so a test counts as a trial in its family and splits at `data_through`.

- **Crowded speculators in soybeans.** Take the speculators' net position over open interest. When its z-score over the last 260 reports is above +1.5, hold `ZS` short to the next report. When it is below −1.5, hold `ZS` long. Else hold bills. Soybean speculators swing from net long to net short (section 4), so both sides of the gate fire, unlike in crude oil. This is the speculators' side of hedging pressure, the rule of `eurusd-speculator-extremes` on soybeans, and a new trial in the family of `soybean-hedging-pressure`. Source: de Roon, Nijman and Veld (2000, #1630), which this report did not read. Refuted if the net Sharpe ratio is not above that of `ZS` held long after roll costs, or if fewer than 20 reports pass the gate. `data_through: 2026-12-11`.
- **The speculators' trades persist.** The weekly changes of `noncomm_net` have a lag-1 autocorrelation of +0.271 (section 4). Hold `ZS` long for a week after a weekly rise of more than one standard deviation of the last 260 changes. Hold it short after a fall of the same size. This tests whether the speculators' flow moves the price for more than one week. Source: Kang, Rouwenhorst and Tang (2020, #1107), on the short-term premium for liquidity. Refuted if the net Sharpe ratio is not above zero, or if the two halves of the sample give results of opposite sign. `data_through: 2026-12-11`.
- **The level of hedging pressure, not its change.** `soybean-hedging-pressure` read the commercials' pressure less its trailing mean, and its write-up names the level as the paper's measure. Hold `ZS` long while the commercials' net short over open interest is above its expanding median from 1998, and hold bills else. Source: de Roon, Nijman and Veld (2000, #1630). Refuted if the net Sharpe ratio is not above that of `ZS` held long. Also refuted if the result after 2010 has the opposite sign to the result before. `data_through: 2026-12-11`.
