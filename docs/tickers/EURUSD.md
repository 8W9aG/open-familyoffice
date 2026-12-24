---
ticker: EURUSD
written: 2026-12-18T20:40:00Z
quarter: 2026Q4
data_through: 2026-12-17
driver: ""
summary: >-
  The price of one euro in US dollars, from the interbank market as Yahoo Finance quotes it,
  with daily bars from December 2003. Over 23 years its price fell a little, at a volatility of
  about 9% a year, and it is still about a third below its peak of April 2008. It moves with
  gold more than with US stocks or bonds. Rules that trade it alone, by carry, value, futures
  positions, hours or FOMC days, were all rejected. Its carry is hard to measure now, because
  our copy of the euro area's short rate ends in January 2026.
sources:
  - "Registry dataset yahoo-finance, series EURUSD=X (5,972 daily bars, 2003-12-01 to 2026-12-17)"
  - "Registry dataset fred, series DEXUSEU (the H.10 noon buying rate)"
  - "Registry dataset fred, series IR3TIB01EZM156N and IR3TIB01USM156N (OECD three-month interbank rates; the euro series pulled with no new value on 2026-12-14)"
  - "Registry dataset fred, series CP0000EZ19M086NEST (euro-area HICP)"
  - "Registry dataset macro-calendar, series ecb.decision and fomc.statement"
  - "Registry dataset cftc-cot, series legacy.6E and tff.6E"
  - "Registry dataset gdelt (no EURUSD series; registry/datasets/gdelt.yaml)"
  - registry/tickers/EURUSD.yaml
  - registry/README.md
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/storage/false_bars.py
  - open_familyoffice/evaluation/conditions.py
  - "backtests/*.json and backtests/portfolios/*.json for the units in section 6"
  - "scripts/ticker_news.py EURUSD --benchmark DXY, run on 2026-12-18 for the sessions in section 7"
  - "GLD.md, section 7, for the FOMC decision of 2026-12-09 (from Kitco, 2026-12-09)"
  - CADUSD.md
  - docs/literature/carry.md
  - docs/literature/carry-fx-volatility.md
  - docs/literature/currency-momentum.md
  - docs/literature/value-momentum-everywhere.md
  - docs/literature/fx-liquidity.md
  - docs/literature/time-series-momentum.md
---

## 1. What it is

`EURUSD` is the price of one euro in US dollars (`registry/tickers/EURUSD.yaml`). It is a spot currency pair, not a fund or a future, so it has no issuer, no fee and no index rules. A long position is long the euro against the US dollar. The CME's euro future, `6E`, is a separate ticker in the registry, and section 6 names the units that trade it.

**Venue.** The registry gives the venue as "the interbank market, as Yahoo Finance quotes it", with the symbol `EURUSD=X`. The market has no exchange of its own, and the registry marks the ticker `regulated: false`. Each daily close is the price at the next day's 00:00 UTC (#933, #2314). So a daily bar does not end at a New York, London or Frankfurt close.

**Costs.** The registry gives a quoted spread of 1 basis point from 2024-01-01, checked on 2026-12-01, from the tastyfx product page that `registry/tickers/EURUSD.yaml` names. Every fill of a currency pair goes to the `ibkr-fx` venue in `open_familyoffice/costs/costs.py`: 0.20 basis point of the trade's value, with a minimum of USD 2.00. So on a trade of USD 100,000 the commission is USD 2.00, and the spread is USD 10.

