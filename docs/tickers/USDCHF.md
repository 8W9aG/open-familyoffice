---
ticker: USDCHF
written: 2026-12-23T12:00:00Z
quarter: 2026Q4
data_through: 2026-12-22
driver: ""
summary: >-
  The price of one US dollar in Swiss francs, from the interbank market as Yahoo Finance quotes
  it, with daily bars from 2003. Over 23 years the dollar lost more than a third of its value in
  francs, and the interest it earned over the franc made up most of that loss. One bar, the end
  of the Swiss National Bank's floor on 2015-01-15, dominates the tail numbers. Carry, trend,
  value, haven and hourly rules that hold the pair were rejected. Two gold rules that hold the
  franc as a small part of a basket are candidates.
sources:
  - "Registry dataset yahoo-finance, series USDCHF=X (6,049 daily bars, 2003-09-17 to 2026-12-22)"
  - "Registry dataset yahoo-finance, series CHFUSD=X, EURUSD=X, JPYUSD=X and DX-Y.NYB (the comparisons of sections 3 and 4)"
  - "Registry dataset dukascopy, series USDCHF (hourly bars, 2003-05-04 to 2026-12-18)"
  - "Registry dataset fred, series IR3TIB01USM156N and IR3TIB01CHM156N (OECD three-month interbank rates, November 2026 values seen on 2026-12-16)"
  - "Registry dataset macro-calendar, series ecb.decision and fomc.statement"
  - "Registry dataset gdelt (no USDCHF series; registry/datasets/gdelt.yaml)"
  - registry/tickers/USDCHF.yaml
  - registry/tickers/CHFUSD.yaml
  - registry/datasets/dukascopy.yaml
  - registry/README.md
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/storage/false_bars.py
  - open_familyoffice/evaluation/conditions.py
  - "registry/strategies/chf-us-rate-easing.md and registry/strategies/haven-fx-weekly-continuation.md, for the Swiss National Bank's floor of 2011 and its end on 2015-01-15"
  - "backtests/*.json and backtests/portfolios/*.json for the units in section 6"
  - "scripts/ticker_profile.py USDCHF, run on 2026-12-23"
  - "scripts/ticker_news.py USDCHF --benchmark DXY, run on 2026-12-23 for the sessions in section 7"
  - "GLD.md, section 7, for the FOMC decision of 2026-12-09 (from Kitco, 2026-12-09)"
  - docs/literature/carry.md
  - docs/literature/carry-fx-volatility.md
  - docs/literature/currency-momentum.md
  - docs/literature/value-momentum-everywhere.md
  - docs/literature/fx-liquidity.md
  - docs/literature/time-series-momentum.md
---

## 1. What it is

`USDCHF` is the price of one US dollar in Swiss francs (`registry/tickers/USDCHF.yaml`). It is a spot currency pair, not a fund or a future, so it has no issuer, no fee and no index rules. A long position is long the US dollar against the franc. `CHFUSD` is the same pair the other way up, and has its own ticker. Some of the project's units on this pair trade that side (section 6).

**Venue.** The registry gives the venue as "the interbank market, as Yahoo Finance quotes it", with the symbol `USDCHF=X`. The market has no exchange of its own, and the registry marks the ticker `regulated: false`. Each daily close is the price at the next day's 00:00 UTC (#933, #2314). So a daily bar does not end at a New York or a Zurich close.

