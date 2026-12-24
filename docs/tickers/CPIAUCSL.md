---
ticker: CPIAUCSL
written: 2026-12-10T07:29:47Z
quarter: 2026Q4
data_through: 2026-10-01
driver: ""
summary: >-
  The US consumer price index for all urban consumers, all items. The Bureau of Labor
  Statistics makes it, and we read it from FRED. It is a price level that nobody can trade.
  Our copy has every month from 1947 except October 2025. It has the vintages from 1972, so
  a rule can read each value as it was first published. The rules here that gate
  commodities, gold, bonds or EURUSD on it did worse than holding the asset or bills.
sources:
  - "Registry dataset fred, series CPIAUCSL (957 monthly values, 1947-01-01 to 2026-10-01, with ALFRED's vintages from 1972-07-21)"
  - registry/tickers/CPIAUCSL.yaml
  - registry/datasets/fred.yaml
  - registry/README.md
  - open_familyoffice/store/vintages.py
  - open_familyoffice/graph/panel.py
  - "backtests/*.json for the strategies in section 6"
  - docs/literature/bls.md
  - docs/literature/fred-api-point-in-time.md
  - docs/literature/truflation.md
  - docs/literature/inflation-narratives-fomc-media.md
  - docs/literature/commodity-futures-facts.md
  - docs/literature/welch-goyal-equity-premium.md
  - docs/literature/value-momentum-everywhere.md
  - docs/literature/expected-returns-ilmanen.md
---

## 1. What it is

`CPIAUCSL` is the US consumer price index for all urban consumers, all items (`registry/tickers/CPIAUCSL.yaml`). It is the price of a fixed basket of consumer goods and services, as an index. The Bureau of Labor Statistics (BLS) makes it, and FRED, the database of the Federal Reserve Bank of St. Louis, republishes it. The repo reads BLS data only through FRED (`docs/literature/bls.md`). The index is a number, not an asset, so nobody can trade it. It has no venue, cost or tax.

**Units.** The value is an index level: 337.476 for October 2026. A change of one point is a different share of the level in each decade. The level was 21.48 in January 1947. So a change of 0.33 points was 1.5% in 1947 and 0.1% in 2026. Section 4 gives the changes in percent where it matters.

**Seasonal adjustment.** The store's vintages show the pattern of a seasonally adjusted series. Each February from 2010 to 2026, one vintage changed the values of the past five calendar years, about 60 of them. `docs/literature/bls.md` says that the BLS revises seasonally adjusted CPI each February. The repo has no file that gives the method of the adjustment.

**Release.** One value a month. FRED dates each value on the first day of its month. Since 2010, each value became known 38 to 60 days after that date, with a median of 44 days. So the October 2026 value, dated 2026-10-01, became known on 2026-11-11. These lags come from the store's vintages (section 3). The repo has no copy of the BLS release calendar.

**Revisions.** The store shows three kinds. The February revision of five years, above. Two changes of the index base, which section 3 describes. And small changes to single months, such as four values in the vintage of 2016-10-19.

## 2. Who runs it

Not yet researched, see #2434. The next renewal of this report fills in this section.

## 3. The data

The one registered source is `fred`, symbol `CPIAUCSL`: 957 monthly values from 1947-01-01 to 2026-10-01. The fetcher asks ALFRED, FRED's archive, for every vintage, and marks each value as known from the day after its vintage date (`registry/datasets/fred.yaml`). The store holds 671 vintages, from 1972-07-21 to 2026-11-10. 656 of the 957 values have more than one version.

