---
ticker: DFII10
written: 2026-12-25T06:53:00Z
quarter: 2026Q4
data_through: 2026-12-22
driver: ""
summary: >-
  The yield of a ten-year US Treasury whose payments rise with inflation (TIPS), in percent. It is
  the bond market's price of a real return, plus a premium for the poorer trading of TIPS. In
  2026 it reached its highest level since November 2008. Nobody can trade the series. The project
  uses it as a gate on gold, Treasuries, property funds and crypto. Its direction alone failed
  each time, and leaving gold only after a sharp rise rests on nine exits.
sources:
  - "Registry dataset fred, series DFII10 (5,997 daily values, 2003-01-02 to 2026-12-22, with ALFRED's vintages from 2005-10-13)"
  - "Registry dataset fred, series DGS10, T10YIE, DGS2 and DCOILWTICO"
  - "Registry dataset yahoo-finance, series SPY, GLD, IEF and VNQ"
  - "Registry dataset coinbase-exchange, series BTC-USD"
  - "Registry dataset macro-calendar, series fomc.statement, release.10 and release.50"
  - registry/tickers/DFII10.yaml
  - registry/datasets/fred.yaml
  - registry/graphs/all.json
  - registry/graphs/suggested-edges.json
  - open_familyoffice/store/vintages.py
  - open_familyoffice/research/closes.py
  - open_familyoffice/evaluation/conditions.py
  - "backtests/*.json for the units in section 6"
  - "scripts/ticker_news.py IEF and GLD, run on 2026-12-25 for the sessions in section 7"
  - "DGS10.md, sections 1 and 7, for the Treasury's method, the FOMC's decisions and the BLS schedule"
  - docs/literature/tips-from-tips.md
  - docs/literature/tips-treasury-bond-puzzle.md
  - docs/literature/campbell-sunderam-viceira-bonds.md
  - docs/literature/value-momentum-everywhere.md
  - docs/literature/financing-biomedical-innovation.md
  - docs/literature/fred-api-point-in-time.md
---

## 1. What it is

`DFII10` is the market yield on ten-year Treasury inflation-indexed securities (`registry/tickers/DFII10.yaml`). These bonds are called TIPS. Their payments rise with consumer prices, so the yield is what a holder earns above inflation. It is often called the ten-year real yield. It can be below zero, and it was from 2020 to 2022.

**One of three linked series.** The nominal yield `DGS10` less `DFII10` equals the breakeven rate `T10YIE`, to two decimals, on each day that all three have. So any two of them hold all the information of the third.

**What the number mixes.** It is not a clean real rate. D'Amico, Kim and Wei split it into a risk-free real yield and a premium for the poorer trading of TIPS ([review](../literature/tips-from-tips.md)). They find that the premium was up to 3 points in the crisis of 2008. TIPS also pay the inflation of about 2.5 months before, which adds a small error.

**Method.** The Treasury fits `DGS10` from indicative bid-side quotes, taken at or near 3:30 p.m. in New York ([DGS10](DGS10.md), section 1). This report read no document on the method behind `DFII10`.

