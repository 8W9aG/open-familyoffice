---
ticker: DGS2
written: 2026-12-21T04:42:00Z
quarter: 2026Q4
data_through: 2026-12-17
driver: ""
summary: >-
  The yield of a two-year US Treasury note at constant maturity, in percent, read from FRED.
  Nobody can trade it. It tracks expectations for the Federal Reserve's policy path over the
  next two years, and our copy runs every business day from June 1976. This quarter it traded
  between 4.46% and 4.88% while the curve from two to ten years narrowed to 0.14 points. Most
  strategies that read it were rejected, while a gold shock-exit rule is a candidate and a
  Kalshi payrolls rule is in paper trade.
sources:
  - "Registry dataset fred, series DGS2 (12,633 daily values, 1976-06-01 to 2026-12-17, with ALFRED's vintages from 2005-06-29)"
  - "Registry dataset fred, series DTB3, DGS3MO, DGS1, DGS3, DGS5 and DGS10, read from the local store on 2026-12-21 for the correlations and spreads in sections 4 and 7"
  - "Registry dataset macro-calendar, series fomc.statement, release.10 and release.50"
  - registry/tickers/DGS2.yaml
  - registry/datasets/fred.yaml
  - registry/datasets/macro-calendar.yaml
  - registry/graphs/suggested-edges.json
  - open_familyoffice/evaluation/conditions.py
  - "backtests/*.json for the strategies and portfolios in section 6"
  - "scripts/ticker_profile.py DGS2 and scripts/ticker_news.py DGS2, run on 2026-12-21"
  - papers/kalshi-payrolls-two-year-yield/README.md
  - papers/gold-real-yield-shock-exit/README.md
  - papers/graph-multileg-sprt/README.md
  - docs/tickers/DGS1.md
  - docs/tickers/DGS10.md
  - docs/tickers/DTB3.md
  - docs/tickers/KALSHI-FED.md
  - docs/literature/fred-api-point-in-time.md
  - docs/literature/bond-risk-premia.md
  - docs/literature/campbell-sunderam-viceira-bonds.md
  - docs/literature/carry.md
  - docs/literature/expected-returns-ilmanen.md
  - docs/literature/pre-fomc-drift.md
  - https://fred.stlouisfed.org/series/DGS2
  - https://www.federalreserve.gov/releases/h15/
  - https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/treasury-yield-curve-methodology
  - "Samuel G. Hanson and Jeremy C. Stein (2015), Monetary Policy and Long-Term Real Rates, Journal of Financial Economics 115(3), 429-448"
  - "Refet S. Gürkaynak, Brian Sack and Eric T. Swanson (2005), Do Actions Speak Louder Than Words? The Response of Asset Prices to Monetary Policy Actions and Statements, International Journal of Central Banking 1(1), 55-93"
  - "Eric T. Swanson and John C. Williams (2014), Measuring the Effect of the Zero Lower Bound on Medium- and Longer-Term Interest Rates, American Economic Review 104(10), 3154-3185"
---

## 1. What it is

