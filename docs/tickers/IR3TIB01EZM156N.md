---
ticker: IR3TIB01EZM156N
written: 2026-12-18T04:05:00Z
quarter: 2026Q4
data_through: 2026-01-01
driver: ""
summary: >-
  The OECD's monthly three-month interbank rate of the euro area, in percent, which we read
  from FRED. Nobody can trade it. The project uses it as the euro's short rate: it sets the
  carry of every EURUSD position and is the signal of the euro-rate gates on EFA and HYG.
  Our copy ends with the value for January 2026. ALFRED has no vintage for 2014 to 2017, and
  since 2027-01-01 the store dates those values by an estimate (#2764). Every rule that
  reads it directly was rejected.
sources:
  - "Registry dataset fred, series IR3TIB01EZM156N (385 monthly values, 1994-01-01 to 2026-01-01, with ALFRED's vintages from 2013-06-04)"
  - registry/tickers/IR3TIB01EZM156N.yaml
  - registry/tickers/EURUSD.yaml
  - registry/datasets/fred.yaml
  - registry/graphs/suggested-edges.json
  - open_familyoffice/costs/fxcarry.py
  - open_familyoffice/store/vintages.py
  - open_familyoffice/costs/cash.py
  - open_familyoffice/evaluation/conditions.py
  - "backtests/*.json and backtests/portfolios/*.json for the units in section 6"
  - docs/literature/fred-api-point-in-time.md
  - docs/literature/carry.md
  - docs/literature/carry-fx-volatility.md
  - docs/literature/currency-momentum.md
  - docs/literature/value-momentum-everywhere.md
---

## 1. What it is

`IR3TIB01EZM156N` is the three-month interbank rate of the euro area, monthly, as the OECD gives it and FRED, of the Federal Reserve Bank of St. Louis, republishes it (`registry/tickers/IR3TIB01EZM156N.yaml`). It is in percent a year. It is a rate, not an asset, so nobody can trade it. It has no venue, cost or tax. The registry puts it in the `bonds` market, with the currency `EUR`.

**Its use in the project.** The registry has the OECD's three-month rate of each G10 country for currency carry (#656, `registry/datasets/fred.yaml`). This series is the euro's. `EURUSD` names it as its base rate and `IR3TIB01USM156N` as its quote rate (`registry/tickers/EURUSD.yaml`). So a long `EURUSD` position earns this rate less the US rate each day, and a short one pays it (`open_familyoffice/costs/fxcarry.py`, #1081).

**Method.** Each value has the first day of its month as its date. FRED's notes don't say whether a value is the month's average or its last value (`registry/datasets/fred.yaml`). The recent values have many decimals. The value for January 2026 is 2.0277272727, which is a whole number of hundredths divided by 22. That fits an average of the month's daily rates over its business days, but no source in the repo says so. `registry/strategies/efa-euro-rate-easing.yaml` calls it "a monthly average published a month later". Our copy has values from January 1994, before the euro's first year. No file in the repo gives the method of those early values.

**Release.** The store dates each value from the day after its ALFRED vintage (`../literature/fred-api-point-in-time.md`). The first vintage is 2013-06-04. From then on, most values came out 32 to 52 days after the first day of their month. The median is 42 days, so a value comes out in the middle of the next month. The value for January 2026 was first known on 2026-02-17. Section 3 gives the exceptions.

**Revisions.** The store holds more than one line for 297 of the 385 months. No line changes a value by 0.005 points or more. The later lines only restate the same value with more or fewer decimals, for example in the vintages of 2024-04-11 and 2025-11-18. The series is not seasonally adjusted.

## 2. Who runs it

Not applicable. The series is untradable. The OECD compiles it, and FRED, of the Federal Reserve Bank of St. Louis, republishes it (section 1, `registry/tickers/IR3TIB01EZM156N.yaml`).

## 3. The data

The one registered source is `fred`, symbol `IR3TIB01EZM156N`: 385 monthly values from 1994-01-01 to 2026-01-01. The fetcher asks ALFRED for every vintage. The store holds 100 vintages.

- **Point in time before 2013.** ALFRED's first vintage of the series is 2013-06-04. It holds 232 values, each month up to April 2013. So the store marks each of them as known only from 2013-06-04. For each value before the first vintage, the harness estimates an earlier first release (`open_familyoffice/store/vintages.py`, #1130). The estimate is the value's own date plus the series' usual lag. That estimate is a model of the past, not a record.
- **No vintage from 2014 to 2017 (#2764).** The values for January 2014 to about September 2017 are in no vintage until 2018-01-03. The estimate above covers only the values before the first vintage, so it does not fill this gap. So a rule or a carry that reads the series as known sees the value of December 2013, +0.274%, from mid-2014 until 2018-01-03. Then it jumps to −0.33%. `cash.known_rates` gives +0.274 at each quarter's start from 2014-07-01 to 2018-04-01, and −0.329 on 2018-07-01. The stored values went below zero in May 2015 and were near −0.33 through 2017. Since 2027-01-01, `open_familyoffice/storage/rate_holes.py` dates each of these values by the series' usual lag, so a rule reads a rate at most five months old (#2764).
- **Late values.** Two other values came out late. One came in the vintage of 2020-01-16. The value for January 2024 came on 2024-04-11, about 100 days after its date.
- **The end of the series.** Our copy stops at January 2026, the value known on 2026-02-17. `registry/datasets/fred.yaml` says that the euro-area and UK rates stop at January 2026. No file in the repo says why, or whether the series will start again. So a rule that reads it sees the same value for more than ten months.
- **Gaps.** The numbers block finds no gap. Each month from January 1994 to January 2026 has one value.
- **A rate, not a price.** The changes are in percentage points of the rate. The carry that a pair earns comes from the rate's level, not from its changes (section 1).
- **One rate.** The registry has no daily euro rate, no policy rate of the ECB, and no euro yield curve.

**What our copy cannot show, and better sources:**

- **The daily euro short-term rate and the ECB's policy rates** (`ecb-estr`, ECB Data Portal, free, medium). `efa-euro-rate-easing` and `hyg-euro-rate-easing` already ask for it under `wanted`. It would replace a monthly value known about six weeks late, and it would continue past January 2026.
- **A point-in-time copy of the OECD rates from 2014 to 2017** (#2764). Until 2027-01-01, every EURUSD carry from mid-2014 to 2018 was wrong by about 0.6 points a year. The store now estimates when each value came out. A true copy would replace that estimate.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py IR3TIB01EZM156N` through 2026-01-01. They describe the past and test nothing. The changes are in percentage points from one month to the next.

- **History:** 385 values and 384 changes, from 1994-01-01 to 2026-01-01, one each month, with no gap.
- **Changes:** the mean change is −0.0127 points a month, and the standard deviation is 0.1596 points, about 16 basis points.
- **Largest fall:** 8.16 points, from 7.58% in March 1995, the highest value, to −0.58% in December 2021, the lowest. For a rate, the "loss" of the numbers block is a fall of the rate. The rate has not gone back to 7.58%.
- **Shape:** the skew is −0.37 and the kurtosis 14.63, against 3 for a normal distribution. The Hill exponents are 2.14 ± 0.49 for falls and 1.93 ± 0.44 for rises. So months of 40 to 95 basis points come far more often than a normal distribution allows. Most months move a few basis points.
- **Autocorrelation:** 0.556 at lag 1, 0.208 at lag 5 and −0.103 at lag 21, with a standard error of 0.051. The size of the change correlates at 0.605 at lag 1. So a month's change tends to continue in the next months: the rate moves in long runs of cuts or rises. A monthly average carries part of one month's change into the next. So part of the lag-1 correlation comes from the averaging.
- **Calendar:** the day of week of the first of the month means nothing for a monthly series. January has the lowest monthly mean, −0.083 ± 0.034 points. This report reads no season into it. It is one of twelve comparisons on 32 years.
- **Market conditions:** the conditions come from VIX and the 2-to-10-year US spread (`open_familyoffice/evaluation/conditions.py`). The mean change is −0.089 ± 0.017 points in condition 4, which holds 21% of the months. It is between −0.002 and +0.016 in conditions 1 to 3. The standard deviation is 0.078 in condition 1 and 0.156 to 0.264 in conditions 2 to 4. So the euro rate fell on average in the months of condition 4, and it moved least in condition 1, the calmest.
- **Benchmarks:** the monthly change has a correlation of +0.134 with `SPY`'s return, −0.195 with `AGG`'s, +0.189 with `GLD`'s and −0.058 with `BTC-USD`'s. Each beta is within two standard errors of zero. So the euro short rate moves almost apart from these US assets month to month.
- **Dependency graph:** the latest build has no usable edge. The build as of 2020-01-01 suggests eight edges from this series (`registry/graphs/suggested-edges.json`). Each is Granger and monthly, with a negative sign. The targets are `EFA` at lag 5 (q 1.5e-10), `UPS` at lag 5 (q 5.6e-08) and `HYG` at lag 4 (q 4.4e-05). They are also `EWJ` at lag 5 (q 5.6e-05), `EWY` at lag 5 (q 1.3e-04) and `EBAY` at lag 4 (q 1.7e-04). The last are `IWM` at lag 5 (q 3.5e-04) and `INDA` at lag 5 (q 5.0e-04). A rise of the euro rate goes with lower returns four or five months later. That build saw no data after 2019, and the edges did not hold for `EFA` and `HYG` after it (section 6).

**Regimes behind the chart.** This report read no source on the causes of these moves, so it gives their dates, not their causes.

- **1994 to 1999, the fall.** The rate was 6.91% in January 1994. It rose to 7.58% in March 1995, the highest value. That month's rise of 0.99 points is the largest in the history. It then fell to 2.58% in 1999.
- **1999 to 2000, the rise.** The rate rose by 0.65 points in October 1999 and reached 5.09% in 2000.
- **2001 to 2005, the fall.** It fell by 0.37 and 0.38 points in September and October 2001, and was between 2.03% and 2.5% from 2003 to 2005.
- **2006 to 2008, the rise.** It rose from 2.51% in January 2006 to 4.85% at the end of 2007. August 2007 had a rise of 0.33 points. The rate reached 5.11% in 2008.
- **Late 2008 to 2009, the crash.** The four largest falls in the history came in four months in a row. They were −0.875 points in November 2008, −0.946 in December, −0.836 in January 2009 and −0.513 in February. The rate was 0.71% at the end of 2009.
- **2011.** It rose to 1.60%, then fell to 0.19% by the end of 2012.
- **May 2015 to June 2022, below zero.** The rate was below zero for 86 months in a row. Its low was −0.58% in December 2021.
- **2022 to 2023, the rise.** From July 2022 it rose each month: +0.36 points in August, +0.62 in September, +0.42 in October and +0.40 in November. It was 2.06% in December 2022 and 3.97% in November 2023, the highest since 2008.
- **2024 to January 2026, the fall.** It fell to 2.82% at the end of 2024 and to 1.98% in June 2025. It was between 1.98% and 2.05% from June 2025 to January 2026, the last value, 2.03%.

## 5. What drives it

A three-month interbank rate is the rate at which banks lend to each other for three months. So it follows the expected policy rate of the central bank over those months, plus a premium for the risk of lending to a bank. This is a general frame, and this report read no source in this run that tests it for the euro area.

**What the reviews in the repo say about a short rate as a signal.**

- **Carry.** `../literature/carry.md` reviews Koijen, Moskowitz, Pedersen and Vrugt (2018). A currency's carry is its short rate less the other currency's. Their currency carry, long and short across many currencies, had a Sharpe ratio of 0.68 before costs. This series is the euro's side of that gap.
- **Carry and FX volatility.** `../literature/carry-fx-volatility.md` reviews Menkhoff, Sarno, Schmeling and Schrimpf (2012). High-rate currencies earn more because they lose when global FX volatility jumps. `eurusd-carry-calm-fx` tests that gate on one pair.
- **Currency momentum.** `../literature/currency-momentum.md` reviews their 2012 paper on currency momentum. It is nearly uncorrelated with carry, and its gain is in minor currencies with high costs.
- **Value.** `../literature/value-momentum-everywhere.md` reviews Asness, Moskowitz and Pedersen (2013), whose currency value is the five-year change in the real exchange rate. `eurusd-carry-real-value` combines it with the carry from this series.
- **Point in time.** `../literature/fred-api-point-in-time.md` explains ALFRED's vintages, which decide when each value counts as known (section 3).

**Literature still to review.** Each has an open review issue:

- **#1643:** Lustig, Roussanov and Verdelhan (2011), on common risk factors in currency markets.
- **#2172:** Jordà and Taylor (2012), on the carry trade and fundamentals.
- **#2351:** Rafferty (2012), on currency returns, skewness and crash risk.
- **#1955:** Denis, Descombes and de La Guéronnière (2026), on carry trades and volatility risk.
- **#2141:** Neuhierl and Weber (2018), on monetary momentum: the run of a central bank's moves as a signal for stocks.

This report opened no new issue.

## 6. What the project knows

The numbers are from the records in `backtests/` on 2026-12-18, net of costs.

**Rules that read the series as a signal.**

| Strategy | Rule | Span | Net Sharpe | Benchmark's Sharpe | Largest loss | Verdict |
| --- | --- | --- | ---: | ---: | ---: | --- |
| `efa-euro-rate-easing` | Each week, hold EFA unless the rate is above its value six months before, else bills | 2001–2026 | +0.36 | +0.30 (EFA) | −34% | **rejected** |
| `hyg-euro-rate-easing` | Each quarter, hold HYG unless the rate is above its value six months before, else bills | 2007–2026 | +0.33 | +0.26 (HYG) | −23% | **rejected** |
| `eurusd-carry` | Each month, hold EURUSD long when this rate is above the US rate, else short | 2003–2026 | +0.00 | −0.05 (EURUSD) | −40% | **rejected** |
| `eurusd-carry-calm-fx` | The same, but only while EURUSD's 21-day volatility is below its 252-day median, else bills | 2005–2026 | +0.07 | −0.11 (EURUSD) | −23% | **rejected** |
| `eurusd-carry-real-value` | The same, but only when five-year real value agrees, else bills | 2004–2026 | −0.21 | bills | −30% | **rejected** |
| `fx-dollar-carry` | Each quarter, four pairs all long against the dollar when the average foreign rate is above the US rate, else all short | 2003–2026 | −0.05 | +0.01 (the pairs) | −32% | **rejected** |
| `fx-dollar-carry-seven` | The same with seven pairs | 2002–2026 | +0.01 | +0.01 (the pairs) | −30% | **rejected** |

`eurusd-carry-real-value` returned +0.4% a year against bills' +1.8%.

What they found:

- **The euro-rate gates failed after the graph's build.** `efa-euro-rate-easing` and `hyg-euro-rate-easing` rest on the edges to `EFA` and `HYG` from the build as of 2020-01-01. Both had a higher Sharpe ratio than their fund over the whole span, but the verdict reads only the days after 2020-01-01. On those days `efa-euro-rate-easing` had +0.35 against EFA's +0.48. Its write-up finds that the gain came mostly from holding bills in 2006 to 2008. Its write-up also finds that it held bills for almost all of 2014 to 2018. In those years the rule read the stale value of December 2013 (section 3, #2764). That value was above the value six months before it. So that span tests the stale value, not the rate.
- **Carry on the euro alone did not pay.** `eurusd-carry` and its two revisions have Sharpe ratios near zero or below. The basket versions, `fx-dollar-carry` and `fx-dollar-carry-seven`, also have Sharpe ratios near zero.
- **Families.** `eurusd-carry-calm-fx` and `eurusd-carry-real-value` belong to `eurusd-carry`.

**Units that read it through EURUSD's carry.** Each unit that holds `EURUSD` earns or pays this rate less the US rate (`open_familyoffice/costs/fxcarry.py`). In the registry, 67 strategies name `EURUSD` or this series. Two of them are candidates: `gold-dollar-trend-dollar-basket` and `gold-dollar-trend-long-dollar`. The harness rejected the rest. Among them are the G10 carry, value and momentum rules, such as `g10-fx-carry`, `fx-g10-value-sort` and `fx-majors-tsmom`. Among them also is the time-series momentum family (`time-series-momentum`). Four portfolios hold such a sleeve. `futures-monthly-trend-sides-equal` is a candidate. The harness rejected `bonds-weekly-six-rules-invvol`, `fx-hourly-event-clock-invvol` and `fx-monthly-five-rules-invvol`. For each of them, the carry of a EURUSD position from mid-2014 to January 2018 used +0.274% in place of a rate near −0.33% (#2764).

**Earlier draws.** No earlier draw named this series as its unit. Fourteen explore draws in `bonds` and `equities` from 2026-12-11 to 2026-12-18 suggested its edges from the build as of 2020-01-01, such as `draw-1211110926` and `draw-1218022444`. Two strategies used them: `efa-euro-rate-easing` and `hyg-euro-rate-easing`. This draw, `draw-1218034710`, is the first research draw for the series.

## 7. This quarter

### The quarter's news

The quarter began on 2026-10-01. Our copy has no value for any month after January 2026, and no vintage after 2026-02-17 (section 3). So no new value of the series became known in the quarter, and the series shows no news from it. The last value, for January 2026, is 2.03%, 0.02 points below December 2025's 2.05%. From June 2025 the rate stayed between 1.98% and 2.05%. Before that, it fell from 3.93% at the start of 2024.

This report gives no external news of the quarter, such as a decision of the ECB. No person watched this run, so it read no web page, and no file in the repo records such news.

Sentiment: not applicable. `gdelt` has no series for this rate (`registry/datasets/gdelt.yaml`).

### Ahead

- **Release.** Up to January 2026, each value came out about six weeks after the first day of its month (section 1). If the OECD and FRED start the series again, each next value would come in the middle of a month. The missing months would then come in at once. No file in the repo gives a scheduled date or says that the series will start again.
- **The stale reading.** While the series stays stopped, every unit that reads it holds the January 2026 value. That holds for the carry of each EURUSD position and for the signal of the euro-rate gates. The gates' six-month change is now from a series that has not moved in ten months.
- **#2764.** The gap from 2014 to 2017 is filled by an estimate since 2027-01-01, and each EURUSD unit was rerun. No verdict changed.

## 8. Ideas

No test of these ideas exists yet. The numbers in this report describe the history up to 2026-01-01, so each idea is a trial in its family and splits at `data_through`.

- **The other edges of the 2020 build.** Hold `IWM` (or `EWJ`, `EWY`, `INDA`) unless the euro rate is above its value five months before, else bills. Source: `registry/graphs/suggested-edges.json`, the build as of 2020-01-01, with `published: 2020-01-01`. Refuted if, after 2020-01-01, the rule's Sharpe ratio is not above the fund's. `efa-euro-rate-easing` and `hyg-euro-rate-easing` failed this test, so the prior is low, and each target is a trial. data_through: 2026-01-01.
- **Monetary momentum in the euro area.** The rate moves in long runs (lag-1 autocorrelation 0.556, section 4). Hold `EFA` while the rate's three-month change is below zero, else bills. Source: Neuhierl and Weber (2018), #2141, which `docs/literature/` doesn't review yet. Review it first. Refuted if the Sharpe ratio after `data_through` is not above EFA's. This needs a daily euro rate (`ecb-estr`), because our copy stopped at January 2026. data_through: 2026-01-01.
- **The carry after #2764 (done on 2027-01-01).** `eurusd-carry` was rerun with the gap from 2014 to 2017 filled, as the same unit, not a new trial. Its net Sharpe ratio is +0.11, where it was −0.02, and it stays rejected. Source: #2764 and section 3. Refuted, as now, if the net Sharpe ratio is not above zero. data_through: 2026-01-01.
- **The rate below zero as a regime.** From May 2015 to June 2022 the rate was below zero (section 4). A carry against the euro, short `EURUSD` only while the euro rate is below zero and below the US rate, else bills. Source: `../literature/carry.md`. Refuted if its Sharpe ratio over bills is not above `eurusd-carry`'s over the same span. The regime has only one spell in our copy, so the test has little power. data_through: 2026-01-01.
