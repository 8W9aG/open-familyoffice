---
ticker: M2SL
written: 2026-12-11T05:40:00Z
quarter: 2026Q4
data_through: 2026-10-01
driver: ""
summary: >-
  The US M2 money stock, seasonally adjusted, in billions of dollars. The Federal Reserve
  publishes it on its H.6 release, and we read it from FRED. It is a quantity that nobody can
  trade. Our copy has every month from 1959 with ALFRED's vintages from 1980, so a rule can
  read each value as it was first published. M2 fell from March 2022 to October 2023, the
  only fall of more than 1% in the history. The two crypto rules that gate on M2 growth were
  in bills only around that fall, and they did not beat holding the coins.
sources:
  - "Registry dataset fred, series M2SL (814 monthly values, 1959-01-01 to 2026-10-01, with ALFRED's vintages from 1980-02-09)"
  - registry/tickers/M2SL.yaml
  - registry/datasets/fred.yaml
  - "backtests/*.json and backtests/portfolios/*.json for the units in section 6"
  - papers/dependency-graph/README.md
  - docs/literature/fred-api-point-in-time.md
  - docs/literature/economic-causality.md
  - docs/literature/inside-the-black-box.md
  - https://www.federalreserve.gov/releases/h6/current/default.htm
  - https://www.federalreserve.gov/releases/h6/
  - https://www.federalreserve.gov/releases/h6/about.htm
  - https://www.federalreserve.gov/releases/h6/h6_technical_qa.htm
  - https://fred.stlouisfed.org/series/M2SL
---

## 1. What it is

