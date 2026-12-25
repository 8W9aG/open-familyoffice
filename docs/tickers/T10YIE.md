---
ticker: T10YIE
written: 2026-12-24T18:21:00Z
quarter: 2026Q4
data_through: 2026-12-23
driver: ""
summary: >-
  The ten-year breakeven inflation rate: the yield of a ten-year Treasury less the yield of a
  ten-year inflation-indexed one, in percentage points. It is the bond market's price of
  inflation, but it also holds premia for risk and for poor trading, and it moves with oil and
  stocks. Nobody can trade the series. The project uses its direction as a gate on commodities,
  Treasuries, crypto and Kalshi's CPI markets, and no gate beat holding the asset or bills.
sources:
  - "Registry dataset fred, series T10YIE (5,998 daily values, 2003-01-02 to 2026-12-23, with ALFRED's vintages from 2014-01-28)"
  - "Registry dataset fred, series DGS10, DFII10, DCOILWTICO and CPIAUCSL"
  - "Registry dataset yahoo-finance, series SPY"
  - "Registry dataset macro-calendar, series fomc.statement and release.10"
  - registry/tickers/T10YIE.yaml
  - registry/datasets/fred.yaml
  - registry/graphs/all.json
  - registry/graphs/suggested-edges.json
  - open_familyoffice/storage/late_posts.py
  - open_familyoffice/store/vintages.py
  - open_familyoffice/research/closes.py
  - open_familyoffice/evaluation/conditions.py
  - "backtests/*.json for the units in section 6"
  - "scripts/ticker_news.py IEF, run on 2026-12-24 for the sessions in section 7"
  - "DGS10.md, sections 1 and 7, for the Treasury's method, the FOMC's decisions and the dates of CPI (from the Treasury, the Federal Reserve and the BLS)"
  - "CL.md, section 5, for oil's supply news of 2026"
  - docs/literature/fred-api-point-in-time.md
  - docs/literature/campbell-sunderam-viceira-bonds.md
  - docs/literature/commodity-futures-facts.md
  - docs/literature/inflation-narratives-fomc-media.md
  - docs/literature/tips-from-tips.md
  - docs/literature/tips-treasury-bond-puzzle.md
---

## 1. What it is

`T10YIE` is the ten-year breakeven inflation rate (`registry/tickers/T10YIE.yaml`). It is the yield of a ten-year nominal Treasury less the yield of a ten-year Treasury inflation-protected security (TIPS). If inflation over the ten years averages the breakeven rate, the two bonds pay about the same. If inflation is higher, the TIPS pay more.

**Definition, checked in the store.** The series equals `DGS10` less `DFII10` on each of the 5,997 days that all three have, with no difference at two decimals. So it holds no information that those two yields do not. It is a difference of two yields, in percentage points, and not a forecast that anybody makes.

**What the number mixes.** The write-ups of `ief-breakeven-trend` and `kalshi-cpi-breakeven-lead` name three parts:

- the inflation that investors expect,
- a premium for the risk of inflation, which raises the rate,
- a premium for the poorer trading of TIPS, which lowers the rate, and most of all in a crisis.

The series cannot separate them.

**Method.** The Treasury fits `DGS10` from indicative bid-side quotes, taken at or near 3:30 p.m. in New York ([DGS10](DGS10.md), section 1). So one leg is a point on a fitted curve, not the yield of a bond that traded. This report read no document on the method behind `DFII10`.

**No venue, cost or tax.** The registry marks the series `tradable: false`. An investor would get a similar exposure by holding TIPS and selling nominal Treasuries of the same duration. The registry has no TIPS fund, so no unit here can do that.

**Release.** FRED gives one value for each business day. Since June 2019 each value becomes known at 00:00 UTC after its own date. That is the evening of the same day in New York (section 3).

**Seasonal adjustment and revisions.** The series is a difference of market yields, with no seasonal adjustment. Two values have been revised, each by 0.01 (section 3).

## 2. Who runs it

Not applicable. The series is untradable. FRED, of the Federal Reserve Bank of St. Louis, publishes it (section 1).

## 3. The data

The one registered source is `fred`, symbol `T10YIE`: 5,998 daily values from 2003-01-02 to 2026-12-23.

