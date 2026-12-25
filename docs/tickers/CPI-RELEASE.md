---
ticker: CPI-RELEASE
written: 2026-12-13T01:41:28Z
quarter: 2026Q4
data_through: 2026-12-10
driver: ""
summary: >-
  The days on which the US consumer price index came out, from FRED's release calendar: one
  bar at 08:30 ET on each day, known from the day before. It is a calendar, not a price, so
  nobody can trade it. A rule uses it to act before or after a CPI release. Our copy has
  every month from 1949 except November 2025, and it also holds each February's revision of
  the seasonal factors as a second day. The strategies that time metals, Treasuries and
  Kalshi markets around it were all rejected.
sources:
  - "Registry dataset macro-calendar, series release.10 (952 days, 1949-03-24 to 2026-12-10)"
  - "Registry dataset macro-calendar, series fomc.statement, release.50 and release.46, for the overlaps in section 4"
  - registry/tickers/CPI-RELEASE.yaml
  - registry/datasets/macro-calendar.yaml
  - open_familyoffice/data/macro/releases.py
  - "backtests/*.json for the units in section 6"
  - "scripts/ticker_news.py TLT, run on 2026-12-13 for the sessions in section 7"
  - docs/tickers/CPIAUCSL.md
  - docs/literature/fred-api-point-in-time.md
  - docs/literature/bls.md
  - docs/literature/pre-fomc-drift.md
  - docs/literature/kalshi-contract-efficiency.md
---

## 1. What it is

`CPI-RELEASE` is the series `release.10` of `macro-calendar`
(`registry/tickers/CPI-RELEASE.yaml`). FRED gives the Consumer Price Index the release id 10,
and the Bureau of Labor Statistics (BLS) publishes it (`open_familyoffice/data/macro/releases.py`). The
series is not a price. It has one bar for each day on which FRED's release calendar says the
release gained data. Each bar has one field, `released`, which is always 1.

- **Time of day.** FRED gives the day only. The dataset puts each bar at 08:30 ET, the usual
  time of BLS releases. That time is an assumption, not a record
  (`registry/datasets/macro-calendar.yaml`). In our copy all 952 bars are at 08:30 ET.
- **When it is known.** FRED keeps no vintages of the schedule, and it lists a rescheduled
  release only on the day it came out. So the dataset makes each day known from 00:00 ET of
  the day before, the least notice that any announcement of a date gives
  (`open_familyoffice/data/macro/releases.py`). In our copy the lead from the known time to the bar is
  31.5 to 33.5 hours, by daylight saving time. A rule can therefore act on the day before a
  release, but never earlier.
- **What a day means.** FRED's docs say that "release dates are published by data sources and
  do not necessarily represent when data will be available"
  (`../literature/fred-api-point-in-time.md`). A day is also any day on which the release
  gained data, not only the day of a new month's index. The dataset names CPI's seasonal
  factors each February as such a day (`registry/datasets/macro-calendar.yaml`).
- **Release calendar.** One release a month. Since 2010, the day of the month in our copy is
  from the 10th to the 30th, with a median of the 14th. The BLS sets the days. The repo has
  no copy of the BLS's own calendar (`../literature/bls.md`).
- **Revisions.** A day does not change after it has passed. The store keeps only days that
  have passed, because a scheduled day could still move.

The index itself is `CPIAUCSL` (`CPIAUCSL.md`). This series says only when it came out.

## 2. Who runs it

Not applicable. The publisher is the Bureau of Labor Statistics, and the calendar is read
from FRED, the database of the Federal Reserve Bank of St. Louis (section 1).

## 3. The data

`macro-calendar` reads the series from FRED's `release/dates` endpoint, in
`open_familyoffice/data/macro/releases.py`. Its earliest days come from FRED's archive
(`registry/datasets/macro-calendar.yaml`).

Faults and limits:

- **A second day each February.** From 2005 to 2024, every February except 2016 and 2018
  has two days. Before 2005, only February 1996 and September 2000 have two days since
  1964. In 2023 the extra day, 10 February, came before
  the regular release of 14 February. In 2024 the extra day was 9 February and the release 13
  February. So a rule that treats each bar as a new month's CPI reads a false release in most
  Februaries. 2025 and 2026 have one February day each. The store does not mark which day is
  which.
- **A missing month.** The series has no day in November 2025. The September 2025 release
  came on 24 October 2025, 43 days after the release before it. The next day is 18
  December 2025, 55 days later, the longest gap in the series. `CPIAUCSL.md` reports that the
  index has no value for October 2025. This report has no source that says why.
- **2013.** The gap from 17 September to 30 October 2013 is 43 days. The dataset's
  description says that FRED lists a release delayed by that year's shutdown only on the day
  it came out (`registry/datasets/macro-calendar.yaml`). So a rule could not see the October
  2013 day until the day before it, as for every other day.
