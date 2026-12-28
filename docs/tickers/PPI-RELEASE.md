---
ticker: PPI-RELEASE
written: 2026-12-28T14:14:35Z
quarter: 2026Q4
data_through: 2026-12-15
driver: ""
summary: >-
  The days on which the US producer price index (PPI) came out, from FRED's release calendar: one
  bar at 08:30 ET on each day, known from the day before. It is a calendar, not a price, so
  nobody can trade it. Most Februaries from 2006 to 2024 hold a second day that only revised old
  data, and the PPI has mostly come out after the CPI since 2020. The strategies that hold
  Treasuries or trade event contracts around it were all rejected.
sources:
  - "Registry dataset macro-calendar, series release.46 (603 days, 1978-02-10 to 2026-12-15)"
  - "Registry dataset macro-calendar, series fomc.statement, release.9, release.10, release.50 and release.53, for the overlaps in section 4"
  - registry/tickers/PPI-RELEASE.yaml
  - registry/datasets/macro-calendar.yaml
  - open_familyoffice/data/macro/releases.py
  - https://github.com/8W9aG/open-familyoffice/issues/4462
  - docs/analyses/event-catalogue.md
  - "backtests/*.json and the write-ups in registry/ for the units in section 6"
  - "scripts/ticker_news.py TLT and SPY, run on 2026-12-29 for the sessions in section 7"
  - docs/tickers/CPI-RELEASE.md
  - docs/tickers/TLT.md
  - docs/tickers/DGS10.md
  - docs/literature/bls.md
  - docs/literature/fred-api-point-in-time.md
  - docs/literature/pre-fomc-drift.md
---

## 1. What it is

`PPI-RELEASE` is the series `release.46` of `macro-calendar`
(`registry/tickers/PPI-RELEASE.yaml`). FRED gives the Producer Price Index the release id 46, and
the Bureau of Labor Statistics (BLS) publishes it (`open_familyoffice/data/macro/releases.py`). The
series has one bar for each day on which FRED's calendar says that the release gained data. Each
bar has one field, `released`, which is always 1.

- **Time of day.** FRED gives the day only. The dataset puts each bar at 08:30 ET, the usual time
  of BLS releases. That time is an assumption, not a record.
- **When it is known.** FRED keeps no vintages of the schedule. So the dataset makes each day known
  from 00:00 ET of the day before, 32.5 hours ahead of the bar. A rule can act on the eve of a
  release, but never earlier.
- **What a day means.** It is any day on which the release gained data. So it can be a day that
  only revised old data (section 3).
- **Release calendar.** One report a month. Since 2010 the day of the month in our copy is from the
  8th to the 30th, with a median of the 14th. The repo has no copy of the BLS's own calendar.
- **Revisions.** A stored day does not change. The store keeps only days that have passed, because
  a scheduled day could still move.

This series says only when the index came out. The index itself is not a registered ticker. FRED
carries it, for example as `PPIFIS` for final demand from 2009
([the review of the BLS](../literature/bls.md)). This unattended run read no BLS page, so the report
does not describe how the index is measured.

The series is untradable. It has no venue, no trading costs and no tax treatment.

## 2. Who runs it

Not applicable. The publisher is the Bureau of Labor Statistics, and the calendar is read from FRED
(section 1).

## 3. The data

`macro-calendar` reads the series from FRED's `release/dates` endpoint, in
`open_familyoffice/data/macro/releases.py`.

**False releases:** in 16 Februaries from 2002 to 2024 the series has two days, two to five days
apart. #4462 compared the days since 2010 with the index's own vintages. It found 11 days that
brought no new month, and it names 16 February 2010 and 14 February 2024. Our copy has 11
February pairs since 2010, and each of those two days is the first of its pair. So the first day of
a pair is probably the revision, and the second the report. The store does not mark which is which.

Other faults and limits:

- **Two real reports in one month.** January 2026 has two days, the 14th and the 30th. #4462
  counts no false day outside the February pairs, so a rule must not drop this second day.
- **Late 2025.** The series has no day from 10 September to 25 November 2025, and the next day is 14
  January 2026. The gaps are 76 and 50 days. The first is the longest in the series. The CPI's
  calendar has a gap in the same months ([its report](CPI-RELEASE.md)). No source that this run read
  gives the cause.
- **Other long gaps.** 64 days from 14 January to 18 March 2004, with no day in February. 50 days
  from 12 December 1995 to 31 January 1996. 46 days from 13 September to 29 October 2013, the
  autumn of that year's shutdown (`registry/datasets/macro-calendar.yaml`).
- **Notice of a late report.** Each day is known from the day before, also after a gap. No record
  here shows that the BLS gave that notice.
- **Weekend days.** 15 February 1986 is a Saturday and 12 February 1989 a Sunday. A rule on trading
  sessions sees them only at the next session.
- **Starts in 1978.** The calendar has no earlier days.
- **No content and no surprise.** The series does not say what the report showed, or what
  economists had forecast.
- **No price.** `scripts/ticker_profile.py PPI-RELEASE` prints no numbers block: it reports "no
  usable bars". The profile reads a price or `value` field, and this series has `released` only. So
  this page has no chart and no table of statistics. The counts here come from the stored series.

**What our copy cannot show, and better sources:**

- **Days on which the index had a new month** (FRED's vintages, free with a key, high): #4462 plans
  this fix. `releases.first_days` already does it for other releases.
- **The consensus forecast before each release** (a data vendor, paid, high): the surprise.
  `kalshi-release-morning-follow` and `polymarket-btc-release-day-underdogs` list it under `wanted`.
- **The BLS's schedule as first published** (BLS, free, medium): the true notice of each day.

## 4. How it behaves

The series is a calendar. It has 603 days from 10 February 1978 to 15 December 2026.

- **Days a year.** Twelve in each year from 1979 to 2001. From 2002 to 2024, twelve or thirteen: the
  years with a February pair have thirteen. 2005 also has thirteen, from two days in May. 2025 has
  ten, and 2026 has thirteen.
- **Days of the week.** Fridays were 171 of the 263 days to 1999, but only 20 of the 88 since 2020.
  Since 2010 there were 65 Thursdays, 57 Wednesdays, 49 Fridays, 42 Tuesdays and one Monday. That
  Monday is the first day of a February pair.

**The order of the PPI and the CPI has turned round.** The table counts the months with exactly
one day of each release:

| Years | PPI first | CPI first | PPI on the eve of the CPI |
|---|---:|---:|---:|
| 1978–1999 | 261 | 0 | 48 |
| 2000–2009 | 95 | 15 | 47 |
| 2010–2019 | 99 | 13 | 65 |
| 2020–2026 | 15 | 60 | 11 |

So for most of the history the PPI was the month's first news on prices. Now it is mostly the
second. A rule fitted to the older years may rest on an order that no longer holds.

**Overlaps with other releases**, from the stored series of `macro-calendar`:

- **Retail sales.** 144 days are shared with `RETAIL-SALES-RELEASE`, 44 of them since 2010. Both come
  at 08:30 ET, so a price move on such a day can't be given to one of them.
- **FOMC.** 13 PPI days are the day of a scheduled FOMC statement, the latest on 18 March 2026. 13
  more are the day before one, the latest on 14 June 2022.
- **Payrolls.** 20 days are shared with `NFP-RELEASE`, the last on 10 October 2003.
- **CPI.** Four days are shared with `CPI-RELEASE`, each in February: 2005, 2006, 2007 and 2023.
- **GDP.** None.

These are descriptions of the series, not tests.

**The dependency graph** has no edge from or to `PPI-RELEASE`. The graph reads price and level
series, and this series has neither.

## 5. What drives it

The days are the BLS's choice. So the series moves only when the BLS changes its schedule, revises
old data, or cannot publish. The project reads it for two mechanisms.

1. **An announcement premium.** Investors may be paid to hold risk when scheduled news is due. The
   main source is Jones, Lamont and Lumsdaine (1998), and #1578 asks for its review. Its sample is
   February 1969 to December 1993. On payroll and PPI days it finds mean excess returns of 0.084%,
   0.098% and 0.132% for the 5-, 10- and 30-year Treasuries
   (`registry/strategies/tlt-announcement-day.md`). It warns that the effect depends on the sample
   period. Later sources are Savor and Wilson (2013), #1111, Ai and Bansal (2018), #1282, and
   Fisher, Martineau and Sheng (2022), #1283. [The review of Lucca and Moench
   (2015)](../literature/pre-fomc-drift.md) is evidence against a drift before the news: that paper
   finds none before other macroeconomic releases.