`M2SL` is the US M2 money stock, seasonally adjusted, in billions of dollars (`registry/tickers/M2SL.yaml`, <https://fred.stlouisfed.org/series/M2SL>). The Board of Governors of the Federal Reserve publishes it on its H.6 statistical release. FRED, the database of the Federal Reserve Bank of St. Louis, republishes it. The series is a quantity, not an asset, so nobody can trade it. It has no venue, cost or tax.

**Definition.** The H.6 release defines M2 as M1 plus two parts. The first is "small-denomination time deposits". The second is "balances in retail money market funds (MMFs), less individual retirement account (IRA) and Keogh account balances at depository institutions and MMFs" (https://www.federalreserve.gov/releases/h6/current/default.htm). M1 is currency, demand deposits and "other liquid deposits", which include savings deposits.

**Changes of definition.** In May 2020 the Fed moved savings deposits into M1. M2 already held them, and the Fed's technical Q&A says that "M2 will remain unchanged" (https://www.federalreserve.gov/releases/h6/h6_technical_qa.htm). On 2026-07-28 the Fed moved the subtraction of IRA and Keogh balances to the level of the aggregate. The Q&A says that unadjusted M2 "remained unchanged" and adjusted M2 had "minor revisions". Our store shows this change: the vintage of 2026-07-29 changed 561 values, from November 1964 to June 2026.

**Release.** Until early 2021 the H.6 release was weekly. The Fed announced on 2020-12-17 that the first monthly release would come on Tuesday 2021-02-23 (technical Q&A). It now comes "on the fourth Tuesday of every month, generally at 1:00 p.m." (https://www.federalreserve.gov/releases/h6/). The store gives each value a known time of the day after its vintage (`registry/datasets/fred.yaml`). So a rule reads a value from a Tuesday release on the Wednesday. The October 2026 value, 23,532.8, came on 2026-11-24 (https://www.federalreserve.gov/releases/h6/current/default.htm). A rule in the store reads it from 2026-11-25.

**Units.** The value is a level in billions of dollars: 286.6 in January 1959 and 23,532.8 in October 2026, about 82 times larger. So a change of 30 billion was 10% of the level in 1959 and 0.13% in 2026. Section 4 gives changes in percent where that matters.

## 2. Who runs it

Not applicable. The series is untradable. Its publisher is the Board of Governors of the Federal Reserve System, on the H.6 release (section 1). FRED republishes it.

## 3. The data

The one registered source is `fred`, symbol `M2SL`: 814 monthly values from 1959-01-01 to 2026-10-01. The fetcher asks ALFRED for every vintage and marks each value as known from the day after its vintage date (`registry/datasets/fred.yaml`, `../literature/fred-api-point-in-time.md`). The store holds 1,933 vintages, from 1980-02-09 to 2026-11-25. Every value but the last has more than one version.

- **Point in time before 1980.** ALFRED's first vintage, of 1980-02-09, already holds the values from January 1959. So the store knows nothing of M2 before 1980 as it was first published. No strategy here reads those years.
- **Weekly, then monthly vintages.** The store has 42 to 50 vintages a year up to 2020, then 19 in 2021 and 11 or 12 a year after it. This matches the change from a weekly to a monthly release in February 2021 (section 1). The delay from a value's date to its first vintage had a median of 44 days from 1980 to 2019. Since 2020 it is 55 days, and in 2025 and 2026 it is 52 to 59 days.
- **Revisions are large against the monthly change.** From 2000, this report compared each month's change as first published with the change in the latest vintage, over 322 months. The median absolute difference is 0.13 percentage points, and 61% of the months differ by more than 0.1. The median monthly change itself is 0.44%. The largest difference is April 2010: −0.38% as first published and +0.41% now. A backtest that read only the latest vintage would see a different series than the one known at the time. The strategies here read the store as of each day.
- **Revisions of 2026 values.** The January 2026 value was 22,442.1 when first published and is 22,386.7 now. The May 2026 value went from 23,052.3 to 22,980.8. Both fell by 0.2% to 0.3% of the level within the year.
- **Vintages that rewrite a long history.** Some vintages change many values at once: 302 values on 2021-08-25, 312 on 2024-10-23, 286 on 2025-10-29 and 561 on 2026-07-29. Each March since 2021, one vintage changed about 120 values, ten years of months. The H.6 pages read for this report list an "annual seasonal factor review" but give no month. So the store's pattern is the only evidence of when the seasonal factors change.
- **No unadjusted series.** The store has only the adjusted series. The H.6 release also gives unadjusted M2, 23,459.7 for October 2026.

**What our copy cannot show, and better sources:**

- **Unadjusted M2** (FRED `M2NS`, free, medium): the same aggregate with no seasonal factors, so with no yearly rewrite of ten years of values.
- **The components** (FRED `WM2NS`, `MMFSL` and others, free, low): retail money funds and time deposits move differently when rates rise. A rule could tell a shift between components from a change in the total.
- **The Fed's balance sheet** (FRED `WALCL`, free, medium): weekly, and known within days, not 55 days. It measures central-bank liquidity, which is the thing that `crypto-m2-liquidity` wants M2 to stand for.
- **Global money** (central banks' M2 in euros, yen and yuan, free, medium): Baks and Kramer (1999, #1196) measure liquidity across the G7. One country's M2 is a narrow proxy for that.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py M2SL` through 2026-10-01. They describe the past and test nothing. The numbers block gives changes in billions of dollars from one month to the next. The level grew about 82 times, so the block's means and spreads mix the growth rate with the size of the level. The percentages below come from the same store.

- **History:** 814 values and 813 changes, from 1959-01-01 to 2026-10-01, with no gap longer than 31 days.
- **Changes:** the mean change is +28.6 billion a month, with a standard deviation of 65.9 billion.
- **Largest fall:** 1,058.4 billion, from 21,770.7 in March 2022 to 20,712.3 in October 2023, a fall of 4.9%. It recovered in 578 days, in May 2025. Before 2022, no fall in the history was over 1%.
- **Shape:** the skew is +7.89 and the kurtosis 105.86, against 3 for a normal distribution. The Hill exponent is 0.43 ± 0.07 for the lower tail and 1.74 ± 0.27 for the upper. Both tails are heavy because a few months of 2020 to 2023 are large in billions against a history of small changes. The largest monthly rises were +6.4% in April 2020, +5.1% in May 2020 and +3.5% in March 2020. The largest falls were −1.45% in March 2023 and −0.93% in April 2023.
- **Autocorrelation:** 0.754 at lag 1, 0.386 at lag 5 and 0.133 at lag 21, each in months, with a standard error of 0.035. So M2 growth persists for months. Part of this comes from the units: a change in billions grows with the level, and that trend alone makes the changes correlate.
- **Day of week and month:** the "day of week" table gives the weekday of each month's first day, not of a release. So it has no meaning here. In the month table, April (+36.9 ± 16.0) and May (+41.4 ± 13.7) have the highest means and the largest errors. Those two months hold the rises of 2020. The series is seasonally adjusted, so this report reads no season into the table.
- **Market conditions:** the conditions come from VIX and the 2-to-10-year Treasury spread, so they start in 1990 and cover 430 months. The mean change is +60.4 and +49.5 billion in conditions 1 and 2, and +23.4 and +37.7 billion in conditions 3 and 4. The standard deviation is 55 billion in condition 1 and 76 to 109 billion in the others. The conditions are not spread evenly over the decades, so the growth of the level can explain part of this.
- **Benchmarks:** the change has a correlation with the same month's return of −0.237 with SPY and +0.045 with AGG. It is +0.026 with GLD and +0.127 with BTC-USD. These rest on 135 to 261 months. Each beta is within 1.4 standard errors of zero. A value becomes public about 55 days after its date, so these same-month numbers say nothing about a lead.
- **Dependency graph:** the latest build has no usable edge. An earlier build in `../../papers/dependency-graph/README.md` read M2SL as a monthly log level. It found pairs into M2 from the federal funds rate, the 13-week bill yield and the ten-year yield. Each had a negative sign at three months. It found one pair out of M2, to GDP two quarters later. The latest build does not keep them, so this report uses none of them.

**Growth over 12 months.** Over 802 months with a value a year before, the 12-month growth had a median of 6.6%. It was below zero in 15 months, all from December 2022 to February 2024, and nowhere else in the history. Its extremes:

| Month | 12-month change | Kind |
| --- | ---: | --- |
| 2019-12 | +6.7% | Before the rise |
| 2021-02 | +26.8% | Peak, the highest |
| 2022-04 | +7.8% | Fall starts |
| 2023-04 | −4.7% | Trough, the lowest |
| 2024-10 | +2.9% | Recovery |
| 2026-10 | +5.9% | Latest |

This report read no source on the causes of these moves, so it names none. The dates match the pandemic of 2020 and the rise of the policy rate from 2022, but the store alone does not show a cause.

**2025 to 2026.** The 12-month growth was 4.2% in September 2025 and 4.1% in January 2026. Then it rose to 5.3% in June 2026 and 5.9% in October 2026. Over the three months to October 2026, the growth was 6.3% a year. Over six months it was 7.2% a year. The level of October 2026 is the highest in the history.

## 5. What drives it

1. **Bank lending and deposits.** Most of M2 is deposits. When banks lend, they make deposits, and M2 grows.
2. **Central-bank and fiscal actions.** Asset purchases by the Fed and transfers from the Treasury add deposits directly. The rises of March to May 2020 (section 4) are the largest in the history.
3. **The price of holding money.** When rates rise, money can move from deposits that pay little into Treasury bills or into money funds. Retail money funds are part of M2, and bills are not. So a rise of rates can lower M2 without any loss of wealth.
4. **Measurement.** The seasonal factors and the changes of definition change the published number with no change in money (section 3).

These four are a general frame, and this report read no source that tests them.

**What the reviews in the repo say.**

- **Timing of the data.** `../literature/economic-causality.md` warns that M2 is "released weeks after" its period and revised later. So a model that reads the latest vintage puts the future into its features. The store's vintages (section 3) answer this.
- **Point in time.** `../literature/fred-api-point-in-time.md` explains ALFRED's vintages.
- **Classification.** `../literature/inside-the-black-box.md` puts `crypto-m2-liquidity` among the growth and sentiment strategies.

**Literature still to review.** Each of the two sources behind the strategies in section 6 has an open review issue:

- **#1095:** Kokabian (2025), on the elasticity of bitcoin to M2 and their cointegration from 2015 to 2025.
- **#1196:** Baks and Kramer (1999), on global liquidity and asset prices.

This report opened no new issue.

## 6. What the project knows

Two strategies read this series, and two portfolios hold the first of them. The numbers are from the records in `backtests/` on 2026-12-11. Each strategy reads M2 as the store knew it at the time.

| Unit | Rule | Span | Net Sharpe | Buy and hold | 1/N | Largest loss | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| `crypto-m2-liquidity` | Each quarter, hold BTC-USD and ETH-USD while 12-month M2 growth is above zero, else bills | 2015–2026 | +1.04 | +1.08 | +0.97 | −88.0% | **candidate** |
| `crypto-m2-liquidity-3m` | The same, with three-month M2 growth | 2015–2026 | +1.01 | +1.08 | +0.97 | −88.0% | **candidate** |
| `crypto-signal-mix` | A third each of `bitcoin-momentum-180d`, `crypto-m2-liquidity` and `crypto-trend-ma` | 2015–2026 | +0.53 | +0.95 | | −90.8% | **candidate** |
| `crypto-macro-signal-mix` | A quarter each of four slow crypto rules, one of them `crypto-m2-liquidity` | 2015–2026 | +1.10 | +1.00 | | −62.7% | **candidate** |

What they found:

- **The M2 gate did not beat holding the coins.** Both strategies have a lower net Sharpe ratio than buy and hold, and the same largest loss. The 12-month rule was in bills for five quarters, from 2023-Q2 to 2024-Q2, and the three-month rule for four quarters around them. Those were mostly quarters in which the coins rose (`registry/strategies/crypto-m2-liquidity.md`, `registry/strategies/crypto-m2-liquidity-3m.md`). 12-month M2 growth first fell below zero in December 2022, after the crash of 2022.
- **After the source.** Both rules cite Kokabian (2025) with a sample end in 2025. After that date, both rules held the coins all the time, so their Sharpe ratio, −0.92, is that of the benchmark. The window after the source tests nothing yet.
- **The labels.** Each label comes from the unit's own Sharpe ratio, not from an excess over the benchmark. The write-ups' summaries give older numbers, from 2014, before the records of 2026-12-10.
- **The portfolios.** `crypto-macro-signal-mix` has a higher net Sharpe ratio than buy and hold and a smaller largest loss. Its other three members read prices, the dollar and VIX, so the result does not show what M2 adds.

**Earlier draws.** `draw-1201230451` led to `crypto-m2-liquidity`, and `draw-1202034159` revised it into `crypto-m2-liquidity-3m`. `draw-1202083231` built `crypto-signal-mix`, and `draw-1204081709` revised it into `crypto-macro-signal-mix`. This draw, `draw-1211045829`, is the first research draw for the series.

## 7. This quarter

### The quarter's news

The quarter began on 2026-10-01. Two H.6 releases came in it up to `data_through`, and each one is a vintage in the store:

- **2026-10-27, the September value.** M2 was 23,413.9 (known from 2026-10-28). The same vintage changed 65 earlier values.
- **2026-11-24, the October value.** M2 was 23,532.8, the highest level in the history, and 5.9% above October 2025 (https://www.federalreserve.gov/releases/h6/current/default.htm).

The series has no trading session, so `scripts/ticker_news.py` gives no session return. `gdelt` has no series for M2SL, so the sentiment is not applicable.

### Ahead

From 2026-12-11 to the end of 2027Q1 (2027-03-31):

- **Releases.** FRED gives 2026-12-22 as the next release, with the November value. The fourth-Tuesday rule of the H.6 release (section 1) then gives 2027-01-26, 2027-02-23 and 2027-03-23, for December to February. These three dates come from the rule, not from a calendar that the Fed published.
- **The March revision.** Each March since 2021, one vintage changed about ten years of values. If that pattern holds, the release of 2027-03-23 will change the values from about 2017. A rule that reads three-month or 12-month growth can then see a slightly different history.
- **The quarterly rules.** `crypto-m2-liquidity` and `crypto-m2-liquidity-3m` act at the start of January 2027. Then the latest value known is that of November 2026, released on 2026-12-22. Growth over 12 and three months was above zero in October 2026. So both rules hold the coins unless the November value or a revision changes that.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial in its family and splits at `data_through`. M2 fell in only one span, 2022 to 2024, so any rule that gates on a fall of M2 rests on one episode.

- **Gate on the Fed's balance sheet, not on M2.** M2 becomes public about 55 days after its month, and its 12-month growth turned negative only after the crypto crash of 2022 (section 6). The Fed publishes its total assets (`WALCL`) each week, a few days after the week. Register `WALCL` and hold BTC-USD and ETH-USD while its 13-week change is above zero, else bills. Source: Baks and Kramer (1999, #1196), on liquidity and asset prices, which this report did not read. This is a new family, not a trial of `crypto-m2-liquidity`. Refuted if the net Sharpe ratio is not above buy and hold of the two coins, or if the deflated Sharpe ratio fails. `data_through: 2026-10-01`.
- **Read M2 growth against its own past, not against zero.** Zero growth happened only in 2022 to 2024. A gate on 12-month growth above its own five-year median would switch more often. This is a third trial of `crypto-m2-liquidity`, from Kokabian (2025, #1095). Refuted if the net Sharpe ratio is not above that of `crypto-m2-liquidity`, or if the rule is in bills in fewer than eight quarters. `data_through: 2026-10-01`.
- **Real M2 for stocks.** Deflate M2 by `CPIAUCSL` and hold SPY while real 12-month M2 growth is above zero, else bills. Source: Baks and Kramer (1999, #1196), on liquidity and asset prices, which this report did not read. Refuted if the net Sharpe ratio is not above that of SPY over the same span. `data_through: 2026-10-01`.
