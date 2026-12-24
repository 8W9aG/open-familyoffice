---
ticker: DEXUSEU
written: 2026-12-17T14:45:00Z
quarter: 2026Q4
data_through: 2026-12-11
driver: ""
summary: >-
  The price of one euro in US dollars at noon in New York, from the Federal Reserve's H.10
  release as FRED gives it, with one value for each business day from 1999. Nobody can trade
  it, and the store knows each value only four to nine days after its date. The project uses
  it as a long history of the euro and as a check on Yahoo's `EURUSD`. Every rule here that
  trades the euro against the dollar was rejected, except two gold rules that use the euro as
  a gauge of the dollar.
sources:
  - "Registry dataset fred, series DEXUSEU (7,007 daily values, 1999-01-04 to 2026-12-11, with ALFRED's vintages from 2005-06-29)"
  - "Registry dataset yahoo-finance, series EURUSD=X and DX-Y.NYB"
  - "Registry dataset fred, series IR3TIB01EZM156N, IR3TIB01USM156N and CP0000EZ19M086NEST"
  - "Registry dataset macro-calendar, series ecb.decision and fomc.statement"
  - "Registry dataset gdelt (no DEXUSEU or EURUSD series; registry/datasets/gdelt.yaml)"
  - registry/tickers/DEXUSEU.yaml
  - registry/tickers/EURUSD.yaml
  - registry/datasets/fred.yaml
  - registry/datasets/macro-calendar.yaml
  - registry/graphs/suggested-edges.json
  - open_familyoffice/research/profile.py
  - open_familyoffice/evaluation/conditions.py
  - "backtests/*.json for the strategies in section 6"
  - "scripts/ticker_news.py EURUSD --benchmark DXY, run on 2026-12-17 for the sessions in section 7"
  - "GLD.md, section 7, for the FOMC decision of 2026-12-09 (from Kitco, 2026-12-09)"
  - docs/literature/fred-api-point-in-time.md
  - docs/literature/carry.md
  - docs/literature/carry-fx-volatility.md
  - docs/literature/currency-momentum.md
  - docs/literature/value-momentum-everywhere.md
  - docs/literature/fx-liquidity.md
  - docs/literature/time-series-momentum.md
  - docs/literature/pre-fomc-drift.md
---

## 1. What it is