2. **Slow reaction to news.** A market that the release does not settle may take in the news too
   slowly. Ottaviani and Sørensen (2015), #1682, is the source that `kalshi-release-morning-follow`
   uses.

Each paper has an open literature issue, so this report opened no new one.

## 6. What the project knows

Five strategies read this series. Each was rejected. The results come from the records in
`backtests/`. Each also reads payrolls, so none tests the PPI alone.

| Strategy | Rule | Span | Result | Verdict |
|---|---|---|---|---|
| `ief-announcement-day` | `IEF` over each payroll and PPI day, else bills | 2002–2026 | Sharpe −1.53, −2.2% a year against bills' +1.8% | **rejected** |
| `tlt-announcement-day` | `TLT` over the same days | 2002–2026 | Sharpe −0.07, +1.3% a year against bills' +1.8% | **rejected** |
| `tlt-announcement-day-high-vol` | The same, only while `TLT`'s volatility is high | 2003–2026 | Sharpe +0.06, +2.0% a year against bills' +1.8% | **rejected** |
| `kalshi-release-morning-follow` | Follow a move of 5c or more in Kalshi's Fed and GDP markets after a CPI, payrolls, PPI or retail sales release | 2021–2026 | Sharpe +0.91, +6.7% a year against bills' +3.7% | **rejected** |
| `polymarket-btc-release-day-underdogs` | The underdog in Polymarket's daily Bitcoin market on days of five releases | 2025–2026 | Sharpe +0.43, +15.1% a year against bills' +4.0% | **rejected** |

What they found:

- **The bond premium was near zero.** On 597 release days, `IEF` earned 0.016% over bills before
  costs (t = 0.76) and `TLT` 0.019% (t = 0.48). `TLT` is the longer bond, and it did not earn a
  clearly larger premium. Both had almost nothing before 2013 and a small, noisy premium after it.
- **Cost.** `IEF`'s estimated round trip cost about 13 bp, far more than the premium.
- **Volatility helped a little.** With the gate open, `TLT` earned 0.063% a day over bills (t = 0.87),
  against 0.008% with it closed. That is still far from proof.
- **Kalshi came closest.** The one check that `kalshi-release-morning-follow` failed is the deflated
  Sharpe ratio, over 12 trials. Its gain came mostly from Fed markets.
- **The false February days were in these tests.** The write-ups of the three bond units say so.

One portfolio, `bonds-daily-four-founders-equal`, holds `ief-announcement-day` as a quarter of its book.
It was rejected.