- **A missing month.** The series has no value for October 2025. The numbers block shows it as the longest spacing, 61 days, from 2025-09-01 to 2025-11-01. The release of September 2025 also came late: it became known on 2025-10-25, 54 days after its date, against the median of 44. This report has no source that says why the month is missing.
- **The gap changes the 12-month rules.** A rule such as `return(series(fred.CPIAUCSL), months)` counts the series' own values, not months (`registry/README.md`, "Offsets and clocks"). So each window of 12 values that ends from November 2025 to October 2026 spans 13 months. The October 2026 value, read 12 values back, is a rise of 4.08% from September 2025. The rise over the 11 months from November 2025 is 3.82%. `commodities-in-inflation`, `commodities-in-inflation-trend` and `ief-real-yield-cpi` read CPI inflation over 12 values. From the November 2026 value on, 12 values back is again 12 months.
- **Point in time before 1972.** ALFRED's first vintage, of 1972-07-21, holds only the values from 1970-12-01. The 288 values from 1947-01-01 to 1970-11-01 first appear in the vintage of 1994-02-18. `open_familyoffice/store/vintages.py` does not use that date. It estimates each early value's release as its own date plus the series' usual lag. That is a model of when each value was public, not a record. No strategy here starts before 2002, so none reads these estimates.
- **Two changes of base.** The value for December 1987 was 345.9 in the vintage of 1988-01-21 and 115.5 in that of 1988-02-27. The value for May 1972 was 124.68 until the vintage of 1994-02-18 made it 41.6. So the vintages before each change hold the index on another base, about three times larger. A rule that divides one vintage's value by another's across such a change would read a fall of two thirds. The repo reads each value as known at each bar. Every value in one vintage has the same base, so the strategies here read no false fall. The store does not name the bases.
- **Revisions of the monthly change.** From 2000, this report compared each month's change as first published with the change in the latest vintage. The median absolute difference is 0.06 percentage points, and 30% of the months differ by more than 0.1. The largest is November 2004: +0.16% as first published and +0.47% now. A backtest that read only the latest vintage would see changes that nobody had at the time. The strategies here read the store as of each day.
- **Headline only.** The series is all items. It has no core index (without food and energy) and no components.

**What our copy cannot show, and better sources:**