- **Other gaps.** No day in February 1951, February 1964 or January 1996. March 1951 and
  March 1964 have two days each, and February 1996 has two. These are the calendar as FRED
  gives it. This report has no source that says why.
- **Weekend days.** Ten days fall on a Saturday or a Sunday: nine from 1950 to 1970, and 13
  December 1992. A rule on trading sessions sees such a day only at the next session.
- **No price.** `scripts/ticker_profile.py CPI-RELEASE` prints no numbers block, because the
  profile reads a price or `value` field, and this series has `released` only. So this page
  has no chart and no table of statistics. The counts in this report come from the stored
  series.
- **No content.** The series says when CPI came out, not what it said. It has no surprise:
  the index less the forecast before it.

**What our copy cannot show, and better sources:**

- **The consensus forecast before each release** (paid, from a data vendor, high): the
  surprise, which is what moves prices on the day. `kalshi-cpi-nowcast-gap` already lists
  the median forecast under `wanted`.
- **A nowcast of each release** (Cleveland Fed inflation nowcasting, free, medium): issues #1991
  and #2296 review the method. It would give a free proxy of the expected value.
- **The BLS's own schedule, as first published** (BLS, free, medium): it would mark the
  February revision days apart from the releases. It would also give each day's
  announcement date in place of the day before.

## 4. How it behaves

The series is a calendar. It has 952 days from 24 March 1949 to 10 December 2026.

- **1949 to 1999:** twelve days a year, with the gaps of section 3. 1949 has ten, from March.
- **2000 to 2024:** thirteen days in most years, because of the February revision day.
- **2025:** eleven days, with no day in November.
- **2026:** twelve days, from 13 January to 10 December.

Since 2010, 68 days were a Wednesday, 52 a Tuesday, 49 a Thursday, 44 a Friday and 3 a
Monday. Every day is at 08:30 ET, before the stock market opens, so the session of the
same day takes the release.

**Overlaps with other releases**, from the stored series of `macro-calendar`:

- **FOMC.** 53 CPI days fall on the day of a scheduled FOMC statement. The latest are 10
  June 2020 and 12 June 2024. Since 2000, 27 CPI days fall on the day of a scheduled
  statement or the day before it, as on 12 and 13 December 2023. A rule that reads both
  calendars must decide which event a window belongs to.
- **Payrolls.** No CPI day falls on the day of the Employment Situation (`release.50`).
- **PPI.** Four CPI days fall on the day of the Producer Price Index (`release.46`). Each is
  a February day, in 2005, 2006, 2007 and 2023.

These are descriptions of the series, not tests.

The dependency graph has no edge from or to `CPI-RELEASE`: the graph reads price and level
series, and this series has neither.

## 5. What drives it

The days are the BLS's choice, and FRED records them (section 1). So the series moves only
when the BLS changes its schedule, revises its seasonal factors, or cannot publish.

The project reads the series for two mechanisms.

1. **An announcement premium.** Investors are paid to hold risk when macro uncertainty
   resolves on a scheduled day. So risky assets earn more on, or before, release days than on
   other days. Savor and Wilson (2013) is the source, and #1111 asks for its review.
   Fisher, Martineau and Sheng (2022) is #1283, and Ai and Bansal (2018) is #1282. Jones,
   Lamont and Lumsdaine (1998), on bond volatility on release days, is #1578. Elder, Miao and
   Ramchander (2012), on metal futures at 08:30 ET, is #1112.
   `../literature/pre-fomc-drift.md` reviews Lucca and Moench (2015). They find the stock
   market's drift before scheduled FOMC statements. They say that it "isn't found before
   other macroeconomic news, or in Treasuries and money-market futures". That is evidence
   against a drift before CPI.
2. **News, not noise.** A price move on a release day carries information. A move on a day
   with no release is more likely order pressure. `kalshi-quiet-day-vwap-reversal` reads the
   series for this reason, and `../literature/kalshi-contract-efficiency.md` reviews how
   Kalshi's prices take in news.

`docs/literature/` has no review of the five announcement papers above yet. Each has an
open literature issue, so this report opened no new issue.

## 6. What the project knows

Five strategies read this series. Each was rejected. The results come from the records in
`backtests/`.

