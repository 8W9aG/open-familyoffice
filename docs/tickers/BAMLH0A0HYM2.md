---
ticker: BAMLH0A0HYM2
written: 2026-12-08T22:46:35Z
quarter: 2026Q4
data_through: 2026-12-07
driver: ""
sources:
  - https://fred.stlouisfed.org/series/BAMLH0A0HYM2
  - https://fred.stlouisfed.org/release?rid=209
  - https://archive.nyu.edu/bitstream/2451/27150/2/wpa03013.pdf
  - https://ideas.repec.org/a/bla/jfinan/v56y2001i6p2177-2207.html
  - https://www.federalreserve.gov/econres/notes/feds-notes/updating-the-recession-risk-and-the-excess-bond-premium-20161006.html
  - https://www.federalreserve.gov/data/sloos.htm
  - https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261112a.htm
  - https://corporate.vanguard.com/content/corporatesite/us/en/corp/articles/beyond-ccc-high-yield-appears-resilient.html
  - https://koreainvestinsights.substack.com/p/high-yield-crossed-350bp-the-damage
  - https://longbridge.com/en/news/306453548
  - https://fattail.ai/hy-spreads-377-widest-since-may-dec-9/
  - https://www.moodys.com/web/en/us/insights/data-stories/1502494-default-trends-october-2026.html
---

## 1. What it is

`BAMLH0A0HYM2` is the option-adjusted spread of the ICE BofA US High Yield Index. It says how much more yield investors ask to hold US junk bonds than to hold Treasuries. ICE Data Indices calculates it, and FRED republishes it. It is a number, not an asset, so nobody can trade it.

**Measurement.** Many junk bonds let the issuer repay early. The option-adjusted spread takes out the value of that right, and measures the rest against a curve of Treasury yields. The index's spread is the average of its bonds' spreads, weighted by market value. The unit is percent: 3.63 means 3.63 percentage points, or 363 basis points.

**Which bonds count**, from FRED's notes:

- Dollar corporate bonds issued publicly in the US market. Rule 144A bonds, which are sold to institutions, count too.
- An average rating from Moody's, S&P and Fitch below investment grade, so BB or lower.
- More than one year to maturity, a fixed coupon schedule, and at least $100 million outstanding.
- No bonds in default. A bond that defaults leaves the index, and its spread leaves the average.

**Rebalancing.** The index changes its members on the last calendar day of each month. If that day is a weekend, the series has a weekend value. So a month-end change mixes a change in price with a change of members.

**Adjustment and revisions.** The series is a daily close with no seasonal adjustment. Our copy has one value for each date, so it shows no revision.

**Release calendar.** FRED posts a value after its date, not on it. It posted the value for Monday 2026-12-07 on Tuesday 2026-12-08 at 17:19 UTC.

**Terms.** The series is copyrighted. FRED's page says that reproduction needs ICE's written permission, and that the data are for internal use. So this report quotes only a few values.

## 2. The data

The one registered source is `fred`, symbol `BAMLH0A0HYM2`: 793 values from 2023-11-28 to 2026-12-07. No gap is longer than 7 days, and the longest is 4.