- **The unadjusted index** (FRED `CPIAUCNS`, free, medium): the same index with no seasonal adjustment, so with no February revision of five years. It would let a rule read 12-month changes that do not move when the seasonal factors change.
- **Core CPI** (FRED `CPILFESL`, free, medium): the index without food and energy. It would separate a rule's response to an oil shock from one to broad inflation.
- **Inflation expected by the market** (FRED `T5YIE`, the 5-year breakeven rate, free, high): the robustness test of `../literature/inflation-narratives-fomc-media.md` uses it. It is daily, and it does not wait 44 days for a release.
- **A nowcast of the next release** (Cleveland Fed inflation nowcasting, free, medium): #1991 and #2296 review the method. It would show how much of each release the market already expected.
- **A daily private index** (Truflation, paid): `../literature/truflation.md` rejects it. The licence forbids publication, and its history before the index started is back-cast. Its "lead" over CPI may be only the release delay.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py CPIAUCSL` through 2026-10-01. They describe the past and test nothing. The numbers block gives changes in index points from one value to the next. Because the level rose about sixteen times, a point is a smaller share of the level each decade. So the block's means and spreads mix the size of inflation with the size of the level. The percentages below come from the same store.

- **History:** 957 values and 956 changes, from 1947-01-01 to 2026-10-01. The median spacing is 31 days.
- **Changes:** the mean change is +0.33 points a month, with a standard deviation of 0.49 points.
- **Largest fall:** 7.62 points, from 219.016 in July 2008 to 211.398 in December 2008, recovered in 669 days. This is the largest fall of the price level in the history. November 2008 had the largest monthly fall, −1.77%.
- **Shape:** the skew is +0.62 and the kurtosis 15.48, against 3 for a normal distribution. The lower tail is the heavier: the Hill exponent is 0.79 ± 0.11 for falls and 2.76 ± 0.40 for rises. The heavy lower tail comes from a few months, most of them in late 2008 and 1949.
- **Autocorrelation:** 0.585 at lag 1, 0.307 at lag 5 and 0.203 at lag 21, each in months, with a standard error of 0.032. So inflation in one month tends to continue in the next months. Part of this comes from the units: a change in points grows with the level, and that trend alone makes the changes correlate.
- **Day of week and month:** the "day of week" table gives the weekday of each month's first day, not of a release. So it has no meaning here. The month table shows the lowest means in November (+0.244 ± 0.071) and December (+0.266 ± 0.049). The highest is in September (+0.400 ± 0.057). The series is seasonally adjusted, and the means are in points, so this report reads no season into them.
- **Market conditions:** the conditions come from VIX and the 2-to-10-year Treasury spread, so they start in 1990 and cover 429 months. The standard deviation of the change is 0.39 to 0.46 points in conditions 3 and 4, and 0.65 to 0.82 in conditions 1 and 2. The means are +0.51 and +0.59 points in conditions 1 and 2, and +0.31 to +0.37 in conditions 3 and 4. The conditions are not spread evenly over the decades, so the level's growth can explain part of this.
- **Benchmarks:** the change has a correlation with the same month's return of +0.149 with SPY and −0.086 with AGG. It is +0.057 with GLD and −0.025 with BTC-USD. These rest on 134 to 260 months. Each beta is within 1.4 standard errors of zero. They are of the same month, but a value becomes public about 44 days later. So they say nothing about a lead.
- **Dependency graph:** the latest build has no usable edge. The graph reads the series as a monthly log level (`open_familyoffice/graph/panel.py`).

**Inflation over 12 months.** Over 944 months with a value a year before, the 12-month rise had a median of 2.87%. It was above 3% in 47% of the months and below zero in 4%. Its peaks and troughs:

| Month | 12-month change | Kind |
| --- | ---: | --- |
| 1948-01 | +10.2% | Peak |
| 1949-08 | −3.0% | Trough, the lowest |
| 1951-04 | +9.6% | Peak |
| 1955-06 | −0.9% | Trough |
| 1974-11 | +12.2% | Peak |
| 1980-03 | +14.6% | Peak, the highest |
| 1990-10 | +6.4% | Peak |
| 2008-07 | +5.5% | Peak |
| 2009-07 | −2.0% | Trough |
| 2015-01 | −0.2% | Trough |
| 2020-05 | +0.2% | Trough |
| 2022-06 | +9.0% | Peak |

This report read no source on the causes of these moves, so it names none, with one exception. `../literature/inflation-narratives-fomc-media.md` reviews a paper on 2019 to 2023. That paper lists six stories that the FOMC told for the rise of inflation. They are supply chains, labour shortage, the pandemic, the energy crisis, pent-up demand, and the Russia–Ukraine war. The paper measures how those stories spread, not whether they are true.

**The spread of monthly changes.** In percent, the standard deviation of the monthly change was 0.40% before 1984, 0.25% from 1984 to 2019 and 0.32% from 2020.

**2025 to 2026.** The 12-month rise fell from 3.02% in September 2025 to 2.39% in January 2026. Then it rose to 4.17% in May 2026, after monthly rises of 0.87% in March and 0.64% in April. June 2026 fell by 0.42%. September 2026 was 3.72%, higher than 67% of the history. October 2026 has no 12-month value, because October 2025 is missing (section 3). Over the three months to October 2026, the rise was 5.7% a year. Over six months it was 3.1% a year.

## 5. What drives it

1. **Money and demand.** Prices rise when spending grows faster than what the economy can make. Policy rates and the money supply act on spending.
2. **Costs and supply.** Energy, food and goods in short supply move the index directly. The heavy lower tail of late 2008, a fall of the level, shows how large a fast fall in a cost can be. The FOMC's six stories of 2021 to 2023 above are mostly about supply.
3. **Expectations.** Households and firms set prices and wages from the inflation that they expect. `../literature/inflation-narratives-fomc-media.md` finds that each FOMC story repeated by the press "raises household inflation expectations by about half a percentage point through the media channel".
4. **Measurement.** The basket's weights, the seasonal factors and the base change the published number with no change in prices (section 3).

These four are a general frame, and this report read no source that tests them.

**What the reviews in the repo say about inflation and assets.**

- **Commodities.** `../literature/commodity-futures-facts.md` reviews Gorton and Rouwenhorst (2006). Their commodity index had a correlation with inflation of 0.01 over monthly returns and 0.45 over five-year returns, from 1959 to 2004. So the link is a slow one, not a monthly one.
- **Stocks.** `../literature/welch-goyal-equity-premium.md` reviews Welch and Goyal (2008), who include inflation, lagged by its release, among fifteen predictors of the equity premium. Few predictors beat the historical mean out of sample.
- **Bonds and currencies.** `../literature/value-momentum-everywhere.md` reviews Asness, Moskowitz and Pedersen (2013). They measure a bond's value by its real yield, the nominal yield less inflation. They measure a currency's value by its real change, which needs each country's CPI.
- **The inflation factor.** `../literature/expected-returns-ilmanen.md` reviews Ilmanen (2011), who treats inflation as one of four factors behind asset returns.
- **Data.** `../literature/fred-api-point-in-time.md` explains ALFRED's vintages, and `../literature/bls.md` why the repo reads BLS data through FRED.

**Literature still to review.** Each source behind a strategy in section 6 has an open review issue:

- **#1075:** Erb and Harvey (2013), on gold's real value.
- **#1541:** Brooks (2017), on macro momentum.
- **#1908:** Rapach, Strauss and Zhou (2010), on combined forecasts.
- **#1241:** Taylor, Peel and Sarno (2001), on real exchange rates.

Knotek and Zaman on inflation nowcasts are #1991 and #2296. This report opened no new issue.

## 6. What the project knows

Twelve strategies read this series. The numbers are from the records in `backtests/` on 2026-12-10. Each strategy reads CPI as the store knew it at the time.

| Strategy | Rule | Span | Net return a year | Net Sharpe | Largest loss | Verdict |
| --- | --- | --- | ---: | ---: | ---: | --- |
| `commodities-in-inflation` | Each quarter, hold DBA, DBB, DBE, GLD and SLV while CPI rose over 3% in 12 values, else bills | 2005–2026 | +2.9% | +0.14 | −47.4% | **rejected** |
| `commodities-in-inflation-trend` | The same, and each fund only while its 63-day return is above zero | 2005–2026 | +1.4% | −0.02 | −24.6% | **rejected** |
| `gold-real-value` | Each quarter, hold GLD while its price over CPI is below its 5-year mean, else bills | 2010–2026 | +2.4% | +0.16 | −19.7% | **rejected** |
| `gold-real-value-zscore` | The same, with a z-score of 1,260 days below zero | 2010–2026 | +3.6% | +0.27 | −26.5% | **rejected** |
| `ief-real-yield-cpi` | Each quarter, hold IEF while the 10-year yield less 12-month CPI inflation is above its 5-year mean, else bills | 2002–2026 | +2.3% | +0.15 | −9.9% | **rejected** |
| `ief-macro-momentum` | Each month, hold IEF while most of four macro themes, one of them inflation, favour bonds, else bills | 2007–2026 | +2.2% | +0.17 | −10.6% | **rejected** |
| `equity-premium-combination` | Each quarter, hold SPY while the mean of four forecasts, one from inflation, is above the bill rate | 2003–2026 | +9.6% | +0.54 | −44.6% | **candidate** |
| `eurusd-real-value` | Each quarter, hold EURUSD against its five-year real change | 2009–2026 | +1.7% | +0.07 | −27.0% | **rejected** |
| `eurusd-real-value-band` | The same, only when the real change is over 10% | 2009–2026 | +1.6% | +0.05 | −18.8% | **rejected** |
| `eurusd-real-value-turn` | The same band, and only when the pair moves back | 2009–2026 | +2.0% | +0.15 | −10.6% | **rejected** |
| `eurusd-real-level-band` | Each quarter, hold EURUSD against its real rate's distance from its five-year mean, over 10% | 2009–2026 | +1.9% | +0.12 | −10.3% | **rejected** |
| `eurusd-carry-real-value` | Each month, hold EURUSD on the side of the higher rate when its real value agrees | 2004–2026 | +0.5% | −0.22 | −29.7% | **rejected** |

What they found:

- **Timing with inflation lost to holding the asset.** Holding the assets gave net Sharpe ratios of +0.51 for the equal-weight commodity book, +0.40 for GLD and +0.17 to +0.18 for IEF. The rules that time them with CPI gave +0.14 to +0.27. The rules lost less in their worst falls, because they held bills for much of the time.
- **The one candidate does not beat SPY.** `equity-premium-combination` has a net Sharpe ratio of +0.54 against +0.57 for SPY over the same span. Its label comes from its own Sharpe ratio, not from an excess over SPY. Inflation is one of its four predictors, so the result does not show what inflation adds.
- **Real value in currencies did not pay.** The five EURUSD rules, in two families, earned about the bill rate or less.
- **Families.** `commodities-in-inflation` has two trials, `gold-real-value` two, `fx-five-year-value` four, and `ief-real-yield-cpi` belongs to `ief-real-yield-value`. `equity-premium-combination` belongs to `equity-premium-timing`, and `eurusd-carry-real-value` to `eurusd-carry`.

**Earlier draws.** `draw-1202102132` led to `commodities-in-inflation` and `draw-1203001156` revised it. `draw-1201222437` led to `gold-real-value`. `draw-1202044253`, `draw-1202063549`, `draw-1204102834` and `draw-1209080927` built the EURUSD real-value family, and `draw-1207193941` led to `eurusd-carry-real-value`. `draw-1203221027` led to `ief-real-yield-cpi`, `draw-1203021607` to `ief-macro-momentum` and `draw-1204060537` to `equity-premium-combination`. This draw, `draw-1210072631`, is the first research draw for the series.

## 7. This quarter

Known events from 2026-12-10 to the end of 2027Q1 (2027-03-31). This run read no release calendar, so each date below is a pattern of the store's past dates, not a date that the BLS set.

- **Monthly values.** In 2026, each value became known in the store from the 11th to the 15th of the month after its own month. So the November 2026 value should come in mid-December 2026, and the December value in mid-January 2027. The January 2027 value should come in mid-February, and the February value in mid-March.
- **The February revision.** Each February from 2010 to 2026, one vintage changed about 60 values, the five calendar years before it. So the vintage of February 2027 should change the values of 2022 to 2026. A rule that reads 12-month inflation can then see a slightly different history than before.
- **The quarterly rules.** The strategies in section 6 that act each quarter act at the start of January 2027. Then they read the October 2026 value, or November 2026 if it is public by then. The October value's 12-value change spans 13 months (section 3).
- **The missing month.** The store shows no sign that a value for October 2025 will come. If one comes, the 12-value rules change back to 12 months at once.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`. The project has already tried CPI as a gate on commodities, gold, bonds and EURUSD, and each one lost to the asset or to bills. A new rule on this series adds to that search.

