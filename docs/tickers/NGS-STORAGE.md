---
ticker: NGS-STORAGE
written: 2026-12-13T08:10:18Z
quarter: 2026Q4
data_through: 2026-12-10
driver: ""
summary: >-
  The EIA's weekly count of working gas in underground storage in the US Lower 48, in billion
  cubic feet, at the time of each Thursday report. Nobody can trade it. A rule reads it to
  judge whether gas is scarce or plentiful against earlier years. Our copy has every week
  from January 2010. This report read EIA's latest values. The one strategy that
  reads it held natural gas futures by the storage deficit and was rejected on a short,
  faulty sample of hourly bars.
sources:
  - "Registry dataset macro-calendar, series ngs.storage (884 reports, 2010-01-07 to 2026-12-10)"
  - registry/tickers/NGS-STORAGE.yaml
  - registry/tickers/NGS-RELEASE.yaml
  - registry/datasets/macro-calendar.yaml
  - open_familyoffice/data/macro/eia.py
  - "backtests/natgas-storage-deficit-hourly.json"
  - registry/strategies/natgas-storage-deficit-hourly.md
  - "scripts/ticker_news.py NG, run on 2026-12-13 for the sessions in section 7"
  - docs/literature/commodity-futures-facts.md
  - docs/literature/noaa.md
  - docs/literature/carry.md
---

## 1. What it is

`NGS-STORAGE` is the level of working gas in underground storage in the US Lower 48 states,
in billion cubic feet (Bcf). The US Energy Information Administration (EIA) publishes it in
its Weekly Natural Gas Storage Report. Our copy reads EIA's series `NW2_EPG0_SWO_R48_BCF`
from its weekly history table (`open_familyoffice/data/macro/eia.py`).

Each bar is one report. It has two values (`registry/datasets/macro-calendar.yaml`):

- `stocks`: the level at the end of the report's week, which ends on a Friday.
- `change`: the change from the week before. In our copy `change` always equals the
  difference of two consecutive `stocks`.

The release calendar (`open_familyoffice/data/macro/eia.py`):

- A week's report usually comes out on the Thursday after the week ends, at 10:30 ET.
- In a holiday week, EIA's schedule gives an alternate day and time. In our copy, 856
  reports are at 10:30 ET and 28 are at 12:00 ET. 833 are on a Thursday, 27 on a
  Wednesday, 23 on a Friday and 1 on a Monday.
- EIA's schedule page shows only the current and the next year. The alternates of earlier
  years come from archive.org's copies of that page, from April 2010.

The dataset describes no seasonal adjustment, and the series shows the full yearly cycle of
injection and withdrawal (section 4). EIA sometimes revises or reclassifies a week, and lists
those changes in its revisions file. Our copy holds the first value and the later one (section 3).

The series is untradable. It has no venue, no trading costs and no tax treatment. A rule
uses it to time a position in a tradable ticker, such as `NG`, the NYMEX Henry Hub natural gas
future. The report's release times alone are the separate ticker `NGS-RELEASE`.

## 2. Who runs it

Not applicable. The publisher is the US Energy Information Administration (section 1).

## 3. The data

