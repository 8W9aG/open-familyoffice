---
ticker: NFP-SURPRISE
written: 2026-12-25T21:24:05Z
quarter: 2026Q4
data_through: 2026-12-04
driver: ""
summary: >-
  The surprise in each US jobs report: the first print of nonfarm payrolls less the median
  that Kalshi's prices implied 30 minutes before it. Nobody can trade it, and it has only 43
  reports, from April 2023. Yields move with it on the day of the report, so it does measure
  news. But the bar becomes known only when Kalshi settles, often hours later, and one bar
  uses a forecast that was seven weeks old. The one strategy that reads it was rejected.
sources:
  - "Registry dataset release-forecasts, series payrolls.surprise (43 bars, 2023-04-07 to 2026-12-04) and payrolls.forecast (44 bars)"
  - "Registry dataset macro-calendar, series release.50, for the release days"
  - "Registry dataset fred, series PAYEMS with ALFRED's vintages, DGS2 and DGS10"
  - "Registry dataset yahoo-finance, TLT, SPY and GLD"
  - registry/tickers/NFP-SURPRISE.yaml
  - registry/datasets/release-forecasts.yaml
  - open_familyoffice/data/macro/release_forecasts.py
  - "backtests/*.json for the units in section 6"
  - "scripts/ticker_news.py TLT, run on 2026-12-25 for the sessions in section 7"
  - docs/tickers/DGS2.md
  - docs/tickers/DGS10.md
  - docs/analyses/event-surprise.md
  - docs/literature/bls.md
  - docs/literature/kalshi-macro-calibration-bias.md
  - docs/literature/kalshi-contract-efficiency.md
  - docs/literature/post-earnings-drift.md
  - https://github.com/8W9aG/open-familyoffice/issues/1405
  - https://www.bls.gov/schedule/news_release/empsit.htm
---

## 1. What it is

`NFP-SURPRISE` is the series `payrolls.surprise` of `release-forecasts` (`registry/tickers/NFP-SURPRISE.yaml`). It has one bar for each US jobs report (the Employment Situation of the Bureau of Labor Statistics, BLS). The surprise is the change in nonfarm payrolls that the report gives, less the change that Kalshi's prices implied before it. The unit is jobs. It is a measure, not an asset, so nobody can trade it, and it has no cost or tax.

**Method** (`open_familyoffice/data/macro/release_forecasts.py`):

- **The markets.** Kalshi's series `KXPAYROLLS` lists a ladder of markets for each report. Each one pays if payrolls rise by more than its strike. So the price of a market is about the chance of a print above that strike.
- **The forecast.** The dataset reads each market's last traded hourly price in the seven days that end at the cutoff. The cutoff is the earlier of the markets' close and 08:00 ET, 30 minutes before the usual release time. The forecast is the point where the chance crosses 50%. The code draws a straight line between the two strikes on each side of it.
- **The print.** The `actual` field is the value that Kalshi settled on.
- **The surprise.** The print less the forecast. A positive value means more jobs than the market expected.

**Fields.** Each bar has `forecast`, `actual`, `surprise` and `forecast_time`. The forecast alone is `NFP-FORECAST`, which is known before the report.

**When it is known.** Each bar is stamped at the time when Kalshi settled the report's last market, not at 08:30 ET. Section 3 gives the delay.

**Seasonal adjustment.** The print is the change in the headline series, `PAYEMS`. The forecast is of the same number, so the surprise needs no adjustment of its own.

**Revisions.** The surprise uses the first print, and it doesn't change when the BLS revises payrolls. The BLS revises them each month and at each annual benchmark (`../literature/bls.md`).

**Release calendar.** One report a month, usually on a Friday: 38 of the 43 bars are Fridays. `NFP-RELEASE` holds the days.

## 2. Who runs it

Not applicable. The BLS publishes the print, Kalshi runs the markets, and this project works out the surprise (section 1).

## 3. The data

The one source is `release-forecasts`, from Kalshi's public API: 43 bars from 2023-04-07 to 2026-12-04. The dataset's survivorship is `free`, and its terms let the site publish only derived figures.

**The prints are right.** Each of the 43 `actual` values equals the change in `PAYEMS` in ALFRED's first vintage for that month.

> **One forecast is seven weeks old.** The report on September 2025 came out on 2025-11-20, but its markets closed for the first date, 2025-10-03. So that bar compares the print of 119,000 with a forecast from 48 days earlier. Its value of +84,909 doesn't measure news on the day. In the other 42 bars, the forecast is from the day of the report. Since this report was written, #4342 leaves that bar out of each read, so the series now has 42 bars to 2026-12-04. The figures in this report still count it.

