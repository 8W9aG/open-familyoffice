---
ticker: DGS10
written: 2026-12-12T06:40:00Z
quarter: 2026Q4
data_through: 2026-12-10
driver: ""
summary: >-
  The yield of a ten-year US Treasury note at constant maturity, in percent. The Treasury
  fits it from the day's yield curve, the Fed publishes it on its H.15 release, and we read
  it from FRED. Nobody can trade it, but it is the rate that prices US duration. Our copy has
  every business day from 1962. The yield reached 5.31% in October 2026, its highest since
  2002. The rules that time Treasuries on it were rejected. The rules that time SPY on the
  term spread are candidates but do not beat holding SPY.
sources:
  - "Registry dataset fred, series DGS10 (16,220 daily values, 1962-01-02 to 2026-12-10, with ALFRED's vintages from 2005-06-29)"
  - registry/tickers/DGS10.yaml
  - registry/datasets/fred.yaml
  - registry/graphs/suggested-edges.json
  - open_familyoffice/evaluation/conditions.py
  - "backtests/*.json for the strategies in section 6"
  - "scripts/ticker_news.py IEF, run on 2026-12-12 for the sessions in section 7"
  - docs/literature/fred-api-point-in-time.md
  - docs/literature/bond-risk-premia.md
  - docs/literature/carry.md
  - docs/literature/value-momentum-everywhere.md
  - docs/literature/welch-goyal-equity-premium.md
  - docs/literature/expected-returns-ilmanen.md
  - docs/literature/pre-fomc-drift.md
  - https://fred.stlouisfed.org/series/DGS10
  - https://www.federalreserve.gov/releases/h15/
  - https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/treasury-yield-curve-methodology
  - https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a1.htm
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a1.htm
  - https://www.bls.gov/schedule/news_release/empsit.htm
  - https://www.bls.gov/schedule/news_release/cpi.htm
---

## 1. What it is