`DEXUSEU` is the number of US dollars that buy one euro, at the noon buying rate in New York, from the Federal Reserve's H.10 release (`registry/tickers/DEXUSEU.yaml`). FRED, of the Federal Reserve Bank of St. Louis, republishes it, and the `fred` dataset reads it from there. The registry marks it `tradable: false`. It is a rate that the Fed records, not a price at which anybody deals. So it has no venue, cost, carry or tax. `EURUSD` (Yahoo's interbank quote) and `6E` (CME's euro futures) are the registered instruments that carry the same risk.

**Definition and method.** The registry gives the series as one of the H.10 daily spot rates of the G10 currencies against the US dollar. These are the noon buying rates in New York (`registry/datasets/fred.yaml`). It is a rate at one time of day, noon in New York. It is not a close and not an average of the day. The series is not seasonally adjusted, because it is a price.

**Release calendar, as the store shows it.** The store marks each value as known from the day after its vintage date (`registry/datasets/fred.yaml`). From 2010, 3,200 values became known on a Tuesday at 00:00 UTC, 917 on a Wednesday and 113 on a Thursday. They came in batches: 690 batches of five values and 169 of four. So FRED posts the week's values together, after the week ends. When a holiday falls on the Monday, it posts them on the next business day. This report read no page of the Fed on the release's day or hour. So these are the dates that the store saw, not a published calendar.

**Revisions.** The store holds two dates with a second vintage in 28 years (section 3). One changed the value.

## 2. Who runs it

Not applicable. The series is untradable. The Federal Reserve publishes it on its H.10 release, and FRED republishes it (section 1). Trade in the interbank market sets the rate that the Fed records. The European Central Bank sets the euro's policy rate, and the FOMC sets the dollar's. The `macro-calendar` dataset records both banks' decisions (`ECB-DECISION`, `fomc.statement`).

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `fred` (`DEXUSEU`) | The H.10 noon rate, each business day from 1999-01-04 | Known four to nine days after its date, with vintages only from 2005-06-29 |
| `yahoo-finance` (`EURUSD=X`) | The tradable quote, daily from December 2003 | Five false closes in 2008 (#2292), no high or low from 2010-08-04 |
| `fred` (`IR3TIB01EZM156N`, `IR3TIB01USM156N`) | The monthly three-month rates that set the carry of `EURUSD` | The euro-area rate stops at January 2026 |
| `gdelt` | No series for `DEXUSEU` or `EURUSD` | `gdelt` matches the names of companies only |

- **History:** 7,007 daily values from 1999-01-04 to 2026-12-11. The profile finds no gap over 7 days. The longest is 5 days, from 2014-12-24 to 2014-12-29.
- **Point in time before 2005.** ALFRED's first vintage of the series is 2005-06-29. It holds 1,631 values, every value from 1999 up to then. So the store marks each of them as known only from 2005-06-29. A read before that time sees no value, because `fred` has no back-fill delay (`open_familyoffice/data/markets/fetchers.py`). `eurusd-carry-real-value`'s write-up says that `DEXUSEU` let its five-year gate start in February 2004 (section 6). Under the store's rule, that gate had no `DEXUSEU` value before mid-2005, so a rerun should check what it read. The store shows no revision of the early values, so they are probably the values as first published ([review](../literature/fred-api-point-in-time.md)).
- **The release lag.** From 2010, 648 values became known 4 days after their date, and 827 after 5. Then 856 came after 6 days, 868 after 7, 792 after 8 and 189 after 9. So a daily rule that reads `DEXUSEU` at a close sees the rate of about a week before, not of that day. Fifteen values from 2010-10-20 to 2010-11-10 became known only in December 2010 or February 2011. The longest lag was 105 days.
- **Revisions.** The value of 2026-08-03 went from 1.1376 to 1.1509 in a later vintage, a change of 1.2%. The value of 2020-08-28 got a second vintage with no change. All other values have one vintage in the store.
- **Against Yahoo's quote.** From 2016 to 2025, the H.10 rate differs from Yahoo's `EURUSD` by a median of 25 basis points. Yahoo's bar of the next day is closer, at 10 (`registry/datasets/fred.yaml`). So a Yahoo close is about a day older than its date. `DEXUSEU` also shows where Yahoo is wrong: on 2008-12-08 Yahoo gives 1.4918, between closes of 1.2717 and 1.2926, and `DEXUSEU` gives 1.2942 (`gold-dollar-trend-long-dollar`, #2292).
- **The profile's units.** The series is untradable, so `scripts/ticker_profile.py` reads its daily changes in dollars, not its returns (`open_familyoffice/research/profile.py`). The tables of day of week and month of year round each mean to 0.000, so they show nothing at that precision.
- **Survivorship:** the euro exists for the whole sample, from its start in 1999.

**What our copy cannot show, and better sources:**

- **A daily euro rate known on its day** (the ECB's euro reference rates, free, medium): a rule could read the rate on its day. It would not wait a week. This report read no ECB page, so it gives no time or terms for that rate.
- **A current euro-area short rate** (the ECB, free, high): the OECD's euro-area rate in our copy stops at January 2026. So a rule that pays carry on `EURUSD` uses a rate that is ten months old.
- **Positions in euro futures** are registered (`COT-6E`, `COT-6E-TFF`), so no new source is needed for them.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py DEXUSEU` through 2026-12-11, and the yearly moves and largest days from the same store. They describe the past and test nothing. The changes are in dollars a euro.

- **Level and changes:** the rate went from 1.1812 on 1999-01-04 to 1.0790 on 2026-12-11, a fall of about 9% in 28 years. The mean daily change is zero to four places, and its standard deviation is 0.0069 dollar, about 0.6% at the rate's usual level.
- **Largest fall:** 0.6394 dollar, from the peak of 1.6010 on 2008-04-22 to 0.9616 on 2022-09-27, a fall of 40%. The rate has not recovered. The low of the whole sample is 0.8270, on 2000-10-25.
- **Shape:** the skew is 0.11 and the kurtosis 6.63, against 3 for a normal distribution. The tail exponents are 3.21 ± 0.17 for falls and 3.24 ± 0.17 for rises, so the two tails are about as heavy.
- **Autocorrelation:** at lags 1, 5 and 21 the daily change shows 0.010, −0.024 and −0.002, against a standard error of 0.012. So the changes show no reliable pattern. Absolute changes show 0.100, 0.153 and 0.143, so volatility clusters.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y` (`open_familyoffice/evaluation/conditions.py`). The mean change is zero in all four. The standard deviation is 0.009 in condition 4 (12.9% of days), against 0.006 to 0.007 in the others. So the rate moves more in turbulent markets, but not in one direction.
- **Benchmarks:** the correlation with `GLD` is 0.321 (beta 0.19 ± 0.01), with `AGG` 0.129 (beta 0.28 ± 0.04), with `SPY` 0.090 and with `BTC-USD` 0.075. So the euro rises against the dollar with gold and, less, with US bonds. Both fit a common dollar factor: when the dollar falls, gold and the euro both rise in dollars.
- **Dependency graph:** the latest build has no usable edge into or out of `DEXUSEU`. The build as of 2020-01-01 has one edge out of it, into `EURUSD`, at a lag of 3 days with a positive sign (`registry/graphs/suggested-edges.json`). Both series quote one rate at different times. So this edge is a fact about the times of the two quotes, not about what moves the euro.

**Regimes and the largest moves.** The yearly moves split into six regimes:

- **1999 to 2001, the first fall:** from 1.18 to 0.89, with the low of 0.8270 on 2000-10-25. Two of the ten largest rises came in 2000: +2.75% on 2000-09-22 and +2.62% on 2000-05-26.
- **2002 to 2007, the long rise:** +17.8% in 2002 and +20.1% in 2003. Then the rate rose in four of the next five years, to 1.46 at the end of 2007.
- **2008 and 2009, the peak and the crisis:** the peak of 1.6010 came on 2008-04-22. Six of the ten largest falls and six of the ten largest rises came from October 2008 to March 2009. The largest fall was −2.96% on 2008-12-19, and the largest rise +4.73% on 2009-03-19.
- **2010 to 2013, a wide range:** small yearly moves, from −7.4% (2010) to +4.5% (2013), at levels from 1.19 to 1.49.
- **2014 and 2015, the fall:** −12.2% and −10.3%, the largest fall of any two years. One of the ten largest rises came at the end: +3.11% on 2015-12-03.
- **2016 to 2026, a range near parity:** yearly moves from −7.5% (2021) to +13.9% (2017). Two of the ten largest falls came in 2016, on 2016-06-24 (−2.17%) and 2016-12-15 (−2.64%). The rate fell below parity in 2022, to 0.9616 on 2022-09-27. It rose 13.4% in 2025 and fell 8.1% in 2026 to 2026-12-11, which is the lowest value of 2026.

## 5. What drives it

- **The gap between the two short rates.** A currency with a higher short rate pays carry. Koijen, Moskowitz, Pedersen and Vrugt find that carry predicts returns in currencies, among other markets ([review](../literature/carry.md)). Menkhoff, Sarno, Schmeling and Schrimpf find that currency carry earns a premium but loses when global FX volatility jumps ([review](../literature/carry-fx-volatility.md)). In our copy the US three-month rate is 4.19% for November 2026, and the last euro-area rate is 2.03% for January 2026. So a long euro position pays carry now, if the euro rate has not moved much since January.
- **Policy decisions.** The ECB and the FOMC set the two short rates. The pre-FOMC drift in US stocks ([review](../literature/pre-fomc-drift.md)) is one finding about prices before a scheduled decision. Karnaukh's paper on the dollar before changes of the Fed's target rate has an open review issue (#2325). Neely's paper on the Fed's asset purchases and the dollar has one too (#2801).
- **Value: the real exchange rate.** A currency that is dear after inflation tends to fall back over years. Asness, Moskowitz and Pedersen find value and momentum across eight markets, currencies among them ([review](../literature/value-momentum-everywhere.md)). The registry has euro-area HICP (`CP0000EZ19M086NEST`) and US CPI, and eight `eurusd-real-*` units test this (section 6).
- **Momentum.** Past currency winners beat losers before costs, but on developed currencies the gain after spreads is small ([review](../literature/currency-momentum.md)). A twelve-month trend works across futures, currency futures among them ([review](../literature/time-series-momentum.md)).
- **Order flow.** Who buys and sells the euro may move it more than the news does. Evans and Lyons (2002) is the source that `eurusd-asset-manager-flow` names, and #3330 asks for its review.
- **Risk appetite and equity flows.** Open issues ask for reviews of two sources. Adrian, Etula and Shin write on risk appetite and exchange rates (#2245). Hau and Rey, and Cenedese and others, write on equity returns and exchange rates (#2460). The yield curve's link to exchange rates (Chen and Tsang, #2270) has one too.
- **Liquidity.** EUR/USD is the cheapest pair to trade, and FX costs rise in a crisis ([review](../literature/fx-liquidity.md)). `EURUSD` pays a 1 basis point spread in the registry from 2024 (`registry/tickers/EURUSD.yaml`).

This report opens no new literature issue. The open issues above cover the sources that it names and that `docs/literature/` doesn't review.

## 6. What the project knows

No unit trades `DEXUSEU`: it is untradable. One unit reads it as a signal:

- `eurusd-carry-real-value` reads `DEXUSEU` for a five-year real value of the euro from 1999, and trades `EURUSD` with the carry. It earned +0.4% a year against bills' +1.8% from 2004 to 2026, with a Sharpe of −0.21. Verdict: rejected.

Every other euro unit trades `EURUSD` or `6E`. The verdicts come from `backtests/`:

- **Carry:** `eurusd-carry` (Sharpe +0.00 against `EURUSD`'s −0.05) and `eurusd-carry-calm-fx` (+0.07 against −0.11) were rejected.
- **Real value:** `eurusd-real-value`, `eurusd-real-value-band`, `eurusd-real-value-turn`, `eurusd-real-level-band` and `eurusd-real-level-smooth` were rejected. The best, `eurusd-real-level-smooth`, earned +2.4% a year against bills' +1.5% from 2009 to 2026, with a Sharpe of +0.24, but not enough to pass.
- **Positions in futures:** `eurusd-speculator-extremes` and `euro-futures-speculator-extremes-weekly` each earned +3.1% a year against bills' +1.8%, and were rejected. `eurusd-asset-manager-flow` lost 2.5% a year and was rejected.
- **Hours and fixes:** `eurusd-us-hours`, `eurusd-us-hours-timed`, `euro-futures-us-hours`, `euro-futures-europe-hours-short` and `usd-fix-reversal-euro-pound` were rejected, each on about two years of hourly bars.
- **The FOMC and the month end:** `fomc-eurusd-dollar-short`, `fomc-week-dollar-short`, `fomc-week-carry-dollar-short`, `fomc-dollar-expected-move`, `fx-month-end-hedge-reversal` and `fx-month-end-equity-hedge` were rejected.
- **G10 sorts and trends** that hold `EURUSD` among other pairs, such as `g10-fx-carry`, `fx-majors-tsmom`, `fx-g10-value-sort` and the `time-series-momentum` family, were all rejected.
- **The euro as a gauge of the dollar:** `gold-dollar-trend-long-dollar` (Sharpe +0.59 against `GLD`'s +0.53 from 2005 to 2026) and `gold-dollar-trend-dollar-basket` (+0.55) are candidates. They read the dollar's trend from `EURUSD` and other pairs to time gold. These are the only candidates that read the euro.

**Earlier draws.** This is the first research draw on `DEXUSEU`. Six strategy draws on the fx market from 2026-12-01 and 2026-12-02 built euro units, and revise draws tried again on `eurusd-carry` and the real-value family. The pattern across them: on the euro, carry, value, positions and hours earned about what bills earned, or less, after spreads and carry. The hourly rules had only about two years of bars. The H.10 rate was useful as a long history and as a check on Yahoo's false closes, not as a signal.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-11 `DEXUSEU` fell 4.9%, from 1.1345 to 1.0790. It fell 1.0% on the first day of the quarter, and stayed from 1.11 to 1.13 to early November. Then it fell to 1.09 on 2026-11-23, and to 1.0790 on 2026-12-11, its lowest value of 2026. The news in our data is about the two central banks:

- **2026-10-28, the FOMC:** the statement came at 14:00 ET (`fomc.statement`), after the noon rate. The noon rate of 2026-10-28 was down 0.04%, and that of 2026-10-29 rose 0.22%. The `EURUSD` bar dated 2026-10-28 rose 0.23%, 0.36 point more than `DXY`.
- **2026-10-29, the ECB:** a scheduled decision at 13:15 UTC (`ecb.decision`), which is after noon in New York. The `EURUSD` bar dated 2026-10-29 rose 0.24%, 0.39 point more than `DXY`. Our data give the time of the decision, not its outcome.
- **2026-12-09, the FOMC:** the FOMC raised its rate by 25 basis points, to 4.00% to 4.25%, by a unanimous vote ([GLD](GLD.md), from Kitco, 2026-12-09). The statement came at 14:00 ET, after the noon rate. The noon rate of 2026-12-10 fell 0.63%. The `EURUSD` bar dated 2026-12-09 rose 0.24%. The bar dated 2026-12-10 fell 1.19%, 2.17 points more than `DXY`. No source read gives the cause of that day's move.
- **The rate gap.** The US three-month rate rose from 3.82% for August to 4.19% for November (`IR3TIB01USM156N`). The euro-area rate in our copy stops at January 2026, so the data can't show the gap's change this quarter.
- **Other large days.** The noon rate fell 0.99% on 2026-10-01 and 0.87% from 2026-11-10 to 2026-11-12, and rose 0.68% on 2026-11-24. The `EURUSD` bars of those days fell 0.68%, fell 0.41% and rose 0.50%. No source read gives the news of those days.

The `EURUSD` returns come from `uv run python scripts/ticker_news.py EURUSD --benchmark DXY --event 2026-10-01 --event 2026-10-28 --event 2026-10-29 --event 2026-11-12 --event 2026-11-24 --event 2026-12-09 --event 2026-12-10`. The script finds no bar for `DEXUSEU` itself, because it reads a close and FRED gives a value. So the noon rate's changes above come from the store's values. **Sentiment:** not applicable. `gdelt` has no series for `DEXUSEU` or `EURUSD`, because it matches only the names of companies.

### Ahead

- **The release:** the store expects each week's values in one batch, after the week ends (section 1). So the values to 2026-12-31 should be known by about the second week of January 2027.
- **The ECB:** a scheduled decision is at 13:15 UTC on 2026-12-17 (`ecb.decision`). `macro-calendar` knows a year's scheduled decisions from 1 January of that year, so our copy does not yet hold the 2027 dates.
- **The FOMC:** the next scheduled statements are on 2027-01-27 and 2027-03-17 (`fomc.statement`).
- **The rates:** the OECD's US rate comes out monthly. The euro-area rate stays at January 2026 until the fetcher finds a newer value.
- **The report:** this report goes stale after 2026Q4, and a later research draw renews it.

## 8. Ideas

These are ideas to test, not edges. Each is in-sample to `data_through` and counts as a trial in its family when an explore draw builds it.

- **The euro on ECB decision days.** Hold `EURUSD` only on the bars that hold an ECB decision. Hold it long when the US rate less the euro rate fell since the last decision, and short when it rose. Source: the `macro-calendar` dataset and the carry channel ([review](../literature/carry.md)). It needs a current euro-area short rate first (section 3). Refuted if, from `data_through` on, the rule's mean on decision bars is not above its mean on random bars (permutation test). Also refuted if its Sharpe is not above bills' after spreads and carry. `data_through: 2026-12-11`.
- **Real value from the H.10 rate.** Revise `eurusd-real-level-smooth`, the best of the real-value family, to read its anchor from `DEXUSEU` as known at each date, in place of 1,260 bars of `EURUSD`. Its anchor then uses the H.10 values from 1999, which the store knows from 2005-06-29. `eurusd-real-level-band` says the grammar can't yet combine the daily rate and the monthly price indexes in that node, so this needs a grammar change first. Source: the value review ([review](../literature/value-momentum-everywhere.md)) and section 3. Count it as a trial in the `eurusd-real-value` family. Refuted if its Sharpe is not above bills' after spreads and carry, over the whole sample and from `data_through` on. `data_through: 2026-12-11`.
- **The noon rate against the close.** On days when the `EURUSD` close is far from the H.10 noon rate of the same date, hold `EURUSD` toward the noon rate for one day. Source: the 25 basis point median gap of section 3, and the liquidity review ([review](../literature/fx-liquidity.md)). The store knows the noon rate a week late. So the rule must read it as known, and it can only trade the gap a week on. Refuted if, from `data_through` on, its mean is not above that of random entries, or its Sharpe is not above bills' after spreads. `data_through: 2026-12-11`.
- **The euro after a US rate rise.** Hold `EURUSD` short for five days after each FOMC statement that raised the rate, and hold bills otherwise. Source: Karnaukh's paper on the dollar before changes of the Fed's target rate, through #2325. Wait for that review: `fomc-eurusd-dollar-short` and `fomc-week-dollar-short` were rejected. Refuted if, from `data_through` on, the rule's mean is not below zero for the euro after rises, against random five-day spans. `data_through: 2026-12-11`.