**No venue, cost or tax.** The registry marks the series `tradable: false`. A holder of TIPS gets this exposure, but the registry has no TIPS fund (#4173). `IEF` is the closest registered fund, and it holds nominal Treasuries.

**Release.** FRED gives one value for each business day. A value usually becomes known two days after its date (section 3).

**Seasonal adjustment and revisions.** The series is a market yield, with no seasonal adjustment. The store holds no revised value.

## 2. Who runs it

Not applicable. The series is untradable. FRED, of the Federal Reserve Bank of St. Louis, publishes it (section 1).

## 3. The data

The one registered source is `fred`, symbol `DFII10`: 5,997 daily values from 2003-01-02 to 2026-12-22.

- **Point in time before October 2005.** ALFRED's first vintage is 2005-10-13. It holds 694 values, up to 2005-10-07. For those the store has no record of the true release. The harness estimates it, as the value's date plus the usual lag for its weekday (`open_familyoffice/store/vintages.py`, [review](../literature/fred-api-point-in-time.md)). So 12% of the history rests on a model of the release.
- **The lag got shorter.** At the end of 2005 a value took 5 to 10 days. From 2006 to 2011 the most common lag was three days. Since 2012 it has been two days, or four over a weekend. So a daily rule reads fresher values since 2012 than before.
- **It is later than the breakeven.** `T10YIE` becomes known one day after its date, and `DFII10` and `DGS10` a day after that. The tick first saw the value of 2026-12-22 on 2026-12-24 at 00:10 UTC, in its first pull after the recorded time.
- **No revisions.** No date has two different values. The two corrections of `DGS10` in April and May 2022 also changed `T10YIE` ([T10YIE](T10YIE.md), section 3), and left this series as it was.
- **Gaps.** The numbers block finds no gap over seven days. The longest is four days. Federal holidays have no value.
- **The hour is not on record.** `open_familyoffice/research/closes.py` gives 3:30 p.m. for `DGS10` and has no hour for this series. So the dependency graph can't mark an edge of `DFII10` that comes only from the clock.

**What our copy cannot show, and better sources:**

- **The trading premium** (the Fed's `DKW_updates.csv`, free, medium): it splits the yield into a real rate and a premium. Its history is not point in time, and #4164 records what a sound registration needs.
- **A TIPS fund** (Yahoo Finance, free, high): a rule could then hold the real yield, and not only read it (#4173).
- **A real yield before 2003** (the Philadelphia Fed's survey of forecasters, free, medium): it forecasts inflation from 1991. The nominal yield less that forecast is a real yield. `ief-real-yield-value` lists it under `wanted`.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py DFII10` through 2026-12-22. The levels by date, the largest days and the links by period come from the same store. They describe the past and test nothing. All changes are in percentage points.

- **Level:** the mean is 1.03 and the median 1.09. The low is −1.19, on 2021-08-03, and the high 3.15, on 2008-11-21. The yield was below zero on 16% of the days, the first on 2011-08-10 and the last on 2022-04-28. On 2026-12-22 it was 2.86, higher than on 99% of the days.
- **Changes:** the mean change is 0.0001 a day and the standard deviation 0.0515, about 5 basis points.
- **Largest fall:** 4.34 points, from 2008-11-21 to 2021-08-03. The yield has not gone back to its high. For a yield, this "loss" is a fall that was a gain for holders of TIPS.
- **Shape:** the skew is −0.25 and the kurtosis 11.06, against 3 for a normal distribution. The tail exponents are 3.40 ± 0.20 for falls and 3.06 ± 0.18 for rises.
- **Autocorrelation:** 0.035 at lag 1, against a standard error of 0.013, and near zero at lags 5 and 21. The size of the change correlates at 0.193, 0.167 and 0.134 at the three lags. So turbulent spells last, but the direction of a day says little about the next.
- **Calendar:** each weekday's mean is within about two standard errors of zero. The largest monthly means are −0.006 ± 0.002 in January and +0.005 ± 0.002 in September. They are two of 17 means on one history.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y`. The standard deviation is 0.045, 0.050, 0.086 and 0.073. No mean change is more than about one standard error from zero. Condition 3 has only 93 days.
- **Benchmarks:** the correlation is −0.700 with `AGG` (beta −11.13 ± 0.96), −0.246 with `GLD` (beta −1.09 ± 0.10), 0.096 with `SPY` and −0.057 with `BTC-USD`. So a rise of one point goes with a fall of about 11% in `AGG`.
- **Other yields:** the daily change has a correlation of 0.81 with `DGS10`, 0.63 with the two-year yield `DGS2` and −0.16 with `T10YIE`. With the change in oil (`DCOILWTICO`) it is −0.02, against 0.30 for the breakeven ([T10YIE](T10YIE.md), section 4). So oil's link with yields runs through the breakeven.
- **Dependency graph:** the latest build holds the series and finds no usable edge into or out of it. The build as of 2020-01-01 suggests none (`registry/graphs/suggested-edges.json`).

**The links change with the period.** The table gives the correlation of the 21-value change in the yield with the asset's return over the same days. The spans overlap, so each period has few independent observations.

| Period | `GLD` | `IEF` | `VNQ` | `SPY` |
| --- | ---: | ---: | ---: | ---: |
| 2003 to 2007 | −0.17 | −0.87 | 0.11 | 0.20 |
| 2008 to 2009 | −0.38 | −0.61 | −0.26 | −0.35 |
| 2010 to 2015 | −0.45 | −0.81 | −0.21 | 0.17 |
| 2016 to 2021 | −0.66 | −0.70 | −0.32 | −0.18 |
| 2022 to 2026 | −0.42 | −0.89 | −0.65 | −0.45 |

- **Gold follows the changes, but not the level.** From the end of 2021 to 2026-12-22 the yield rose from −1.04 to 2.86, and `GLD` gained 93%. Yet the correlation of their 21-value changes stayed near −0.4. So something else carried gold over those years, and this series can't say what.
- **Property and stocks became more sensitive.** `VNQ` had almost no link before 2008, and has its strongest since 2022.
- **Bitcoin has almost none.** Its 21-value correlation is −0.14 since 2015, and changes sign between periods.

**Regimes and the largest moves.** The data give the dates. This report read no source on their causes, except where it names one.

- **2003 to 2007, a normal range:** the yield stayed between 1.36 and 2.83.
- **2008, the spike:** it rose from 0.90 on 2008-03-10 to 3.15 on 2008-11-21, while the breakeven collapsed. The model of D'Amico, Kim and Wei puts the trading premium at 2.76 points on that day. So in that model, most of the record high was poor trading and not a high real rate. Fleckenstein, Longstaff and Lustig find a smaller gap from inflation swaps, 1.75 points at its peak ([review](../literature/tips-treasury-bond-puzzle.md)).
- **2009 to 2012, the long fall:** the largest daily fall, 0.62, came on 2009-03-18. The yield ended 2012 at −0.67.
- **2013, the jump:** it rose from −0.74 on 2013-04-05 to 0.92 on 2013-09-05.
- **2014 to 2019, low:** it stayed between −0.09 and 1.17.
- **March 2020:** the largest daily rise, 0.39, came on 2020-03-17, and the second-largest fall, 0.45, on 2020-03-20.
- **2022, the rise:** it went from −1.04 on 2022-03-08 to 1.74 on 2022-11-03. The daily standard deviation, 0.081, was the highest since 2008.
- **2023 to 2026, high:** it reached 2.52 in October 2023. In 2026 it rose from 1.72 on 2026-02-27 to 2.95 on 2026-10-05, and again on 2026-12-03. The last value as high was on 2008-11-24. This time the breakeven was above 2, so the high does not come with the collapse of 2008.

**Hindsight.** The regimes above were drawn after the fact, from the finished chart. No rule could have named them at the time.

## 5. What drives it

- **The policy path.** The correlation of 0.63 with the two-year yield fits a real rate that follows what investors expect from the Fed. This is a reading of a correlation, not a test.
- **How well TIPS trade.** In a rush for cash, investors sell TIPS more than nominal Treasuries, and the real yield rises with no change in the real rate. Section 4 shows the case of 2008. A rule that reads a rise in this yield also reads such a rush.
- **Risk.** Campbell, Sunderam and Viceira find that the link between bonds and stocks changed sign over the decades ([review](../literature/campbell-sunderam-viceira-bonds.md)). In their data, the ten-year TIPS yield averaged 1.89% from 1999 to 2014. Their model gives 4.62%, so it does not explain the level.

**What the yield is said to drive:**

- **Gold.** Gold pays no income, so the real yield is the income that a holder gives up. The source of `gold-real-yield` is Barsky, Epstein, Lafont-Mueller and Yoo (2021), whose review is open (#1066). It is about moves in the same period, not about a forecast.
- **Bonds.** Asness, Moskowitz and Pedersen use a bond's real yield as a measure of its value ([review](../literature/value-momentum-everywhere.md)). They rank countries against each other. The project's rules time one country, which is a different test.
- **Biotech.** Early biotech firms rely on outside capital, so a higher real yield should lower their prices. One review gives this as a reason to test a filter on `IBB` ([review](../literature/financing-biomedical-innovation.md)). No unit has done so. A filter on credit spreads, `ibb-credit-spread-financing-filter`, was rejected.

**Literature still to review.** This run was unattended and read no web page. Each of these has an open issue:

- **#1066:** Barsky, Epstein, Lafont-Mueller and Yoo (2021), on what drives gold.
- **#1075:** Erb and Harvey (2013), on gold and real yields.
- **#1635 and #1636:** two studies of property funds and interest rates, behind `vnq-real-yield`.
- **#1735:** Karau (2021), on monetary policy and bitcoin.

This report opened no new issue.

## 6. What the project knows

No unit trades `DFII10`: it is untradable. Ten strategies read it. The numbers come from `backtests/` on 2026-12-25. Returns are net of costs and before UK tax.

| Strategy | Rule | Span | Sharpe | Benchmark's Sharpe | Largest loss | Null p | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| `gold-real-yield` | Each week, `GLD` while the yield is below its value 20 values before, else bills | 2004–2026 | +0.47 | +0.50 | −39.4% | 0.20 | **rejected** |
| `gold-real-yield-12m` | The same, over 252 values | 2004–2026 | +0.23 | +0.50 | −43.9% | 0.84 | **rejected** |
| `gold-real-yield-shock-exit` | Each week, `GLD` unless the yield rose over 0.5 points in 20 values | 2004–2026 | +0.59 | +0.50 | −37.8% | 0.01 | **candidate** |
| `ief-real-yield-value` | Each quarter, `IEF` while the yield is above its mean of 1,260 values, else bills | 2008–2026 | +0.14 | +0.14 | −13.5% | 0.44 | **rejected** |
| `treasury-value-composite` | Each quarter, `ZN` and `ZB` while two of three value measures are high | 2008–2026 | +0.01 | +0.05 | −17.3% | 0.57 | **rejected** |
| `vnq-real-yield` | Each day, `VNQ` while the yield is below its value 20 values before, else bills | 2004–2026 | −0.21 | +0.36 | −70.2% | 1.00 | **rejected** |
| `crypto-real-yield-falling` | Each month, `BTC-USD` and `ETH-USD` while the yield fell over 21 values, else bills | 2015–2026 | +0.53 | +0.99 | −80.0% | 0.77 | **rejected** |
| `crypto-real-yield-shock` | Each month, the coins unless the yield rose over 0.5 points in 126 values | 2015–2026 | +1.09 | +0.99 | −87.6% | 0.65 | **candidate** |
| `crypto-real-yield-or-trend` | Each month, a coin unless the yield rose over 126 values and the coin is below its 304-day mean | 2016–2026 | +1.09 | +0.95 | −73.9% | 0.27 | **candidate** |
| `crypto-real-yield-or-trend-6m` | The same, with a 182-day mean | 2016–2026 | +1.27 | +0.98 | −65.0% | 0.05 | **candidate** |

The benchmark is the same asset bought and held, or equal shares where a rule holds two. The null p-value compares each rule with random spells in the market of the same total length. A small one says that the rule chose its days better than chance.

What they found:

- **The direction alone failed.** Four rules hold an asset only after the yield fell, in gold, property and crypto. All four were rejected, each with a lower Sharpe ratio than its benchmark. The links of section 4 hold within the same days. They did not carry over to the days after.
- **The crypto sign was wrong.** The coins earned more after a rise in the yield than after a fall (`crypto-real-yield-falling`).
- **Costs punished the short windows.** `vnq-real-yield` traded 283 spells, and paid costs of 123% of capital over the run.
- **Leaving gold only after a shock did better.** `gold-real-yield-shock-exit` held `GLD` 98% of the time. It is live as a paper trade. Its gain rests on nine exits, and October 2008 gives a large part of it. In one model, most of the rise of 2008 was a trading premium (section 4). So the rule may have read a rush for cash and not a real rate. Its write-up also says that the level of 0.5 was chosen by someone who knew of the episodes of 2013 and 2022.
- **The value rules made Treasuries safer, not better.** `ief-real-yield-value` lost 13.5% at worst against 24.5% for `IEF`, with the same Sharpe ratio.
- **The best crypto rule may owe its gain to the trend.** `crypto-real-yield-or-trend-6m` changed only the length of the coin's own mean. Its write-up says that the thesis held by its numbers, but not by its mechanism.

`ief-real-yield-cpi` makes a real yield from `DGS10` less CPI inflation. It belongs to the family of `ief-real-yield-value`, and was also rejected.

**Portfolios.** Eight portfolios hold one of these strategies:

- `eight-sources-equal-risk` and `eight-sources-past-risk`, both paper trades, hold `gold-real-yield-shock-exit` as one of eight sources.
- `commodities-weekly-three-sleeves-equal` and `equities-gold-weekly-vix-regime` hold it too, and are candidates.
- `inverse-volatility-four-assets` holds `gold-real-yield`, `bonds-quarterly-founders-shared-pool` holds `ief-real-yield-value`, and `crypto-hourly-vol-real-yield-pool` holds `crypto-real-yield-or-trend`. All three are candidates.
- `equities-daily-four-rules-hrp` holds `vnq-real-yield`, and was rejected.

**Earlier draws.** In gold, `draw-1201220519` gave the first rule, and `draw-1201232356` and `draw-1211060659` revised it. `draw-1203061428` and `draw-1213120832` gave the Treasury rules, and `draw-1203093640` the property rule. In crypto, `draw-1203164819` gave the first rule, and `draw-1203195649`, `draw-1205003201` and `draw-1211145437` revised it. This draw, `draw-1225064944`, is the first research draw on the series.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-22 the yield went from 2.93 to 2.86. It hardly moved over the quarter, but it travelled far within it. It touched 2.95 on 2026-10-05, fell to 2.60 on 2026-10-30 and 2026-11-05, and was back at 2.95 on 2026-12-03. The ten-year nominal yield fell 0.27 points from end to end, and the breakeven 0.20. So the bond market priced lower inflation, and almost the same real return.

| Date | Event | Change in `DFII10` | Change in `DGS10` | `IEF` that session | `GLD` that session |
| --- | --- | ---: | ---: | ---: | ---: |
| 2026-10-02 | Payrolls, 8:30 a.m. | +0.04 | +0.04 | −0.28% | −0.68% |
| 2026-10-14 | CPI, 8:30 a.m. | −0.04 | −0.02 | +0.19% | −1.49% |
| 2026-10-22 | No scheduled event in this report's sources | −0.12 | −0.17 | +1.08% | −2.63% |
| 2026-10-28 | FOMC holds its rate, 2:00 p.m. | +0.03 | +0.06 | −0.27% | +0.33% |
| 2026-11-06 | Payrolls, 8:30 a.m. | +0.03 | +0.02 | −0.12% | −0.79% |
| 2026-11-10 | CPI, 8:30 a.m. | +0.12 | +0.10 | −0.86% | −2.68% |
| 2026-12-04 | Payrolls, 8:30 a.m. | −0.05 | −0.07 | +0.54% | +1.19% |
| 2026-12-09 | FOMC raises its rate to 4 to 4-1/4%, 2:00 p.m. | −0.07 | −0.09 | +0.43% | +2.35% |
| 2026-12-10 | CPI, 8:30 a.m. | −0.01 | +0.01 | +0.28% | −4.13% |

The FOMC's decisions are from [DGS10](DGS10.md), section 7. The days of CPI and payrolls are from `release.10` and `release.50`. CPI and payrolls came before the open, and the FOMC's statements in the session, so the same session took each one. The returns come from `scripts/ticker_news.py`. Each one is the whole day's, so it holds the day's other news too.

- **CPI of 2026-11-10 was the largest rise.** The yield rose 0.12, and 0.08 more by 2026-11-12, the next value in the store. `GLD` fell 2.68% and 2.82% in the two sessions.
- **The Fed raised its rate and the real yield fell.** It fell 0.07 on 2026-12-09.
- **Gold did not always follow.** On 2026-10-22 the yield fell 0.12 and `GLD` fell 2.63%. On 2026-12-10 the yield hardly moved and `GLD` fell 4.13%.
- **Other large days:** −0.11 on 2026-11-20 and +0.10 on 2026-12-01. No source here gives a cause. The quarter's daily standard deviation was 0.046, against 0.039 for the year.
- **Sentiment:** not applicable. `gdelt` has no series for `DFII10`.

### Ahead

From 2026-12-22 to the end of 2027Q1 (2027-03-31):

- **Daily values.** One value for each business day, usually known two days after its date.
- **CPI:** 2027-01-13, 2027-02-11 and 2027-03-10, at 8:30 a.m. **Payrolls:** 2027-01-08, 2027-02-05 and 2027-03-05, at 8:30 a.m. (the BLS schedules, from [DGS10](DGS10.md), section 7).
- **The FOMC:** statements on 2027-01-27 and 2027-03-17 (`fomc.statement`).
- **The rules, on the value of 2026-12-22:**
  - The yield is 0.07 above its value 20 values before. So `gold-real-yield` and `vnq-real-yield` would hold bills, and `gold-real-yield-shock-exit` would hold `GLD`.
  - It is 0.58 above its value 126 values before, just over the limit of `crypto-real-yield-shock`. A small fall before January would keep that rule in the coins.
  - It is far above its mean of 1,260 values, 1.62. So `ief-real-yield-value` will most likely hold `IEF`.
- **Revisions:** this report knows of no planned change to the series.

## 8. Ideas

These are ideas to test, not edges. Each comes after a read of the whole history, so it counts as a trial in its family when an explore draw builds it. The direction of the yield over one month has failed in three markets. So none of these uses it again.

- **The real yield as value, held through TIPS.** Register a TIPS fund first (#4173). Each quarter, hold it while the yield is above its own mean of the last 1,260 values, and bills otherwise. Source: Asness, Moskowitz and Pedersen ([review](../literature/value-momentum-everywhere.md)). It belongs to the family of `ief-real-yield-value`, which held nominal bonds and so also took the risk of inflation. Refuted if the net Sharpe ratio is not above that of the TIPS fund held always. `data_through: 2026-12-22`.
- **Was the gold shock a real rate or a rush for cash?** Split the nine exits of `gold-real-yield-shock-exit` by what `T10YIE` did over the same 20 values. If it fell by more than 0.25 points, count the shock as a rush for cash. This is a check of a live rule, not a new strategy. Source: the trading premium of section 5 ([review](../literature/tips-from-tips.md)). Refuted if `GLD` did as badly in the other shocks as in the rushes for cash. Nine exits give little power, so report each one. `data_through: 2026-12-22`.
- **Property funds after a real-yield shock.** Each month, hold `VNQ` unless the yield rose over 0.5 points in 126 values, else bills. Source: the stronger link of `VNQ` since 2022 in section 4, and the cost drag of `vnq-real-yield`, whose family it joins. The limit is that of `crypto-real-yield-shock`, fixed before the test. Refuted if the net Sharpe ratio is not above that of `VNQ`, or if the gain disappears without 2022. `data_through: 2026-12-22`.
- **A real-yield filter on biotech.** Each month, hold `IBB` unless the yield rose over 0.5 points in 126 values, else bills. Source: the need of biotech firms for outside capital ([review](../literature/financing-biomedical-innovation.md)). Refuted if the net Sharpe ratio is not above that of `IBB`, or if the same filter does as well on `SPY`. In the second case, the filter says nothing about biotech. The rejected credit-spread filter of section 5 is a reason for doubt. `data_through: 2026-12-22`.