[The event catalogue](../analyses/event-catalogue.md) (#3729) tested PPI days alone, on 2009 to
2023. It entered at the first hourly bar after the release and subtracted the mean of the same hours
on nearby days:

| On | Holding | Mean | 95% interval | Adjusted p |
|---|---|---:|---:|---:|
| `SPY` | First hour | +0.6 bp | −4.8 to +5.9 | 0.988 |
| `SPY` | To the close | −3.6 bp | −16.2 to +9.1 | 0.988 |
| `SPY` | One day | +7.7 bp | −12.1 to +27.4 | 0.959 |
| `TLT` | First hour | +0.7 bp | −4.7 to +6.1 | 0.988 |
| `TLT` | To the close | +1.1 bp | −8.6 to +10.8 | 0.988 |
| `TLT` | One day | +5.3 bp | −11.6 to +22.2 | 0.988 |

None passed. Its 191 events equal all the stored days of those years, so they include 11 February
pairs. The study took each event's plain return, whatever the report said.

No earlier draw chose this ticker for research. The five strategies came from `draw-1203043949`,
`draw-1203152249`, `draw-1214010757`, `draw-1227023530` and `draw-1213201758`.

## 7. This quarter

### The quarter's news

The quarter had three PPI days. Each is stored at 08:30 ET, before the open, so the same day's session
took the news. The returns come from `scripts/ticker_news.py`.

| Release day | `TLT` that session | `SPY` that session |
|---|---:|---:|
| 2026-10-15 | +1.37% | +0.28% |
| 2026-11-13 | −0.43% | −0.36% |
| 2026-12-15 | −0.01% | −1.27% |

Each return is the whole session's, so it holds all the day's other news.

- **15 October** was also the day of retail sales, at the same time.
- **Each PPI followed the CPI**, by one day in October, three in November and five in December. The
  CPI days were 14 October, 10 November and 10 December.
- **15 December** brought the PPI for November ([the report on `TLT`](TLT.md)).

This run read no release, so it gives no figure from them. Sentiment: not applicable. `gdelt` has no
series for this ticker, `TLT` or `SPY`.

### Ahead

The store keeps only days that have passed, and this run read no BLS calendar. So the PPI days below
are a pattern of past days, not dates from the BLS.

- **Monthly releases.** From March to December 2026 each release came from the 10th to the 18th of
  its month. So the next three should come near the middle of January, February and March 2027.
- **After the CPI.** The CPI is due on 13 January, 11 February and 10 March 2027
  ([the report on `DGS10`](DGS10.md)). In 2026 the PPI came after the CPI in 10 of the 11 months that
  had one day of each.
- **February.** 2025 and 2026 had no second day. A rule that counts releases in February 2027 should
  check whether there are two.
- **FOMC.** Scheduled statements are on 27 January and 17 March 2027. The March one falls near the
  expected PPI day, as in March 2026, when both came on the 18th.

## 8. Ideas

None of these is evidence of an edge. Each comes after a read of the whole history, so a test counts
as a trial in its family and splits at `data_through`. The bond and event tests of section 6 found no
premium, so the prior is against the second and third ideas.

- **Remove the revision days first.** #4462 is a fix to the data, not a strategy. Once it is done,
  rerun the five strategies of section 6. Source: the February pairs in section 3. Refuted, as a fix
  that matters, if no unit's verdict changes. data_through: 2026-12-15.
- **Hold bonds only when the PPI comes before the CPI.** The first price report of a month should
  settle more doubt than the second, so its premium should be larger. Hold `TLT` over a PPI day only
  when no CPI has come out since the last PPI, else bills. Source: Jones, Lamont and Lumsdaine
  (1998), #1578, and the order in section 4. It is a new trial in the `ief-announcement-day` family.
  Refuted if `TLT`'s mean excess return on those days is not above its mean on the other PPI days.
  Also refuted if the deflated Sharpe ratio fails. Few such days are left since 2020, so the test rests on older
  years. data_through: 2026-12-15.
- **Leave out the release days.** The same paper finds that bonds are more volatile on release days,
  and the project found almost no premium for it. So hold `TLT` on every day except payroll and PPI
  days, and bills on those. Source: #1578 and the write-up of `tlt-announcement-day`. It is a new
  trial in the `ief-announcement-day` family. Refuted if the net Sharpe ratio is not above that of
  `TLT` bought and held. The small premium after 2012 speaks against it. data_through: 2026-12-15.