- **The history is short, by licence.** FRED says that from April 2026 the series has only three years of observations. FRED's copy now starts on 2023-12-11. Ours starts two weeks earlier, because the store keeps what it pulled. The store will grow past three years, but only forward.
- **There is no credit crisis in it.** The sample misses 2008, 2020 and 2022. Every number in section 3 comes from a time of mostly low spreads.
- **Our known time was too early (#2297).** The store marks each value as known from 00:00 UTC on the day after its date. For the value of 2026-12-07 that is about 17 hours before FRED posted it. The cause is that ALFRED, FRED's archive, dates each vintage on the observation's own day. A rule that decides at 00:00 UTC can therefore read a value that it could not have had. A Friday value is marked as known on Saturday. This was measured on one day only, because FRED's API gives the time of the last post and not of earlier ones. **Note, 2026-12-09:** this is fixed. The tick's log showed the same fault for each of the 7 values that it saw come in. The store now reads each value as known from the end of the next business day.
- **Weekend values.** Eleven values fall on a Saturday or Sunday. All are month ends.
- **Survivorship.** The index drops defaulted bonds. That is right for a spread, but the spread is not a return: it leaves out the losses from default.

**What our copy cannot show, and better sources:**

- **The full history** (`ice-bofa-hy-oas-history`, ICE Data Indices, paid, high): daily values from 1996, with several credit crises. `crypto-credit-calm` already lists it under `wanted`.
- **The excess bond premium** (Federal Reserve Board, free, high): monthly from 1973. It is the part of corporate spreads that expected default does not explain. The Fed warns that the whole history can be revised each month, so a backtest would need saved vintages.
- **Spreads by rating** (FRED, key, medium): BB, B and CCC separately, with the same three-year limit and copyright. #1716 asks for them. Section 4 shows why they matter now.
- **`BAA10Y`** (FRED, already registered): Moody's Baa yield less the 10-year Treasury yield, daily from 1986. It is the project's free stand-in. But Baa is investment grade, so it measures safer companies.

## 3. How it behaves

These numbers come from `scripts/ticker_profile.py BAMLH0A0HYM2` through 2026-12-07. They describe the past and test nothing. Changes are in percentage points. A rise is bad news for holders of junk bonds.

- **Changes:** the mean daily change is −0.0003, with a standard deviation of 0.0700, or 7 basis points.
- **Largest fall in the level:** 2.01 points, from 2025-04-07 to 2026-08-28. The numbers block calls this the "largest loss", but for a spread it is a recovery in credit.
- **Shape:** the skew is 1.05 and the kurtosis 14.16, against 3 for a normal distribution. The tail exponents are 2.80 ± 0.44 for falls and 2.21 ± 0.35 for rises. Both tails are heavy, and the largest changes are rises.
- **Autocorrelation:** 0.107 at lag 1, with a standard error of 0.036. So a change tends to continue a little on the next day. Bond prices that update slowly could cause this, and it is not a return that anyone could earn. Lags 5 and 21 show nothing (−0.004 and −0.019). Absolute changes have 0.295, 0.140 and 0.088, so volatility clusters.
- **Day of the week:** Wednesday (−0.010 ± 0.005) and Monday (−0.009 ± 0.005) have the lowest means of the weekdays, and Friday the highest (+0.008 ± 0.007). The 5 Saturdays average +0.034 ± 0.012 and the 6 Sundays +0.020 ± 0.011. Those are all month ends, so a change of members may be part of it.
- **Month of the year:** no month is two standard errors from zero. Each month has only three years of data.
- **Market conditions:** 99.0% of the days are in condition 2. Only 8 days are in condition 4, with a standard deviation of 0.217 against 0.067. Eight days are too few to compare the means.
- **Benchmarks:** the correlation with SPY is −0.637, with a beta of −4.54 ± 0.52. So a 1% fall in SPY came with a rise of about 4.5 basis points. With BTC-USD the correlation is −0.268, with AGG 0.168 and with GLD −0.055.
- **Dependency graph:** the latest build has no usable edge.

**The level.** This report read the level from the same store, because the numbers block covers only changes. It ran from 2.59 (2025-01-22) to 4.61 (2025-04-07), with a median of 3.03. The last value, 3.63, is higher than 94% of the sample. That says little about a full credit cycle.

**The largest moves.** The events happened at the same time as the moves. The report did not test that they caused them. The events of 2024 and 2025 are general knowledge, and no source was read for them.

| Date | Change | Event at the time |
| --- | ---: | --- |
| 2025-04-03 | +0.59 | The first session after the US announced broad tariffs |
| 2025-04-04 | +0.44 | China announced tariffs in reply |
| 2025-05-12 | −0.38 | The US and China agreed to cut tariffs for 90 days |
| 2024-08-02 | +0.37 | A weak US jobs report, as yen carry trades unwound |
| 2023-12-14 | −0.32 | The day after a Fed meeting that pointed to rate cuts |
| 2025-08-01 | +0.27 | A weak US jobs report, and new tariff rates |
| 2026-11-20 | +0.24 | A fall in AI stocks. The S&P 500 lost 3.7%, according to a newsletter that cites press reports |

**Autumn 2026.** The spread was 2.60 on 2026-08-28, close to the lowest in the sample. It reached 3.77 on 2026-11-25, its highest since May 2025, and then eased.

## 4. What drives it

1. **Expected defaults.** A lender asks for more when more borrowers may fail. A search extract of Moody's October update gives a baseline for the global default rate of junk-rated companies. It is 3.9% at the end of 2026, and 2.4% by October 2027. Its severe case is 7.4%. The page itself did not load its text. Longbridge reports that Goldman Sachs expects a 4% default rate for high yield in 2027, and Morgan Stanley 4.5%.
2. **Equity prices and volatility.** A company's shares absorb losses before its bonds do, so a fall in shares makes the bonds riskier. Huang and Kong (2003) studied the same family of indexes, then run by Merrill Lynch, from January 1997 to July 2002. The return and volatility of the Russell 2000 explained 41% to 47% of the monthly changes for the BB and B indexes. This was in the same month, so it is not a forecast.
3. **Interest rates and the economy.** In that paper, spreads fell when the level of rates rose. With the leading and coincident economic indicators, eight variables explained 61% for BB and 68% for B.
4. **Appetite for risk.** Expected default explains only part of a spread. The Fed's staff call the rest the excess bond premium, and use it to estimate the chance of a recession in the next 12 months. Collin-Dufresne, Goldstein and Martin (2001) find that one common factor drives most of what their variables miss. They could not name it.
5. **A few weak companies.** The average can move when most bonds do not. A newsletter that uses the ICE data gives these spreads for 2026-11-20: 2.29 for BB, 4.08 for B and 14.02 for CCC and lower. BB and B were below their peaks of April 2025, and CCC was 2.65 points above its own. Vanguard wrote on 2026-11-10, about a Bloomberg index, that four of more than 150 CCC issuers made up over 30% of the CCC spread. Many of the weakest are in telecoms and media.
6. **What is in the index.** Vanguard says that CCC bonds are now less than 10% of the market, less than half their share before the 2008 crisis. Riskier loans moved to private credit. So a spread of 3.6 today does not cover the same risk as 3.6 in 2006.

**Literature.** Reviews that the project has:

- [Corporate bond transaction costs](../literature/corporate-bond-transaction-costs.md): what it costs to trade the bonds behind the index.
- [Expected Returns](../literature/expected-returns-ilmanen.md) (Ilmanen): the credit premium among other premia.
- [Margin-based asset pricing](../literature/margin-based-asset-pricing.md): how limits on funding move prices.

Reviews that are still open:

- **#2298:** Huang and Kong (2003). This report read the abstract and parts of the data and results sections.
- **#2299:** Collin-Dufresne, Goldstein and Martin (2001). This report read only the abstract.
- **#1896:** Gilchrist and Zakrajšek (2012), the source of the excess bond premium. The paper's page did not load.
- **#1141, #1142 and #1143:** Fama and French (1989), Greenwood and Hanson (2013), and Asvanunt and Richardson (2017), on what credit spreads say about later returns. This report did not read them.

## 5. What the project knows

Three strategies read this series. No portfolio does. The numbers are from the records in `backtests/` on 2026-12-08.

| Strategy | Rule | Net return a year | Net Sharpe | Largest loss | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `hyg-credit-spread-value` | Each quarter, hold HYG while the spread is above its five-year mean, else bills | +1.6% | none | 0.0% | **rejected** |
| `crypto-credit-calm` | Each week, hold BTC and ETH while the spread is at or below its level 20 values earlier, else bills | +1.3% | +0.14 | −51.3% | **rejected** |
| `kalshi-gdp-credit-spread` | After a four-week move of 0.50 points, buy the matching side of Kalshi's GDP markets | +5.1% | +0.57 | −2.5% | **rejected** |

Why each one failed:

- **`hyg-credit-spread-value` never traded.** Its mean needs 1,260 values, and the series had 784. The record measures bills, not the idea (#1895).
- **`crypto-credit-calm` had no crisis to avoid.** Its test starts in 2024. Its deflated Sharpe ratio is 0.484 against 0.95, over 3 trials.
- **`kalshi-gdp-credit-spread` held almost nothing.** Its mean exposure was 0.67%, under the floor of 1%. Its deflated Sharpe ratio was 0.934. Nearly 90% of the gross profit came from one GDP release.

The last two decide at 00:00 UTC, so the early known time of section 2 may have helped them. Both are rejected anyway.

**Note, 2026-12-09 (#2297):** it did help them. With the right times, the Sharpe ratio of `crypto-credit-calm` is −0.19, and that of `kalshi-gdp-credit-spread` is −0.84. The table and the list above are from before the change. Below, `crypto-baa-calm` and `crypto-baa-regime` are now **rejected** too, because their DSR reads the returns of `crypto-credit-calm`.

**The same ideas on `BAA10Y`,** which the maintainer chose as the replacement in #1895:

- `hyg-baa-spread-value`: **rejected**. Its Sharpe ratio was +0.37 against HYG's +0.26, but it held HYG through 2008 and lost 34.7%.
- `crypto-baa-calm` and `crypto-baa-regime`: both **candidate**, with Sharpe ratios of +0.95 and +0.92. Equal shares of the two coins had +0.95, so neither gate clearly improved on them.

**A related rule did better.** `hyg-lending-standards` reads the Fed's survey of bank lending, not a spread. Its label is **paper trade**, with a Sharpe ratio of +0.58 against HYG's +0.26.

**The dependency-graph paper** found that this series seemed to predict IWM the next day. The link was an artefact of the dates. It vanished when each value was placed on the day it describes.

**Earlier draws.** `draw-1202004725`, `draw-1204045433` and `draw-1207161600` led to the three strategies. `draw-1208223841`, this one, is the first research draw for the series.

## 6. This quarter

Known events from 2026-12-09 to the end of 2027Q1 (2027-03-31):

- **Daily releases:** FRED's page gives 2026-12-09 as the next release. Its list of later release dates did not load.
- **Index rebalances:** 2026-12-31, 2027-01-31, 2027-02-28 and 2027-03-31, from the rule in section 1. The January and February dates are Sundays, so expect a weekend value on each.
- **The window moves.** FRED drops its oldest values as it adds new ones. A fresh pull into an empty store loses them. Our store and the Modal Volume keep what they already have.
- **Fed meetings:** 2026-12-08 to 09, with new economic projections, then 2027-01-26 to 27 and 2027-03-16 to 17.
- **The Fed's survey of bank lending:** the next one should come around the January meeting. The Fed's page gives no date.
- **The excess bond premium:** the Fed aims to post it after 10:00 Eastern Time on the fourth business day of each month.

This report found no notice of a benchmark revision, or of an end to the series on FRED. FRED's notes say that access may end if its agreement with ICE does.

## 7. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial and splits at `data_through`. Three years of this series cannot test a rule about credit cycles. So the first two ideas use longer series. Any rule that reads this series needs #2297 fixed first.

- **Hold high yield by the excess bond premium, not by the whole spread.** Each month, hold HYG while the premium is below its own past mean, and bills otherwise. Source: the Fed's note on the excess bond premium, and Gilchrist and Zakrajšek (2012, #1896), which needs its review first. It needs the data registered, with saved vintages, because the history is revised. Refuted if the net Sharpe ratio is not above HYG's, or if the largest loss is not smaller. `data_through: 2026-12-07`.
- **Use small-company shares as the early sign for high yield.** Each week, hold a high-yield fund while the volatility of `IWM` is below its one-year mean, and bills otherwise. Source: Huang and Kong (2003, #2298), who tie high-yield spreads to the Russell 2000's volatility in the same month. A lead is a further claim that they do not make. `hyg-equity-lead` already failed with a daily signal from equity returns, so costs matter. Refuted if the net Sharpe ratio is not above the fund's own, or if it fails the deflated Sharpe ratio. `data_through: 2026-12-07`.
- **Separate broad credit stress from a few weak companies.** Compare the change in the BB spread with the change in the CCC spread. Cut equity risk only when both widen. Source: the split between ratings in November 2026 (section 4). It needs the rating series of #1716, and more than three years of them. Refuted if SPY's volatility after both widen is not higher than after CCC widens alone. `data_through: 2026-12-07`.