**Late stamps.** A rule can't read the surprise at 08:30 ET. It must wait for Kalshi to settle:

| Year | Bars | Shortest delay after 08:30 ET, hours | Median | Longest |
| --- | ---: | ---: | ---: | ---: |
| 2023 | 9 | 3.5 | 4.6 | 6.4 |
| 2024 | 12 | 2.7 | 4.1 | 9.0 |
| 2025 | 10 | 0.4 | 1.5 | 4.5 |
| 2026 | 12 | 0.6 | 1.2 | 6.2 |

36 of the 43 bars became known after the stock market's open at 09:30 ET. The bar of 2024-01-05 became known at 17:29 ET, after the close. So a rule on daily bars acts at that day's close at the earliest, and for that one bar at the next session. A person who read the report at 08:30 ET knew the surprise hours sooner. So a backtest on this series is late, not early.

**Gaps:**

- **January to March 2023.** `release.50` has three reports in 2023 before the first bar.
- **2025-02-07.** The report on January 2025 has no bar. `payrolls.forecast` has none either, so the strikes gave no median.
- **October 2025.** No report gave that month's payrolls on a day of its own. `payrolls.forecast` still has a bar for it (14,423, at 2025-11-07), but `release.50` has no release on that day (#4342).
- **The longest spacing** is 76 days, from 2025-09-05 to 2025-11-20.
- **2024-01-10** is a day in `release.50` with no bar. It is five days after a normal report, so it isn't a new month's print.

**The forecast is rough.** It rests on the last trades at a few strikes, which can be up to seven days old. The line between two strikes is an assumption. On #1405, its mean absolute error was 67,743 jobs, against 95,000 for a forecast that repeats the last print. So it beats that simple rule, but part of each surprise is the error of the reading.

**What our copy can't show, and better sources:**

- **The economists' consensus before each report** (paid, from a survey vendor, high impact): decades of surprises in place of 43, and no thin strikes. #1405 compares the vendors' prices. `kalshi-macro-surprise-drift` lists it under `wanted`.
- **The order book of each market** (Kalshi, paid, medium): the bid and the ask at the cutoff in place of the last trade.
- **The other numbers in the report.** The series has no surprise for the unemployment rate, for wages, or for the revisions to past months. The market learns them in the same minute.

## 4. How it behaves

The numbers block reads the field `surprise`, and its "changes" are the change from one report's surprise to the next. A surprise isn't a level that builds up. So the block's largest loss (336,276 jobs, from 2023-10-06 to 2026-03-06) is only the distance between the highest and the lowest surprise. The figures below that aren't in the block come from the same stored bars.

**Size.** The surprise has a mean of +16,317 jobs and a standard deviation of 79,602. The mean is 1.3 standard errors above zero, so there is no clear bias. The median is +23,538. The mean absolute surprise is 67,743. 25 of the 43 were positive, and 11 were 100,000 jobs or more in size.

| Year | Bars | Positive | Mean | Mean absolute |
| --- | ---: | ---: | ---: | ---: |
| 2023 | 9 | 5 | +21,683 | 66,836 |
| 2024 | 12 | 7 | +22,205 | 67,829 |
| 2025 | 10 | 7 | +25,386 | 46,632 |
| 2026 | 12 | 6 | −1,154 | 85,930 |

**Largest surprises:**

| Largest beats | Jobs | Largest misses | Jobs |
| --- | ---: | --- | ---: |
| 2023-10-06 | +184,276 | 2026-03-06 | −152,000 |
| 2024-02-02 | +153,001 | 2024-11-01 | −121,333 |
| 2026-09-04 | +116,545 | 2026-12-04 | −110,762 |

The project's files give no cause for these prints, so this report names none.

**From one report to the next.** The lag-1 autocorrelation of the surprises is −0.27, with a standard error of about 0.15. The block's −0.569 is for the changes. A series with no memory would give −0.5 there, so that figure alone shows little.

**Distribution.** The changes have a skew of −0.11 and a kurtosis of 2.16, against 3 for a normal distribution. The tail exponents (1.68 ± 0.53 and 3.08 ± 0.97) rest on a few bars each. The same is true of the means by month and by weekday, with at most four bars a month.

**Yields on the day of the report.** The surprise measures news. The table compares it with each market's move on the same day.

| Series | Days | Correlation with the surprise | Mean move, beats | Mean move, misses |
| --- | ---: | ---: | ---: | ---: |
| `DGS2` | 43 | +0.57 | +7.2 bp | −5.7 bp |
| `DGS10` | 43 | +0.53 | +5.2 bp | −3.6 bp |
| `TLT` | 41 | −0.48 | −0.62% | +0.55% |
| `GLD` | 41 | −0.44 | −0.48% | +0.62% |
| `SPY` | 41 | +0.10 | +0.05% | −0.27% |

