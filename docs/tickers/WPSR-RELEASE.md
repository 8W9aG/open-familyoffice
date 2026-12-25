---
ticker: WPSR-RELEASE
written: 2026-12-23T22:35:59Z
quarter: 2026Q4
data_through: 2026-12-23
driver: ""
summary: >-
  The times at which the EIA's Weekly Petroleum Status Report came out, one bar for each
  report, known from the day before. It is a calendar, not a price, so nobody can trade it. A
  rule uses it to act around the week's main news on US oil stocks. The days come from EIA's
  own archive, but the time of day is assumed, and the time given to holiday reports looks too
  late. The strategies that trade crude oil, energy futures or the Canadian dollar around it
  were all rejected.
sources:
  - https://www.eia.gov/petroleum/supply/weekly/archive/
  - "Registry dataset macro-calendar, series wpsr.release (802 reports, 2011-08-03 to 2026-12-23)"
  - "Registry dataset macro-calendar, series fomc.statement, release.10, release.50, ngs.release and market.holiday, for the overlaps in section 4"
  - "Registry dataset alpha-vantage-intraday, USO@hourly (to 2026-12-18), for the check of the release times in section 3"
  - registry/tickers/WPSR-RELEASE.yaml
  - registry/datasets/macro-calendar.yaml
  - open_familyoffice/data/macro/eia.py
  - docs/analyses/event-catalogue.md
  - "backtests/*.json for the units in section 6"
  - "scripts/ticker_news.py CL, run on 2026-12-23 for the sessions in section 7"
  - docs/tickers/WPSR-CRUDE.md
  - docs/tickers/CL.md
  - docs/literature/commodity-futures-fundamentals.md
  - docs/literature/pre-fomc-drift.md
---

## 1. What it is

`WPSR-RELEASE` is the series `wpsr.release` of `macro-calendar`
(`registry/tickers/WPSR-RELEASE.yaml`). The US Energy Information Administration (EIA)
publishes the Weekly Petroleum Status Report (WPSR). The series has one bar for each time that
the report came out. Each bar has one field, `released`, which is always 1.

- **The days.** They come from EIA's archive of the report, which starts on 3 August 2011. The
  archive records each release, with its holiday moves and outages (`open_familyoffice/data/macro/eia.py`).
- **The time of day.** The archive gives the day only, so the time is assumed. It is 10:30 ET on
  a Wednesday, 12:00 ET on a Thursday, and 17:00 ET on any other day. EIA's schedule page gives
  the 12:00 for a holiday Thursday. The 17:00 is a safe guess, after any likely release.
- **When it is known.** Each bar is known from 00:00 ET of the day before. So the lead is 34.5
  hours on a Wednesday, 36 hours on a Thursday and 41 hours on another day. A rule can act on
  the eve of a report, but never earlier.
- **Release calendar.** One report a week, usually on Wednesday.
- **Revisions.** A day does not change after it has passed. The store keeps only days that have
  passed, because a scheduled day could still move.

The numbers in each report are separate tickers: `WPSR-CRUDE`, `WPSR-GASOLINE`,
`WPSR-DISTILLATE` and `WPSR-CUSHING`. [The report on crude stocks](WPSR-CRUDE.md) covers what
the numbers say. This report covers only when they come out. `NGS-RELEASE` is the same kind of
series for EIA's weekly report on natural gas storage.

The series is untradable. It has no venue, no trading costs and no tax treatment.

## 2. Who runs it

Not applicable. The publisher is the US Energy Information Administration (section 1).

## 3. The data

