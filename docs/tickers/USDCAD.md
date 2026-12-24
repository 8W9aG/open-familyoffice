---
ticker: USDCAD
written: 2026-12-18T13:40:00Z
quarter: 2026Q4
data_through: 2026-12-17
driver: ""
summary: >-
  The price of one US dollar in Canadian dollars, from the interbank market as Yahoo Finance
  quotes it, with daily bars from 2003. Over 23 years its price went almost nowhere, at a
  volatility of about 8.5% a year, and it rises when US stocks fall. A long position earns
  carry now, because the US short rate is above the Canadian rate. Every rule here that trades
  it, alone or as one of the G10 currencies, was rejected.
sources:
  - "Registry dataset yahoo-finance, series USDCAD=X (6,051 daily bars, 2003-09-17 to 2026-12-17)"
  - "Registry dataset yahoo-finance, series CADUSD=X and EURUSD=X (the weekend bars of section 3)"
  - "Registry dataset fred, series DEXCAUS (the H.10 noon buying rate)"
  - "Registry dataset fred, series IR3TIB01USM156N and IR3TIB01CAM156N (OECD three-month interbank rates, November 2026 values seen on 2026-12-16)"
  - "Registry dataset macro-calendar, series boc.decision and fomc.statement"
  - "Registry dataset gdelt (no USDCAD series; registry/datasets/gdelt.yaml)"
  - registry/tickers/USDCAD.yaml
  - registry/tickers/CADUSD.yaml
  - registry/datasets/macro-calendar.yaml
  - registry/README.md
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/storage/false_bars.py
  - open_familyoffice/evaluation/conditions.py
  - "backtests/*.json and the write-ups in registry/strategies/ for the strategies in section 6"
  - "scripts/ticker_profile.py USDCAD --no-pull, run on 2026-12-18 on the shared cache"
  - "scripts/ticker_news.py USDCAD --benchmark DXY --no-pull, run on 2026-12-18 for the sessions in section 7"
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

`USDCAD` is the price of one US dollar in Canadian dollars (`registry/tickers/USDCAD.yaml`). It is a spot currency pair, not a fund or a future, so it has no issuer, no fee and no index rules. A long position is long the US dollar against the Canadian dollar. `CADUSD` is the same pair the other way up, and has its own report ([CADUSD](CADUSD.md)). Both come from Yahoo Finance (`USDCAD=X` and `CADUSD=X`). Most of the project's G10 units trade this side of the pair (section 6).

**Venue.** The registry gives the venue as "the interbank market, as Yahoo Finance quotes it". The market has no exchange of its own, and the registry marks the ticker `regulated: false`. Each daily close is the price at the next day's 00:00 UTC (#933, #2314). So a daily bar does not end at a New York or a Toronto close.

**Costs.** The registry gives a quoted spread of 2 basis points from 2024-01-01, checked on 2026-12-02, from tastyfx's product page that `registry/tickers/USDCAD.yaml` names. Every fill of a currency pair goes to the `ibkr-fx` venue in `open_familyoffice/costs/costs.py`: 0.20 basis point of the trade's value, with a minimum of USD 2.00. So on a trade of USD 100,000 the commission is USD 2.00, and the spread is most of the cost.