The two missing days are Good Fridays, 2023-04-07 and 2026-04-03, when the funds had no session. Without the bar of 2025-11-20, each correlation moves by 0.03 or less. So more jobs than expected went with higher yields and with lower bonds and gold, and stocks showed no clear link.

**Hindsight.** These moves start before the surprise is known in our store, so no rule can earn them. In the next session, the correlation with the surprise was +0.04 for `DGS2`, +0.13 for `DGS10`, −0.16 for `TLT`, −0.09 for `GLD` and −0.06 for `SPY`. The standard error is about 0.15, so none differs from zero.

**The block's benchmarks** compare the change in the surprise with each fund's return over the same weeks. They show −0.44 with AGG and −0.40 with GLD, the same signs as above, and almost none with SPY (−0.01) or BTC-USD (+0.13).

**The first print isn't the last word.** The last report has no revision yet. In the other 42, the store's latest change in payrolls is below the first print in 33 and above it in 9. The median revision is −63,000 jobs, about the size of a typical surprise. In 12 of the 42, the latest value would turn the sign of the surprise. So the surprise says what the market learned that day, not how many jobs there were.

**Market conditions.** 41 of the 42 changes fall in one condition of VIXCLS and T10Y2Y, so the block can't compare conditions.

**Dependency graph.** No usable edge. `open_familyoffice/graph/graphs.py` reads only a `value` field, and this series has none. So the graph never tested it.

## 5. What drives it

A surprise has three parts:

1. **News about jobs.** Hiring was stronger or weaker than traders thought.
2. **Noise in the first print.** The BLS survey has sampling error, and the later revisions are large (section 4). Cajner et al. (2019), on payrolls data from ADP and the BLS survey together, is open for review as #2794. `kalshi-payrolls-adp-bridge` rests on it.
3. **Error in the forecast.** The strikes are coarse and the last trades can be old (section 3).

**How markets take it in.** Andersen, Bollerslev, Diebold and Vega (2003) study how exchange rates react to the surprise in macro releases. Its review is open as #1375. Jones, Lamont and Lumsdaine (1998), on bond volatility on release days, is #1578. The day moves of section 4 agree with a fast reaction, but they aren't a test of it.

**Does a surprise repeat?** `../literature/post-earnings-drift.md` reviews Bernard and Thomas (1989), who find that an earnings surprise tends to repeat at the next announcement. `../literature/kalshi-macro-calibration-bias.md` finds that the errors of Kalshi's CPI and GDP prices don't persist from release to release. It has no result for payrolls. Diercks, Katz and Wright (2026), on Kalshi's macro markets, is open as #1321.

**Can the forecast be beaten?** Reviews of how well jobless claims forecast payrolls are open as #2280 and #2281. Section 6 shows how the project's own tries ended.

Each of these papers has a review or an open issue, so this report opened no new literature issue.

## 6. What the project knows

**One strategy reads this series.** `kalshi-macro-surprise-drift` bought the side of the next CPI and payrolls markets that the last surprise favoured. It was **rejected**: −2.7% a year against bills' +3.7%, with a Sharpe ratio of −1.28. Among large payrolls surprises, 11 were followed by one of the same sign and 15 by one of the opposite sign. These figures are from its rerun without the stale bar of 2025-11-20 (section 3). No portfolio holds the strategy or reads the series.

**Event study.** `docs/analyses/event-surprise.md` counted these surprises and didn't test them. Its rules need 60 events, and payrolls had 43.

**Rules that try to beat the forecast.** Each trades `KALSHI-PAYROLLS` from 2023 to 2026, when bills earned +4.6% a year. Each was **rejected**.

| Strategy | What it reads | Sharpe | Return a year |
| --- | --- | ---: | ---: |
| `kalshi-payrolls-adp-bridge` | ADP's private payrolls | +0.42 | +11.9% |
| `kalshi-payrolls-two-year-yield` | The 28-day change in `DGS2` | +0.36 | +8.0% |
| `kalshi-payrolls-credit-spread` | The credit spread | +0.23 | +6.5% |
| `kalshi-payrolls-small-cap-lead` | Small stocks against large ones | +0.08 | +5.0% |
| `kalshi-payrolls-base-rate` | Past prints of `PAYEMS` | −0.12 | +3.2% |
| `kalshi-payrolls-unemployment-trend` | The unemployment rate's trend | −0.40 | +3.7% |
| `kalshi-payrolls-claims` | Jobless claims | −0.46 | +0.6% |
| `kalshi-payrolls-stock-month` | The stock market's month | −0.54 | −3.9% |
| `kalshi-payrolls-claims-agree` | Initial and continuing claims, when they agree | −0.61 | +2.5% |