| Strategy | Rule | Span | Result | Verdict |
| --- | --- | --- | --- | --- |
| `metals-macro-announcement` | Gold, silver and copper futures from 12 hours before to 12 hours after each CPI or payrolls release, else bills | 2024–2026, hourly | Sharpe −0.91, −3.3% a year against bills' +4.2% | **rejected** |
| `metals-pre-announcement` | The same, but out 1 hour after the release | 2024–2026, hourly | Sharpe −0.58, +0.4% a year against bills' +4.2% | **rejected** |
| `metals-pre-window-gold` | Gold futures before each FOMC, CPI and payrolls release | 2024–2026, hourly | Sharpe −0.85, −1.2% a year against bills' +4.2% | **rejected** |
| `fomc-pre-window-tlt-macro` | `TLT` in the 24 hours before each FOMC, CPI and payrolls release, out before it | 2024–2026, hourly | Sharpe +0.49, +5.9% a year against bills' +4.4% | **rejected** |
| `kalshi-quiet-day-vwap-reversal` | Fade a 10c daily move in Kalshi's Fed, CPI and payrolls markets, only on days with no release | 2021–2026, daily | Sharpe +0.75, +8.9% a year against bills' +3.7% | **rejected** |

What they found:

- **Metals.** In `metals-macro-announcement`, the 28 CPI windows earned +4.63 bps each before
  costs, with a t-statistic of +0.19. The metals earned their gains outside the windows.
  `metals-pre-announcement` and `metals-pre-window-gold` are later trials of the same family.
- **Treasuries.** `fomc-pre-window-tlt-macro` found 35 CPI windows with +4.29 bps each before
  costs, smaller per hour than before FOMC statements. The family's t-statistic was +1.17,
  short of StepM's bar, on 2.9 years of hourly bars.
- **Kalshi.** `kalshi-quiet-day-vwap-reversal` uses the series only to skip release days. An
  earlier trial of its family found that a broad CPI move on a release day held more often
  than it reversed.
- **Short samples.** Four of the five use Yahoo's hourly bars, which keep about 730 days. So
  none has tested the CPI days over their 76 years.

No portfolio reads this series. No earlier draw chose it for research. `draw-1202040057`
led to `metals-macro-announcement`.

## 7. This quarter

### The quarter's news

The quarter had three CPI days, all at 08:30 ET, before the open, so the same session took
each one. The returns come from `scripts/ticker_news.py TLT`.

| Release day | `TLT` that session | Less `SPY` |
|---|---:|---:|
| 2026-10-14 | +0.66% | +1.74% |
| 2026-11-10 | −1.32% | −0.95% |
| 2026-12-10 | +0.59% | +3.52% |

Each return is the whole session's, so it holds all the day's other news. 10 December 2026
was also the day after the FOMC statement of 9 December, and the day of a 30-year bond
auction (`AUCTION-BOND-30Y.md`). The values that each release brought are in `CPIAUCSL.md`.

Sentiment: not applicable. `gdelt` has no series for this ticker or for `TLT`.

### Ahead

The store keeps only days that have passed, and this run read no BLS calendar. So the
dates below are a pattern of the store's past days, not dates that the BLS set.

- **Monthly releases.** In 2026 each release came from the 10th to the 14th of its month. So
  the next three should come in mid-January, mid-February and mid-March 2027.
- **February.** From 2005 to 2024 most Februaries had a second day for the seasonal factors.
  2025 and 2026 had none. A rule that counts release days in February 2027 should check the
  day count.
- **FOMC.** The stored schedule gives scheduled statements on 27 January and 17 March 2027.
  The January statement is about two weeks after the expected CPI day, and the March one
  about a week after it.

## 8. Ideas

None of these is evidence of an edge. Each comes after a read of the whole history, so a
test counts as a trial in its family and splits at `data_through`. The project has already
timed metals and Treasuries around CPI days over two years of hourly bars, and each was
rejected.

- **Drop the February revision day.** A rule that reads `release.10` as "a new month's CPI"
  reads a false release in most Februaries from 2005 to 2024. A grammar condition or a
  dataset field that marks the first day of each month as the release would fix it. Test it
  as a harness fix with its own tests. Then rerun `fomc-pre-window-tlt-macro` with it.
  Refuted as a fix if no window's decision changes. data_through: 2026-12-10.
- **The CPI day on daily bars over 2002 to 2026.** `fomc-pre-window-tlt-macro` names the
  short hourly span as its limit. Hold `TLT` on the session of each CPI day (the release is
  before the open), else bills, from 2002. Source: Savor and Wilson (2013), #1111, and Jones,
  Lamont and Lumsdaine (1998), #1578. This is a new trial in the `fomc-window-tlt` family.
  Refuted if the net excess return over bills is not above zero, or if the deflated Sharpe
  ratio fails. Also refuted if `TLT`'s mean return on CPI sessions is not above its mean on
  other sessions.
  data_through: 2026-12-10.
- **Stocks on the CPI day, not before it.** Lucca and Moench (2015) find no drift before
  other macro news (`../literature/pre-fomc-drift.md`). Savor and Wilson (2013) find the
  premium on the day itself. Hold `SPY` on CPI sessions, else bills, from 2002. Source: #1111.
  Refuted if `SPY`'s mean return on CPI sessions is not above its mean on other sessions.
  Also refuted if the net Sharpe ratio is not above `SPY`'s. data_through: 2026-12-10.
