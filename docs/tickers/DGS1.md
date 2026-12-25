---
ticker: DGS1
written: 2026-12-19T09:00:28Z
quarter: 2026Q4
data_through: 2026-12-17
driver: ""
summary: >-
  The yield of a one-year US Treasury at constant maturity, in percent, read from FRED.
  Nobody can trade it. It is the rung of the curve that follows the Fed's next few
  decisions, and our copy has every business day from 1962. This quarter it rose to
  4.73%, its highest since July 2024, while the ten-year yield fell, so the curve from
  one to ten years nearly flattened. Both strategies that read it, two trials of the
  Cochrane–Piazzesi bond factor, were rejected.
sources:
  - "Registry dataset fred, series DGS1 (16,225 daily values, 1962-01-02 to 2026-12-17, with ALFRED's vintages from 2005-06-29)"
  - "Registry dataset fred, series DGS2, DGS3MO, DGS10 and DTB3, read from the local store on 2026-12-19 for the spreads in sections 4 and 7"
  - "Registry dataset macro-calendar, series fomc.statement, release.10 and release.50"
  - registry/tickers/DGS1.yaml
  - registry/datasets/fred.yaml
  - registry/datasets/macro-calendar.yaml
  - registry/graphs/suggested-edges.json
  - open_familyoffice/evaluation/conditions.py
  - "backtests/bond-risk-premia.json and backtests/ief-cochrane-piazzesi.json"
  - "scripts/ticker_profile.py DGS1 and scripts/ticker_news.py DGS1, run on 2026-12-19"
  - papers/graph-multileg-sprt/README.md
  - docs/tickers/DGS10.md
  - docs/tickers/DTB3.md
  - docs/tickers/KALSHI-FED.md
  - docs/literature/fred-api-point-in-time.md
  - docs/literature/bond-risk-premia.md
  - docs/literature/campbell-sunderam-viceira-bonds.md
  - docs/literature/carry.md
  - docs/literature/expected-returns-ilmanen.md
  - docs/literature/pre-fomc-drift.md
---

## 1. What it is

`DGS1` is the market yield on US Treasury securities at one-year constant maturity, in percent (`registry/tickers/DGS1.yaml`). FRED, of the Federal Reserve Bank of St. Louis, republishes it each business day (`registry/datasets/fred.yaml`). It is a yield, not an asset, so nobody can trade it. It has no venue, cost or tax. The registry has no instrument that holds one-year Treasuries: no ETF of one-to-three-year notes and no two-year note future. `DTB3` (three-month bills) and `DGS2` (two years) are its nearest registered neighbours.

**Method.** `DGS1` is one of the constant-maturity yields of the Fed's H.15 release, the same family as `DGS10`. `DGS10.md` section 1 gives the method from the Treasury's and the Fed's pages. Each trading day, the Treasury fits a par yield curve to indicative bid-side quotes of the most recently auctioned securities. The Federal Reserve Bank of New York collects those quotes at or near 3:30 p.m. Eastern Time. Since 6 December 2021, the fit uses a monotone convex method. So `DGS1` is the yield that a new one-year security would pay at par, read off that curve. It is not the yield of one bill, and it is a bond-equivalent yield. `DTB3` is a discount rate (`DTB3.md`), so the two use different bases.

**Release.** The Fed posts the H.15 release each weekday, but not on holidays or on days when the Board does not open (`DGS10.md` section 1). In our store, most values since 2010 became known two days after their date (section 3).

**Revisions.** The store holds seven dates with more than one value in 65 years (section 3). The series is not seasonally adjusted.

## 2. Who runs it

Not applicable. The series is untradable. The US Treasury fits the yield curve. The Board of Governors of the Federal Reserve System publishes the value on its H.15 release, and FRED republishes it (section 1).

## 3. The data

The one registered source is `fred`, symbol `DGS1`: 16,225 daily values from 1962-01-02 to 2026-12-17. The fetcher asks ALFRED for every vintage, and marks each value as known from the day after its vintage date (`registry/datasets/fred.yaml`, `../literature/fred-api-point-in-time.md`).