- **Time commodities with the five-year change, not the one-year change.** Gorton and Rouwenhorst (2006) find the link to inflation at five years, not at a month (`../literature/commodity-futures-facts.md`). `commodities-in-inflation` used one year. Hold the equal-weight commodity book while CPI's five-year rise is above its own past median, else bills. This is a third trial of `commodities-in-inflation`. Refuted if the net Sharpe ratio is not above that of the equal-weight book over the same span, or if the deflated Sharpe ratio fails. `data_through: 2026-10-01`.
- **Read the unadjusted index for 12-month rules.** Register `CPIAUCNS` and run the rule of `ief-real-yield-cpi` on it. A 12-month change of the unadjusted index needs no seasonal factors, so the February revision does not move it. Refuted if the gate differs from that of `ief-real-yield-cpi` in fewer than 5% of the quarters. Also refuted if the net Sharpe ratio is not above that of IEF. `data_through: 2026-10-01`.
- **Count months, not values.** A rule that measures 12-month inflation by date would not span 13 months across the missing October 2025. This needs an operator that reads a series a fixed time back, which the grammar may not have. Test it as a harness fix with its own tests first. Then rerun `commodities-in-inflation` with it and compare the gate's quarters. Refuted as a fix if no quarter's decision changes. `data_through: 2026-10-01`.