`DGS2` is the market yield on US Treasury securities at two-year constant maturity, quoted on an investment basis (`registry/tickers/DGS2.yaml`, [FRED DGS2](https://fred.stlouisfed.org/series/DGS2)). FRED reports it in percent, daily, not seasonally adjusted. The Board of Governors of the Federal Reserve System publishes it on the H.15 release of selected interest rates. It is a yield, not an asset, so nobody can trade it. It has no venue, cost or tax. The registry has no tradable instrument for two-year Treasuries: no short-Treasury ETF and no two-year note future. `AGG`, `IEF`, `TLT`, `ZN` and `ZB` are the registered Treasury and bond instruments, all at longer durations.

**Method.** `DGS2` belongs to the constant-maturity family of the H.15 release (`DGS10.md` section 1, [Federal Reserve H.15](https://www.federalreserve.gov/releases/h15/)). Each trading day, the US Treasury fits a par yield curve to indicative bid-side quotes for the most recently auctioned securities. The Federal Reserve Bank of New York collects those quotes at or near 3:30 p.m. Eastern Time. Since 6 December 2021, the Treasury uses a monotone convex method in place of a quasi-cubic Hermite spline ([Treasury yield curve methodology](https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/treasury-yield-curve-methodology)). Each value estimates what a new two-year note would yield at par, rather than the traded yield of one specific issue.

**Release.** The Treasury usually posts the daily curve by 6:00 p.m. Eastern Time (`DGS10.md` section 1). The Fed posts the H.15 release Monday through Friday at 4:15 p.m. Eastern Time, except on holidays or Board closures. FRED then republishes the series. In our store, most values since 2010 became known two calendar days after their date (section 3).

**Revisions.** Both FRED and the Treasury note that published curve values can change (`DGS10.md` section 1). Our store holds five dates with more than one vintage in 50 years (section 3). The series is not seasonally adjusted.

## 2. Who runs it

Not applicable. The series is untradable. The US Department of the Treasury fits the daily par yield curve. The Board of Governors of the Federal Reserve System publishes the constant-maturity yield on its H.15 release (section 1). FRED, at the Federal Reserve Bank of St. Louis, republishes it.

## 3. The data

The one registered source is `fred`, symbol `DGS2`: 12,633 daily values from 1976-06-01 to 2026-12-17. That starts 14 years later than `DGS1` and `DGS10` (both 1962-01-02). The fetcher pulls every ALFRED vintage and marks each value as known from the day after its vintage date (`registry/datasets/fred.yaml`, `../literature/fred-api-point-in-time.md`).

- **Point in time before 2005.** ALFRED's first vintage of `DGS2` is 2005-06-29. It holds 7,260 values, every observation from 1976-06-01 up to then. A rule that reads the series strictly as known sees no value before 2005-06-29 unless the harness backfills earlier release dates. Two strategies in section 6 (`ief-jobless-claims-easing` and `gold-two-year-yield-shock-exit`) start before mid-2005. Only four pre-2005 dates carry a later vintage: three tiny rounding edits and one unchanged duplicate. So reading pre-2005 values on their own date approximates the original H.15 prints if ALFRED's first snapshot kept them.
- **Release lag.** Since 2010, 2,843 values became known two days after their date, 377 after three days and 659 after four. Another 309 became known after five days, 52 after six or seven, and 2 after one day. Four- to seven-day lags span weekends and federal holidays. A daily rule that acts at a session close sees the yield from two days earlier, not that day's 3:30 p.m. curve.
- **Revisions.** Five dates in the store carry more than one vintage. Three are tiny edits: 1990-11-21 (7.53 to 7.55 on 2020-07-22), 1994-11-23 (7.181 to 7.18 on 2005-12-07) and 1995-11-29 (5.43 to 5.42 on 2020-07-22). One kept the same value: 1982-12-31 (9.48 on 2005-06-29 and 2006-02-08). The one large revision is 2008-05-28: 2.34 on 2008-05-31 revised to 2.62 on 2008-06-06, a 28-basis-point jump.
- **Gaps.** The numbers block reports zero gaps longer than seven days. The longest spacing is five calendar days, from 1978-05-26 to 1978-05-31. Federal holidays have no observation, such as 2026-11-11.
- **A quote, not a traded return.** The series is an indicative bid-side yield at about 3:30 p.m. Eastern Time, not a 4:00 p.m. traded close. Daily changes are in percentage points of yield. A two-year note's daily return is roughly minus its modified duration (just under two years) times the yield change, plus carry.
- **Zero lower bound compression.** The lowest value in the store is 0.09% on 2021-02-05. The yield sat at or below 0.25% on 551 business days (2011-08-09 to 2021-09-22). It sat at or below 0.50% on 1,305 days (2010-08-06 to 2021-11-26). Fixed basis-point thresholds behave differently near zero than in higher-rate regimes.

**What our copy cannot show, and better sources:**

- **A tradable two-year Treasury instrument** (a short-Treasury ETF such as SHY or the CME two-year note future ZT, free daily prices, medium). Without one, rules on `DGS2` cannot hold two-year duration and must trade `IEF`, `TLT`, `GLD`, commodities or Kalshi contracts.
- **Zero-coupon yields and forward rates** (Federal Reserve Board, Gürkaynak, Sack and Wright curve, free, high). `ief-cochrane-piazzesi`, `ief-jobless-claims-easing` and `ief-macro-momentum` list it in `wanted` to build clean forward rates and extend bond returns back to 1961.
- **Two-year Treasury note auction results** (`macro-calendar` `auction.note-2y` and `result.note-2y`, free, low). The ticker registry holds 10-, 20- and 30-year auction tickers (`AUCTION-NOTE-10Y`, `AUCTION-BOND-20Y`, `AUCTION-BOND-30Y`), but no two-year note auction ticker.

## 4. How it behaves

These figures come from `scripts/ticker_profile.py DGS2` through 2026-12-17. They describe the historical record and test no hypothesis. Daily changes are in percentage points of yield.

- **History:** 12,633 daily values and 12,632 changes from 1976-06-01 to 2026-12-17, one each business day.
- **Changes:** the mean daily change is −0.0002 points, and the period standard deviation is 0.0797 points (about 8.0 basis points). That matches `DGS1`'s 0.0785 (`DGS1.md`) and exceeds `DGS10`'s 0.0647 (`DGS10.md`), because the short end swung wider around 1979–1982.
- **Largest fall:** 16.86 points, from the all-time high of 16.95% on 1981-09-08 to the all-time low of 0.09% on 2021-02-05, unrecovered. For a yield, a fall is a capital gain for bondholders.
- **Shape:** skew is −0.42 and kurtosis is 21.20 (against 3 for a normal distribution, 12.08 for `DGS10` and 31.59 for `DGS1`). Tail weight is heavy and roughly symmetric, with Hill exponents of 2.21 ± 0.09 on the lower tail and 2.32 ± 0.09 on the upper tail.
- **Autocorrelation:** raw daily changes have autocorrelation of 0.081 at lag 1, 0.016 at lag 5 and 0.009 at lag 21 (Bartlett IID SE 0.009). Absolute changes persist far more strongly: 0.290 at lag 1, 0.308 at lag 5 and 0.247 at lag 21. Volatility clusters across weeks and months, while direction persists only weakly from one day to the next.
- **Day of week and month:** Monday's mean change is +0.006 ± 0.002 points, against −0.003 to −0.001 on Tuesday through Friday. By month, February has the highest mean (+0.007 ± 0.003) and October and November the lowest (−0.002 ± 0.003). These are 17 descriptions on one history, not seasonal rules.
- **Market conditions:** the four conditions come from `VIXCLS` and `T10Y2Y` (`open_familyoffice/evaluation/conditions.py`), covering 8,997 days from 1990. Because `T10Y2Y` is `DGS10` less `DGS2`, the yield enters the condition definition itself. Daily change volatility rises from 0.039 points in condition 1 (calmest) to 0.060 in condition 2, 0.072 in condition 3 and 0.059 in condition 4. The mean change shifts from +0.002 ± 0.001 in condition 1 to −0.004 ± 0.001 in condition 4. On average, the two-year yield fell during the most turbulent state.
- **Benchmarks:** daily changes correlate −0.599 with `AGG` (beta −9.67 ± 1.18) and +0.171 with `SPY` (beta +0.81 ± 0.10). They correlate −0.200 with `GLD` (beta −0.89 ± 0.11) and −0.016 with `BTC-USD` (beta −0.02 ± 0.03). Its bond-index correlation sits between `DGS1` (−0.404) and `DGS10` (−0.756). Its negative correlation with gold is slightly stronger than either neighbour.
- **Neighbours on the curve:** across 9,246 common business days since 1990, daily changes in `DGS2` correlate 0.951 with `DGS3` and 0.899 with `DGS5`. They correlate 0.849 with `DGS1`, 0.787 with `DGS10`, 0.409 with `DGS3MO` and 0.401 with `DTB3`. `DGS2` moves much more closely with intermediate notes than with three-month bills.
- **Dependency graph:** the latest build has no usable edge. In the 2020-01-01 build (`registry/graphs/suggested-edges.json`), daily Granger tests suggest eight negative edges out of `DGS2`. Four point to utilities: `NEE` (lag 1, q = 7.0e-13), `ETR` (lag 2, q = 1.7e-10), `AEP` (lag 1, q = 1.1e-08) and `EXC` (lag 1, q = 1.2e-06). Two point to defensive stocks: `PG` (lag 1, q = 5.5e-05) and `JNJ` (lag 1, q = 2.3e-04). Two more point to `AIG` (lag 3, q = 2.4e-04) and WTI crude `CL` (lag 1, q = 3.5e-04). That build saw no data after 2019. `../../papers/graph-multileg-sprt/README.md` tested one motif on `DGS2`, `common_driver:NEE_vs_ETR`. After 2020-01-01 its Sharpe ratio was −1.15 for one leg and −1.49 with smooth SPRT scaling, against −1.52 for random shifts (p = 0.41).

**Subperiod volatility** (standard deviation of daily changes from the store) was 0.051 points in 1976–1978 and 0.145 in 1979–1987. It was 0.062 in 1988–2007, 0.044 in 2008–2019 and 0.062 from 2020 through 2026-12-17.

**Regimes behind the chart.** This section gives dates and levels from the store without inferring causes beyond sourced events in sections 5 and 7.

- **1976 to 1981, the climb.** The series opens at 7.26% on 1976-06-01, dips to 5.31% on 1976-12-03, and climbs to 16.95% on 1981-09-08. All ten largest daily rises (peaking at +0.89 on 1981-07-20) came between 1979 and 1982. Nine of the ten largest falls (led by −0.84 on 1980-12-19) came in the same span. In 1980 alone the yield dropped from 15.36% (1980-03-24) to 8.36% (1980-06-17) before ending the year at 13.06%.
- **1981 to 2008, the stepped decline.** The one top-ten daily fall outside 1979–1982 was −0.84 points on 1987-10-20, tied for the largest drop in the record. The yield fell from 6.93% (2000-05-18) to 1.10% (2003-06-13) and rose to 5.29% (2006-06-28). It then dropped from 5.10% (2007-06-14) to 0.65% on 2008-12-16.
- **2009 to 2021, near zero.** Outside a climb to 2.98% on 2018-11-08, the yield stayed low for over a decade, touching 0.09% on 2021-02-05.
- **2022 to 2023, the rebound.** The yield rose from 0.77% on 2022-01-04 to 5.19% on 2023-10-17.
- **2024 to 2026.** After touching 5.04% on 2024-04-30, the yield eased to 3.41% on 2025-10-16 and 3.38% on 2026-02-27 (the 2026 low). It then climbed to 4.92% on 2026-09-28, its highest print since 2024-05-29 (4.96%) and above 98.2% of days since December 2007. On 2026-12-17 it stood at 4.81%, above 96.7% of days since December 2007.

## 5. What drives it

At two years, a Treasury yield reflects the expected path of the Federal Reserve's policy rate over eight quarters plus a term premium. Because it sits beyond the next meeting yet short of long-run growth uncertainty, researchers use two-year yield moves to measure monetary policy news.

1. **Target actions and forward guidance.** Gürkaynak, Sack and Swanson (2005, #3774) split intraday FOMC surprises into a current target-rate factor and a future policy-path factor. They show that FOMC statements and forward guidance drive two-year and longer yields far more than immediate target changes alone. `KALSHI-FED.md` tracks the same policy-rate path in prediction markets.
2. **Transmission into long-term real rates and term premia.** Hanson and Stein (2015, #3773) use FOMC-day changes in the two-year nominal yield as their measure of monetary policy news. They find that a 100-basis-point rise in the two-year yield on FOMC days lifts ten-year forward real rates by 42 basis points. They attribute that co-movement to yield-oriented investors shifting term premia rather than pure rate expectations.
3. **Macroeconomic news and the zero lower bound.** Swanson and Williams (2014, #3775) measure how strongly Treasury yields respond to scheduled macroeconomic announcements. They find that two-year yields stayed responsive to economic news in 2008–2010 and hit the zero lower bound constraint only from late 2011. That timing matches the 2011–2021 low-yield window in section 3.
4. **Bond risk premia and curve factors.** `../literature/bond-risk-premia.md` reviews Cochrane and Piazzesi (2005), where the two-year yield enters a tent-shaped combination of forward rates forecasting bond excess returns. `../literature/campbell-sunderam-viceira-bonds.md` reviews Campbell, Sunderam and Viceira (2017). They find that transitory expected inflation drives most of that tent factor and report weak quarterly out-of-sample power.

**Other reviews in the repository:**

- **Carry.** `../literature/carry.md` reviews Koijen, Moskowitz, Pedersen and Vrugt (2018), where bond carry equals the yield spread over the short rate plus roll-down.
- **Pre-FOMC drift.** `../literature/pre-fomc-drift.md` reviews Lucca and Moench (2015), who document pre-announcement equity drift but none in Treasuries or money-market futures.
- **Many premia.** `../literature/expected-returns-ilmanen.md` reviews Ilmanen (2011), who places term and rate-volatility timing among roughly a dozen return premia.
- **Point in time.** `../literature/fred-api-point-in-time.md` documents ALFRED's vintage semantics.

**Literature issues:** this report opened and prioritised three new review issues. They cover Hanson and Stein (2015, #3773), Gürkaynak, Sack and Swanson (2005, #3774) and Swanson and Williams (2014, #3775). Open reviews already cover #1332 (Campbell and Shiller, 1991), #1333 (Fama and Bliss, 1987) and #1139 (Brooks, Katz and Lustig, 2018). Others cover #1541 (Brooks, 2017), #1578 (Jones, Lamont and Lumsdaine, 1998) and #1704 (Ludvigson and Ng, 2009). Two more cover #2316 (Piazzesi and Swanson, 2008) and #3771 (Cieslak and Povala, 2015).

## 6. What the project knows

Nine strategies read `DGS2`, spanning Treasuries, gold, commodities and Kalshi macro prediction markets. The figures below come from `backtests/*.json` as of 2026-12-21, net of costs, with every strategy reading `DGS2` as known at each decision.

| Strategy | Rule | Span | Net Sharpe | Benchmark | Largest loss | Verdict |
| --- | --- | --- | ---: | --- | ---: | --- |
| `kalshi-payrolls-two-year-yield` | Daily in a payrolls market's last 7 days, buy yes after a +0.10-point 28-day rise in `DGS2` or no after a −0.10-point fall | 2023–2026 | +0.92 | +4.6%/yr (bills, rule +12.1%/yr) | −6.7% | **paper trade** |
| `gold-two-year-yield-shock-exit` | Monthly, hold `GLD` unless `DGS2` rose over 0.50 points in 20 days, else bills | 2004–2026 | +0.51 | +0.50 (`GLD`) | −45.6% | **candidate** |
| `ief-macro-momentum` | Monthly, hold `IEF` when over half of four 1-year macro themes (including falling `DGS2`) favour bonds, else bills | 2007–2026 | +0.17 | +0.20 (`IEF`) | −10.6% | **rejected** |
| `ief-jobless-claims-easing` | Weekly, hold `IEF` while 4-week initial claims exceed 26-week claims and `DGS2` is below its 126-day mean, else bills | 2002–2026 | +0.03 | +0.20 (`IEF`) | −7.6% | **rejected** |
| `bond-risk-premia` | Monthly, hold `TLT` while a 5-year regression on `DGS1`, `DGS2`, `DGS3` and `DGS5` beats `DGS1`, else bills | 2008–2026 | −0.04 | +0.11 (`TLT`) | −36.5% | **rejected** |
| `ief-cochrane-piazzesi` | Monthly, hold `IEF` while a 10-year regression on the same four yields beats `DGS1`, else bills | 2013–2026 | −0.07 | −0.08 (`IEF`) | −13.5% | **rejected** |
| `cyclical-commodities-two-year-rising` | Quarterly, hold `DBA`, `DBB` and `DBE` in thirds while `DGS2` exceeds its level six months earlier, else bills | 2007–2026 | −0.11 | +0.13 (three funds) | −52.2% | **rejected** |
| `kalshi-gdp-two-year-yield` | Quarterly, buy Kalshi GDP markets on the side of a 0.25-point quarterly move in `DGS2` | 2021–2026 | −0.46 | +3.7%/yr (bills, rule +2.6%/yr) | −7.2% | **rejected** |
| `kalshi-quiet-dip-against-yield` | Hourly, buy a 5-day low in Kalshi Fed, CPI or payrolls markets when `DGS2`'s 5-day change disagrees | 2021–2026 | −0.90 | +3.7%/yr (bills, rule −0.2%/yr) | −11.8% | **rejected** |

What these tests found:

- **Timing Treasuries on `DGS2` failed across four trials.** `bond-risk-premia`, `ief-cochrane-piazzesi`, `ief-macro-momentum` and `ief-jobless-claims-easing` were all rejected. Each either trailed buy-and-hold or missed the deflated Sharpe gate.
- **The one paper-trade rule rests on a thin sample.** `kalshi-payrolls-two-year-yield` reached a net Sharpe ratio of +0.92 and +12.1% a year against bills' +4.6%, with a single-trial DSR of 0.963. Its study (`../../papers/kalshi-payrolls-two-year-yield/README.md`) shows 39 payrolls reports, 24 profitable (sign test p = 0.10), with three 2026 reports driving 65% of profit. Counting all six Kalshi payrolls strategies in the repository lowers its DSR to 0.65 (or 0.90 for two effective independent trials).
- **The gold shock-exit rule barely leaves gold.** `gold-two-year-yield-shock-exit` (in the `gold-real-yield` family, alongside `../../papers/gold-real-yield-shock-exit/README.md`) stayed invested on 97.3% of days. It edged `GLD`'s Sharpe ratio (+0.51 against +0.50) with the same 45.6% drawdown.
- **Other cross-market tests failed.** `cyclical-commodities-two-year-rising`, `kalshi-gdp-two-year-yield` and `kalshi-quiet-dip-against-yield` all lost money relative to their benchmarks.
- **Portfolios.** `bond-risk-premia` appears as a sleeve in five candidate portfolios: `hierarchical-risk-parity`, `hrp-long-trend-four-sleeves`, `inverse-volatility`, `inverse-volatility-four-assets` and `shrunk-min-variance`. No registered portfolio holds `gold-two-year-yield-shock-exit` or `kalshi-payrolls-two-year-yield`.
- **Families.** `ief-cochrane-piazzesi` belongs to `bond-risk-premia` and `ief-jobless-claims-easing` to `ief-jobless-claims-trend`. `gold-two-year-yield-shock-exit` belongs to `gold-real-yield` and `kalshi-quiet-dip-against-yield` to `kalshi-hourly-dip-buy`.

**Earlier draws.** Eight earlier strategy draws produced rules that read `DGS2`: `draw-1203021607`, `draw-1212154958`, `draw-1212171931`, `draw-1213121405`, `draw-1217114729`, `draw-1217182603`, `draw-1218010809` and `draw-1219111718`. Multiple explore draws on bonds also carried `DGS10.md`'s Cochrane–Piazzesi idea, which names `DGS2`. This draw, `draw-1221043510`, is the first research draw for `DGS2`.

## 7. This quarter

### The quarter's news

From 2026-10-01 to 2026-12-17, our store holds 53 daily values of `DGS2`. The yield ended September at 4.88% (2026-09-30) and opened October with a 10-basis-point drop to 4.78%. It hit the quarter's low of 4.46% on 2026-11-05 and rallied back to 4.88% on 2026-11-13 (the quarter's high). On 2026-12-17 it ended at 4.81%, 7 basis points below the end of September.

The Treasury samples quotes near 3:30 p.m. Eastern Time (section 1). So 8:30 a.m. macro releases and 2:00 p.m. FOMC statements enter that same day's value. Event dates and times come from `macro-calendar` (`fomc.statement`, `release.10` for CPI and `release.50` for payrolls). FOMC decisions come from `DGS10.md` and `KALSHI-FED.md`, and yield changes come from the store. The table lists every scheduled release in those three series plus every day with a move of at least 0.10 points.

| Date | Event (time, ET) | `DGS2` | Change |
| --- | --- | ---: | ---: |
| 2026-10-01 | No scheduled release in `macro-calendar` | 4.78% | −0.10 |
| 2026-10-02 | September payrolls (8:30) | 4.83% | +0.05 |
| 2026-10-14 | September CPI (8:30) | 4.82% | +0.03 |
| 2026-10-22 | No scheduled release in `macro-calendar` | 4.65% | −0.16 |
| 2026-10-28 | FOMC holds range at 3-3/4 to 4% (14:00) | 4.67% | −0.03 |
| 2026-11-05 | No scheduled release in `macro-calendar` | 4.46% | −0.12 |
| 2026-11-06 | October payrolls (8:30) | 4.51% | +0.05 |
| 2026-11-10 | October CPI (8:30) | 4.73% | +0.17 |
| 2026-11-12 | No scheduled release in `macro-calendar`, no value for 11 November | 4.86% | +0.13 |
| 2026-11-20 | No scheduled release in `macro-calendar` | 4.63% | −0.13 |
| 2026-12-01 | No scheduled release in `macro-calendar` | 4.84% | +0.10 |
| 2026-12-04 | November payrolls (8:30) | 4.79% | −0.07 |
| 2026-12-09 | FOMC raises range to 4 to 4-1/4% (14:00) | 4.78% | −0.05 |
| 2026-12-10 | November CPI (8:30) | 4.78% | 0.00 |
| 2026-12-17 | No scheduled release in `macro-calendar` | 4.81% | +0.10 |

- **The Fed.** On 2026-10-28 the FOMC held its target range at 3-3/4 to 4% by a 10–2 vote (`DGS10.md`). On 2026-12-09 it raised the range by 1/4 point to 4 to 4-1/4% unanimously. `DGS2` dipped 3 basis points on the hold and 5 basis points on the hike. It had already climbed from 4.46% on 2026-11-05 to 4.86% on 2026-12-02. On 2026-12-17 it sat 56 basis points above the top of the new range. That matches `KALSHI-FED.md`'s report that Kalshi priced another rise in January 2027.
- **Largest moves of the year.** The quarter held both the largest rise and the largest fall of 2026. The +0.17-point jump on 2026-11-10 (October CPI day) was the largest since +0.20 on 2025-04-09. The −0.16-point drop on 2026-10-22 was the largest since −0.25 on 2025-08-01. Six other days moved by 10 to 13 basis points with no release in `macro-calendar`. One of those, 2026-11-12, followed the Veterans Day holiday, when `DGS10.md` notes a new 30-year bond auction. This report did not read the BLS releases or market commentary for unscheduled days, so it cites no causes for them.
- **Bear-flattening across the curve.** From 2026-09-30 to 2026-12-17, `DGS10` less `DGS2` narrowed from +0.41 points (peak +0.51 on 2026-10-07) to +0.18. Its low was +0.14 on 2026-12-09, 2026-12-11 and 2026-12-14. `DGS2` less `DGS1` narrowed from +0.34 (peak +0.37 on 2026-10-02) to 0.00 on 2026-12-15 and ended at +0.08. `DGS2` less `DTB3` narrowed from +0.85 to +0.52, after a low of +0.39 on 2026-12-15.
- **Sentiment:** not applicable. `gdelt` has no series for `DGS2` (`scripts/ticker_news.py DGS2`).

### Ahead

From 2026-12-17 through the end of 2027Q1 (2027-03-31):

- **Daily releases.** The Fed publishes H.15 each business day except holidays and Board closures (`DGS10.md`). This report did not pull the Board's 2027 holiday list, so it lists no closure dates.
- **The Fed.** `macro-calendar` `fomc.statement` schedules two FOMC statements in 2027Q1: 2027-01-27 at 14:00 ET, and 2027-03-17 at 14:00 ET with a Summary of Economic Projections.
- **Data releases.** `DGS10.md` lists BLS payrolls on 2027-01-08, 2027-02-05 and 2027-03-05, and CPI on 2027-01-13, 2027-02-11 and 2027-03-10, each at 8:30 a.m. Eastern Time.
- **Active rules.** On 2026-12-17, `DGS2`'s 20-bar change was +0.01 points (from 4.80% on 2026-11-18), far below the +0.50-point trigger of `gold-two-year-yield-shock-exit`. Its 28-calendar-day change was +0.05 points (from 4.76% on 2026-11-19), inside the ±0.10-point no-trade band of `kalshi-payrolls-two-year-yield`. That rule next evaluates in the week before the 2027-01-08 payrolls report. At 4.81%, `DGS2` sat above its 126-day mean (4.50%) and +0.76 points above its level six months earlier (4.05% on 2026-06-16).

No repository file or cited source reports a planned change to the Treasury's curve methodology or a benchmark revision for 2027Q1.

## 8. Ideas

None of these is evidence of an edge. Each idea follows a read of the full history to `data_through`. Any strategy built from it counts as a trial in its family and splits at `data_through`. The harness already rejected four Treasury-timing rules on `DGS2`, so new bond rules add to that search.

- **Volatility-scaled two-year yield shock exit on gold.** Swanson and Williams (2014, #3775) and sections 3 and 4 show that two-year yield volatility compressed near the zero lower bound. Daily change volatility was 0.044 in 2008–2019 against 0.062 before and after, so a fixed 0.50-point trigger rarely fires in low-rate regimes. Rule: each month, hold `GLD` unless `DGS2`'s 20-day rise exceeds 2.5 times its trailing 252-day standard deviation of 20-day changes, else bills. It belongs to the `gold-real-yield` family. Refuted if the net Sharpe ratio after costs and tax misses `GLD` or `gold-two-year-yield-shock-exit`, or if the family DSR fails. `data_through: 2026-12-17`.
- **Post-FOMC Treasury timing on two-year yield path shocks.** Hanson and Stein (2015, #3773) and Gürkaynak, Sack and Swanson (2005, #3774) link FOMC-day two-year yield shocks to long-term real rates. #1139 tracks Brooks, Katz and Lustig (2018) on post-FOMC bond drift. Rule: after each scheduled FOMC statement (`macro-calendar` `fomc.statement`), wait for the decision-day `DGS2` value under the two-day release lag (section 3). Then hold `IEF` for 20 trading days when the FOMC-day change in `DGS2` was negative, else bills. Refuted if the net Sharpe ratio does not beat holding `IEF` over the same span, or if the deflated Sharpe ratio fails. `data_through: 2026-12-17`.
- **Hold intermediate Treasuries when the two-to-ten-year spread is steep.** `../literature/carry.md` defines bond carry from curve slope and roll-down. `treasury-curve-carry` used `DGS10` less `DTB3` and held duration 86% of days (`DGS10.md`), whereas `DGS10` less `DGS2` narrowed to +0.14 this quarter. Rule: each month, hold `IEF` while `DGS10` less `DGS2` is above its trailing five-year median, else bills. It is a trial in the `treasury-curve-carry` family. Refuted if the net Sharpe ratio is not above that of `IEF`, or if the deflated Sharpe ratio fails across the family. `data_through: 2026-12-17`.
- **Test the suggested edge from `DGS2` to utilities.** `registry/graphs/suggested-edges.json` (`graph: all-2020-01-01`, `published: 2020-01-01`) suggests four negative daily Granger edges from `DGS2` to `NEE`, `ETR`, `AEP` and `EXC` (q down to 7.0e-13). Rule: hold those four utilities equal-weight, and shift to bills for one session after `DGS2` rises by over one trailing 252-day standard deviation. The rule reads `DGS2` with its two-day release lag (section 3). `../../papers/graph-multileg-sprt/README.md` already found negative Sharpe ratios after 2020 for a `NEE`/`ETR` motif, so the prior is against it. Refuted if the net Sharpe ratio after 2020-01-01 misses equal-weight buy-and-hold, or if the deflated Sharpe ratio fails. `data_through: 2026-12-17`.