**Rules that trade the day of the report** without its surprise were also **rejected**. They include `tlt-announcement-day` (Sharpe −0.07 from 2002), `ief-announcement-day` (−1.53 from 2002) and `metals-macro-announcement` (−0.93 from 2024). `haven-fx-cpi-payroll-drift` (−0.89 from 1996) read the news from the currency's own move. Its write-up names this series as the better signal, and says that the history is too short.

**Draws.** No earlier draw chose this ticker for research. `draw-1224021638` led to `kalshi-macro-surprise-drift`.

## 7. This quarter

### The quarter's news

The quarter had three jobs reports by `data_through`, each at 08:30 ET. That is before the stock market's open, so the same day's session took each one. The prints and forecasts come from the store. The `TLT` returns come from `scripts/ticker_news.py TLT`, and the `DGS2` changes from `DGS2.md`.

| Report day | Month | Forecast | Print | Surprise | Known, ET | `DGS2` | `TLT` | `TLT` less `SPY` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2026-10-02 | September | 89,091 | 29,000 | −60,091 | 09:46 | +0.05 | −0.30% | −1.04% |
| 2026-11-06 | October | 76,111 | 165,000 | +88,889 | 09:14 | +0.05 | −0.01% | −0.32% |
| 2026-12-04 | November | 104,762 | −6,000 | −110,762 | 09:11 | −0.07 | +0.80% | +2.30% |

- **October's report went against the usual link.** Payrolls missed, and the two-year yield still rose. Each move is a whole day's, so it holds other news too, such as the report's other numbers.
- **November's report was the third fall in payrolls in the sample's first prints**, after those of 2026-03-06 (−92,000) and 2026-08-07 (−23,000). The miss was the third largest. Yields fell and `TLT` rose, as in most misses.
- **The surprise changed sign at each of the last four reports.** 2026-09-04 was +116,545.

Sentiment: not applicable. `gdelt` has no series for this ticker.

### Ahead

- **Reports.** The BLS schedule, as `DGS10.md` read it, has the next three on 2027-01-08, 2027-02-05 and 2027-03-05, each at 08:30 ET.
- **The Fed.** FOMC statements are due on 2027-01-27 and 2027-03-17 (`DGS2.md`). The report of 8 January is the last before the first of these. Those of 5 February and 5 March come between the two.
- **Revisions.** The BLS revises payrolls each month and at the annual benchmark (`../literature/bls.md`). This report has no source for the next benchmark's date. A revision doesn't change a stored surprise.
- **A delayed report.** If a report slips after its markets close, it gets no bar here, because its forecast is old by then (#4342). `NFP-FORECAST` keeps the forecast.

## 8. Ideas

None of these is evidence of an edge. Each comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`. With 43 reports, only a large effect can pass.

- **Fade the last surprise in Kalshi's next payrolls markets.** Surprises changed sign more often than they repeated (section 6). Buy no after a beat and yes after a miss, with the other rules of `kalshi-macro-surprise-drift`. This is a new trial in that family. Source: this report and that write-up. Refuted if the mean excess over bills after fees isn't above zero, or if the surprises after `data_through` don't have a negative autocorrelation. data_through: 2026-12-04.
- **Bonds after the surprise is known.** Hold `IEF` or `TLT` for five sessions after a miss of 50,000 jobs or more, from the first close after the bar's known time, else bills. Source: Andersen et al. (2003), #1375, which argues for a fast reaction, so the expected result is a rejection. The next-session correlations in section 4 point the same way. Refuted if the mean return after misses isn't above the mean after beats, or if the net excess over bills isn't above zero. data_through: 2026-12-04.
- **Uncertainty before the report.** The strikes also give the width of the market's forecast, not only its median. Store the distance between the 25% and 75% points as a new field, known at the cutoff. Then hold `TLT` over the report only when that width is above its median so far. Source: Hu, Pan, Wang and Zhu (2022), #2633, on the premium for heightened uncertainty before announcements. It is a new trial in the `ief-announcement-day` family, which holds `tlt-announcement-day`. Refuted if the mean return on wide-forecast days isn't above the mean on the other report days. Also refuted if the net excess over bills isn't above zero. data_through: 2026-12-04.
- **A longer history first.** Each idea above has little power. The economists' consensus would give decades of surprises (section 3). Test with it that yields move with the surprise on the day, then test the days after. Refuted as a source if its surprises don't agree in sign with these in most of the 43 reports. data_through: 2026-12-04.