`DGS10` is the market yield on US Treasury securities at 10-year constant maturity, quoted on an investment basis (`registry/tickers/DGS10.yaml`). FRED gives its units as "Percent, Not Seasonally Adjusted", daily. Its source is the Board of Governors of the Federal Reserve System, on the H.15 release of selected interest rates (https://fred.stlouisfed.org/series/DGS10). It is a yield, not an asset, so nobody can trade it. It has no venue, cost or tax. `IEF`, `ZN` and `TLT` are the registered instruments that carry its risk.

**Method.** The yield is not the yield of one note. The H.15 release says that yields at constant maturity "are interpolated by the U.S. Treasury from the daily yield curve" (https://www.federalreserve.gov/releases/h15/). The Treasury fits a par yield curve "using a monotone convex method". Its inputs are "indicative, bid-side market price quotations (not actual transactions)" for the most recently auctioned bills, notes and bonds. The Federal Reserve Bank of New York collects them "at or near 3:30 PM each trading day". The monotone convex method replaced a quasi-cubic Hermite spline as of 6 December 2021 (https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/treasury-yield-curve-methodology). So each value is the yield that a new ten-year note would pay at par, at about 3:30 p.m. Eastern Time.

**Release.** The Treasury usually posts the curve by 6:00 p.m. Eastern Time each trading day (the methodology page above). The Fed posts the H.15 release "daily Monday through Friday at 4:15pm". It does not post it on holidays or when the Board is closed (https://www.federalreserve.gov/releases/h15/). FRED then republishes it. In the store, 2,838 of the values since 2010 became known two days after their date. Nearly all the rest became known within three to seven days (section 3).

**Revisions.** FRED says that "All data are subject to revision", and the Treasury "reserves the option to make changes to the yield curve". The store holds only five revised values in 64 years (section 3). The series is not seasonally adjusted.

## 2. Who runs it

Not applicable. The series is untradable. The US Treasury fits the yield curve. The Board of Governors of the Federal Reserve System publishes the value on its H.15 release (section 1). FRED, of the Federal Reserve Bank of St. Louis, republishes it.

## 3. The data

The one registered source is `fred`, symbol `DGS10`: 16,220 daily values from 1962-01-02 to 2026-12-10. The fetcher asks ALFRED for every vintage, and marks each value as known from the day after its vintage date (`registry/datasets/fred.yaml`, `../literature/fred-api-point-in-time.md`).

- **Point in time before 2005.** ALFRED's first vintage of the series is 2005-06-29. It holds 10,830 values, every value from 1962 up to then. So the store marks each value before mid-2005 as known only from 2005-06-29. A rule that reads the series as known at each date sees no value before then, unless the harness estimates an earlier release. No strategy in section 6 starts before 2000. The store shows no revision of the values before 2005. So a backtest that reads them as known on their own date probably reads what the H.15 release said then. That holds only if ALFRED's first vintage kept the values as first published.
- **Release lag.** Since 2010, 2,838 values became known two days after their date. 377 became known after three days, 658 after four, 310 after five, and 52 after six or seven. Four to seven days are weekends and holidays. A daily rule that reads the yield at a close sees the yield of two days before, not of that day.
- **Revisions.** Only five dates have more than one value. Two are from the first vintages of 2005 (1982-12-31 with no change, and 1991-01-29 from 8.05 to 8.03 in 2020). Three are corrections within days: 2014-01-14 from 2.77 to 2.88, 2022-04-01 from 2.38 to 2.39, and 2022-05-18 from 2.88 to 2.89. The 2014 correction of 11 basis points is the one large one.
- **Gaps.** The numbers block finds no gap over seven days. The longest spacing is five days, from 1971-02-11 to 1971-02-16. Federal holidays have no value, such as 2026-11-11.
- **A quote, not a trade.** The inputs are indicative bid-side quotes (section 1). A yield at 3:30 p.m. differs from a futures or ETF close at 4:00 p.m. The changes are in percentage points of yield, not returns. A bond's return is roughly minus its duration times the change, plus its carry. So a rule that trades `IEF` from these changes needs a duration model or the ETF's own prices.
- **One maturity.** The registry also has `DGS1`, `DGS2`, `DGS3`, `DGS5`, `DTB3`, `T10Y2Y`, `T10Y3M`, the real yield `DFII10` and the breakeven `T10YIE`. It has no 7-, 20- or 30-year yield, and no zero-coupon or forward rates.

**What our copy cannot show, and better sources:**

- **Zero-coupon yields and forward rates** (Fed, Gürkaynak, Sack and Wright curve, free, high): `../literature/bond-risk-premia.md` needs forward rates at one to five years. `registry/portfolios/inverse-volatility.md` names the same need.
- **The 30-year yield** (FRED `DGS30`, free, medium): it would extend the curve past ten years, for rules on `TLT` and `ZB`.
- **Intraday Treasury futures** (CME `ZN` ticks, paid, medium): they would show how the yield moved in the minutes after a release. A daily quote at 3:30 p.m. hides that.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py DGS10` through 2026-12-10. They describe the past and test nothing. The changes are in percentage points of yield from one business day to the next.

- **History:** 16,220 values and 16,219 changes, from 1962-01-02 to 2026-12-10, one each business day.
- **Changes:** the mean change is +0.0001 points a day, and the standard deviation is 0.0647 points, about 6.5 basis points.
- **Largest fall:** 15.32 points, from 15.84% on 1981-09-30, the highest value, to 0.52% on 2020-08-04, the lowest. For a yield, the "loss" of the numbers block is a fall of the yield, which was a gain for holders of bonds. The yield has not gone back to 15.84%.
- **Shape:** the skew is −0.25 and the kurtosis 12.08, against 3 for a normal distribution. The two tails have about the same weight, with Hill exponents of 2.85 ± 0.10 for falls and 2.77 ± 0.10 for rises. So days of 30 to 75 basis points come far more often than a normal distribution allows.
- **Autocorrelation:** 0.063 at lag 1, 0.023 at lag 5 and −0.005 at lag 21, with a standard error of 0.008. The size of the change correlates much more: 0.278 at lag 1 and 0.241 at lag 21. So a calm or a turbulent month tends to continue, but its direction does not.
- **Day of week and month:** Monday's mean change is +0.005 ± 0.001 points, and the other days are between −0.002 and 0.000. A Monday change spans the weekend. November has the lowest monthly mean, −0.004 ± 0.002. This report reads no season into these. They are 17 comparisons on one history.
- **Market conditions:** the conditions come from VIX and the 2-to-10-year spread (`open_familyoffice/evaluation/conditions.py`), so they start in 1990 and cover 8,992 days. Condition 1 is the calmest. The standard deviation of the change rises from 0.050 points in condition 1 to 0.065 to 0.068 in conditions 3 and 4. The mean change is −0.003 ± 0.001 in condition 4, against +0.000 to +0.001 in conditions 1 to 3. So on average the yield fell in condition 4, the most turbulent by the factors.
- **Benchmarks:** the change has a correlation of −0.756 with `AGG`'s return on the same day, with a beta of −13.24 ± 1.44. A rise of one point in the yield goes with a fall of about 13% in `AGG`. The correlation is +0.181 with `SPY` and −0.188 with `GLD`, and −0.009 with `BTC-USD`. So since 1993 the yield has tended to rise on days when stocks rose.
- **Dependency graph:** the latest build has no usable edge. The build as of 2020-01-01 suggests one edge from `DGS10`: it predicts `CL` at a lag of two days, with a negative sign and q = 0.00067 (`registry/graphs/suggested-edges.json`). That build saw no data after 2019.

**The spread of the daily change** was 0.035 points from 1962 to 1978 and 0.116 from 1979 to 1987. It was 0.058 from 1988 to 2007, 0.057 from 2008 to 2019, and 0.059 from 2020. This report computed each spread from the store, by date.

**Regimes behind the chart.** This report read no source on the causes of these moves, so it gives their dates, not their causes.

- **1962 to 1981, the rise.** The yield went from 4.06% at the start to 15.84% on 1981-09-30. Eight of the ten largest daily rises came from 1980 to 1982, the largest +0.65 points on 1980-02-19.
- **1981 to 2020, the fall.** The yield fell for almost 39 years, to 0.52% on 2020-08-04. The largest daily fall in the history was −0.75 points on 1987-10-20. The largest since 1987 was −0.51 on 2009-03-18.
- **2021 to 2023, the rise back.** The yield went from 0.93% at the start of 2021 to 4.98% on 2023-10-19.
- **2026.** The yield fell to 3.97% on 2026-02-27, the year's low. It then rose to 5.31% on 2026-10-05. That is the highest since 2002-05-14, and higher than 98.8% of the days since December 2007. On 2026-12-10 it was 4.93%.

## 5. What drives it

One reading of a ten-year yield has two parts. The first is the mean of the short rates that investors expect over ten years. The second is a term premium for holding duration. So three things can move it. This is a general frame, and this report read no source that tests it.

1. **The expected path of the policy rate.** News on inflation, jobs and the Fed's decisions changes the expected short rates. Section 7 shows the daily changes on the quarter's releases.
2. **The term premium.** `../literature/bond-risk-premia.md` reviews Cochrane and Piazzesi (2005). One tent-shaped combination of forward rates forecasts the excess return of Treasuries over a year, with an R² up to 0.44. The factor is countercyclical. So the extra pay for duration changes over time, and a yield is not only a forecast of rates.
3. **Supply and the Fed's holdings.** The Treasury's auctions add duration, and the Fed's purchases take it away. `AUCTION-BOND-30Y.md` covers the 30-year auction calendar. #1767 asks for a review of D'Amico and King (2013) on the Fed's purchases.

**What the reviews in the repo say about the yield as a signal.**

- **Carry.** `../literature/carry.md` reviews Koijen, Moskowitz, Pedersen and Vrugt (2018). For ten-year government bonds, carry is the yield spread over the short rate plus the roll-down along the curve. Their bond carry strategy had a Sharpe ratio of 0.52 across countries. `treasury-curve-carry` tests one US version, timed in one market only.
- **Value.** `../literature/value-momentum-everywhere.md` reviews Asness, Moskowitz and Pedersen (2013). Their bond value is the five-year change in the ten-year yield, or the real yield. `treasury-value-5y` and `ief-real-yield-cpi` test it in time-series form.
- **Stocks.** `../literature/welch-goyal-equity-premium.md` reviews Welch and Goyal (2008). The term spread and the long yield are among their predictors, and few predictors beat the historical mean out of sample. `equity-premium-timing` uses the term spread for this reason.
- **The Fed's announcements.** `../literature/pre-fomc-drift.md` reviews Lucca and Moench (2015). They find the drift before the FOMC in stocks, but not in Treasuries.
- **Many premia.** `../literature/expected-returns-ilmanen.md` reviews Ilmanen (2011), who treats the term premium as one premium among about a dozen.
- **Point in time.** `../literature/fred-api-point-in-time.md` explains ALFRED's vintages.

**Literature still to review.** Each has an open review issue:

- **#1333:** Fama and Bliss (1987), on forward rates and bond returns.
- **#1332:** Campbell and Shiller (1991), on yield spreads and later rates.
- **#1704:** Ludvigson and Ng (2009), on macro factors in bond risk premia.
- **#1578:** Jones, Lamont and Lumsdaine (1998), on macro news and bond volatility.
- **#1767:** D'Amico and King (2013), on the Fed's Treasury purchases.

This report opened no new issue.

## 6. What the project knows

Six strategies read this series, and one more names it as a wanted dataset. The numbers are from the records in `backtests/` on 2026-12-12, net of costs. Each strategy reads the yield as the store knew it at the time.

| Strategy | Rule | Span | Net Sharpe | Benchmark's Sharpe | Largest loss | Verdict |
| --- | --- | --- | ---: | ---: | ---: | --- |
| `equity-premium-timing` | Each quarter, hold SPY while a 10-year regression on the term spread (DGS10 less DTB3) forecasts more than bills | 2003–2026 | +0.55 | +0.57 (SPY) | −39.5% | **candidate** |
| `equity-premium-timing-sized` | The same forecast, sized to a 12% volatility target up to 1.5 times | 2003–2026 | +0.45 | +0.57 (SPY) | −49.8% | **candidate** |
| `equity-premium-combination` | Each quarter, hold SPY while the mean of four forecasts, two of them from DGS10, beats bills | 2003–2026 | +0.54 | +0.57 (SPY) | −44.6% | **candidate** |
| `treasury-curve-carry` | Each month, hold IEF and TLT while DGS10 is above DTB3, else bills | 2002–2026 | +0.24 | +0.16 (IEF and TLT) | −34.4% | **rejected** |
| `treasury-value-5y` | Each quarter, hold ZN and ZB while DGS10 is above its value 1,260 days before, else bills | 2000–2026 | −0.12 | −0.01 (ZN and ZB) | −15.8% | **rejected** |
| `ief-real-yield-cpi` | Each quarter, hold IEF while DGS10 less 12-month CPI inflation is above its 5-year mean, else bills | 2002–2026 | +0.15 | +0.17 (IEF) | −9.9% | **rejected** |

`ief-announcement-day` holds IEF on payroll and PPI days and does not read the yield. Its `wanted` block names DGS10 with a duration model as a better source. It is rejected, with a net Sharpe ratio of −1.44.

What they found:

- **The yield as a gate on Treasuries did not pay.** Each of the three Treasury rules was rejected. `treasury-curve-carry` had a higher Sharpe ratio than holding IEF and TLT, and was rejected even so. DGS10 was above DTB3 on 86% of the days from August 2002. So the rule held duration 86% of the time and differed little from holding it.
- **The term spread as a gate on SPY is a candidate, but not better than SPY.** The three SPY rules give net Sharpe ratios of +0.45 to +0.55, against +0.57 for SPY. Their labels come from their own scores, not from an excess over SPY. `equity-premium-timing` also lost less in its worst fall than SPY did.
- **Portfolios.** `equity-premium-timing` is a sleeve of seven portfolios. Six are candidates: `inverse-volatility`, `inverse-volatility-four-assets`, `hierarchical-risk-parity`, `hrp-long-trend-four-sleeves`, `shrunk-min-variance` and `equities-quarterly-invvol`. `fx-daily-cross-asset-invvol` is rejected.
- **Families.** `equity-premium-timing-sized` and `equity-premium-combination` belong to `equity-premium-timing`. `ief-real-yield-cpi` belongs to `ief-real-yield-value`.

**Earlier draws.** `draw-1204060537` and `draw-1209051627` named `equity-premium-timing`. `draw-1202132627`, `draw-1202152524` and `draw-1203074115` named `treasury-value-5y`. `draw-1210133341` named `treasury-curve-carry`, and `draw-1203152249` named `ief-announcement-day`. This draw, `draw-1212063232`, is the first research draw for the series.

## 7. This quarter

### The quarter's news

The quarter began on 2026-10-01 with the yield at 5.24%, after 5.29% on 2026-09-30. The yield rose to 5.31% on 2026-10-05, and fell to 4.84% on 2026-11-05, the quarter's low. On 2026-12-10 it was 4.93%, 36 basis points below the end of September.

The yield is quoted at about 3:30 p.m. Eastern Time (section 1). So news at 8:30 a.m. or at 2:00 p.m. is in the same day's value. The changes below come from the store. The `IEF` returns come from `scripts/ticker_news.py IEF`. Each one is the whole day's, so it holds all the day's other news too.

| Date | Event | Change in DGS10 | `IEF` that session | Less `SPY` |
| --- | --- | ---: | ---: | ---: |
| 2026-10-22 | No scheduled release in this report's sources | −0.17 | +1.08% | +2.26% |
| 2026-10-28 | FOMC holds the range at 3-3/4 to 4%, 2:00 p.m. | +0.06 | −0.27% | −0.62% |
| 2026-11-06 | October payrolls, 8:30 a.m. | +0.02 | −0.12% | −0.43% |
| 2026-11-10 | October CPI, 8:30 a.m. | +0.10 | −0.86% | −0.49% |
| 2026-11-12 | New 30-year bond auction, with no value in the store for 11 November | +0.12 | −0.80% | −0.45% |
| 2026-12-04 | November payrolls, 8:30 a.m. | −0.07 | +0.54% | +2.04% |
| 2026-12-09 | FOMC raises the range to 4 to 4-1/4%, 2:00 p.m. | −0.09 | +0.43% | +0.38% |
| 2026-12-10 | November CPI, 8:30 a.m. | +0.01 | +0.28% | +3.22% |

- **The Fed.** On 2026-10-28 the FOMC kept the target range at 3-3/4 to 4%, by 10 votes to 2. Cook and Hammack dissented, for a rise of 1/4 point (https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm). On 2026-12-09 it raised the range "by 1/4 percentage point to 4 to 4-1/4 percent", by 12 votes to 0 (https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm). The implementation note of October kept the rollover of all maturing Treasuries and the purchases of bills (https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a1.htm). The note of December kept them too (https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a1.htm). The yield rose 6 basis points on the hold, and fell 9 on the rise.
- **Data.** The payroll dates are from the BLS schedule (https://www.bls.gov/schedule/news_release/empsit.htm). The CPI dates are from its CPI schedule (https://www.bls.gov/schedule/news_release/cpi.htm). This report did not read the releases themselves, so it gives no figure from them.
- **The largest day.** The fall of 17 basis points on 2026-10-22 was the largest daily change of 2026. No source that this report read gives its cause.
- **Sentiment:** not applicable. `gdelt` has no series for `DGS10` or for `IEF`.

### Ahead

From 2026-12-10 to the end of 2027Q1 (2027-03-31):

- **Daily values.** FRED gives 2026-12-14 as the next release (https://fred.stlouisfed.org/series/DGS10). The H.15 release is not posted on holidays or when the Board is closed (https://www.federalreserve.gov/releases/h15/). This report read no list of the Board's holidays, so it gives no dates.
- **The Fed.** FOMC meetings on 2027-01-26 to 27 and 2027-03-16 to 17. The March meeting has new economic projections (https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm).
- **Data.** Payrolls on 2027-01-08, 2027-02-05 and 2027-03-05, and CPI on 2027-01-13, 2027-02-11 and 2027-03-10, each at 8:30 a.m. (the BLS schedules above).
- **The rules.** `treasury-curve-carry` acts at the start of January. DGS10 was above DTB3 on each of the quarter's 48 days in the store, by 0.66 to 1.27 points. So it holds IEF and TLT unless the curve inverts. The quarterly rules act at the start of January on the yield known then.

This report found no notice of a change to the Treasury's method or of a benchmark revision.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`. The project has already tried the yield as a gate on Treasuries three times, and each was rejected. A new rule adds to that search.

- **Time Treasuries with the Cochrane–Piazzesi factor.** `../literature/bond-risk-premia.md` gives the rule, and #659 plans it. The registry has `DGS1`, `DGS2`, `DGS3`, `DGS5` and `DGS10`, which give par yields, not the forward rates of the paper. Fit the factor on the last ten years each quarter, and hold `IEF` while its forecast of the excess return is above zero, else bills. Refuted if the net Sharpe ratio is not above that of `IEF` over the same span, or if the deflated Sharpe ratio fails. `data_through: 2026-12-10`.
- **Hold duration only when the yield is calm.** The size of the daily change has an autocorrelation of 0.278, and on average the yield fell in the most turbulent condition (section 4). Size `IEF` to a volatility target from the yield's own 63-day spread of changes, times its duration. This is a description, not a finding, and `../literature/expected-returns-ilmanen.md` treats volatility timing as its own premium. Refuted if the net Sharpe ratio is not above that of `IEF`. `data_through: 2026-12-10`.
- **Test the suggested edge from DGS10 to crude oil.** The build as of 2020-01-01 suggests that DGS10 predicts `CL` two days later with a negative sign (section 4). Hold `CL` short for two days after a rise of the yield above a threshold fixed before the test, else bills. The spec names the edge with `graph: all-2020-01-01` and `published: 2020-01-01`. Refuted if the result after 2020 is not above zero, or if the deflated Sharpe ratio fails. `data_through: 2026-12-10`.
- **Read the yield two days late in daily rules.** A daily rule on DGS10 sees the yield of two days before (section 3). Compare a daily `IEF` rule on DGS10 with the same rule on `IEF`'s own price, which is known at the close. This is a harness check, not a strategy. Refuted as a problem if the two rules' daily positions differ on fewer than 5% of the days. `data_through: 2026-12-10`.
