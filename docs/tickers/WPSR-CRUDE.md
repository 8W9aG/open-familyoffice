---
ticker: WPSR-CRUDE
written: 2026-12-18T22:46:56Z
quarter: 2026Q4
data_through: 2026-12-16
driver: ""
summary: >-
  The EIA's weekly count of US commercial crude oil stocks, excluding the Strategic Petroleum
  Reserve, in thousand barrels, at the time of each Weekly Petroleum Status Report. Nobody can
  trade it. A rule reads it to judge whether crude is scarce or plentiful. Our copy has every
  report from August 2011, with no consensus forecast, so it shows the
  change but not the surprise. Every strategy that has read it, by its weekly change, its level
  against a year before, or its level against five years, has been rejected.
sources:
  - "Registry dataset macro-calendar, series wpsr.crude (801 reports, 2011-08-03 to 2026-12-16)"
  - registry/tickers/WPSR-CRUDE.yaml
  - registry/tickers/WPSR-RELEASE.yaml
  - registry/datasets/macro-calendar.yaml
  - open_familyoffice/data/macro/eia.py
  - docs/tickers/CL.md
  - docs/tickers/NGS-STORAGE.md
  - backtests/crude-draw-uso-weekly.json
  - backtests/crude-stocks-yoy-uso-weekly.json
  - backtests/crude-stocks-momentum-uso-weekly.json
  - backtests/crude-stocks-low-cl-weekly.json
  - backtests/crude-stocks-change-uso-session.json
  - "scripts/ticker_news.py CL, run on 2026-12-18 for the sessions in section 7"
  - "exchange_calendars XNYS calendar (market.holiday), read on 2026-12-18 for the holidays in section 7"
  - docs/literature/commodity-futures-facts.md
  - docs/literature/carry.md
---

## 1. What it is

`WPSR-CRUDE` is the level of US commercial crude oil stocks, excluding the Strategic
Petroleum Reserve (SPR), in thousand barrels. The US Energy Information Administration (EIA)
publishes it in its Weekly Petroleum Status Report (WPSR). Our copy reads it from the EIA's
weekly history table (`open_familyoffice/data/macro/eia.py`).

Each bar is one report. It has two values (`registry/datasets/macro-calendar.yaml`):

- `stocks`: the level at the end of the report's week.
- `change`: the change from the week before. In our copy `change` equals the difference of
  two consecutive `stocks` in every report but two (section 3).

The release calendar (`open_familyoffice/data/macro/eia.py`, `registry/datasets/macro-calendar.yaml`):

- A report usually comes out on Wednesday at 10:30 ET. In our copy, 682 of the 801 reports
  are on a Wednesday at 10:30 ET.
- In a holiday week, the report usually moves to Thursday at 12:00 ET, the time that EIA's
  schedule gives. 107 reports are on a Thursday at 12:00 ET.
- A report on any other day has an assumed time of 17:00 ET, because EIA's archive gives the
  day only. 12 reports have that time: 10 on a Friday and 2 on a Monday. Most are in the weeks
  of Christmas and New Year.
- The days come from EIA's archive of the report, which starts on 3 August 2011. It records
  each release with its holiday moves and outages.

The dataset describes no seasonal adjustment, and the series shows a yearly cycle (section 4).
Our copy holds the values as first published, and EIA's restatement of 2016 (section 3).

The series is untradable. It has no venue, no trading costs and no tax treatment. A rule
uses it to time a position in a tradable ticker. Examples are `CL`, the NYMEX WTI crude
future, and `USO`, a fund that holds front-month WTI futures. The report's release times alone are the
separate ticker `WPSR-RELEASE`. The same report also gives `WPSR-GASOLINE`,
`WPSR-DISTILLATE` and `WPSR-CUSHING` (stocks at Cushing, Oklahoma).

## 2. Who runs it

Not applicable. The publisher is the US Energy Information Administration (section 1).

## 3. The data

