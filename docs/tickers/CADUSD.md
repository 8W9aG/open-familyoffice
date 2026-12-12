---
ticker: CADUSD
written: 2026-12-12T18:15:00Z
quarter: 2026Q4
data_through: 2026-12-11
driver: ""
summary: >-
  The price of one Canadian dollar in US dollars, from the interbank market as Yahoo Finance
  quotes it, with daily bars from 2003. Over 23 years its price went nowhere, at a volatility
  of about 8.6% a year. It peaked in November 2007 and is still more than a third below that
  peak. It moves with US stocks more than with US bonds. Every rule here that trades it, alone
  or as one of the G10 currencies, was rejected. A long position pays carry now, because the
  Canadian short rate is below the US rate.
sources:
  - "Registry dataset yahoo-finance, series CADUSD=X (6,044 daily bars, 2003-09-17 to 2026-12-11)"
  - "Registry dataset fred, series DEXCAUS (the H.10 noon buying rate, read on 2026-12-12)"
  - "Registry dataset fred, series IR3TIB01CAM156N and IR3TIB01USM156N (OECD three-month interbank rates)"
  - "Registry dataset macro-calendar, series boc.decision, boc.ahead and fomc.statement"
  - "Registry dataset gdelt (no CADUSD series; registry/datasets/gdelt.yaml)"
  - registry/tickers/CADUSD.yaml
  - registry/tickers/USDCAD.yaml
  - registry/README.md
  - open_familyoffice/costs.py
  - open_familyoffice/tax.py
  - open_familyoffice/storage/false_bars.py
  - open_familyoffice/conditions.py
  - "backtests/*.json for the strategies in section 6"
  - "scripts/ticker_news.py CADUSD --benchmark DXY, run on 2026-12-12 for the sessions in section 7"
  - "GLD.md, section 7, for the FOMC decision of 2026-12-09 (from Kitco, 2026-12-09)"
  - docs/literature/carry.md
  - docs/literature/carry-fx-volatility.md
  - docs/literature/currency-momentum.md
  - docs/literature/value-momentum-everywhere.md
  - docs/literature/fx-liquidity.md
  - docs/literature/time-series-momentum.md
---

## 1. What it is

`CADUSD` is the price of one Canadian dollar in US dollars (`registry/tickers/CADUSD.yaml`). It is a spot currency pair, not a fund or a future, so it has no issuer, no fee and no index rules. A long position is long the Canadian dollar against the US dollar. `USDCAD` is the same pair the other way up, the price of one US dollar in Canadian dollars. Both come from Yahoo Finance (`CADUSD=X` and `USDCAD=X`).

**Venue.** The registry gives the venue as "the interbank market, as Yahoo Finance quotes it". The market has no exchange of its own, and the registry marks the ticker `regulated: false`. Each daily close is the price at the next day's 00:00 UTC (#933, #2314). So a daily bar does not end at a New York or a Toronto close.

**Costs.** The registry gives a quoted spread of 2 basis points from 2024-01-01, checked on 2026-12-02, from tastyfx's product page that `registry/tickers/CADUSD.yaml` names. Every fill of a currency pair goes to the `ibkr-fx` venue in `open_familyoffice/costs.py`: 0.20 basis point of the trade's value, with a minimum of USD 2.00. So on a trade of USD 100,000 the commission is USD 2.00 and the spread is most of the cost.