- **Point in time before 2005.** ALFRED's first vintage of the series is 2005-06-29. It holds 10,830 values, every value up to then. So the store marks each value before mid-2005 as known only from 2005-06-29 (27 more from 2005-12-21 and 5 from 2005-07-07). A rule that reads the series as known at each date sees no value before then. Both strategies in section 6 start after 2005, so this does not touch them.
- **Release lag.** Since 2010, 2,844 values became known two days after their date. 377 became known after three days, 659 after four, 308 after five, and 52 after six or seven. Two became known after one day. Four to seven days are weekends and holidays. So a daily rule that reads the yield at a close sees the yield of two days before.
- **Revisions.** Seven dates have more than one value. Three are from the first vintages of 2005: 1982-12-31 with no change, 1991-07-24 from 6.29 to 6.28 in 2020, and 1998-08-28 from 4.963 to 4.96. Four are corrections within days or weeks. In 2008, 2008-05-28 went from 2.11 to 2.21 and 2008-05-29 from 2.17 to 2.16. In 2019, 2019-02-26 went from 2.56 to 2.55 and 2019-02-27 from 2.55 to 2.54. The 2008 correction of 10 basis points is the one large one.
- **Gaps.** The numbers block finds no gap over seven days. The longest spacing is five days, from 1971-02-11 to 1971-02-16. Federal holidays have no value, such as 2026-11-11.
- **A quote, not a trade.** The inputs are indicative bid-side quotes at about 3:30 p.m. (section 1). The changes are in percentage points of yield, not returns. A one-year security's return over a day is about minus one times the change, plus its carry. So a move of 10 basis points is about 0.1% of price.
- **No zero bound in the data.** The lowest value is 0.04% on 2021-05-21. The yield was at or below 0.25% on 1,515 days from 2010-08-06 to 2021-12-01. In those years its daily changes were small because the policy rate stayed near zero, not because the market was calm.

**What our copy cannot show, and better sources:**