`macro-calendar` builds the series in `open_familyoffice/data/macro/eia.py` (#1397).

Faults and limits:

- **First values and the restatement of 2016.** Until October 2016 the report counted the oil
  on producers' leases, 22 to 34 million barrels from 2011 on. EIA then took it out of the
  whole history. When this report was written, our copy held the restated values only. Since
  27 December 2026 it holds each week as its report printed it, and the restated value from
  the report of 13 October 2016 (#1502). The figures below are of the restated values.
- **When it is known.** Each bar is known only at its release time: in all 801 bars the
  `known` time equals the bar's time. So a rule can't act on a number before the report.
- **Assumed times.** The 12 reports at 17:00 ET have an assumed time. If such a report came
  out earlier in the day, a rule that reads it acts later than it could have, never earlier.
- **Two weeks at one time.** On 15 November 2023 two weeks came out together, and the bar
  holds the later week (`registry/datasets/macro-calendar.yaml`). Its `change` is 3,592, the
  later week's own change. But the stocks rose 17,461 from the bar before. The archive has no
  release in the 14 days before 29 June 2022. That bar's `change` is −2,762, but the stocks
  fell 3,148 from the bar before. A rule that reads `change` sees only the last week of each.
- **Gaps.** 579 of the 800 steps between reports are 7 days, and 204 are 6 or 8 days, from
  holiday moves. The longer steps are in the weeks of Christmas, at 9 to 12 days, in 2012, 2013,
  2018, 2019, 2024 and 2025. The others are 9 to 21 October 2013, 13 to 22 January 2021,
  15 to 29 June 2022 and 1 to 15 November 2023.
- **Starts in August 2011.** EIA's history table goes back further. Our copy starts with the
  first report in EIA's archive of release days. So a comparison with five years before has a
  value only from 27 July 2016.
- **No surprise.** The analysts' consensus before each report is not free. So the series has
  no surprise against expectations, which is the usual measure of the report's news. The raw
  change holds a seasonal part that the market expects (section 4).
- **No API report.** The American Petroleum Institute's report, which comes out the evening
  before (`registry/strategies/crude-eia-report-drift-hourly.md`), is not registered. That
  write-up cites Ye and Karali (2016), literature issue #1517, on how the market responds to
  each of the two.
- **No price.** `scripts/ticker_profile.py WPSR-CRUDE` prints no numbers block: it reports
  "no usable bars". The profile reads a price or `value` field, and this series has `stocks`
  and `change` only. So this page has no chart and no table of statistics. The counts in this
  report come from the stored series.
- **What it can't show.** The SPR, the stocks of each region (PADD), refinery runs, imports and
  exports, and the shape of the futures curve that the stocks should move. Of these, only
  Cushing is registered, as `WPSR-CUSHING`.

## 4. How it behaves

The series is a yearly cycle on a level that moved with a few large shocks.

**The yearly cycle.** The mean weekly change, by month of the report, in thousand barrels:

| Month | Mean change |
|---|---:|
| January | −57 |
| February | +2,927 |
| March | +2,767 |
| April | +2,347 |
| May | −155 |
| June | −2,258 |
| July | −2,677 |
| August | −1,549 |
| September | −1,242 |
| October | +1,868 |
| November | +1,196 |
| December | −1,652 |

Stocks usually build from February to April and in October and November, and draw from June
to September and in December. The yearly high came between March and June in most years.

**The level.**

- **The lowest level** was 301,123, reported on 21 December 2011.
- **The level rose** from about 330,000 in 2013 to above 450,000 by the end of 2015. It stayed
  between about 430,000 and 536,000 in 2016 and 2017. The yearly high of 2017 was 535,543, on
  5 April 2017.
- **The highest level** was 540,722, reported on 24 June 2020. Stocks rose by 112,616 from
  their low of 23 January 2020 to that high. `docs/tickers/CL.md` shows `CL`'s negative close
  of 20 April 2020 in the same months.
- **Since 2021** the level stayed between about 404,500 and 503,000. The lowest report of 2026
  was 404,508, on 29 July 2026.

**The weekly change** has a mean of +96 and a standard deviation of 5,109. 396 reports showed
a draw and 405 a build. The largest draw was −17,049, reported on 2 August 2023. The largest
build was +21,563, reported on 3 March 2021.

**Against earlier years.** `crude-stocks-low-cl-weekly` compares each report with the mean of
the reports 52, 104, 156, 208 and 260 reports before it. On that measure:

- The largest deficit was 15.6% below the mean, on 27 April 2022.
- The largest surplus was 41.9% above the mean, on 31 August 2016, the first year with a
  value.
- Stocks were more than 5% below the mean in 122 of the 541 reports with a value.
- On 16 December 2026, stocks of 422,481 were 1.6% below the mean of 429,222. Against the
  report 52 reports before, they were 1,936 lower.

These are descriptions of the series, not tests.

**The dependency graph** has no edge from or to `WPSR-CRUDE`. The graph's members
(`registry/graphs/all.json`) don't include any `wpsr` series, so it has never been tested for
an edge to `CL`, `USO` or any other ticker.

## 5. What drives it

Commercial stocks are the gap between supply (production and imports) and demand (refinery
runs and exports), summed over time. Refineries run harder in summer for driving demand, which
fits the draws from June to September in section 4. The builds in spring and autumn fit the
seasons when refineries run less. Our data has no refinery runs, so this reading is not tested
here.

The literature that the project has read or listed on stocks and prices:

- **The theory of storage.** When stocks are low, holders of crude value it now more than
  later. Then the curve slopes down (backwardation), and a long roll earns the gap. When stocks
  are high, the curve slopes up (contango), and a long roll pays it (`docs/tickers/CL.md`,
  section 5). Gorton, Hayashi and Rouwenhorst (2013) study this link across commodity futures.
  Literature issue #1486 is open. Its forerunner, Gorton and Rouwenhorst (2006), is reviewed in
  [commodity-futures-facts.md](../literature/commodity-futures-facts.md). That review says
  that the roll yield of oil turned negative after 2008.
- **Carry.** [carry.md](../literature/carry.md) defines commodity carry as the slope from the
  nearest to the next contract. A stock signal stands in for that slope, which our data
  doesn't give for `CL` directly.
- **The report as news.** Ye and Karali (2016), on the information in inventory announcements
  in crude futures, is literature issue #1517. The project's write-ups cite it for a response
  within the day. Halova, Kurov and Kucher (2014), on the surprise in EIA's inventory reports,
  is literature issue #1377.

`docs/literature/` has no full review of a paper on crude oil stocks yet. This run opened no
new literature issue, because the three sources above already have open issues.

## 6. What the project knows

Five strategies read this series. Each is rejected.

| Strategy | Rule | Result |
|---|---|---|
| `crude-draw-uso-weekly` | `USO` for the week after a draw, else bills | Sharpe −0.36 against `USO`'s +0.05, 2011 to 2026 |
| `crude-stocks-yoy-uso-weekly` | `USO` while stocks are below their level 52 reports before | Sharpe −0.31 against `USO`'s +0.02, 2012 to 2026 |
| `crude-stocks-momentum-uso-weekly` | The same, and only while `USO`'s 252-day return is positive | Sharpe −0.06 against `USO`'s +0.01, 2012 to 2026 |
| `crude-stocks-low-cl-weekly` | `CL` while stocks are more than 5% below their five-year mean | Sharpe +0.07 against `CL`'s +0.16, 2016 to 2026 |
| `crude-stocks-change-uso-session` | `USO` from 11:30 ET to the close on a report day, long after a draw, short after a build | Sharpe −1.66, −14.2% a year against bills' +1.7%, 2011 to 2026 |

The results come from the briefs of each write-up and `backtests/<id>.json`.

What failed, from the write-ups:

- `crude-draw-uso-weekly` entered about nine days after the report it read, with a newer
  report out by then. The draw didn't predict a better week, before costs too. Its write-up
  reads this as an efficient response on the day.
- `crude-stocks-yoy-uso-weekly` held `USO` into the fall of late 2014.
  `crude-stocks-momentum-uso-weekly` added a filter on `USO`'s own trend, and that cut the
  drawdown but not the loss against `USO`. These three are one family.
- `crude-stocks-low-cl-weekly` cut the drawdown to 44% against `CL`'s 90%, but earned less.
  It used the 5% limit with no search, and not the paper's own measure.
- `crude-stocks-change-uso-session` found the reverse of its claim before costs: after the
  first hour, `USO` moved with the change in stocks, not against it. Its own check, not the
  harness's, gives −10.1 bp a report (t = −2.07, 789 reports).

Four more strategies read only the report's time (`WPSR-RELEASE`): `crude-eia-report-drift-hourly`,
`crude-eia-report-fade-hourly`, `energy-futures-midweek-hourly` and
`cad-follows-crude-eia-reaction`. Each is rejected, on about 730 days of hourly bars. Two more
read distillate stocks: `distillate-stocks-low-ho-cl-weekly` and
`crack-spread-fade-ho-cl-stocks-daily`, both rejected.

The earlier draws: draw-1203084300 revised `crude-draw-uso-weekly` into
`crude-stocks-yoy-uso-weekly`, and draw-1209013018 revised that into
`crude-stocks-momentum-uso-weekly`. `crude-stocks-low-cl-weekly` came from the first idea in
`docs/tickers/CL.md`. No earlier draw chose this ticker for research.

## 7. This quarter

### The quarter's news

Eleven reports came out in the quarter up to 16 December 2026. Each is the news. Stocks drew
in each of the first five reports, by 17,560 in all, to 409,760 on 4 November. They then built
in each of the next five, to 424,555 on 9 December. The last report showed a draw of 2,074.

| Report | Time (ET) | Stocks | Change | `CL` that session | Less `SPY` |
|---|---|---:|---:|---:|---:|
| 2026-10-07 | Wed 10:30 | 424,134 | −3,186 | −1.30% | −1.06% |
| 2026-10-15 | Thu 12:00 | 415,577 | −8,557 | +3.03% | +2.74% |
| 2026-10-21 | Wed 10:30 | 412,517 | −3,060 | −4.56% | −5.08% |
| 2026-10-28 | Wed 10:30 | 410,625 | −1,892 | +2.88% | +2.54% |
| 2026-11-04 | Wed 10:30 | 409,760 | −865 | −8.29% | −9.95% |
| 2026-11-12 | Thu 12:00 | 414,417 | +4,657 | +2.55% | +2.91% |
| 2026-11-18 | Wed 10:30 | 417,797 | +3,380 | −3.20% | −2.89% |
| 2026-11-25 | Wed 10:30 | 418,906 | +1,109 | +1.99% | +2.28% |
| 2026-12-02 | Wed 10:30 | 422,194 | +3,288 | +0.67% | +0.70% |
| 2026-12-09 | Wed 10:30 | 424,555 | +2,361 | −0.34% | −0.39% |
| 2026-12-16 | Wed 10:30 | 422,481 | −2,074 | +2.97% | +1.87% |

The levels and times come from the stored series, in thousand barrels. They are EIA's latest
values, so a week revised later shows its revision here. Each report came out during the
session, so the same session took it. The returns come from `scripts/ticker_news.py CL`. Each
is the whole session's return of `CL`'s continuous front month, so it holds all the day's other
news too. The largest fall, −8.29% on 4 November, is also in `docs/tickers/CL.md`, which lists
no other dated event for it. Our copy has no consensus forecast, so this report can't say which
reports surprised the market.

Two reports moved to Thursday at 12:00 ET, on 15 October and 12 November, in holiday weeks
(`open_familyoffice/data/macro/eia.py`).

Against the mean of the same week in the five years before (section 4), stocks were 0.8% above
it on 7 October. The gap turned to a deficit on 15 October and grew to 4.6% on 12 November.
It then shrank to 0.6% on 9 December and was 1.6% on 16 December. It never reached the 5%
limit of `crude-stocks-low-cl-weekly` in the quarter.

Sentiment: not applicable. `gdelt` has no series for this ticker or for `CL`.

### Ahead

Reports usually come out each Wednesday at 10:30 ET. Up to the end of March 2027, that gives
about fifteen reports.

NYSE's calendar (`market.holiday`) has five holidays up to the end of March 2027. They are
Friday 25 December 2026, Friday 1 January 2027, Monday 18 January 2027, Monday 15 February
2027 and Friday 26 March 2027. In 2026, a Monday holiday came in January and in February. The
reports of those weeks came out on Thursday at 12:00 ET, on 22 January and 19 February. In
the weeks of Christmas and New Year, the stored reports moved in most years. In 2025 one came
out on Monday 29 December, at the assumed 17:00 ET. EIA's schedule for the weeks ahead is on its own pages, which this unattended run did not
read. The dataset reads the archive at each pull, so the stored times will follow it.

In section 4's monthly means, January has about no change on average, and February and March
build. In every year from 2012 to 2026 but 2022, the last report of April was above the
first report of January.

## 8. Ideas

- **Weekly change against its seasonal mean.** Compare each report's `change` with the mean
  change of the same week in the five years before. Hold `CL` long for the week after a draw
  larger than that mean, or a build smaller than it, and bills otherwise. This is a seasonal
  stand-in for the surprise that the consensus would give, which `crude-draw-uso-weekly` read
  as the raw change. Source: Halova, Kurov and Kucher (2014), issue #1377, and Ye and Karali
  (2016), issue #1517, both to be reviewed first. Refuted if `CL`'s mean weekly return after a tight report
  is not above its mean after a loose one, after costs. Also refuted if the rule fails the
  deflated Sharpe ratio. It counts as a trial in the `crude-draw-uso-weekly` family.
  data_through: 2026-12-16.
- **Fade the report day's afternoon.** `crude-stocks-change-uso-session` found that after the
  first hour, `USO` moved with the change, not against it. The reverse rule holds `USO` short
  after a draw and long after a build from 11:30 ET to the close. Source: that write-up. It
  found the pattern after its test, so this is a second trial in its family. Refuted if the
  net return per report after costs is not above zero after 16 December 2026. Also refuted
  if the rule fails the deflated Sharpe ratio. Its write-up expects the gross mean of about 10 bp to be
  near the cost of a round trip. data_through: 2026-12-16.
- **Stocks and Cushing together.** Read `WPSR-CRUDE` and `WPSR-CUSHING` together: hold `CL` long
  only while both are below their five-year same-week means. Cushing is the delivery point of
  `CL`, so its stocks may bear more on the front of the curve. Source: the theory of storage,
  Gorton, Hayashi and Rouwenhorst (2013), #1486, which needs its review first. Refuted if `CL`'s
  mean weekly return in weeks when both are low is not above its mean in other weeks, after
  costs. It counts as a trial in the `crude-stocks-low-cl-weekly` family.
  data_through: 2026-12-16.
- **Test the series in the graph.** Add `macro-calendar` `wpsr.crude` to the dependency graph's
  members, as its `stocks` level and its `change`, so the next build tests it against `CL`,
  `USO` and other tickers. This is a fix to coverage, not a strategy. Refuted, as an idea, if
  no edge from it passes the graph's tests. data_through: 2026-12-16.