**Carry.** A held pair earns its base currency's short rate less its quote currency's, each day, and a short position pays it (`registry/README.md`, #1081). For `EURUSD` the base rate is the OECD's three-month interbank rate of the euro area (`IR3TIB01EZM156N`), and the quote rate is the US one (`IR3TIB01USM156N`). The latest US value in our copy is 4.19% for November 2026, known from 2026-12-16. The latest euro value is 2.03% for January 2026, known from 2026-02-17. The pull of 2026-12-14 found no later euro value. So a long position pays about 2.16 points a year on these values, but the euro side is ten months old (section 3). The profile numbers in section 4 are the price alone, without this carry.

**Tax (`open_familyoffice/costs/tax.py`).** The tax model has no rule of its own for currency gains. It taxes a gain on a pair as it taxes a gain on a share, by the holding period:

- **US (2026):** short-term gains at the income rate, long-term gains at the gains rate.
- **UK (2026/27):** net gains over the GBP 3,000 exemption, at the gains rate.
- **Australia (2026-27):** the 50% discount after 12 months.
- **New Zealand (2026-27):** every gain and loss is income.
- **UAE (2026):** no personal tax on gains.

This report checked no tax law on currency gains, so it can't say where the model differs from the law.

## 2. Who runs it

Not applicable. An exchange rate has no manager, issuer or index provider. Trade in the interbank market sets the price, as section 1 gives. The European Central Bank's Governing Council sets the euro area's policy rates, and the Federal Reserve's FOMC sets the US rate. The `macro-calendar` dataset records the time of each decision of both (`ecb.decision`, `fomc.statement`), but not what each decided.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` (`EURUSD=X`) | Daily bars from 2003-12-01, and hourly bars for about 730 days | No high or low from 2010-08-04, and eight swapped bars left out of each read (below) |
| `fred` (`DEXUSEU`) | The H.10 noon buying rate in New York, US dollars to one euro | Not tradable, with one value a business day at noon |
| `fred` (`IR3TIB01EZM156N`, `IR3TIB01USM156N`) | The two monthly short rates that set the carry | The euro series ends in January 2026 in our copy |
| `fred` (`CP0000EZ19M086NEST`) | Euro-area consumer prices, for a real exchange rate | Monthly, latest value for October 2026 |
| `cftc-cot` (`legacy.6E`, `tff.6E`) | Weekly positions of traders in the CME euro future | A future's positions, not the spot market's |
| `gdelt` | No series for `EURUSD` | `gdelt` matches the names of companies only |

- **History:** 5,972 daily bars from 2003-12-01 to 2026-12-17. Two gaps are over 7 days: from 2008-07-31 to 2008-08-08, and from 2008-08-08 to 2008-08-26, the longest at 18 days.
- **Swapped dates in August 2008.** Yahoo filed the bars of 1 to 12 August 2008 with the day and the month swapped. So the bar of 12 August is on 8 December. FRED's `DEXUSEU` shows it. `open_familyoffice/storage/false_bars.py` lists the eight false bars, and each read of the store leaves them out (#2292). This makes the two gaps above. So the returns dated 2008-08-08 (−3.49%) and 2008-08-26 (−2.66%) each span more than a week. They are the first and third largest falls in the store, but they are not one day's moves.
- **The weekday of a bar changes in 2010.** To 2010-07-30 the store has bars dated Monday to Friday. From 2010-08-08 it has bars dated Sunday to Thursday, with no bar dated Friday. So the "Fri" row of the day-of-week table in section 4 is the bars before 2010, and the "Sun" row the bars after. The two rows are not a weekday effect. `CADUSD` has the same change ([CADUSD](CADUSD.md)).
- **No range from 2010-08-04.** The last bar with a high and a low is dated 2010-08-03. A rule or a spread estimate that needs the range has none after it (#933).
- **The euro rate stops in January 2026.** FRED's copy of the OECD series `IR3TIB01EZM156N` has no value after January 2026. The pull of 2026-12-14 ran and found nothing new. So since February 2026 a carry rule on `EURUSD` reads a euro rate that does not move. In that time the US rate moved from 3.82% for August to 4.19% for November. This report could not check why the series stopped. A carry or rate-gap rule that runs into 2026 is at risk from it (section 8).
- **Prices:** a currency has no splits or dividends, so the close is the adjusted close. The pair's return to a holder also has the carry of section 1, which the harness adds from the rates.
- **Survivorship:** the pair exists for the whole sample.

**What our copy cannot show, and better sources:**

- **A current euro short rate** (€STR or Euribor, free, high): the carry of section 1 needs a euro rate after January 2026.
- **Long hourly history** (Dukascopy, free, high): hourly `EURUSD` from 2003, in place of Yahoo's two years. The hour-of-day units of section 6 had only about two years.
- **What each central bank decided** (each bank's press releases, free, medium): `macro-calendar` gives the time of each decision. It does not give the rate change or the surprise.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py EURUSD` through 2026-12-17, and the yearly returns and largest days from the same store. They describe the past and test nothing.

- **Return and risk:** the price fell 0.47% a year, at a volatility of 9.12%. The Sharpe ratio over bills was −0.20 ± 0.21. From the first bar on 2003-12-01 to 2026-12-17, the price went from 1.197 to 1.073 USD.
- **Largest loss:** 39.98%, from the peak of 1.599 USD on 2008-04-22 to the low of 0.960 on 2022-09-27. The price has not recovered: it is about a third below the peak.
- **Shape:** the skew is 0.04 and the kurtosis 5.71, against 3 for a normal distribution. The tail exponents are 3.11 ± 0.18 for losses and 3.24 ± 0.19 for gains, so the two tails are about as heavy.
- **Autocorrelation:** at lags 1, 5 and 21 the daily return shows −0.019, +0.016 and +0.008, against a standard error of 0.013. Only lag 1 is just beyond one standard error. Absolute returns show 0.155, 0.167 and 0.120, so volatility clusters, but less than in `CADUSD`.
- **Calendar:** the day-of-week rows mix two eras (section 3). December has the highest monthly mean (+0.040% ± 0.024%) and May the lowest (−0.037% ± 0.025%). These are the extremes of 12 means, so they are not evidence of a pattern.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y` (`open_familyoffice/evaluation/conditions.py`). The daily mean was −0.004% ± 0.011% in condition 1 (44% of days) and +0.001% ± 0.009% in condition 2 (47%). It was +0.137% ± 0.071% in condition 3 (93 days) and −0.015% ± 0.040% in condition 4 (448 days). The daily volatility in condition 4 was 0.86%, against about 0.50% to 0.57% in the calm conditions. So the euro moved more in turbulent days, but in no direction that the data can tell. The condition 3 mean rests on 93 days and is under two standard errors from zero.
- **Benchmarks:** the correlation with `GLD` is 0.353, with a beta of 0.17 ± 0.01. With `SPY` it is 0.225 (beta 0.11), with `AGG` 0.148 (beta 0.26), and with `BTC-USD` 0.080. So the euro moves most with gold, as the other side of a dollar move, and only a little with US stocks.
- **Dependency graph:** the latest build has no usable edge into `EURUSD`.

**Regimes and the largest moves.** The yearly returns split into five regimes:

- **2004 to 2007, the rise:** the euro rose in three of four years, by 11.5% in 2006 and 10.6% in 2007. 2005 was the exception, at −12.7%.
- **2008 and 2009, the peak and the crash:** the euro peaked on 2008-04-22, then fell 4.3% over 2008 and rose 2.5% in 2009. Six of its ten best days fell from September to December 2008, the best +2.90% on 2008-11-04. Its best day of the whole sample was +3.46% on 2009-03-18.
- **2010 to 2013, the euro area's debt years:** −7.2% in 2010 and −2.6% in 2011, then +1.9% and +4.1%. Two of the ten worst days are here: −2.59% on 2010-08-11 and −2.18% on 2011-09-11.
- **2014 and 2015, the fall:** −12.0% and −10.2%, the largest fall of any two years in the sample. Two of the ten worst days came in 2015: −2.31% on 2015-01-22 and −2.35% on 2015-10-22. A best day, +2.85%, came on 2015-12-03.
- **2016 to 2026, a range around parity:** the yearly moves were from −7.0% (2021) to +13.5% (2017). The low of the whole sample, 0.960 USD, came on 2022-09-27. Two worst days are here: −2.54% on 2016-06-26 and −2.78% on 2020-03-19. The euro rose 12.9% in 2025, with a best day of +2.79% on 2025-04-10, and is −8.7% in 2026 to 2026-12-17.

The store gives the dates of these moves, not their causes, and this report read no source for the news behind them.

## 5. What drives it

- **The gap between the two short rates.** A currency with a higher short rate pays carry, and the carry trade holds such currencies against those with lower rates. Koijen, Moskowitz, Pedersen and Vrugt find that carry predicts returns in currencies among other markets ([review](../literature/carry.md)). Menkhoff, Sarno, Schmeling and Schrimpf find that currency carry earned a premium but loses when global FX volatility jumps ([review](../literature/carry-fx-volatility.md)). On our values the US rate is above the euro rate (section 1), so the carry is against a long position. Jordà and Taylor (2012) on carry and fundamentals is an open issue (#2172).
- **Value.** Value and momentum across eight markets, currencies among them, correlate negatively ([review](../literature/value-momentum-everywhere.md)). The registry's value units on `EURUSD` read its five-year real change from `CP0000EZ19M086NEST` and US prices (section 6).
- **Momentum.** Past currency winners beat losers before costs, but on developed currencies the return after spreads is small ([review](../literature/currency-momentum.md)). A twelve-month trend works across futures, currency futures among them ([review](../literature/time-series-momentum.md)).
- **Order flow and positions.** Evans and Lyons (2002) on order flow and exchange rates is an open issue (#3330). The registry reads positions in the euro future from `cftc-cot`, and two such units were rejected (section 6).
- **The Fed and the yield curve.** Three open issues ask for reviews here. They are Karnaukh on the dollar before FOMC rate changes (#2325), and Neely (2015) on the Fed's asset purchases (#2801). The third is Chen and Tsang (2013) on the yield curve and exchange rates (#2270). `fomc-dollar-expected-move` (section 6) cites the first.
- **Risk appetite.** Adrian, Etula and Shin (2015) on risk appetite and exchange rates is an open issue (#2245). The beta to `SPY` (section 4) is small, so the euro is a weaker risk currency than `CADUSD`.
- **Liquidity.** FX costs differ across pairs and jump in crises, and liquidity falls across pairs together ([review](../literature/fx-liquidity.md)). The registry's 1-basis-point spread holds only from 2024.

This report opens no new literature issue. The open issues above cover the sources it names, and the reviews above cover carry, momentum, value and liquidity.

## 6. What the project knows

Every unit that trades or reads `EURUSD`, with its recorded verdict from `backtests/`. Two strategies are candidates, and one portfolio is a candidate. All others were rejected.

**Units on `EURUSD` alone:**

- **Carry:** `eurusd-carry` held the side of the higher three-month rate, each month. It scored a Sharpe of +0.00 against the pair's −0.05, and was rejected. `eurusd-carry-calm-fx` held it only in calm FX markets (Sharpe +0.07), and `eurusd-carry-real-value` only when five-year real value agreed (+0.4% a year against bills' +1.8%). Both were rejected.
- **Value:** `eurusd-real-value`, `eurusd-real-value-band`, `eurusd-real-value-turn`, `eurusd-real-level-band` and `eurusd-real-level-smooth` held the euro against its five-year real change or level, in the family of `fx-five-year-value`. All were rejected. The best, `eurusd-real-level-smooth`, earned +2.4% a year against bills' +1.5%, with a Sharpe of +0.24.
- **Positions in euro futures:** `eurusd-speculator-extremes` followed speculators at extremes of their net position (+3.1% a year against bills' +1.8%, Sharpe +0.19). `eurusd-asset-manager-flow` followed asset managers' buying (Sharpe −0.49). Both were rejected.
- **Hours:** `eurusd-us-hours` and `eurusd-us-hours-timed` held the euro in US hours, on about two years of hourly bars. Their Sharpe ratios were −1.43 and −1.84, and both were rejected.
- **FOMC:** `fomc-eurusd-dollar-short` held the euro around each FOMC statement (Sharpe −1.11). `fomc-dollar-expected-move` held it and the pound on the side of the expected rate change (Sharpe −0.76). Both were rejected.

**Units on `EURUSD` with other pairs or assets:**

- **Gold and the dollar:** `gold-dollar-trend-long-dollar` holds `GLD`, but shorts `EURUSD` when the dollar index and gold are both on the dollar's side of their 126-day means. It scored a Sharpe of +0.59 against `GLD`'s +0.53, a candidate. `gold-dollar-trend-dollar-basket` shorts five dollar-index currencies in its place (Sharpe +0.55), also a candidate.
- **G10 carry, value, momentum and the rest:** the sorts and baskets across seven dollar pairs were all rejected. They are `g10-fx-carry`, `g10-fx-carry-high-vix`, `fx-carry-calm-dollar`, `fx-carry-dollar-vol-rising`, `fx-carry-to-volatility`, `fx-carry-change`, `fx-dollar-carry` and `fx-dollar-carry-seven` for carry. For value: `fx-five-year-value`, `fx-g10-value-sort`, `fx-g10-value-band`, `fx-g10-value-carry-agree` and `fx-g10-value-momentum`. For momentum: `fx-majors-tsmom` and its three revisions, `g10-fx-momentum-3m` and `fx-g10-momentum-1m-sort`. The others are `fx-illiquid-minus-liquid`, `fx-majors-weekly-reversal`, `fx-negative-skew-side`, `fx-negative-skew-sort`, `fx-month-end-equity-hedge`, `fx-month-end-hedge-reversal`, `fx-weekend-gap-reversal`, `fx-dollar-funding`, `fx-dollar-funding-band`, `fx-dollar-industrial-production` and `fx-dollar-industrial-production-trend`.
- **FOMC weeks and the fixes:** `fomc-week-dollar-short`, `fomc-week-carry-dollar-short` and `usd-fix-reversal-euro-pound` were rejected.
- **Trend across markets:** `time-series-momentum` and the 15 members of its family that hold `EURUSD` were all rejected.
- **Portfolios:** `futures-monthly-trend-sides-equal` is a candidate. `fx-monthly-five-rules-invvol`, `fx-hourly-event-clock-invvol` and `bonds-weekly-six-rules-invvol` were rejected.

**Units on the euro future, `6E`:** `euro-futures-us-hours`, `euro-futures-europe-hours-short` and `euro-futures-speculator-extremes-weekly` trade it, and `gold-follows-euro-shock-hourly` reads it. All four were rejected.

**Earlier draws.** This is the first research draw on `EURUSD`. Strategy draws on the fx market built the units above, among them `draw-1202024813` (US hours), `draw-1202060203` (FOMC days), `draw-1202034516` (five-year value) and `draw-1202051512` (carry on the euro). The pattern across them is this. Alone or in a basket, carry, value, trend, positions and hour-of-day rules earned about what bills earned, or less, after spreads and carry. The hourly rules had only about two years of bars. The candidates use the euro as the short side of a dollar trend that a gold position holds.

## 7. This quarter

### The quarter's news

From 2026-10-01 to 2026-12-17 `EURUSD` fell 5.3%, from 1.1327 USD on the bar dated 2026-09-30 to 1.0727. The quarter's high was 1.1255 on the bar dated 2026-10-04, and its low 1.0672 on the bar dated 2026-12-16. The news in our data is about the two central banks:

- **2026-10-28, the FOMC:** the statement came at 14:00 ET, during the session (`fomc.statement`). The bar dated 2026-10-28 took it. It rose 0.23%, 0.36 point more than `DXY`. Our data give the time of the decision, not its outcome.
- **2026-10-29, the ECB:** the decision came at 14:15 CET, 13:15 UTC, during the session (`ecb.decision`). The bar dated 2026-10-29 took it, and rose 0.24%, 0.39 point more than `DXY`.
- **2026-12-09, the FOMC:** the FOMC raised its rate by 25 basis points, to 4.00% to 4.25%, by a unanimous vote ([GLD](GLD.md), from Kitco, 2026-12-09). The statement came at 14:00 ET, during the session. The bar dated 2026-12-09 rose 0.24%. The bar dated 2026-12-10 fell 1.19%, the largest fall of the quarter. No source read gives the cause of that day's move. `CADUSD` fell 0.81% on the same bar ([CADUSD](CADUSD.md)).
- **2026-12-17, the ECB:** the decision came at 14:15 CET, during the session. The bar dated 2026-12-17 took it and rose 0.52%, after a fall of 0.82% on the bar dated 2026-12-16. Our data give the time, not the decision.
- **Other large days:** the bar dated 2026-10-01 fell 0.68%. The bar dated 2026-11-08, a Sunday bar, fell 0.72% (`DXY` has no bar that day), and the next bar rose 0.67%. No source read gives these days' news.
- **The rate gap:** the US three-month rate rose from 3.82% for August to 4.19% for November. Our euro rate did not change, because the series stops in January 2026 (section 3).

`DXY` is a dollar index, so it falls when the euro rises. The column less `DXY` is about twice each move, and not a measure of a euro move of its own. The returns come from `uv run python scripts/ticker_news.py EURUSD --benchmark DXY --event 2026-10-01 --event 2026-10-28 --event 2026-10-29 --event 2026-11-08 --event 2026-11-09 --event 2026-12-09 --event 2026-12-10 --event 2026-12-16 --event 2026-12-17`. **Sentiment:** not applicable. `gdelt` has no series for `EURUSD`, because it matches only the names of companies.

### Ahead

- **The FOMC:** the next scheduled statements are on 2027-01-27 and 2027-03-17 (`fomc.statement`).
- **The ECB:** `macro-calendar` knows a year's scheduled decisions from 1 January of that year, so our copy does not yet hold the 2027 dates.
- **The carry:** the US rate for December 2026 comes out in January. The euro rate has had no new value since January 2026. Unless FRED's series resumes, each carry rule on the euro reads a stale rate.
- **The report:** this report goes stale after 2026Q4, and a later research draw renews it.

## 8. Ideas

These are ideas to test, not edges. Each is in-sample to `data_through` and counts as a trial in its family when an explore draw builds it.

- **A current euro rate first.** Register a euro short rate that runs past January 2026, such as €STR or three-month Euribor. Rerun `eurusd-carry` on it, as a new trial in its family. Source: section 3 and the carry review ([review](../literature/carry.md)). Refuted if the rerun's verdict and Sharpe from 2026-02-01 on are the same as with the stale rate, so that the stale rate cost nothing. `data_through: 2026-12-17`.
- **The ECB's decision days.** Hold `EURUSD` only on the bars that take an ECB decision. Hold it long when the euro-area rate less the US rate rose since the last decision, and short when it fell. Source: the `macro-calendar` dataset and the carry channel. The FOMC-day units failed, so this tests the other bank. Refuted if, from `data_through` on, the rule's mean on decision bars is not above its mean on random bars (permutation test). Also refuted if its Sharpe is not above bills' after spreads and carry. `data_through: 2026-12-17`.
- **The euro as the short side of a gold hedge, alone.** The two candidates short the euro when the dollar index and gold trend toward the dollar. Test whether the short alone, held in bills otherwise, earns more than bills, to see if the euro leg adds anything. Source: `gold-dollar-trend-long-dollar` and the gold correlation of section 4. Refuted if its Sharpe is not above bills' after spreads and carry, over the whole sample and from `data_through` on. `data_through: 2026-12-17`.
- **Asset managers and speculators together.** Hold `EURUSD` with the asset managers' four-week change in `tff.6E` only when the speculators' net share in `legacy.6E` is not at an extreme against it. Source: `eurusd-speculator-extremes`, `eurusd-asset-manager-flow` and Evans and Lyons (2002) through #3330. Wait for that review. Refuted if the rule's Sharpe is not above that of the better of the two parents, after costs, from `data_through` on. `data_through: 2026-12-17`.