- **Zero-coupon yields and forward rates** (Federal Reserve Board, Gürkaynak, Sack and Wright curve, free, medium). `ief-cochrane-piazzesi` names it in `wanted`: the one-year forward rates of `../literature/bond-risk-premia.md` need zero-coupon prices, not par yields.
- **A tradable one-to-three-year Treasury instrument** (an ETF of short Treasuries or the two-year note future, free daily prices, medium). Without one, no rule can hold the risk that `DGS1` measures. A rule on `DGS1` must trade `IEF`, `TLT` or bills.
- **The one-year bill auction** (the 52-week bill in `macro-calendar`'s Treasury auctions, free, low). The local store holds only the 10-, 20- and 30-year auctions. The 52-week auction's high rate is a traded yield on the same rung.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py DGS1` through 2026-12-17. They describe the past and test nothing. The changes are in percentage points of yield from one business day to the next.

- **History:** 16,225 values and 16,224 changes, from 1962-01-02 to 2026-12-17, one each business day.
- **Changes:** the mean change is +0.0001 points a day, and the standard deviation is 0.0785 points, about 8 basis points. That is more than `DGS10`'s 0.0647 (`DGS10.md`), because the short end moved much more around 1980.
- **Largest fall:** 17.27 points, from 17.31% on 1981-09-03, the highest value, to 0.04% on 2021-05-21, the lowest. For a yield, the "loss" of the numbers block is a fall of the yield, which was a gain for holders of bonds. The yield has not gone back to 17.31%.
- **Shape:** the skew is −0.23 and the kurtosis 31.59, against 3 for a normal distribution and 12.08 for `DGS10`. The Hill exponents are 1.96 ± 0.07 for falls and 2.01 ± 0.07 for rises. So the tails are heavy and about even, heavier than at ten years.
- **Autocorrelation:** 0.107 at lag 1, 0.021 at lag 5 and 0.016 at lag 21, with a standard error of 0.008. The size of the change correlates much more: 0.372 at lag 1, 0.382 at lag 5 and 0.341 at lag 21. So a calm or a turbulent month tends to continue. The lag-1 correlation of the direction is small but nearly twice `DGS10`'s 0.063.
- **Day of week and month:** Monday's mean change is +0.009 ± 0.002 points, and the other days are between −0.004 and 0.000. A Monday change spans the weekend. October has the lowest monthly mean, −0.004 ± 0.002, and February the highest, +0.005 ± 0.002. This report reads no season into these. They are 17 comparisons on one history.
- **Market conditions:** the conditions come from VIX and the 2-to-10-year spread (`open_familyoffice/evaluation/conditions.py`), so they start in 1990 and cover 8,997 days. Condition 1 is the calmest by those factors. The standard deviation of the change is 0.025 points in condition 1, 0.050 in condition 2, 0.063 in condition 3 and 0.045 in condition 4. The mean change is +0.001 to +0.002 points in conditions 1 and 2, and −0.002 ± 0.002 and −0.003 ± 0.001 in conditions 3 and 4. So on average the yield fell in the two turbulent conditions.
- **Benchmarks:** the change has a correlation of −0.404 with `AGG`'s return on the same day. Its beta is −4.99 ± 0.95, much less than `DGS10`'s −13.24. The correlation is +0.129 with `SPY`, −0.146 with `GLD` and −0.015 with `BTC-USD`.
- **Its neighbours on the curve.** Since 1990, the daily change of `DGS1` has a correlation of 0.849 with that of `DGS2`, 0.628 with `DGS10`, 0.578 with `DGS3MO` and 0.569 with `DTB3`. This report computed these from the store. So `DGS1` moves most with the two-year yield, and less with bills than with the ten-year yield.
- **Dependency graph:** the latest build has no usable edge. The build as of 2020-01-01 suggests twelve edges from `DGS1`, all with a negative sign, by Granger tests on daily data (`registry/graphs/suggested-edges.json`). Four point to utilities: `NEE` and `ETR` at lag 1, `AEP` at lag 3 and `EXC` at lag 5. Five point to consumer, health and telecom stocks: `MCD`, `MO`, `TGT`, `LLY` and `T`, each at lag 1. Three point to financials: `AXP` at lag 1, `AIG` at lag 3 and `WFC` at lag 4. The smallest q is 3.0e-13 for `NEE`. That build saw no data after 2019. `papers/graph-multileg-sprt/README.md` tested one motif built on `DGS1`, `common_driver:NEE_vs_AEP`. Its weekly Sharpe ratio after 2020-01-01 was −1.32 for one leg and −1.53 with the SPRT scale, against −1.50 for the random median.

**The spread of the daily change** was 0.060 points from 1962 to 1978 and 0.168 from 1979 to 1987. It was 0.053 from 1988 to 2007, 0.032 from 2008 to 2019, and 0.049 from 2020. This report computed each spread from the store, by date.

**Regimes behind the chart.** This report read no source on the causes of these moves, so it gives their dates, not their causes.

- **1962 to 1981, the rise.** The yield went from 3.22% at the start to 17.31% on 1981-09-03. All ten of the largest daily rises and nine of the ten largest falls came from 1979 to 1982. The largest rise was +1.10 points on 1981-07-20, and the largest fall −1.08 on 1980-12-19. In 1980 alone the yield went from 16.47% on 1980-03-26 to 7.63% on 1980-06-13 and back to 13.86% at the year's end.
- **1981 to 2008, the fall in steps.** The one large fall outside 1979 to 1982 was −0.83 points on 1987-10-20. The yield fell from 6.09% at the start of 2000 to 1.93% on 2001-11-07. It rose from 1.15% in March 2004 to 5.30% on 2006-06-26. It fell from 3.17% at the start of 2008 to 0.34% on 2008-12-30.
- **2008 to 2021, near zero.** Apart from a rise to 2.74% on 2018-11-07, the yield stayed low. It reached its lowest value, 0.04%, on 2021-05-21.
- **2022 to 2023, the rise back.** The yield went from 0.38% on 2022-01-04 to 4.80% on 2022-11-07, and to 5.49% on 2023-09-27.
- **2024 to 2026.** The yield fell to 3.47% at the end of 2025 and to 3.40% on 2026-02-10, the year's low. It then rose to 4.73% on 2026-12-17, the year's high and the highest since 2024-07-31. 92.3% of the days since December 2007 had a lower yield.

## 5. What drives it

A one-year yield is close to the mean of the policy rates that investors expect over the next year, plus a small term premium. So it moves on what the market learns about the Fed's next decisions. This is a general frame, and this report read no source that tests it for `DGS1`.

1. **The expected path of the policy rate.** News on inflation and jobs changes the expected decisions, and the decisions themselves update it. Section 7 shows the daily changes on the quarter's releases and decisions. `KALSHI-FED.md` reads the same expectations from prediction markets.
2. **The term premium.** `../literature/bond-risk-premia.md` reviews Cochrane and Piazzesi (2005). One tent-shaped combination of the one-to-five-year forward rates forecasts Treasuries' excess returns over a year. There, the one-year yield is both a predictor and the hurdle. `../literature/campbell-sunderam-viceira-bonds.md` reviews Campbell, Sunderam and Viceira (2017), who use the one-year zero-coupon yield among their measures. They report that transitory expected inflation drives most of that tent factor, and a quarterly R² of only 0.03 for it on three-year bonds.
3. **Carry and roll-down.** `../literature/carry.md` reviews Koijen, Moskowitz, Pedersen and Vrugt (2018). For a bond, carry is the yield spread over the short rate plus the roll-down along the curve. The spread of `DGS1` over bills is the shortest such carry on the registered curve (section 7).

**What the reviews in the repo say about the short end.**

- **The Fed's announcements.** `../literature/pre-fomc-drift.md` reviews Lucca and Moench (2015). They find the drift before the FOMC in stocks, but not in Treasuries or money-market futures.
- **Many premia.** `../literature/expected-returns-ilmanen.md` reviews Ilmanen (2011), who treats the term premium as one premium among about a dozen.
- **Point in time.** `../literature/fred-api-point-in-time.md` explains ALFRED's vintages.

**Literature still to review.** Each has an open review issue:

- **#1333:** Fama and Bliss (1987), on forward rates and bond returns. Its one-year forward rates start from the same rung.
- **#1332:** Campbell and Shiller (1991), on yield spreads and later rates.
- **#1704:** Ludvigson and Ng (2009), on macro factors in bond risk premia.
- **#1578:** Jones, Lamont and Lumsdaine (1998), on macro news and bond volatility.

This report cites no new outside source, so it opened no new issue.

## 6. What the project knows

Two strategies read this series, both trials of one family. The numbers are from the records in `backtests/` on 2026-12-19, net of costs. Each strategy reads the yields as the store knew them at the time.

| Strategy | Rule | Span | Net Sharpe | Benchmark's Sharpe | Largest loss | Verdict |
| --- | --- | --- | ---: | ---: | ---: | --- |
| `bond-risk-premia` | Each month, hold TLT while a 5-year regression on `DGS1`, `DGS2`, `DGS3` and `DGS5` forecasts its price return over a year above `DGS1`, else bills | 2008–2026 | −0.04 | +0.11 (TLT) | −36.5% | **rejected** |
| `ief-cochrane-piazzesi` | The same with a 10-year fit, IEF's total return and IEF | 2013–2026 | −0.07 | −0.08 (IEF) | −13.5% | **rejected** |

What they found:

- **The factor did not time Treasuries.** `bond-risk-premia` earned less than holding TLT. `ief-cochrane-piazzesi` had about the Sharpe ratio of holding IEF, with a smaller largest loss. The harness rejected it even so.
- **`DGS1` has two roles in both rules.** It is one of the four predictors, and divided by 100 it is the hurdle that the forecast must beat. So a rise in `DGS1` both changes the forecast and raises the hurdle.
- **Family.** `ief-cochrane-piazzesi` names `bond-risk-premia` as its family. Its source is `DGS10.md` with `sample_end: 2026-12-10`, so its after-source window holds only a few days. #659 plans the test of the factor from 2004.
- **The graph edges.** No strategy uses any of the twelve suggested edges from `DGS1` (section 4). The one study that used one, `papers/graph-multileg-sprt/README.md`, found a negative Sharpe ratio after 2020.

**Earlier draws.** No earlier draw chose `DGS1`. Fourteen explore draws on the bonds market, from `draw-1212090213` to `draw-1219045337`, carried among their suggestions the Cochrane–Piazzesi idea of `DGS10.md`, which names `DGS1`. This draw, `draw-1219085741`, is the first research draw for the series.

## 7. This quarter

### The quarter's news

From 2026-10-01 to 2026-12-17, our store holds 53 daily values of `DGS1`. The yield ended September at 4.54% (2026-09-30) and fell to 4.44% on 2026-10-01. It fell to the quarter's low of 4.28% on 2026-11-05. It then rose to 4.65% on 2026-11-12, and to 4.73% on 2026-12-17, the quarter's and the year's high. That is 19 basis points above the end of September.

The quotes behind the yield come at about 3:30 p.m. Eastern Time (section 1). So a release at 8:30 a.m. and an FOMC statement at 2:00 p.m. are in the same day's value. The dates and times of the events below come from `macro-calendar` (`fomc.statement`, `release.10` for CPI and `release.50` for payrolls). The decisions come from `DGS10.md` and `KALSHI-FED.md`. The changes come from the store.

| Date | Event (time, ET) | `DGS1` | Change |
| --- | --- | ---: | ---: |
| 2026-10-01 | No scheduled release in `macro-calendar` | 4.44% | −0.10 |
| 2026-10-02 | September payrolls (8:30) | 4.46% | +0.02 |
| 2026-10-14 | September CPI (8:30) | 4.53% | +0.05 |
| 2026-10-22 | No scheduled release in `macro-calendar` | 4.41% | −0.11 |
| 2026-10-28 | FOMC holds the range at 3-3/4 to 4% (14:00) | 4.47% | −0.03 |
| 2026-11-05 | No scheduled release in `macro-calendar` | 4.28% | −0.11 |
| 2026-11-06 | October payrolls (8:30) | 4.33% | +0.05 |
| 2026-11-10 | October CPI (8:30) | 4.56% | +0.18 |
| 2026-11-20 | No scheduled release in `macro-calendar` | 4.51% | −0.11 |
| 2026-12-04 | November payrolls (8:30) | 4.67% | −0.04 |
| 2026-12-09 | FOMC raises the range to 4 to 4-1/4% (14:00) | 4.70% | −0.01 |
| 2026-12-10 | November CPI (8:30) | 4.70% | 0.00 |

- **The Fed.** On 2026-10-28 the FOMC kept the target range at 3-3/4 to 4%, by 10 votes to 2. On 2026-12-09 it raised the range by 1/4 point to 4 to 4-1/4% (`DGS10.md`, with the Fed's statements as its sources). `DGS1` fell 3 basis points on the hold and 1 on the rise. It had already risen 44 basis points from the quarter's low by 2026-12-02. On 2026-12-17 it was 48 basis points above the top of the new range. `KALSHI-FED.md` reports that Kalshi's last trades priced a third rise in January 2027.
- **The largest day.** The quarter's largest change was +0.18 points on 2026-11-10, the day of October's CPI. It was the largest daily rise since +0.20 on 2025-04-09. The day before, 2026-11-09, `DGS1` rose 5 basis points with no scheduled release. This unattended run did not read the BLS releases, so it gives no CPI figure.
- **Falls with no release.** Each of the quarter's four falls of 10 basis points or more came on a day with no scheduled release in `macro-calendar`. This report read no source on their causes and gives none.
- **The curve flattened.** From 2026-09-30 to 2026-12-17, `DGS10` less `DGS1` narrowed from +0.75 points to +0.26, with a low of +0.17 on 2026-12-14. `DGS2` less `DGS1` narrowed from +0.34 to +0.02 on 2026-12-16, and was 0.00 on 2026-12-15. `DGS1` less `DGS3MO` stayed between +0.11 and +0.39. So the short end rose and the long end fell, as `DTB3.md` also found to 2026-12-10.
- **Sentiment:** not applicable. `gdelt` has no series for `DGS1` (`scripts/ticker_news.py DGS1`).

### Ahead

From 2026-12-17 to the end of 2027Q1 (2027-03-31):

- **Daily values.** The Fed posts the H.15 release each business day, except holidays and days when the Board does not open (`DGS10.md`). This unattended run read no list of the Board's holidays, so it gives no dates.
- **The Fed.** `macro-calendar` `fomc.statement` gives two scheduled decisions in 2027Q1: 2027-01-27 at 14:00 ET, and 2027-03-17 at 14:00 ET with a Summary of Economic Projections.
- **Data.** `DGS10.md` gives the BLS dates for payrolls (2027-01-08, 2027-02-05 and 2027-03-05) and CPI (2027-01-13, 2027-02-11 and 2027-03-10), each at 8:30 a.m.
- **The rules.** `bond-risk-premia` and `ief-cochrane-piazzesi` act at the start of each month on the yields known then. With `DGS1` at 4.73%, the forecast must beat a hurdle of 4.73% a year to hold duration.

The project's files hold no notice of a change to the Treasury's method or of a benchmark revision.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history to `data_through`, so a test counts as a trial in its family and splits at `data_through`. The project has already tried the Cochrane–Piazzesi factor twice on `DGS1`, and the harness rejected both. A new rule adds to that search.

- **Hold duration when the curve from one to ten years is steep.** `../literature/carry.md` defines bond carry as the yield spread over the short rate plus the roll-down. `treasury-curve-carry` uses `DGS10` less `DTB3` and held duration 86% of the time (`DGS10.md`). A spread over `DGS1` is narrower and was near zero this quarter, so it would switch more often. Rule: each month, hold `IEF` while `DGS10` less `DGS1` is above its trailing five-year median, else bills. It is a trial in the `treasury-curve-carry` family. Refuted if the net Sharpe ratio is not above that of `IEF` over the same span, or if the deflated Sharpe ratio fails. `data_through: 2026-12-17`.
- **Test the suggested edge from `DGS1` to `NEE`.** The build as of 2020-01-01 suggests that a rise in `DGS1` predicts a fall in `NEE` one day later, with q = 3.0e-13 (section 4). Rule: hold `NEE` short for one session after `DGS1` rises by more than one trailing 252-day standard deviation, else bills. The spec names the edge with `graph: all-2020-01-01` and `published: 2020-01-01`, and reads `DGS1` with its two-day release lag (section 3). `papers/graph-multileg-sprt/README.md` already found a negative Sharpe ratio after 2020 for a motif on this edge, so the prior is against it. Refuted if the net return after 2020-01-01 is not above zero, or if the deflated Sharpe ratio fails. `data_through: 2026-12-17`.
- **Hold duration only when the short rate is calm.** The size of the daily change has an autocorrelation of 0.372 at lag 1 and 0.341 at lag 21. On average the yield fell in the turbulent conditions (section 4). Rule: each month, hold `IEF` while the 63-day spread of `DGS1`'s daily changes is below its trailing 252-day 75th percentile, else bills. `DTB3.md` proposes the same rule on `DTB3`, so the two are one family. `../literature/expected-returns-ilmanen.md` treats volatility timing as its own premium. Refuted if the net Sharpe ratio is not above that of `IEF`, or if the deflated Sharpe ratio fails. `data_through: 2026-12-17`.
- **Replace the hurdle, keep the forecast.** In `ief-cochrane-piazzesi`, `DGS1` is both a predictor and the hurdle (section 6). Rule: the same forecast as `ief-cochrane-piazzesi`, with a hurdle of `DTB3` in place of `DGS1`, as a third trial in the `bond-risk-premia` family. Source: `../literature/bond-risk-premia.md`. The paper takes the excess over the one-year yield because it holds for a year, but the rule rebalances each month into bills, which earn `DTB3`. Refuted if the net Sharpe ratio is not above that of `IEF` and of `ief-cochrane-piazzesi`, or if the deflated Sharpe ratio fails across three trials. `data_through: 2026-12-17`.