`macro-calendar` builds the series in `open_familyoffice/data/macro/eia.py` (#1397).

Faults and limits:

- **First values and revisions.** When this report was written, our copy held EIA's latest
  values only. Since 27 December 2026 it holds each week as its report printed it, and each
  revision from the report that it came out with (#1502). The totals of five regions count from
  16 November 2015 at 15:00 ET, when EIA first gave them (#4478). The figures below are of the
  latest values.
- **When it is known.** Each bar is known only at its release time: in all 884 bars the
  `known` time equals the bar's time. So a rule can't act on a number before the report.
- **Derived days.** EIA keeps no archive of the gas report's release days. So each day is
  derived from the week's end and the holiday schedule. The schedule never showed one move.
  A snowstorm put the report of February 2010 on Friday the 12th, and our copy had it a day
  early until 27 December 2026 (#4478). Archived copies of more than 300 reports since March
  2010 agree with the derived days. A move in a week with no copy would not be known.
- **No surprise.** The analysts' consensus before each report is not free. So the series has
  no surprise against expectations, which is the usual measure of the report's news (#1377).
- **Gaps.** None. The 884 reports run from 7 January 2010 to 10 December 2026, about one each
  week. 821 of the steps between reports are 7 days. The others are holiday moves, such as
  the 11 days from 18 to 29 December 2025 and the 2 days to 31 December 2025. The first
  report, on 7 January 2010, has no `change`.
- **Starts in 2010.** EIA's history table goes back further. Our copy starts with the first
  report whose day the dataset can derive.
- **No price.** `scripts/ticker_profile.py NGS-STORAGE` prints no numbers block. The
  profile reads a price or `value` field, and this series has `stocks` and `change` only. So
  this page has no chart and no table of statistics. The counts in this report come from the
  stored series.
- **What it can't show.** Storage by region, the consensus forecast, and the weather that
  drives demand. `docs/literature/noaa.md` describes free weather data, such as the Climate
  Prediction Center's degree days and forecasts. No such dataset is registered.

## 4. How it behaves

The series is a yearly cycle. Storage falls in winter, when gas is withdrawn for heating, and
rises from spring to autumn, when gas is injected.

- **The yearly low** came in March or early April in every year from 2010 to 2026.
- **The yearly high** came in November in every year from 2010 to 2026.
- **The lowest level** was 824 Bcf, reported on 3 April 2014, after the winter of 2013 to
  2014. The next lowest yearly lows were 1,107 Bcf in March 2019 and 1,281 Bcf in April 2018.
- **The highest level** was 4,047 Bcf, reported on 17 November 2016. The level passed 4,000
  Bcf in only four reports, one in November 2015 and three in November 2016.
- **The weekly change** has a mean of +0.8 Bcf and a standard deviation of 98 Bcf. The
  largest withdrawal was −359 Bcf, reported on 11 January 2018. The largest injection was
  +132 Bcf, reported on 4 June 2015.

**Against earlier years.** `natgas-storage-deficit-hourly` compares each report with the mean
of the reports 52, 104, 156, 208 and 260 weeks before it, near the EIA's own five-year
comparison. On that measure:

- The largest deficit was −693 Bcf, on 7 December 2018.
- The largest surplus was +868 Bcf, on 7 April 2016.
- On 10 December 2026, storage of 3,811 Bcf was 216 Bcf above that mean, the largest
  surplus of the quarter.

These are descriptions of the series, not tests.

**The dependency graph** has no edge from or to `NGS-STORAGE`. The graph's members
(`registry/graphs/all.json`) don't include the `macro-calendar` storage series, so it has
never been tested for an edge to `NG` or any other ticker.

## 5. What drives it

Storage is the gap between supply and demand, summed over time. Demand for heating rises with
cold weather, so a cold winter draws storage down and a mild one leaves a surplus.
`docs/literature/noaa.md` treats temperature as the cause of gas demand, not the other way
round, and calls weather to natural gas "an edge whose direction is known".

The literature that the project has read on storage and prices:

- **The theory of storage.** When stocks are low, the futures curve slopes down and a long
  position earns more. Gorton, Hayashi and Rouwenhorst (2012), *The Fundamentals of
  Commodity Futures Returns*, find this across 31 commodities to January 2011
  (`registry/strategies/natgas-storage-deficit-hourly.md`). Literature issue #1486 is open.
  Its forerunner, Gorton and Rouwenhorst (2006), is reviewed in
  [commodity-futures-facts.md](../literature/commodity-futures-facts.md).
- **Seasonality is priced.** [carry.md](../literature/carry.md) and
  [noaa.md](../literature/noaa.md) say that a seasonal commodity curve already prices the
  expected season. So a storage signal must beat the curve, not only predict winter.
- **The report as news.** Halova, Kurov and Kucher (2014), on the surprise in EIA's inventory
  reports, is literature issue #1377.
- **Weather, storage and prices.** Mu (2007), *Weather, storage, and natural gas price
  dynamics*, is in *Energy Economics*. It finds that weather shocks move both the mean and
  the volatility of gas futures returns. [noaa.md](../literature/noaa.md) summarises this
  from its abstract. Literature issue #2926 asks for its review.

`docs/literature/` has no full review of a paper on natural gas storage yet.

## 6. What the project knows

One strategy reads this series:

- `natgas-storage-deficit-hourly`: `NG` long while storage is below the mean of the same week
  in the five years before, and short while it is above it. It changes side in the hour after
  each report. Rejected. From July 2024 to December 2026 its Sharpe ratio was −1.18. Its
  return was −67.7% a year, against bills' +4.2% a year, with a drawdown of 94%
  (`backtests/natgas-storage-deficit-hourly.json`). The write-up shows that the loss came
  mostly from Yahoo's unadjusted rolls and corrupt bars in `NG`'s hourly series. Storage was
  also in surplus for most of the span, so the rule was short while `NG` rose. With
  about 100 reports and 10 changes of side, the test says little about the thesis.

No portfolio reads it, and no unit reads `NGS-RELEASE`. The strategy came from
draw-1211053440, an explore draw on futures at the hourly horizon. Its note warned that
Yahoo's 730 days of hourly bars are too few to judge (#1360). No earlier draw chose this
ticker for research.

## 7. This quarter

### The quarter's news

Eleven reports came out in the quarter up to 10 December 2026. Each is the news. Storage
rose by 61 to 85 Bcf a week in October and early November. It reached the year's high of
3,882 Bcf in the report of 19 November. It then fell by 23 or 24 Bcf a week in the last three reports.

| Report | Time (ET) | Stocks (Bcf) | Change (Bcf) | `NG` that session | Less `SPY` |
|---|---|---:|---:|---:|---:|
| 2026-10-01 | Thu 10:30 | 3,415 | +64 | −1.95% | −2.13% |
| 2026-10-08 | Thu 10:30 | 3,500 | +85 | −1.09% | −0.67% |
| 2026-10-15 | Thu 10:30 | 3,567 | +67 | +1.19% | +0.90% |
| 2026-10-22 | Thu 10:30 | 3,644 | +77 | +0.22% | +1.40% |
| 2026-10-29 | Thu 10:30 | 3,724 | +80 | +4.79% | +5.17% |
| 2026-11-05 | Thu 10:30 | 3,801 | +77 | −0.41% | +4.00% |
| 2026-11-13 | Fri 10:30 | 3,862 | +61 | −3.29% | −2.93% |
| 2026-11-19 | Thu 10:30 | 3,882 | +20 | −3.08% | −1.12% |
| 2026-11-25 | Wed 12:00 | 3,858 | −24 | −1.63% | −1.34% |
| 2026-12-03 | Thu 10:30 | 3,834 | −24 | +3.01% | +2.97% |
| 2026-12-10 | Thu 10:30 | 3,811 | −23 | +8.94% | +11.87% |

The levels and times come from the stored series. They are EIA's latest values on the day of
this report, so a week revised by then shows its revision here. Each report came out during the session, so the same
session took it. The returns come from `scripts/ticker_news.py NG`. Each is the whole
session's return of `NG`'s continuous front month, so it holds all the day's other news too.
Our copy has no consensus forecast, so this report can't say which reports surprised the
market.

Two reports moved off Thursday, as the holiday schedule gave them
(`open_familyoffice/data/macro/eia.py`). One came out on Friday 13 November. The other came out on
Wednesday 25 November at 12:00 ET.

Section 4 compares storage with the mean of the same week in the five years before. On that
measure, storage was 27 Bcf above it on 1 October. It was 1 to 2 Bcf below it from 15 to 29
October. The surplus then
grew in each report, to 216 Bcf on 10 December.

Sentiment: not applicable. `gdelt` has no series for this ticker or for `NG`.

### Ahead

Reports usually come out each Thursday at 10:30 ET. Up to the end of March 2027, that gives
about fifteen reports, through the winter's withdrawals. In each year since 2010 the series
reached its yearly low in March or early April.

The reports at the end of each of the last two years moved off Thursday
(`open_familyoffice/data/macro/eia.py`). In 2025 they came out on Wednesday 24 December, Monday 29
December and Wednesday 31 December. In 2026, 24 and 31 December are both Thursdays before a
holiday. Their alternates are on EIA's schedule page, which this unattended run did not read.
The dataset reads that page at each pull, so the stored times will follow it.

## 8. Ideas

- **Storage on daily bars of each contract.** Retest `natgas-storage-deficit-hourly`'s rule
  on daily bars of single `NG` contracts with a stated roll, from 2010, in place of Yahoo's
  730 days of hourly continuous bars. Source: Gorton, Hayashi and Rouwenhorst (2012), #1486,
  sample end 31 January 2011. Refuted if the rule's net Sharpe ratio after 31 January 2011 is
  not above 0, or if it fails the deflated Sharpe ratio. It counts as a trial in the
  `natgas-storage-deficit-hourly` family. data_through: 2026-12-10.
- **Trade the change, not the level.** Compare each report's `change` with the mean change of
  the same week in the five years before. Hold `NG` long for the week after a withdrawal
  larger than that mean, or an injection smaller than it, and short after the reverse. This
  is a seasonal stand-in for the surprise that the consensus would give. Source: Mu
  (2007), #2926, and Halova, Kurov and Kucher (2014), #1377, both to be reviewed first. Refuted if
  `NG`'s mean return in the weeks after a tight report is not above its mean after a loose
  one, after costs. data_through: 2026-12-10.
- **Volatility on report days.** Storage news may move gas volatility more than its mean. Hold
  `NG` at a smaller size from the eve of each report (`NGS-RELEASE`) to its close, and at full
  size otherwise. Source: Mu (2007), #2926. This is an idea about risk, not return. Refuted if
  `NG`'s absolute return on report sessions is not above its absolute return on other
  sessions after 2010. Also refuted if the scaled rule's volatility and largest loss are not
  lower, at the same mean exposure. data_through: 2026-12-10.
- **Test the series in the graph.** Add `macro-calendar` `ngs.storage` to the dependency
  graph's members, as its `stocks` level and its `change`, so the next build tests it against
  `NG` and other tickers. This is a fix to coverage, not a strategy. Refuted, as an idea,
  if no edge from it passes the graph's tests. data_through: 2026-12-10.