`macro-calendar` builds the series in `open_familyoffice/data/macro/eia.py` (#1397).

Faults and limits:

- **Holiday reports look earlier than their stored time.** The store gives all 107 Thursday
  reports 12:00 ET, the time on EIA's current schedule page. `USO`'s hourly volume does not fit
  that time. The table shows the median share of the day's volume that traded from 10:30 to
  11:30 ET on Thursdays:

  | Years | Thursdays with a report | Other Thursdays |
  |---|---:|---:|
  | 2011–2014 | 23.4% | 16.9% |
  | 2015–2018 | 27.4% | 18.0% |
  | 2019–2022 | 21.5% | 17.2% |
  | 2023–2026 | 17.9% | 16.0% |

  The next hour, which holds 12:00, was busier than on other Thursdays only in 2015 to 2018.
  So many of these reports probably came out before 11:30 ET. The evidence is weakest for the
  latest years, and it gives no exact time. A rule that acts after the report acts late on these
  days, never early. But a rule that must be out before the report would still hold through it.
  Issue #4006 asks for a record of the real times.
- **Twelve reports at 17:00 ET.** Ten came out on a Friday and two on a Monday. No record gives
  their time.
- **Notice of a late report.** The store makes every day known from the day before. After an
  outage, no record here shows that EIA gave that notice. The reports of 21 October 2013, 22
  January 2021, 29 June 2022 and 15 November 2023 followed gaps of 9 to 14 days. On the eve of
  each one, a rule may know more than the market did.
- **A missed report leaves no mark.** The series has no bar for a report that was due and did
  not come. A rule that waits for the next report sees only silence.
- **Starts in August 2011.** The archive has no earlier days. EIA's crude stocks go back to
  1982, and #1501 asks for a record of the earlier release days.
- **No content and no surprise.** The series does not say what the report showed. The analysts'
  forecast before each report is not free, and #1503 looks for a free source.
- **Stale pulls in December 2026.** EIA's site refused the project's pulls until #3691 was
  fixed. Our copy now has every weekly report of the quarter.
- **No price.** `scripts/ticker_profile.py WPSR-RELEASE` prints no numbers block: it reports "no
  usable bars". The profile reads a price or `value` field, and this series has `released` only.
  So this page has no chart and no table of statistics. The counts in this report come from the
  stored series.

**What our copy cannot show, and better sources:**

- **EIA's holiday schedule for each past year** (archived copies of EIA's page, free, high): the
  real time of each Thursday, Friday and Monday report (#4006).
- **The consensus forecast before each report** (a data vendor, paid, high): the surprise in the
  report (#1503).
- **The American Petroleum Institute's report times and numbers** (paid, medium): that report
  comes out the evening before (`registry/strategies/crude-eia-report-drift-hourly.md`). So part
  of the news may be in the price before EIA's report.

## 4. How it behaves

The series is a calendar. It has 802 reports from 3 August 2011 to 23 December 2026.

| Day | Stored time (ET) | Reports |
|---|---|---:|
| Wednesday | 10:30 | 683 |
| Thursday | 12:00 | 107 |
| Friday | 17:00 | 10 |
| Monday | 17:00 | 2 |

- **Reports a year.** Each full year has 51 to 53. 2022 and 2023 have 51, and each had one gap of
  14 days. 2026 has 51 up to 23 December.
- **Moved reports.** In a full year, five to nine reports come out on a Thursday. Most of them follow a
  holiday of the New York Stock Exchange (NYSE) by three days or less. The other 25 are all in
  October and November, one or two a year, in weeks with no NYSE holiday just before them. So a
  rule can't find every moved report from the stock market's calendar.
- **Christmas and New Year.** Nine of the ten Friday reports came out between 27 December and 4
  January. So did one of the two Monday reports, on 29 December 2025.
- **Gaps.** 580 of the 801 gaps between reports are 7 days, and 204 are 6 or 8 days. The longest
  are 14 days, from 15 to 29 June 2022 and from 1 to 15 November 2023. The next are 12 days, from
  9 to 21 October 2013 and from 17 to 29 December 2025.

**Overlaps with other releases**, from the stored series of `macro-calendar`:

- **FOMC.** 115 of the 123 scheduled FOMC statements in the span came out on the day of a WPSR.
  That is about one report in seven. The statement comes at 14:00 or 14:15 ET, a few hours after
  the report. So a rule that holds crude or a currency through the afternoon of a report day also
  holds it through these statements.
- **CPI.** 64 reports share a day with a CPI release (`CPI-RELEASE`), which comes at 08:30 ET.
- **Natural gas storage.** 131 reports share a day with EIA's gas report (`NGS-RELEASE`), mostly
  in holiday weeks.
- **Payrolls.** 5 reports share a day with the Employment Situation.

**`USO` on report days.** The hour here is 10:30 to 11:30 ET on a Wednesday. With a report, `USO`'s
median move, up or down, was 55 bp, on 24% of the day's volume. With no report, it was 44 bp, on
19%. So crude trades and moves more in the hour after a report.

These are descriptions of the series, not tests.

**The dependency graph** has no edge from or to `WPSR-RELEASE`. The graph reads price and level
series, and this series has neither.

## 5. What drives it

The days are EIA's choice, so the series moves only for holidays and outages. The project reads it
for three mechanisms.

1. **The report as news.** Ye and Karali (2016) study crude futures within the day of each
   inventory announcement. #1517 asks for its review and gives what the abstract says. Prices respond at
   once, against the surprise in stocks, and the response to EIA's report is longer and larger. If
   the response is immediate, a rule that acts an hour later has little left to earn. Halova,
   Kurov and Kucher (2014), on noise in these announcements, is #1377.
2. **An announcement premium.** Investors may be paid to hold risk while a scheduled report is
   still unknown. [The review of Lucca and Moench (2015)](../literature/pre-fomc-drift.md) covers
   the drift of stocks before FOMC statements. That paper finds no such drift before other
   macroeconomic news. No unit has tested crude before the WPSR.
3. **Stocks and the risk premium.** Low stocks go with higher returns on futures, in [the review of
   Gorton, Hayashi and Rouwenhorst (2013)](../literature/commodity-futures-fundamentals.md). That
   work needs the numbers in the report. This series only says when they become known.

Each source has a review or an open literature issue, so this report opened no new one.

## 6. What the project knows

Five strategies read this series. Each was rejected. The results come from the records in
`backtests/`.

| Strategy | Rule | Span | Result | Verdict |
|---|---|---|---|---|
| `crude-eia-report-drift-hourly` | `CL` from 12:00 to 16:00 ET on a report day, with the sign of its move over the report | 2024–2026 | Sharpe −2.04, −13.1% a year against bills' +4.2% | **rejected** |
| `crude-eia-report-fade-hourly` | The same hours, against that sign | 2024–2026 | Sharpe −1.47, −8.7% a year against bills' +4.2% | **rejected** |
| `cad-follows-crude-eia-reaction` | `CADUSD` in the same hours, with the sign of `CL`'s move | 2024–2026 | Sharpe −0.44, +3.7% a year against bills' +4.2% | **rejected** |
| `energy-futures-midweek-hourly` | `CL`, `HO` and `NG` from Tuesday's close to Friday's close | 2024–2026 | Sharpe −0.30 against buy and hold's +0.13 | **rejected** |
| `crude-stocks-change-uso-session` | `USO` from 11:30 ET to the close, long after a draw, short after a build | 2011–2026 | Sharpe −1.80, −15.5% a year against bills' +1.7% | **rejected** |

What they found:

- **The afternoon is close to noise.** The drift rule and the fade rule hold the same hours on
  opposite sides, and both lost to bills. Before costs, the fade earned about +0.03 in logs over
  127 report days, and the drift lost about 0.11.
- **The entry is late.** On hourly bars that start on the hour, these rules enter at 12:00 ET, 90
  minutes after a 10:30 report. None has tested the first hour.
- **`USO` partly gave back its first move.** In `crude-stocks-change-uso-session`, `USO` moved with the
  change in stocks after 11:30 ET, by about 10 bp a report before costs. That is near the cost of
  a round trip, and it was found after the test.
- **`energy-futures-midweek-hourly` uses the report as a clock.** The grammar had no weekday operator,
  so the rule found Wednesday from this series.
- **Short samples.** Four of the five use Yahoo's hourly bars, which keep about 730 days.

One portfolio holds a member that reads this series. `fx-hourly-event-clock-invvol` holds
`cad-follows-crude-eia-reaction` with three other currency rules. It was rejected.

[The event catalogue](../analyses/event-catalogue.md) (#3729) also tested the report's day itself. Its
sample to 2023 has 646 reports. It took `USO`'s return after each one, whatever the report said. Then
it subtracted the mean of the same hours on nearby days with no report:

| Holding | Mean | 95% interval | Adjusted p |
|---|---:|---:|---:|
| First hour | −3.5 bp | −8.8 to +1.7 | 0.812 |
| To the close | −8.4 bp | −18.1 to +1.3 | 0.803 |
| One day | −4.7 bp | −25.1 to +15.7 | 0.988 |

None passed. On the Thursday reports, that study entered after the stored 12:00 ET, which may be
after the response (section 3).

No earlier draw chose this ticker for research. The five strategies came from `draw-1203131216`,
`draw-1212064227`, `draw-1215231122`, `draw-1216181827` and `draw-1218201413`.

## 7. This quarter

### The quarter's news

Twelve reports came out from 1 October to 23 December 2026. Ten came on a Wednesday and two on a
Thursday. Each stored time is during the session, so the same session took each report.

| Report | Stored time (ET) | `CL` that session | Less `SPY` |
|---|---|---:|---:|
| 2026-10-07 | Wed 10:30 | −1.30% | −1.06% |
| 2026-10-15 | Thu 12:00 | +3.03% | +2.74% |
| 2026-10-21 | Wed 10:30 | −4.56% | −5.08% |
| 2026-10-28 | Wed 10:30 | +2.88% | +2.54% |
| 2026-11-04 | Wed 10:30 | −8.29% | −9.95% |
| 2026-11-12 | Thu 12:00 | +2.55% | +2.91% |
| 2026-11-18 | Wed 10:30 | −3.20% | −2.89% |
| 2026-11-25 | Wed 10:30 | +1.99% | +2.28% |
| 2026-12-02 | Wed 10:30 | +0.67% | +0.70% |
| 2026-12-09 | Wed 10:30 | −0.34% | −0.39% |
| 2026-12-16 | Wed 10:30 | +2.97% | +1.87% |
| 2026-12-23 | Wed 10:30 | no bar yet | no bar yet |

The returns come from `scripts/ticker_news.py CL`. Each is the whole session's, so it holds all the
day's other news. [The report on crude stocks](WPSR-CRUDE.md) gives the change in stocks in each
report up to 16 December.

- **Moved reports.** The reports of 15 October and 12 November moved to Thursday.
- **FOMC days.** The reports of 28 October and 9 December came out on the day of an FOMC statement.

Sentiment: not applicable. `gdelt` has no series for this ticker or for `CL`.

### Ahead

The store keeps only days that have passed, and this unattended run did not read EIA's schedule. So
the days below follow the pattern of past reports. They are not dates from EIA.

- **Weekly reports.** Up to 31 March 2027 there are fourteen more weeks, and the usual day is
  Wednesday. The first is 30 December 2026.
- **Holiday weeks.** NYSE is closed on Monday 18 January and Monday 15 February 2027
  ([the report on crude stocks](WPSR-CRUDE.md), section 7). In 2026, the reports of those weeks came on
  a Thursday, 22 January and 19 February. So 21 January and 18 February 2027 are the likely days.
- **FOMC days.** The scheduled statements of 27 January and 17 March 2027 are both on a Wednesday, so
  each should share its day with a report.

## 8. Ideas

None of these is evidence of an edge. Each comes after a read of the whole history, so a test counts
as a trial in its family and splits at `data_through`.

- **Leave out the FOMC days.** About one report in seven shares its afternoon with an FOMC statement.
  Run the rule of `crude-eia-report-fade-hourly` only on report days with no scheduled statement.
  Source: the overlap in section 4 and that unit's write-up. It is a new trial in the
  `crude-eia-report-drift-hourly` family. Refuted if the mean return of the held hours before costs is
  not above zero, or if the rule fails the deflated Sharpe ratio. data_through: 2026-12-23.
- **Crude before the report.** Hold `USO` from the close of the day before to 10:30 ET on each
  Wednesday report day, else bills, from 2011. Use Wednesdays only, because the Thursday times are
  not safe (#4006). Source: the announcement premium, through
  [pre-fomc-drift.md](../literature/pre-fomc-drift.md), whose paper finds no such drift before other
  macro news. So the prior is against this idea. Refuted if `USO`'s mean return in that window is not
  above its mean in the same window on days with no report. Also refuted if the net return is not
  above bills'. data_through: 2026-12-23.
- **Trade the first hour's reversal only after a large move.** `crude-stocks-change-uso-session` found
  that `USO` gave back about 10 bp after 11:30 ET, near its cost. A larger first move may leave more
  to give back. On Wednesday report days, hold `USO` against its move from 10:30 to 11:30 ET. Do so only
  when that move is larger than the median of the past 52 reports. Source: that write-up. It is a new trial in
  that unit's family. Refuted if the net return per report after costs is not above zero, or if the
  rule fails the deflated Sharpe ratio. data_through: 2026-12-23.
- **Fix the holiday times first.** #4006 is a fix to the data, not a strategy. Once it is
  done, rerun the units of section 6 that read the series. Source: the volume check in section 3.
  Refuted, as a fix that matters, if no unit's verdict changes. data_through: 2026-12-23.