**Costs.** The registry gives a quoted spread of 2 basis points from 2024-01-01, checked on 2026-12-02, from the tastyfx product page that `registry/tickers/USDCHF.yaml` names. Every fill of a currency pair goes to the `ibkr-fx` venue in `open_familyoffice/costs/costs.py`: 0.20 basis point of the trade's value, with a minimum of USD 2.00. So on a trade of USD 100,000 the commission is USD 2.00, and the spread is USD 20. An hourly fill pays the spread of the `dukascopy` bar when that is wider than the registry's (#3296). In 2026 the median spread of those bars was about 1 basis point at most hours. It was about 4 in the hour from 20:00 UTC and 7.5 in the hour from 21:00.

**Carry.** A held pair earns its base currency's short rate less its quote currency's, each day, and a short position pays it (`registry/README.md`, #1081). For `USDCHF` the base rate is the OECD's US three-month interbank rate (`IR3TIB01USM156N`) and the quote rate is the Swiss one (`IR3TIB01CHM156N`). Their latest values in our copy are for November 2026: 4.19% for the United States and −0.045% for Switzerland. So a long position now earns about 4.2 points a year, and a short position pays it. In our copy the US rate was above the Swiss rate in every month from October 2003 to November 2026. The profile numbers in section 4 are the price alone, without this carry.

**Tax (`open_familyoffice/costs/tax.py`).** The tax model has no rule of its own for currency gains. It taxes a gain on a pair as it taxes a gain on a share, by the holding period:

- **US (2026):** short-term gains at the income rate, long-term gains at the gains rate.
- **UK (2026/27):** net gains over the GBP 3,000 exemption, at the gains rate.
- **Australia (2026-27):** the 50% discount after 12 months.
- **New Zealand (2026-27):** every gain and loss is income.
- **UAE (2026):** no personal tax on gains.

This report checked no tax law on currency gains, so it can't say where the model differs from the law.

## 2. Who runs it

Not applicable. An exchange rate has no manager, issuer or index provider. Trade in the interbank market sets the price. Two central banks matter most to it. The Federal Reserve's FOMC sets the US policy rate, and `macro-calendar` records its statements (`fomc.statement`). The Swiss National Bank has also acted on the franc itself, with a floor against the euro from 2011 to 2015 (section 4). `macro-calendar` does not hold its decisions, and #1625 asks for them.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` (`USDCHF=X`) | Daily bars from 2003-09-17 | No high or low from 2010-08-04, and one false close left out of each read |
| `dukascopy` (`USDCHF`) | Hourly bars from 2003-05-04, with the spread of each hour | One bank's own quotes, not the whole market's |
| `fred` (`IR3TIB01USM156N`, `IR3TIB01CHM156N`) | The two monthly short rates that set the carry | Monthly averages, public about two weeks after the month ends |
| `gdelt` | No series for `USDCHF` | `gdelt` matches the names of companies only |

- **History:** 6,049 daily bars from 2003-09-17 to 2026-12-22, with no gap over 7 days. The longest gap is 5 days, from 2025-04-16 to 2025-04-21.
- **The weekday of a bar changes in 2010.** To mid-2010 the store has bars dated Monday to Friday. From August 2010 it has bars dated Sunday to Thursday. So in section 4 the "Fri" row is almost all bars before August 2010, and the "Sun" row is the bars after. The two rows are not a weekday effect.
- **A Friday bar in December 2026.** The store has a bar dated Friday 2026-12-11, the only one since August 2010. It splits that weekend's move across two bars. #3529 covers this fault on Yahoo's currency pairs.
- **A false close.** Yahoo has a close of 1.1694 on 2009-02-06, and FRED had 1.1566 on the next business day. `open_familyoffice/storage/false_bars.py` leaves the bar out of each read. `CHFUSD` keeps its own bar of that date, because the file has no entry for that side.
- **The two sides are one series.** On the 6,049 days that both have, `USDCHF` is one over `CHFUSD` to within rounding, except on the newest bar. So a test of one side against the other finds only the pair itself.
- **No range from 2010-08-04.** The daily bars have a close but no true high or low (#933). So a rule or a spread estimate that needs the range has none.
- **Prices:** a currency has no splits or dividends, so the close is the adjusted close. A holder's return also has the carry of section 1, which the harness adds from the rates.
- **Survivorship:** the pair exists for the whole sample.

**What our copy cannot show, and better sources:**

- **The Swiss National Bank's decisions** (Swiss National Bank, free, high): the times of its policy decisions, and of its moves outside the calendar. #1625 asks for them.
- **Traders' positions in Swiss franc futures** (CFTC Commitments of Traders, free, medium): the registry has such series for the euro, but none for the franc.
- **Swiss consumer prices** (OECD, free, medium): a value rule needs the real exchange rate. `fx-g10-value-sort` asks for the same data for seven currencies under `wanted`.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py USDCHF` through 2026-12-22, and the yearly returns and largest days from the same store. They describe the past and test nothing.

- **Return and risk:** the price fell 1.99% a year, at a volatility of 10.24%. The Sharpe ratio over bills was −0.32 ± 0.21. From 2003-09-17 to 2026-12-22 the price went from 1.381 to 0.865 francs. The rate gap averaged about 1.8 points a year over the same span. So a holder who earned the carry lost only a little before costs.
- **Largest loss:** 47.84%, from 1.386 on 2003-09-18 to the low of the whole sample, 0.723 on 2011-08-09. The price has not recovered.
- **Shape:** the skew is −2.27 and the kurtosis 82.93, against 3 for a normal distribution. One bar makes most of this. Without the bar of 2015-01-15 the skew is +0.51 and the kurtosis 17.4. The tail exponents are 3.30 ± 0.19 for losses and 3.33 ± 0.19 for gains, so the two tails are about as heavy.
- **Autocorrelation:** at lags 1, 5 and 21 the daily return shows −0.009, +0.004 and −0.013, against a standard error of 0.013. None differs from zero. Absolute returns show 0.109, 0.106 and 0.092, so volatility clusters.
- **Calendar:** the day-of-week rows mix two eras (section 3). December has the lowest monthly mean (−0.056% ± 0.026%) and September the highest (+0.030% ± 0.031%). These are the extremes of 12 means, so they are not evidence of a pattern.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y` (`open_familyoffice/evaluation/conditions.py`). The daily mean was −0.001% ± 0.013% in condition 1 (44.0% of days) and −0.003% ± 0.009% in condition 2 (46.9%). It was −0.211% ± 0.085% in condition 3, which has only 95 days, and −0.009% ± 0.049% in condition 4 (451 days). So the franc did not reliably gain on the dollar on the most turbulent days.
- **Benchmarks:** the correlation with `GLD` is −0.363, with a beta of −0.20 ± 0.01. With `AGG` it is −0.219 (beta −0.43). With `SPY` it is only −0.022, and with `BTC-USD` −0.034. So over the whole sample the pair was not a bet on US stocks. On matching bar dates, its correlation with `EURUSD` is −0.71 and with `JPYUSD` −0.36. So most of its moves are the dollar's moves against Europe.
- **Dependency graph:** the latest build has no usable edge into `USDCHF`.

> **One bar sets the risk.** On 2015-01-15 the price fell 16.1% in one daily bar, when the Swiss National Bank ended its floor for the euro against the franc. The volatility of the bars from 2011-09-07 to 2015-01-13, before the end of the floor, was 8.9% a year. A risk number from those years gave no sign of the fall.

**Regimes and the largest moves.** The yearly returns run from the last close of each year to the next:

- **2003 to 2011, the long fall:** the dollar rose 15.4% in 2005, and fell in each other year from 2004 to 2010. Six of its ten worst days are from September 2008 to August 2011. The low came on 2011-08-09, after a fall of 4.13% that day.
- **September 2011 to January 2015, the floor:** on 2011-09-06 the dollar rose 9.68%, its best day, when the Swiss National Bank set the floor. The pair rose 11.4% in 2014.
- **2015-01-15, the end of the floor:** in the `dukascopy` bars, the hour from 09:00 UTC opened at 1.021. It traded as low as 0.727 and closed at 0.875. The spread at that close was about 62 basis points, against about 1 the hour before. A stop order in that hour could fill far from its price.
- **2015 to 2022, a range:** the yearly moves were from −7.1% (2020) to +1.7% (2021). The price stayed below 1.031, its high on 2015-11-29.
- **2023 to 2026, a wider range:** −8.9% in 2023, +7.4% in 2024 and −12.3% in 2025. The bar dated 2025-04-10 fell 4.06%, the fourth-worst day. No source read gives its cause. The price reached 0.763 on 2026-01-27, its lowest since 2011. 2026 is +9.2% to 2026-12-22.

## 5. What drives it

- **The gap between the two short rates.** Koijen, Moskowitz, Pedersen and Vrugt find that carry predicts returns in currencies among other markets ([review](../literature/carry.md)). Menkhoff, Sarno, Schmeling and Schrimpf find that high-rate currencies lose when global FX volatility rises, and low-rate currencies then gain ([review](../literature/carry-fx-volatility.md)). The franc has been the low-rate side for the whole sample. The dollar's price fall took back most of what the rate gap paid (section 4).
- **The search for a haven.** Ranaldo and Söderlind (2010) study the franc and the yen as safe havens. #1082 asks for a review. The near-zero correlation with `SPY` in section 4 suggests a limit. The dollar can also gain in a crisis, so this pair sets one haven against another.
- **Liquidity.** Mancini, Ranaldo and Wrampelmeyer find that the franc and the yen have negative liquidity betas, "thus offering insurance" when FX liquidity falls ([review](../literature/fx-liquidity.md)). Their sample is 2007 to 2009, one crisis.
- **The Swiss National Bank.** The two largest daily moves of the sample are the start and the end of its floor. Neither shows first in a US rate, as `chf-us-rate-easing` notes.
- **Momentum and value across currencies.** Past currency winners beat losers before costs, but on developed currencies the return after spreads is small ([review](../literature/currency-momentum.md)). Value and momentum across eight markets, currencies among them, correlate negatively ([review](../literature/value-momentum-everywhere.md)). A twelve-month trend works across futures, currency futures among them ([review](../literature/time-series-momentum.md)).
- **The hour of the day.** Breedon and Ranaldo (2013) find that a currency weakens in its own trading hours. #1176 asks for a review, and `chf-jpy-us-afternoon` tested it on two years of bars.

This report opens no new literature issue. The open issues #1082 and #1176 cover the two papers that have no review yet.

## 6. What the project knows

These are the strategies whose specs trade or read `USDCHF` or `CHFUSD`, with the verdicts in `backtests/`. All are rejected except the two gold units.

**The franc alone, or with the yen:**

- **US rates:** `chf-us-rate-easing` held `CHFUSD` unless the US short rate had risen. Its Sharpe was +0.06 against the pair's +0.04. Verdict: rejected.
- **Havens:** `haven-fx-stock-downtrend` earned 2.2% a year against bills' 2.3%. `haven-fx-weekly-continuation` lost 4.6% a year, and `haven-fx-cpi-payroll-drift` lost 3.9% a year. `fx-havens-fed-holdings-growth` had a Sharpe of −0.08. Verdict for each: rejected.
- **Hours:** `chf-jpy-us-afternoon` had a Sharpe of −3.15, and `haven-fx-after-es-shock-hourly` −2.21, from 2024 to 2026. Verdict for each: rejected.

**The franc in a basket of currencies:**

- **Carry:** `g10-fx-carry`, `g10-fx-carry-high-vix`, `fx-carry-calm-dollar`, `fx-carry-to-volatility`, `fx-carry-change`, `fx-carry-dollar-vol-rising`, `fx-dollar-carry-seven` and `fomc-week-carry-dollar-short` were rejected. `fx-dollar-carry` reads only the Swiss rate, and was rejected too.
- **Trend and momentum:** `fx-majors-tsmom`, `fx-majors-tsmom-band`, `fx-majors-tsmom-confirmed`, `fx-majors-tsmom-carry-agree`, `g10-fx-momentum-3m` and `fx-g10-momentum-1m-sort` were rejected. So were `time-series-momentum-fx-long-short`, `time-series-momentum-long-capped-fx-both` and `time-series-momentum-long-capped-fx-excess`.
- **Value:** `fx-g10-value-band`, `fx-g10-value-carry-agree`, `fx-g10-value-momentum` and `fx-g10-value-sort` were rejected. The last came closest, with 2.9% a year against bills' 1.5%.
- **Reversal, skew, liquidity and the yield curve:** `fx-majors-weekly-reversal`, `fx-negative-skew-side`, `fx-negative-skew-sort`, `fx-illiquid-minus-liquid` and `fx-dollar-yield-slope` were rejected. The write-ups of both skew units note that the bar of 2015-01-15 sets the pair's skew for a year.
- **Hours:** `fx-intraday-momentum-us-close`, `fx-weekend-gap-reversal`, `usd-european-fix-reversal` and `fx-hourly-shock-reversal` were rejected. Their records start in 2024.

**Gold, with the franc as a small part:** `gold-dollar-trend-dollar-basket` and `gold-dollar-trend-falling-currencies` hold `GLD`. They go short a basket of currencies, `CHFUSD` among them, when gold falls and the dollar rises. Each had a Sharpe of +0.55 against `GLD`'s +0.53. Verdict for each: candidate. Most of that return is gold's, so it says little about the franc.

**Portfolios:** `fx-carry-value-momentum`, `fx-daily-risk-regime-invvol` and `fx-monthly-five-rules-invvol` hold some of the units above. Verdict for each: rejected.

**Earlier draws.** This is the first research draw on `USDCHF`. Research draws also wrote the reports on [CADUSD](CADUSD.md), [USDCAD](USDCAD.md), [EURUSD](EURUSD.md) and [DEXUSEU](DEXUSEU.md). The strategy draws on the fx market built the units above. The pattern across them: carry, trend and value rules on the dollar pairs mostly earned about what bills earned, or less, after spreads. The hourly rules had about two years of bars, and costs took more than any edge.

## 7. This quarter

### The quarter's news

From 2026-10-01 to 2026-12-22 `USDCHF` rose 3.5%, from 0.8357 on the bar dated 2026-09-30 to 0.8645. It first fell to 0.8154 on 2026-11-05, the quarter's low. Then it rose to 0.8726 on 2026-12-16, the quarter's high. The news in our data is about rates:

- **2026-10-28, the FOMC:** the statement came at 14:00 ET, during the session (`fomc.statement`). The bar dated 2026-10-28 took it, and fell 0.10%, about the same as `DXY`. Our data give the time of the decision, not its outcome.
- **2026-10-29, the ECB:** the decision came at 13:15 UTC, during the session (`ecb.decision`). The bar dated 2026-10-29 fell 0.52%, 0.38 point more than `DXY`.
- **2026-12-09, the FOMC:** the FOMC raised its rate by 25 basis points, to 4.00% to 4.25%, by a unanimous vote ([GLD](GLD.md), from Kitco, 2026-12-09). The statement came at 14:00 ET, during the session. The bar dated 2026-12-09 fell 0.28%, 0.19 point more than `DXY`. The bar dated 2026-12-10 rose 1.36%, the largest move of the quarter and 0.39 point more than `DXY`. No source read gives the cause of that day's move.
- **2026-12-17, the ECB:** the decision came at 13:15 UTC, during the session. The bar dated 2026-12-17 fell 0.67%, 0.14 point more than `DXY`, after a rise of 0.53% the day before.
- **The rate gap:** the US three-month rate rose from 3.82% for August to 4.19% for November. The Swiss rate stayed just below zero, at −0.045% for November. So the carry with a long position grew from about 3.9 to about 4.2 points a year.
- **Other large days:** the bar dated 2026-10-01 fell 0.61%, and the bar dated 2026-11-02 fell 0.77%. The bar dated 2026-11-11 rose 0.90%, and the bar dated 2026-11-24 fell 0.68%. No source read gives these days' news.

Our data hold no Swiss National Bank decision for the quarter (section 3), so this list can miss one. The returns come from `uv run python scripts/ticker_news.py USDCHF --benchmark DXY --event 2026-10-01 --event 2026-10-28 --event 2026-10-29 --event 2026-11-02 --event 2026-11-11 --event 2026-11-24 --event 2026-12-09 --event 2026-12-10 --event 2026-12-16 --event 2026-12-17`. The daily bars of `USDCHF` and `DXY` do not end at the same hour, so a gap on one day can be a matter of timing. **Sentiment:** not applicable. `gdelt` has no series for `USDCHF`, because it matches only the names of companies.

### Ahead

- **The FOMC:** the next scheduled statements are on 2027-01-27 and 2027-03-17 (`fomc.statement`).
- **The ECB:** `macro-calendar` knows a year's scheduled decisions from 1 January of that year, so our copy does not yet hold the 2027 dates.
- **The Swiss National Bank:** our copy holds none of its dates, past or future (#1625).
- **The carry:** the OECD rates for December 2026 to February 2027 come out monthly, from January to March. Each new value changes the carry that a held pair earns or pays.
- **The report:** this report goes stale after 2026Q4, and a later research draw renews it.

## 8. Ideas

These are ideas to test, not edges. Each is in-sample to `data_through` and counts as a trial in its family when an explore draw builds it.

- **The franc against the euro as the haven.** Section 4 shows that most of this pair's moves are the dollar's moves against Europe. Going short `EURUSD` and short `USDCHF` in equal shares removes the dollar and leaves the franc against the euro. Hold that in turbulent market conditions, fitted on the past only, and bills otherwise. Source: Ranaldo and Söderlind (2010), through #1082. Wait for that review. Refuted if, from `data_through` on, its mean in turbulent conditions is not above its mean in calm ones after spreads and carry. `data_through: 2026-12-22`.
- **The US afternoon on the long hourly history.** `chf-jpy-us-afternoon` had two years of bars and no crisis. Run the same rule, with no change to its hours, on the `dukascopy` bars from 2003. It is a new trial in that unit's family. Source: Breedon and Ranaldo (2013), through #1176. Refuted if its mean hourly return before costs is not above that of random hours. Also refuted if its Sharpe is not above bills' after each bar's own spread. `data_through: 2026-12-22`.
- **The Swiss National Bank's decision days.** Hold `USDCHF` only on the bars that take one of its decisions, in the direction of the last change in the rate gap. It needs the dataset of #1625 first. Source: the carry channel ([review](../literature/carry.md)). Refuted if, from `data_through` on, the rule's mean on decision bars is not above its mean on random bars (permutation test). `data_through: 2026-12-22`.
- **The dollar's carry only when the gap is wide.** The gap is now about 4.2 points, against an average of about 1.8 (section 4). Hold `USDCHF` long while the gap is above its own five-year mean, and bills otherwise. The basket carry units of section 6 were rejected, so expect little. Source: section 1 and the carry review ([review](../literature/carry.md)). Refuted if, from `data_through` on, its Sharpe is not above that of the pair held all the time, with carry, or not above bills'. `data_through: 2026-12-22`.