**Carry.** A held pair earns its base currency's short rate less its quote currency's, each day, and a short position pays it (`registry/README.md`, #1081). For `CADUSD` the base rate is the OECD's Canadian three-month interbank rate (`IR3TIB01CAM156N`) and the quote rate is the US one (`IR3TIB01USM156N`). Their latest values in our copy are for October 2026, known from 2026-11-17: 2.4475% for Canada and 4.12% for the United States. So a long position now pays about 1.67 points a year, and a short position earns it. The profile numbers in section 4 are the price alone, without this carry.

**Tax (`open_familyoffice/tax.py`).** The tax model has no rule of its own for currency gains. It taxes a gain on a pair as it taxes a gain on a share, by the holding period:

- **US (2026):** short-term gains at the income rate, long-term gains at the gains rate.
- **UK (2026/27):** net gains over the GBP 3,000 exemption, at the gains rate.
- **Australia (2026-27):** the 50% discount after 12 months.
- **New Zealand (2026-27):** every gain and loss is income.
- **UAE (2026):** no personal tax on gains.

This report checked no tax law on currency gains, so it can't say where the model differs from the law.

## 2. Who runs it

Not applicable. An exchange rate has no manager, issuer or index provider. Trade in the interbank market sets the price, as section 1 gives. The Bank of Canada sets the Canadian policy rate on fixed announcement dates, and the Federal Reserve's FOMC sets the US rate. The `macro-calendar` dataset records both banks' decisions (`BOC-DECISION`, `BOC-AHEAD`).

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` (`CADUSD=X`) | Daily bars from 2003-09-17, and hourly bars for about 730 days | No high or low from 2010-08-04, and one false close (below) |
| `fred` (`DEXCAUS`) | The H.10 noon buying rate in New York, Canadian dollars to the US dollar | Not tradable, with one value a business day at noon |
| `fred` (`IR3TIB01CAM156N`, `IR3TIB01USM156N`) | The two monthly short rates that set the carry | Monthly, with ALFRED's vintages only from 2013-06-04 |
| `gdelt` | No series for `CADUSD` | `gdelt` matches the names of companies only |

- **History:** 6,044 daily bars from 2003-09-17 to 2026-12-11, with no gap over 7 days. The longest gap is 5 days, from 2025-04-16 to 2025-04-21.
- **The weekday of a bar changes in 2010.** To mid-2010 the store has bars dated Monday to Friday. From August 2010 it has bars dated Sunday to Thursday, with no bar dated Friday. So the "Fri" row of the day-of-week table in section 4 is the bars before 2010, and the "Sun" row the bars after. The two rows are not a weekday effect.
- **A false close on 2020-12-31.** The bar dated 2020-12-31 closes about 3.3% above the bars on each side. The next bar, dated 2021-01-03, gives the move back. FRED's `DEXCAUS` gives 1.2753 Canadian dollars to the US dollar on 2020-12-31 and 1.2781 on 2021-01-04. Those rates put the Canadian dollar near 0.784 USD, close to the bars around it. `open_familyoffice/storage/false_bars.py` lists the mirror bar of `USDCAD=X` on 2021-01-01, but not this one. #2859 asks for the fix. Until then the profile counts the false bar as the best day (+3.25%) and the next bar as the fourth worst (−2.93%). Both raise the kurtosis. The harness pays them as returns in every backtest that holds `CADUSD` over that new year.
- **No range from 2010-08-04.** The bars have a close but no high or low, so a rule or a spread estimate that needs the range has none (#933).
- **Prices:** a currency has no splits or dividends, so the close is the adjusted close. The pair's return to a holder also has the carry of section 1, which the harness adds from the rates.
- **Survivorship:** the pair exists for the whole sample.
- **Hourly bars:** Yahoo keeps about 730 days of hourly currency bars, so an hourly rule on `CADUSD` has about two years of history (`fx-hourly-shock-reversal`).

**What our copy cannot show, and better sources:**

- **Long hourly history** (Dukascopy, free, high): hourly `USDCAD` from 2003, built from tick data, in place of Yahoo's two years. `fx-hourly-shock-reversal` records this under `wanted`.
- **Positions of traders in Canadian dollar futures** (CFTC Commitments of Traders, free, medium): the registry has COT series for euro futures (`COT-6E`). It has none for the Canadian dollar.
- **Canadian inflation and terms of trade** (Statistics Canada, free, medium): a value rule needs the real exchange rate. The store has no Canadian CPI bound to the pair.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py CADUSD` through 2026-12-11, and the yearly returns and largest days from the same store. They describe the past and test nothing.

- **Return and risk:** the price fell 0.22% a year, at a volatility of 8.56%. The Sharpe ratio over bills was −0.19 ± 0.21. From 2003-09-17 to 2026-12-11 the price went from 0.732 to 0.695 USD.
- **Largest loss:** 37.58%, from the peak of 1.088 USD on 2007-11-06 to the low of 0.679 on 2025-02-02. The price has not recovered: it is about 36% below the peak.
- **Shape:** the skew is −0.10 and the kurtosis 6.51, against 3 for a normal distribution. The tail exponents are 2.96 ± 0.17 for losses and 3.11 ± 0.18 for gains, so the two tails are about as heavy. The false bar of section 3 adds to both.
- **Autocorrelation:** at lags 1, 5 and 21 the daily return shows −0.020, −0.043 and +0.001, against a standard error of 0.013. Absolute returns show 0.212, 0.187 and 0.167, so volatility clusters strongly.
- **Calendar:** the day-of-week rows mix two eras (section 3). April has the highest monthly mean (+0.048% ± 0.022%) and January the lowest (−0.030% ± 0.025%). These are the extremes of 12 means, so they are not evidence of a pattern.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y` (`open_familyoffice/conditions.py`). The daily mean was +0.007% ± 0.010% in condition 1 (44% of days) and +0.002% ± 0.009% in condition 2 (47%). It was −0.110% ± 0.065% in condition 3 (95 days) and −0.022% ± 0.040% in condition 4 (452 days). The daily volatility in condition 4 was 0.84%, against about 0.49% in the calm conditions. So the Canadian dollar tended to fall against the US dollar in the turbulent days, but neither mean is reliably below zero.
- **Benchmarks:** the correlation with `SPY` is 0.467, with a beta of 0.21 ± 0.01. With `GLD` it is 0.308 (beta 0.14), with `AGG` only 0.063, and with `BTC-USD` 0.128. So the Canadian dollar moves with US stocks, as a currency that rises when investors take risk, and almost not with US bonds.
- **Dependency graph:** the latest build has no usable edge into `CADUSD`.

**Regimes and the largest moves.** The yearly returns split into five regimes:

- **2004 to 2007, the rise to parity:** the Canadian dollar rose in three of four years, by 16.8% in 2007. It passed 1 USD to its peak on 2007-11-06. One of its ten worst days came just after, −3.16% on 2007-11-12.
- **2008 and 2009, the crash and the rebound:** it fell 18.0% in 2008 and rose 15.6% in 2009. Six of its ten worst days and eight of its ten best fell from October to December 2008, the most volatile weeks in the sample. The worst was −3.53% on 2008-10-22, and the best +3.76% on 2008-10-29.
- **2010 to 2012, near parity:** small moves, from −2.0% to +5.3% a year.
- **2013 to 2015, the fall:** −6.6%, −8.6% and −16.4%, the largest fall of any three years in the sample.
- **2016 to 2026, a range:** the yearly moves were from −7.7% (2024) to +7.1% (2017). The low of the whole sample, 0.679 USD, came on the bar dated 2025-02-02, a Sunday bar, and the next bar rose 2.07%. No source read gives that weekend's news. 2026 is −4.8% to 2026-12-11.

## 5. What drives it

- **The gap between the two short rates.** A currency with a higher short rate pays carry, and the carry trade holds such currencies against those with lower rates. Koijen, Moskowitz, Pedersen and Vrugt find that carry predicts returns in currencies among other markets ([review](../literature/carry.md)). Menkhoff, Sarno, Schmeling and Schrimpf find that currency carry earned a premium but loses when global FX volatility jumps ([review](../literature/carry-fx-volatility.md)). The Canadian rate is below the US rate in our latest values (section 1), so the carry is against a long position now.
- **Risk appetite.** The beta to `SPY` and the losses in the turbulent conditions (section 4) fit a currency that falls when investors sell risk. This is the same risk that the carry review says high-rate currencies carry. In 2008 the Canadian dollar fell with stocks (section 4).
- **Oil and the terms of trade.** A higher oil price may raise Canada's export income and the Canadian dollar. Three open literature issues ask for reviews that would say how strong the link is, and whether it forecasts. They are Ferraro, Rogoff and Rossi (2015) on oil and the Canadian dollar (#2585), and Chen and Rogoff (2003) on commodity currencies (#2059). The third is Chen, Rogoff and Rossi (2010) on the link the other way (#1587). `cad-oil-catch-up` cites the first of them, as it is commonly cited. It finds that a month's gap between oil and `USDCAD` does not close (section 6). `CL` and `DCOILWTICO` are registered, so a rule can read oil.
- **Momentum and value across currencies.** Past currency winners beat losers before costs, but on developed currencies the return after spreads is small ([review](../literature/currency-momentum.md)). Value and momentum across eight markets, currencies among them, correlate negatively ([review](../literature/value-momentum-everywhere.md)). A twelve-month trend works across futures, currency futures among them ([review](../literature/time-series-momentum.md)).
- **Liquidity.** FX costs differ across pairs and jump in crises, and liquidity falls across pairs together ([review](../literature/fx-liquidity.md)). The registry's 2-basis-point spread holds only from 2024.
- **The Fed's balance sheet.** Neely (2015) finds that the Fed's asset purchase announcements of 2008 and 2009 lowered the dollar's value, as `fx-havens-fed-holdings-growth` cites it. That unit's holding rule on the Fed's Treasury holdings was rejected (section 6).

This report opens no new literature issue. The three open issues above cover the oil link, and the reviews above cover carry, momentum, value and liquidity.

## 6. What the project knows

Every unit that trades `CADUSD` or the same pair as `USDCAD`, with its recorded verdict from `backtests/`. All were rejected.

**Units on `CADUSD`:**

- **Carry:** `fx-dollar-carry-seven` holds seven currencies all long or all short against the dollar by their average rate gap. It scored a Sharpe of +0.01, the same as buying and holding the seven pairs. Verdict: rejected.
- **Momentum and value sorts:** `fx-g10-momentum-1m-sort` holds last month's two best currencies against the two worst. `fx-g10-value-sort` holds the two that fell most in five years against the two that rose most. Both were rejected. The value sort earned +2.9% a year against bills' +1.5%, with a Sharpe of +0.28, but not enough to pass.
- **Liquidity:** `fx-illiquid-minus-liquid` held the two most volatile currencies against the two calmest. Verdict: rejected.
- **Havens and the Fed:** `fx-havens-fed-holdings-growth` held the yen, the franc and the Canadian dollar while the Fed's Treasury holdings grew. Verdict: rejected.
- **Hourly shocks:** `fx-hourly-shock-reversal` faded hourly moves beyond three standard deviations, on two years of hourly bars. Verdict: rejected, with a Sharpe of −3.13.

**Units on `USDCAD`:**

- **Oil:** `cad-oil-catch-up` held `USDCAD` against oil's 21-day move when the pair moved with oil. Verdict: rejected, with a Sharpe of −0.29. `commodity-currencies-lead-commodities` read a basket of the Australian, New Zealand and Canadian dollars to time commodity funds. Verdict: rejected.
- **Carry:** `g10-fx-carry`, `g10-fx-carry-high-vix`, `fx-carry-calm-dollar`, `fx-carry-to-volatility` and `fx-carry-change` were rejected. None beat buying and holding the seven pairs on Sharpe.
- **Trend and momentum:** `fx-majors-tsmom`, `fx-majors-tsmom-confirmed`, `fx-majors-tsmom-carry-agree`, `g10-fx-momentum-3m` and `time-series-momentum-long-capped-fx-both` were rejected.
- **Value:** `fx-g10-value-band`, `fx-g10-value-carry-agree` and `fx-g10-value-momentum` were rejected.
- **Reversal, skew and the yield curve:** `fx-majors-weekly-reversal`, `fx-negative-skew-side`, `fx-negative-skew-sort` and `fx-dollar-yield-slope` were rejected.
- **Hours:** `fx-intraday-momentum-us-close`, `fx-weekend-gap-reversal` and `usd-european-fix-reversal` were rejected, each on about two years of hourly bars.

**Earlier draws.** This is the first research draw on `CADUSD`. Many strategy draws on the fx market built the G10 units above, and revise draws tried again on `fx-dollar-carry`, `fx-five-year-value`, `fx-majors-tsmom` and `eurusd-carry`. The pattern across them: on seven dollar pairs, carry, trend, value and reversal rules earned about what bills earned, or less, after spreads and carry. The hourly rules had only about two years of bars, and their costs exceeded their edge.

## 7. This quarter

### The quarter's news

From 2026-10-01 to 2026-12-11 `CADUSD` fell 1.0%, from 0.7025 USD on 2026-09-30 to 0.6953. It rose to 0.7158 on the bar dated 2026-11-01, then fell to 0.6961 on 2026-11-23, and ended near that low. The news in our data is about the two central banks' rates:

- **2026-10-28, both banks decided on one day:** the Bank of Canada's scheduled decision came at 09:45 ET and the FOMC's statement at 14:00 ET (`macro-calendar`, `boc.decision` and `fomc.statement`). Both came during the trading day. The bar dated 2026-10-28 rose 0.45%, 0.58 point more than `DXY`, and the bar dated 2026-10-29 was flat. Our data give the times of the decisions, not their outcomes.
- **The rate gap widened.** The US three-month rate rose from 3.82% for August to 4.12% for October. The Canadian rate rose from 2.28% to 2.4475%. These are the OECD series, with the October values known from 2026-11-17. So the carry against a long position grew from about 1.54 to about 1.67 points a year.
- **2026-12-09, both banks again:** the FOMC raised its rate by 25 basis points, to 4.00% to 4.25%, by a unanimous vote ([GLD](GLD.md), from Kitco, 2026-12-09). The statement came at 14:00 ET, during the trading day (`fomc.statement`). `boc.ahead` counts down to a scheduled Bank of Canada decision on the same day, but our copy holds no record of that decision yet. The bar dated 2026-12-09 fell 0.30%, 0.21 point more than `DXY`. The bar dated 2026-12-10 fell 0.81%, 1.79 points more than `DXY`, the largest fall of the quarter. No source read gives the cause of that day's move.
- **2026-11-08 and 2026-11-24:** the bar dated 2026-11-08 fell 0.72% (`DXY` has no bar that day), and the bar dated 2026-11-24 rose 0.65%, 1.14 points more than `DXY`. No source read gives either day's news.

The returns of these sessions come from `uv run python scripts/ticker_news.py CADUSD --benchmark DXY --event 2026-10-28 --event 2026-10-29 --event 2026-11-08 --event 2026-11-24 --event 2026-12-09 --event 2026-12-10`. **Sentiment:** not applicable. `gdelt` has no series for `CADUSD`, because it matches only the names of companies.

### Ahead

- **The FOMC:** the next scheduled statements are on 2027-01-27 and 2027-03-17 (`fomc.statement`).
- **The Bank of Canada:** `macro-calendar` knows a year's scheduled decisions from 1 January of that year, so our copy does not yet hold the 2027 dates.
- **The carry:** the OECD rates for November and December 2026 come out monthly. Each new value changes the carry that a held pair earns or pays.
- **The data:** #2859 would drop the false bar of 2020-12-31. The profile's best day and the backtests that hold `CADUSD` over that new year would then change.
- **The report:** this report goes stale after 2026Q4, and a later research draw renews it.

## 8. Ideas

These are ideas to test, not edges. Each is in-sample to `data_through` and counts as a trial in its family when an explore draw builds it.

- **The two central banks' decision days.** Hold `CADUSD` only on the bars that hold a Bank of Canada or an FOMC decision. Hold it long when the rate gap rose since the last decision, and short when it fell. Source: the `macro-calendar` dataset and the carry channel ([review](../literature/carry.md)). Refuted if, from `data_through` on, the rule's mean on decision bars is not above its mean on random bars (permutation test). Also refuted if its Sharpe is not above bills' after spreads and carry. `data_through: 2026-12-11`.
- **The change in the rate gap, on one pair.** Hold `CADUSD` long for a month when the Canadian rate less the US rate rose over the last three months, and short when it fell. `fx-carry-change` tried this as a sort across seven pairs and was rejected, so this is a different form, not a revision that it supports. Source: the carry review and `fx-carry-change`. Refuted if its Sharpe is not above that of holding the pair, after carry and costs, over the whole sample and from `data_through` on. `data_through: 2026-12-11`.
- **Out in turbulent conditions.** Hold `CADUSD` short, or hold bills, in the turbulent market conditions, and hold the pair otherwise, with the conditions fitted on the past only (`regime` or `calm`). Source: the condition means of section 4 and the carry-volatility review ([review](../literature/carry-fx-volatility.md)). The section 4 means are in-sample and not reliably below zero. Refuted if the pair's mean in the turbulent conditions is not below its mean in the calm ones, out of sample from `data_through`. `data_through: 2026-12-11`.
- **Oil over days, not months.** Hold `CADUSD` with oil's move over the last one to five days, when the pair has not followed it yet. Source: Ferraro, Rogoff and Rossi (2015), through #2585, which would give the horizons at which oil forecasts the Canadian dollar. Wait for that review: `cad-oil-catch-up` found no catch-up at 21 days. Refuted if, from `data_through` on, the rule's Sharpe is not above bills' after spreads and carry. Also refuted if its mean is not above that of random entries. `data_through: 2026-12-11`.