**Carry.** A held pair earns its base currency's short rate less its quote currency's, each day, and a short position pays it (`registry/README.md`, #1081). For `USDCAD` the base rate is the OECD's US three-month interbank rate (`IR3TIB01USM156N`) and the quote rate is the Canadian one (`IR3TIB01CAM156N`). Their latest values in our copy are for November 2026, known from 2026-12-15: 4.19% for the United States and 2.63% for Canada. So a long position now earns about 1.56 points a year, and a short position pays it. The profile numbers in section 4 are the price alone, without this carry.

**Tax (`open_familyoffice/costs/tax.py`).** The tax model has no rule of its own for currency gains. It taxes a gain on a pair as it taxes a gain on a share, by the holding period:

- **US (2026):** short-term gains at the income rate, long-term gains at the gains rate.
- **UK (2026/27):** net gains over the GBP 3,000 exemption, at the gains rate.
- **Australia (2026-27):** the 50% discount after 12 months.
- **New Zealand (2026-27):** every gain and loss is income.
- **UAE (2026):** no personal tax on gains.

This report checked no tax law on currency gains, so it can't say where the model differs from the law.

## 2. Who runs it

Not applicable. An exchange rate has no manager, issuer or index provider. Trade in the interbank market sets the price, as section 1 gives. The Federal Reserve's FOMC sets the US policy rate, and the Bank of Canada sets the Canadian rate on fixed announcement dates. The `macro-calendar` dataset records both banks' decisions (`fomc.statement`, `boc.decision`).

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` (`USDCAD=X`) | Daily bars from 2003-09-17, and hourly bars for about 730 days | No high or low from 2010-08-04, one false close left out of each read, and four weekend bars in December 2026 (below) |
| `fred` (`DEXCAUS`) | The H.10 noon buying rate in New York, Canadian dollars to the US dollar | Not tradable, with one value a business day at noon |
| `fred` (`IR3TIB01USM156N`, `IR3TIB01CAM156N`) | The two monthly short rates that set the carry | Monthly, with ALFRED's vintages only from 2013-06-04 |
| `gdelt` | No series for `USDCAD` | `gdelt` matches the names of companies only |

- **History:** 6,051 daily bars from 2003-09-17 to 2026-12-17, with no gap over 7 days. The longest gap is 5 days, from 2025-04-16 to 2025-04-21.
- **The weekday of a bar changes in 2010.** To mid-2010 the store has bars dated Monday to Friday. From August 2010 it has bars dated Sunday to Thursday. So the "Fri" row of the day-of-week table in section 4 is mostly the bars before 2010, and the "Sun" row the bars after. The two rows are not a weekday effect.
- **Weekend bars in December 2026.** The store has bars dated Friday 2026-12-04, Saturday 2026-12-05, Friday 2026-12-11 and Saturday 2026-12-12. Each came from a pull at 00:07 UTC on the day after its date. Each Saturday bar repeats the Friday bar's close. These are the "Sat" row (n = 2, mean 0.000%) and two of the "Fri" rows in section 4. `CADUSD=X` has the bars of 2026-12-11 and 2026-12-12 too, and `EURUSD=X` has none. The return over each weekend stays the same, split across more bars. But a rule that counts bars sees more bars on these two weekends. The pair has such bars on no other weekend since 2010. #3529 asks to drop or fold them.
- **A false holiday close.** Yahoo sends a bar for the New Year holiday, stamped 2021-01-01, at 1.2753. `open_familyoffice/storage/false_bars.py` lists it as a false holiday close: FRED's `DEXCAUS` had 1.2781 on 2021-01-04. So each read of the store leaves it out (#2859). On this side of the pair the bar is close to its neighbours. Its mirror on `CADUSD=X` is 3.3% off, and [CADUSD](CADUSD.md), section 3, gives that fault. The numbers in section 4 are without the bar.
- **No range from 2010-08-04.** The bars have a close but no high or low, so a rule or a spread estimate that needs the range has none (#933).
- **Prices:** a currency has no splits or dividends, so the close is the adjusted close. The pair's return to a holder also has the carry of section 1, which the harness adds from the rates.
- **Survivorship:** the pair exists for the whole sample.
- **Hourly bars:** Yahoo keeps about 730 days of hourly currency bars, so an hourly rule on `USDCAD` has about two years of history. The rejected hourly units of section 6 had only that.

**What our copy cannot show, and better sources:**

- **Long hourly history** (Dukascopy, free, high): hourly `USDCAD` from 2003, built from tick data, in place of Yahoo's two years. #3287 asks for it, and `fx-hourly-shock-reversal` records it under `wanted`.
- **Positions of traders in Canadian dollar futures** (CFTC Commitments of Traders, free, medium): the registry has COT series for some futures, such as `COT-CL`. It has none for the Canadian dollar.
- **Canadian inflation and terms of trade** (Statistics Canada, free, medium): a value rule needs the real exchange rate. The store has no Canadian CPI bound to the pair.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py USDCAD` through 2026-12-17, and the yearly returns and largest days from the same store. They describe the past and test nothing.

- **Return and risk:** the price rose 0.24% a year, at a volatility of 8.52%. The Sharpe ratio over bills was −0.14 ± 0.21. From 2003-09-17 to 2026-12-17 the price went from 1.367 to 1.444 Canadian dollars.
- **Largest loss:** 34.18%, from 1.396 on 2004-05-17 to the low of the whole sample, 0.919 on 2007-11-06. The price was back above 1.396 on 2016-01-05, 2,982 days after the low. The high of the whole sample, 1.472, came on the bar dated 2025-02-02. The price at `data_through` is about 1.9% below it.
- **Shape:** the skew is +0.19 and the kurtosis 6.33, against 3 for a normal distribution. The tail exponents are 3.18 ± 0.18 for losses and 2.95 ± 0.17 for gains, so the gains' tail is a little heavier. Large rises of the US dollar against the Canadian dollar came in the crashes (below).
- **Autocorrelation:** at lags 1, 5 and 21 the daily return shows −0.017, −0.043 and +0.002, against a standard error of 0.013. The lag-5 value is about three standard errors below zero, but it is one of six values read. Absolute returns show 0.206, 0.194 and 0.173, so volatility clusters strongly.
- **Calendar:** the day-of-week rows mix two eras (section 3). April has the lowest monthly mean (−0.046% ± 0.022%) and January the highest (+0.027% ± 0.024%). These are the extremes of 12 means, so they are not evidence of a pattern.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y` (`open_familyoffice/evaluation/conditions.py`). The daily mean was −0.005% ± 0.010% in condition 1 (44.0% of days) and +0.001% ± 0.009% in condition 2 (46.9%). It was +0.115% ± 0.065% in condition 3 (95 days) and +0.030% ± 0.040% in condition 4 (452 days). The daily volatility in condition 4 was 0.84%, against 0.49% in the calm conditions. So the US dollar tended to rise against the Canadian dollar on turbulent days, but neither mean is reliably above zero.
- **Benchmarks:** the correlation with `SPY` is −0.468, with a beta of −0.21 ± 0.01. With `GLD` it is −0.309 (beta −0.14), with `AGG` only −0.061, and with `BTC-USD` −0.130. So a long position is a bet against risk appetite: it rises when US stocks fall.
- **Dependency graph:** the latest build has no usable edge into `USDCAD`.

**Regimes and the largest moves.** The yearly returns, from the last close of each year to the next, split into five regimes:

- **2003 to 2007, the fall below parity:** the US dollar fell in four of five years, by 14.3% in 2007. It went below 1 Canadian dollar and reached its low on 2007-11-06. One of its ten best days came just after, +3.26% on the bar dated 2007-11-12.
- **2008 and 2009, the crash and the rebound:** it rose 21.9% in 2008 and fell 13.5% in 2009. Eight of its ten worst days and six of its ten best fell from October to December 2008, the most volatile weeks in the sample. The best was +3.66% on 2008-10-22, and the worst −3.63% on 2008-10-29.
- **2010 to 2012, near parity:** small moves, from −5.0% to +2.1% a year.
- **2013 to 2015, the rise:** +7.0%, +9.4% and +19.7%, the largest rise of any three years in the sample. In 2015 alone it rose 19.7%.
- **2016 to 2026, a range:** the yearly moves were from −6.7% (2017) to +8.4% (2024). The high of the whole sample came on the bar dated 2025-02-02, a Sunday bar. The next bar fell 2.03%, one of the ten worst days. No source read gives that weekend's news. 2026 is +5.5% to 2026-12-17.

## 5. What drives it

- **The gap between the two short rates.** A currency with a higher short rate pays carry, and the carry trade holds such currencies against those with lower rates. Koijen, Moskowitz, Pedersen and Vrugt find that carry predicts returns in currencies among other markets ([review](../literature/carry.md)). Menkhoff, Sarno, Schmeling and Schrimpf find that currency carry earned a premium but loses when global FX volatility jumps ([review](../literature/carry-fx-volatility.md)). The US rate is above the Canadian rate in our latest values (section 1), so the carry is with a long position now.
- **Risk appetite.** The negative beta to `SPY` and the gains in the turbulent conditions (section 4) fit a pair whose base currency rises when investors sell risk. In 2008 the US dollar rose 21.9% against the Canadian dollar as stocks fell (section 4). This is the other side of the risk that the carry review says high-rate currencies carry: here the high-rate currency is the safe one.
- **Oil and the terms of trade.** A higher oil price may raise Canada's export income and lower `USDCAD`. Three open literature issues ask for reviews that would say how strong the link is, and whether it forecasts. They are Ferraro, Rogoff and Rossi (2015) on oil and the Canadian dollar (#2585), and Chen and Rogoff (2003) on commodity currencies (#2059). The third is Chen, Rogoff and Rossi (2010) on the link the other way (#1587). `cad-oil-catch-up` cites the first of them. It finds that a month's gap between oil and `USDCAD` does not close (section 6). The registry has `CL` and `DCOILWTICO`, so a rule can read oil.
- **Momentum and value across currencies.** Past currency winners beat losers before costs, but on developed currencies the return after spreads is small ([review](../literature/currency-momentum.md)). Value and momentum across eight markets, currencies among them, correlate negatively ([review](../literature/value-momentum-everywhere.md)). A twelve-month trend works across futures, currency futures among them ([review](../literature/time-series-momentum.md)).
- **Liquidity.** FX costs differ across pairs and jump in crises, and liquidity falls across pairs together ([review](../literature/fx-liquidity.md)). The registry's 2-basis-point spread holds only from 2024.

This report opens no new literature issue. The three open issues above cover the oil link, and the reviews above cover carry, momentum, value and liquidity.

## 6. What the project knows

Every strategy whose spec trades or reads `USDCAD`, with its recorded verdict from `backtests/`. Each has the verdict rejected. [CADUSD](CADUSD.md), section 6, gives the units on the other side of the pair, `CADUSD`. Each of them has the verdict rejected too.

- **Oil:** `cad-oil-catch-up` held `USDCAD` against oil's 21-day move when the pair had not followed it. It scored a Sharpe of −0.29 against the pair's +0.02 from 2003. Verdict: rejected. `commodity-currencies-lead-commodities` read a basket of the Australian, New Zealand and Canadian dollars to time commodity funds. It scored +0.01 against the equal-weight book's +0.20. Verdict: rejected.
- **Carry:** `g10-fx-carry`, `g10-fx-carry-high-vix`, `fx-carry-calm-dollar`, `fx-carry-to-volatility`, `fx-carry-change` and `fx-carry-dollar-vol-rising` were rejected. The last stepped out of the carry book while the dollar's volatility was high and rising. It scored a Sharpe of +0.15 against the seven pairs' +0.13, with a drawdown of 24% against 14%.
- **Trend and momentum:** `fx-majors-tsmom`, `fx-majors-tsmom-confirmed`, `fx-majors-tsmom-carry-agree`, `fx-majors-tsmom-band`, `g10-fx-momentum-3m`, `time-series-momentum-fx-long-short`, `time-series-momentum-long-capped-fx-both` and `time-series-momentum-long-capped-fx-excess` were rejected. The last two timed the seven pairs on their excess return, spot move plus carry. They earned +0.7% and +1.0% a year against bills' +1.8%.
- **Value:** `fx-g10-value-band`, `fx-g10-value-carry-agree` and `fx-g10-value-momentum` were rejected.
- **Reversal, skew and the yield curve:** `fx-majors-weekly-reversal`, `fx-negative-skew-side`, `fx-negative-skew-sort` and `fx-dollar-yield-slope` were rejected.
- **Hours:** `fx-intraday-momentum-us-close`, `fx-weekend-gap-reversal`, `usd-european-fix-reversal` and `fx-hourly-shock-reversal` were rejected, each on about two years of hourly bars.

**Earlier draws.** This is the first research draw on `USDCAD`. The research draw on `CADUSD` (`draw-1212180640`) wrote its report, and `draw-1217140743` wrote the report on the euro's noon rate, `DEXUSEU`. Many strategy draws on the fx market built the G10 units above. The pattern across them: on seven dollar pairs, carry, trend, value and reversal rules earned about what bills earned, or less, after spreads and carry. The hourly rules had only about two years of bars, and their costs exceeded their edge. The one rule on this pair alone, `cad-oil-catch-up`, found no catch-up to oil at 21 days.

## 7. This quarter

### The quarter's news

From 2026-10-01 to 2026-12-17 `USDCAD` rose 1.5%, from 1.4236 on 2026-09-30 to 1.4442. It fell to 1.3970 on the bar dated 2026-11-01, then rose to 1.4366 on 2026-11-23. It rose again in December to 1.4481 on 2026-12-16, the quarter's high. The news in our data is about the two central banks' rates:

- **2026-10-28, both banks decided on one day:** the Bank of Canada's scheduled decision came at 09:45 ET and the FOMC's statement at 14:00 ET (`macro-calendar`, `boc.decision` and `fomc.statement`). Both came during the trading day. The bar dated 2026-10-28 fell 0.45%, 0.32 point more than `DXY`. Our data give the times of the decisions, not their outcomes.
- **The rate gap.** The US three-month rate rose from 3.82% for August to 4.12% for October and 4.19% for November. The Canadian rate rose from 2.28% to 2.4475% and then 2.63%. These are the OECD series, with the November values known from 2026-12-15. So the carry with a long position grew from about 1.54 points a year for August to about 1.67 for October. It fell to about 1.56 for November.
- **2026-12-09, both banks again:** the FOMC raised its rate by 25 basis points, to 4.00% to 4.25%, by a unanimous vote ([GLD](GLD.md), from Kitco, 2026-12-09). The statement came at 14:00 ET, and the Bank of Canada's scheduled decision at 09:45 ET, both during the trading day (`fomc.statement`, `boc.decision`). Our copy gives the time of the Bank of Canada's decision, not its outcome. The bar dated 2026-12-09 rose 0.30%, 0.38 point more than `DXY`. The bar dated 2026-12-10 rose 0.82%, the largest move of the quarter. That is 0.15 point less than `DXY`, so it was mostly a rise of the US dollar against all currencies. No source read gives the cause of that day's move.
- **Other large days:** the bar dated 2026-10-18 fell 0.52% (`DXY` has no bar that day). The bar dated 2026-11-08 rose 0.72% (no `DXY` bar), and the bar dated 2026-11-24 fell 0.64%, 0.15 point more than `DXY`. The bar dated 2026-12-16 rose 0.40%, 0.45 point less than `DXY`. No source read gives these days' news.

The returns of these sessions come from `uv run python scripts/ticker_news.py USDCAD --no-pull --benchmark DXY --event 2026-10-18 --event 2026-10-28 --event 2026-11-08 --event 2026-11-24 --event 2026-12-09 --event 2026-12-10 --event 2026-12-16`. **Sentiment:** not applicable. `gdelt` has no series for `USDCAD`, because it matches only the names of companies.

### Ahead

- **The FOMC:** the next scheduled statements are on 2027-01-27 and 2027-03-17, the second with projections (`fomc.statement`).
- **The Bank of Canada:** `macro-calendar` knows a year's scheduled decisions from 1 January of that year, so our copy does not yet hold the 2027 dates.
- **The carry:** the OECD rates for December 2026 and January 2027 come out monthly. Each new value changes the carry that a held pair earns or pays.
- **The weekend bars:** if Yahoo keeps sending bars dated Friday and Saturday, more weekends will add bars that section 3 describes.
- **The report:** this report goes stale after 2026Q4, and a later research draw renews it.

## 8. Ideas

These are ideas to test, not edges. Each is in-sample to `data_through` and counts as a trial in its family when an explore draw builds it.

- **Long the dollar against the Canadian dollar in turbulent conditions.** Hold `USDCAD` long in the turbulent market conditions (3 and 4), fitted on the past only (`regime` or `calm`), and bills otherwise. The long position earns the carry now, so the carry does not work against the hedge as it does for most safe-haven trades. Source: the condition means of section 4 and the carry-volatility review ([review](../literature/carry-fx-volatility.md)). The section 4 means are in-sample and not reliably above zero. Refuted if, from `data_through` on, the pair's mean in the turbulent conditions is not above its mean in the calm ones. Also refuted if, as a sleeve beside `SPY`, it does not cut the book's drawdown more than bills do. `data_through: 2026-12-17`.
- **A weekly reversal on this pair alone.** The lag-5 autocorrelation of −0.043 (section 4) hints at a weekly reversal. `fx-majors-weekly-reversal` tried a reversal across seven pairs, with the verdict rejected. So this is one pair of that family, not a new family. Source: the profile of section 4. Take a rule that holds against the last five days' move. Refuted if, from `data_through` on, it does not beat holding the pair after spreads and carry. Also refuted if its mean is not above that of random entries. `data_through: 2026-12-17`.
- **The two central banks' decision days.** Hold `USDCAD` only on the bars that hold a Bank of Canada or an FOMC decision. Hold it long when the US rate less the Canadian rate rose since the last decision, and short when it fell. Source: the `macro-calendar` dataset and the carry channel ([review](../literature/carry.md)), and the same idea in [CADUSD](CADUSD.md), section 8. A test of either side is one trial of one family. Refuted if, from `data_through` on, the rule's mean on decision bars is not above its mean on random bars (permutation test). Also refuted if its Sharpe is not above bills' after spreads and carry. `data_through: 2026-12-17`.
- **Oil over days, not months.** Hold `USDCAD` against oil's move over the last one to five days, when the pair has not followed it yet. Source: Ferraro, Rogoff and Rossi (2015), through #2585, which would give the horizons at which oil forecasts the Canadian dollar. Wait for that review: `cad-oil-catch-up` found no catch-up at 21 days, and it is the family's first trial. Refuted if, from `data_through` on, the rule's Sharpe is not above bills' after spreads and carry. Also refuted if its mean is not above that of random entries. `data_through: 2026-12-17`.