- **Point in time before 2014.** ALFRED's first vintage of the series is 2014-01-28. It holds 2,769 values, up to 2014-01-24. For those the store has no record of the true release. The harness estimates it, as the value's date plus the usual lag for its weekday (`open_familyoffice/store/vintages.py`). So 46% of the history rests on a model of the release ([review](../literature/fred-api-point-in-time.md)). A revision before 2014 would not show.
- **The release lag changed in 2019.** From 2014 to 2019-06-20 no value became known one day after its date. The usual lag was two days, or four over a weekend. From 2019-06-21 nearly every value has a lag of one day. From 2020 on, only 16 values took longer. So a daily rule reads fresher values after June 2019 than before.
- **It is known before its own legs.** The tick first saw the value of 2026-12-22 on 2026-12-23 at 00:07 UTC. It first saw the values of `DGS10` and `DFII10` for that date a day later. The tick's log also shows that `T10YIE` was never missing after its `known` time from 2026-11-29 to 2026-12-09 (`open_familyoffice/storage/late_posts.py`).
- **Revisions.** The value of 2022-04-01 went from 2.79 to 2.80, and that of 2022-05-18 from 2.71 to 2.72. `DGS10` was corrected by 0.01 for the same two dates.
- **Gaps.** The numbers block finds no gap over seven days. The longest is four days. Federal holidays have no value.
- **The hour is not on record.** `open_familyoffice/research/closes.py` has no hour for this series, so the dependency graph can't mark an edge that comes only from the clock (#4089). The identity in section 1 is a lead: one leg, `DGS10`, is struck at about 3:30 p.m.

**What our copy cannot show, and better sources:**

- **A model of expected inflation** (Cleveland Fed's `EXPINF10YR` on FRED, key, low): it takes out the two premia and starts in 1982. `ief-breakeven-trend` lists it under `wanted`.
- **A TIPS fund** (Yahoo Finance, free, high): with one, a rule could trade the breakeven against `IEF`, and not only read it.
- **Inflation swaps** (provider not yet chosen, paid, medium): they price inflation with no TIPS in the trade.
- **History before 2003** (none in FRED's series): the whole record holds two deep crises and one burst of high inflation.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py T10YIE` through 2026-12-23. The levels by date, the largest days and the links with other yields and oil come from the same store. They describe the past and test nothing. All changes are in percentage points.

- **Level:** the mean is 2.11 and the median 2.23. The rate was between 1.5 and 2.5 on 84% of the days. The low is 0.04, on 2008-11-20, and the high 3.02, on 2022-04-21. It has never been below zero. On 2026-12-23 it was 2.17, higher than on about 45% of the days.
- **Changes:** the mean change is 0.0001 a day and the standard deviation 0.0334, about 3 basis points. `DGS10` moves about 6 basis points a day, so most of a Treasury's daily move is in the real yield.
- **Largest fall:** 2.72 points, from 2004-05-19 to 2008-11-20. The rate took 4,743 days to come back, until November 2021. For a series that nobody can hold, this "loss" is a fall in the price of inflation.
- **Shape:** the skew is −0.37 and the kurtosis 12.96, against 3 for a normal distribution. The tail exponents are 2.63 ± 0.15 for falls and 3.07 ± 0.18 for rises.
- **Autocorrelation:** 0.108 at lag 1, against a standard error of 0.013, and near zero at lags 5 and 21. That error assumes a constant variance, which this series does not have. The size of the change correlates at 0.250, 0.221 and 0.159 at the three lags, so turbulent spells last.
- **Calendar:** each weekday's mean is within about one standard error of zero. The largest monthly means are +0.004 in January and −0.004 in August. They are two of 17 means on one history.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y`. The standard deviation is 0.028, 0.031, 0.062 and 0.054. The mean change is within about one standard error of zero in conditions 1, 2 and 4. It is −0.012 ± 0.006 in condition 3, which has only 93 days.
- **Benchmarks:** the correlation is 0.298 with `SPY` (beta 0.86 ± 0.07) and −0.204 with `AGG`. It is only 0.061 with `GLD` and 0.075 with `BTC-USD`. So the rate moves with stocks far more than with the two assets often called inflation hedges.
- **Oil:** the correlation with the change in the WTI spot price (`DCOILWTICO`) is 0.30 over one day, 0.40 over five and 0.51 over 21. The longer spans overlap. With `SPY` it is 0.30, 0.42 and 0.47.
- **Its two legs:** the daily change has a correlation of 0.447 with `DGS10` and −0.156 with `DFII10`. In 2008 and 2009 the second was −0.31, so the two legs parted most in the crisis.
- **Dependency graph:** the latest build, of 2026-12-15, holds `T10YIE` and finds no usable edge into or out of it. The build as of 2020-01-01 suggests none (`registry/graphs/suggested-edges.json`). An earlier paper listed ten daily edges into it and three out of it ([paper](../../papers/dependency-graph/README.md)). Most of the ten came from stock funds, one day before. Such an edge can come from the clock alone (#3882).

**The rate against the inflation that followed.** The store has 166 months, from January 2003 to November 2016, for which the next ten years of `CPIAUCSL` are complete. The breakeven averaged 2.10, and CPI then rose 2.24% a year. Month by month the gap went from −1.06 to +1.96 points. The correlation between the two was −0.30. The ten-year spans overlap, so this is little more than one independent observation. It gives no support to reading the level as a good forecast.

**Regimes and the largest moves.** The data give the dates. This report read no source on their causes, except where it names one.

- **2003 to mid-2008, a narrow range:** the rate stayed between 2.16 and 2.76 from 2004 to 2007. The daily standard deviation in 2007 was 0.018.
- **Late 2008, the collapse:** the rate fell from 2.57 at its high of the year to 0.04 on 2008-11-20. That day's fall, 0.36, is the largest in the series. Seven of the twelve largest falls came from September to November 2008. The largest rise, 0.33, came on 2008-09-19.
- **2009 to 2014, back in the range:** it ended 2009 at 2.37, and reached 2.64 in 2011 and in 2012.
- **2015 to 2019, low and calm:** the rate fell to 1.18 in 2016, and ended 2019 at 1.77.
- **2020, a second collapse:** the rate fell 0.32 on 2020-03-09, and the year's low was 0.50. It ended the year at 1.99.
- **2021 and 2022, the peak:** the rate rose to its record of 3.02 in April 2022, and ended that year at 2.30.
- **2023 to 2026, back in the range:** in 2026 the high was 2.50, on 2026-05-04, and the low 2.07, on 2026-12-15. CPI rose 3.7% over the year to November 2026, well above the rate.

**Hindsight.** The regimes above were drawn after the fact, from the finished chart. No rule could have named them at the time.

## 5. What drives it

- **Expected inflation.** The policy path, wages and energy prices change what investors expect. The FOMC's own stories matter for households: each one that the press repeats raises their expectations by about half a percentage point ([review](../literature/inflation-narratives-fomc-media.md)). That paper measures a survey, and uses breakevens only as a control.
- **Oil.** Section 4 shows the link. A ten-year rate has little reason to follow this month's oil price, yet it does. The report on `CL` names the supply news that moved oil in 2026 ([CL](CL.md), section 5). `commodities-breakeven-trend` warned that a rule on this rate may be a commodity trend rule in disguise.
- **The risk of inflation, and its sign.** Campbell, Sunderam and Viceira find that the covariance of US bonds and stocks changed sign. It was positive in the early 1980s, when bonds were "inflation bets", and negative in the 2000s, when they were "deflation hedges" ([review](../literature/campbell-sunderam-viceira-bonds.md)). In their model that shift lowers the ten-year nominal term premium by about 2 points. The breakeven's positive correlation with `SPY` fits a market in which falling inflation is bad news.
- **How well TIPS trade.** In a rush for cash, investors sell TIPS more than nominal Treasuries. Then the breakeven falls with no change in expected inflation. The write-up of `ief-breakeven-trend` gives this as the reason for the depth of the fall of 2008. A model by D'Amico, Kim and Wei agrees: it puts this premium near 3 points after the Lehman bankruptcy ([review](../literature/tips-from-tips.md)). Fleckenstein, Longstaff and Lustig measure it from inflation swaps, and find less: a peak of 1.75 points, or about 40% of the fall ([review](../literature/tips-treasury-bond-puzzle.md)).
- **Commodities as the other side.** Gorton and Rouwenhorst find a correlation of commodity futures with inflation of only 0.01 over a month and 0.45 over five years ([review](../literature/commodity-futures-facts.md)). So a monthly rule that joins the two asks for a link that is weak at that span.

**Literature still to review.** This run was unattended and read no web page.

- **#1541:** Brooks (2017), on macro momentum, the source of `ief-breakeven-trend`.
- **#3966 and #3967:** two papers on bitcoin and inflation, behind `crypto-breakeven-rising`.

## 6. What the project knows

No unit trades `T10YIE`: it is untradable. Five strategies read it, each through its direction and never its level. The numbers come from `backtests/` on 2026-12-24. Returns are net of costs and before UK tax.

| Strategy | Rule | Span | Sharpe | Benchmark's Sharpe | Largest loss | Verdict |
| --- | --- | --- | ---: | ---: | ---: | --- |
| `commodities-breakeven-trend` | Each month, five commodity ETFs while the rate rose over 63 values, else bills | 2004–2026 | +0.19 | +0.31 | −43.0% | **rejected** |
| `commodities-breakeven-trend-confirmed` | The same, and only a fund whose 252-day return is above zero | 2005–2026 | +0.07 | +0.30 | −28.0% | **rejected** |
| `commodities-breakeven-or-trend` | A fund while the rate or its own 63-day return rose | 2005–2026 | +0.25 | +0.33 | −57.2% | **rejected** |
| `ief-breakeven-trend` | Each quarter, `IEF` while the rate is below its value 252 values before, else bills | 2004–2026 | −0.04 | +0.15 | −12.8% | **rejected** |
| `crypto-breakeven-rising` | Each quarter, `BTC-USD` and `ETH-USD` while the rate rose over 63 values, else bills | 2015–2026 | +0.77 | +1.14 | −93.5% | **candidate** |

The benchmark is the same assets bought and held. One strategy reads the five-year rate, `T5YIE`. `kalshi-cpi-breakeven-lead` buys the side of Kalshi's CPI markets that a month's move favours. It was rejected, with a Sharpe ratio of −0.29.

What they found:

- **No gate beat its benchmark.** This holds in three markets and at two horizons. The candidate label of `crypto-breakeven-rising` comes from the coins' own rise. Its write-up says that the thesis did not hold.
- **The gate picked its days no better than chance.** The harness compares each rule with random spells of the same length. The null p-values are 0.68, 0.75, 0.71, 0.85 and 0.60, in the table's order.
- **It did step aside in late 2008.** The first commodity rule was out for most of that fall, as its thesis said. One crash is too few to rest a rule on.
- **It turned late in Treasuries.** `ief-breakeven-trend` missed much of the gains of 2010, 2011 and 2020, because the rate rose while nominal yields fell.

**Portfolios.** `commodities-monthly-momentum-breakeven-equal` holds `commodities-breakeven-trend` with sector momentum. It was rejected, with a Sharpe ratio of +0.26 against +0.32 for the funds held. `bonds-quarterly-founders-shared-pool` gives `ief-breakeven-trend` a mean weight of about 4%. It is a candidate, at +0.39 against +0.37.

**Earlier draws.** `draw-1202103537` registered the first rule. `draw-1202170651` and `draw-1204211755` revised it. `draw-1210165415` gave the Treasury rule and `draw-1223153600` the crypto rule. `draw-1224181802` is the first research draw on the series.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-23 the rate fell from 2.36 to 2.17. Its low, 2.07 on 2026-12-15, is also the low of 2026. From 2026-09-30 to 2026-12-22 the ten-year nominal yield fell 0.27 points and the breakeven 0.20. So most of the fall in the nominal yield was a lower price of inflation, not a lower real yield.

**Oil fell too.** WTI went from 97.18 dollars on 2026-09-30 to 109.72 on 2026-10-23, and to 77.73 on 2026-12-15, the day of the breakeven's low. By 2026-12-22 it was back at 86.64, and the breakeven at 2.16. This is a match of dates, not a test of cause.

| Date | Event | Change in `T10YIE` | Change in `DGS10` | Change in `DFII10` | `IEF` that session |
| --- | --- | ---: | ---: | ---: | ---: |
| 2026-10-14 | CPI, 8:30 a.m. | +0.02 | −0.02 | −0.04 | +0.19% |
| 2026-10-28 | FOMC holds its rate, 2:00 p.m. | +0.03 | +0.06 | +0.03 | −0.27% |
| 2026-11-10 | CPI, 8:30 a.m. | −0.02 | +0.10 | +0.12 | −0.86% |
| 2026-12-09 | FOMC raises its rate to 4 to 4-1/4%, 2:00 p.m. | −0.02 | −0.09 | −0.07 | +0.43% |
| 2026-12-10 | CPI, 8:30 a.m. | +0.02 | +0.01 | −0.01 | +0.28% |

The FOMC's decisions are from [DGS10](DGS10.md), section 7, and the CPI days from `release.10`. CPI came before the open and the FOMC's statements in the session, so the same session took each one. The `IEF` returns come from `scripts/ticker_news.py IEF`.

- **The scheduled events moved the rate little.** None of the five moved it by more than 0.03. The quarter's daily standard deviation was 0.022.
- **CPI of 2026-11-10 moved the real yield.** The nominal yield rose 0.10 and the breakeven fell 0.02. So the whole rise was in the real yield.
- **The largest moves had no scheduled event in this report's sources.** The rate fell 0.05 on 2026-10-22 and 0.05 on 2026-11-02. WTI fell from 107.56 to 100.06 on the second of those days. On the first, `DGS10` fell 0.17, and no source here gives the cause.
- **Sentiment:** not applicable. `gdelt` has no series for `T10YIE`.

### Ahead

From 2026-12-23 to the end of 2027Q1 (2027-03-31):

- **Daily values.** One value for each business day, known at 00:00 UTC after its date.
- **CPI:** 2027-01-13, 2027-02-11 and 2027-03-10, at 8:30 a.m. (the BLS schedule, from [DGS10](DGS10.md), section 7).
- **The FOMC:** statements on 2027-01-27 and 2027-03-17 (`fomc.statement`).
- **The rules:** the strategies of section 6 act next at the start of January 2027. The rate is far below its value of late September, 2.36, so the 63-value gates will most likely be closed. It was 2.25 at the end of 2025, so `ief-breakeven-trend` will most likely hold `IEF`.
- **Revisions:** this report knows of no planned change to the series.

## 8. Ideas

These are ideas to test, not edges. Each comes after a read of the whole history, so it counts as a trial in its family when an explore draw builds it. The direction of the rate has failed as a gate five times. So none of these uses it again.

- **Value in the breakeven, traded with a TIPS fund.** Register a TIPS fund first (#4173). Each quarter, hold it when the rate is below its own mean of the last 1,260 values, and `IEF` when it is above. Source: section 4, where the rate came back to its range after 2008, 2016 and 2020. Refuted if the net Sharpe ratio is not above that of an equal mix of the two funds. Also refuted if the gain disappears without 2008 and 2020. `data_through: 2026-12-23`.
- **TIPS after a rush for cash.** When the rate falls more than 0.5 points in 21 values, hold a TIPS fund in place of `IEF` for the next 126 sessions. Source: the trading premium of section 5. The gap closed from 1.75 points to about 0.4 in the year after November 2008 ([review](../literature/tips-treasury-bond-puzzle.md)). It needs the fund of #4173. Refuted if the mean excess over `IEF` after such falls is not above that of random spans of the same length (permutation test). There are few such falls, so the test has little power. `data_through: 2026-12-23`.
- **Bonds as a hedge only while inflation news is good news for stocks.** Each quarter, hold `IEF` beside `SPY` while the correlation of daily changes in the rate with `SPY`'s returns over 252 values is above zero. Hold bills in place of `IEF` otherwise. Source: Campbell, Sunderam and Viceira ([review](../literature/campbell-sunderam-viceira-bonds.md)). It is close to `ief-stock-bond-hedge` and its planned revision (#3085), so it belongs in that family. Refuted if its drawdown is not smaller than that of `SPY` with `IEF` held always, at the same or a higher net Sharpe ratio. `data_through: 2026-12-23`.
- **The part of the rate that oil does not explain.** Fit the 21-value change of the rate on that of `DCOILWTICO` over a trailing window, and read only the rest. Test it first as a forecast of the next year's CPI, against the plain change. Source: the correlation of 0.51 in section 4. This is a check of the signal, not a strategy. Refuted if the rest forecasts CPI no better out of sample than the plain change does. `data_through: 2026-12-23`.
