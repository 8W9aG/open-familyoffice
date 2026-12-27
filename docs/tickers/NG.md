---
ticker: NG
written: 2026-12-24T03:02:20Z
quarter: 2026Q4
data_through: 2026-12-22
driver: ""
summary: >-
  The NYMEX future on Henry Hub natural gas, the main US gas price. The raw front-month price
  is about a quarter lower than in 2000, but a holder who rolled it each month lost almost
  everything, because the next contract usually cost more. A few sharp jumps, most of them in
  winter, shape its history. No rule built to trade gas alone has passed here, and each hourly
  test had only about two years of bars.
sources:
  - "registry/tickers/NG.yaml: the venue, the multiplier of 10,000, the listed months, and the harness's roll rule (#464, #2836)"
  - "registry/datasets/yahoo-finance.yaml: the one registered source, symbol NG=F"
  - "Registry dataset macro-calendar, series ngs.storage: the EIA's weekly storage reports to 2026-12-10"
  - "open_familyoffice/costs/costs.py: the ibkr-us-futures commission of USD 0.85 a contract"
  - "open_familyoffice/costs/tax.py: the tax rules for a gain on a future"
  - "registry/strategies/natgas-weekend-gap-follow.md: the weekend hours of CME Globex"
  - "registry/strategies/energy-futures-intraday-momentum.md: the time of the daily settlement"
  - "registry/strategies/natgas-follows-micro-gold.md: the tick, and the size of the estimated spread"
  - "registry/strategies/natgas-storage-deficit-hourly.md: the theory of storage, and the faults of the hourly bars"
  - "docs/literature/noaa.md: weather, forecasts and gas prices"
  - "docs/literature/oil-natural-gas-weak-tie.md and docs/literature/global-natural-gas-integration.md: gas against oil, and US gas against foreign gas"
---

## 1. What it is

`NG` is the Henry Hub natural gas future, listed on NYMEX, part of CME Group (`registry/tickers/NG.yaml`). This report ran without web access, so it gives only the contract terms that this repo records. It gives no delivery terms, margin or price limit, because no file here states them with a source.

**Contract.** The registry gives a multiplier of 10,000: a price of $3.00 makes one contract worth $30,000. There is a contract for every month. A contract stops trading 3 business days before the first day of its month. So the January 2027 contract stops on 2026-12-29. The registry's series is Yahoo's continuous front month, `NG=F`. The harness back-adjusts it by ratio on the first bar after the last trading day (#2836).

**Hours.** CME Globex is shut from Friday 17:00 to Sunday 18:00 New York time (the write-up of `natgas-weekend-gap-follow`). The daily settlement is at 14:30 New York time (`energy-futures-intraday-momentum`).

**Size, liquidity and costs.** At the last stored close of $3.579, one contract is worth about $35,800. The median day of the last 252 bars traded about 154,000 contracts of the front month. `ibkr-us-futures` (`open_familyoffice/costs/costs.py`) charges $0.85 a contract, about 0.24 basis points of one contract's value. Its notes say that exchange and clearing fees may be extra.

The registry gives `NG` no quoted spread, so the harness estimates one from the bars' ranges. The write-up of `natgas-follows-micro-gold` puts that estimate at about 1% to 2% of the price in most years. One tick of $0.001 is about 0.03% of a price near $3. So the harness very likely charges `NG` far too much (#1659). A position held all year also rolls twelve times, and each roll pays two fills.

**Tax (`open_familyoffice/costs/tax.py`).** These are the model's rules for a gain on a future:

- **US (2026):** Section 1256. The model taxes 60% of the gain at the long-term rate and 40% at the short-term rate, whatever the holding period.
- **UK (2026/27):** the capital gains rate, after the yearly exemption.
- **Australia (2026-27):** the net capital gain is income. A contract is at the front for about a month, so a trade rarely reaches the 12 months that the discount needs.
- **New Zealand (2026-27):** every gain and loss is income.
- **UAE (2026):** no personal tax on gains.

The harness does not cover tax on short positions, so a long-short result is before tax.

## 2. Who runs it

Not applicable: `NG` is a future. NYMEX, part of CME Group, lists it (`registry/tickers/NG.yaml`).

## 3. The data

The one registered source is `yahoo-finance`, symbol `NG=F`: 6,609 daily bars from 2000-08-30 to 2026-12-22. No gap is longer than 7 days.

- **The roll is most of the story.** Yahoo puts one front-month contract after another, with no adjustment. The gap from the last close to the first open of the next contract is not a return. The harness takes it out at 315 rolls. The daily return on those bars has a standard deviation of 7.27% before the adjustment and 3.40% after it. The other bars have 3.57%. The gaps have a seasonal shape:

  | Roll after the last trading day in | n | Mean gap | Median gap | Rises |
  | --- | ---: | ---: | ---: | ---: |
  | January (to the March contract) | 26 | −5.80% | −1.34% | 7 |
  | February (to April) | 26 | +0.47% | +0.85% | 17 |
  | March (to May) | 26 | +1.83% | +1.11% | 20 |
  | April (to June) | 26 | +3.06% | +1.69% | 24 |
  | May (to July) | 26 | +2.51% | +1.10% | 21 |
  | June (to August) | 26 | +1.50% | +1.12% | 20 |
  | July (to September) | 26 | +0.63% | +0.15% | 14 |
  | August (to October) | 26 | +2.18% | +1.44% | 19 |
  | September (to November) | 27 | +7.71% | +4.14% | 26 |
  | October (to December) | 27 | +7.60% | +7.12% | 23 |
  | November (to January) | 27 | +3.06% | +2.80% | 21 |
  | December (to February) | 26 | −0.84% | +0.16% | 13 |

- **The raw price hides the loss.** The raw price went from $4.80 to $3.58, a fall of 26%. The adjusted series fell by 99.7%. The rolls make the whole difference, 5.58 in log terms. So never read a return on `NG` from the raw series.
- **A few rolls are probably on the wrong day (#4029).** The harness counts the series' own bars to find the last trading day. When a weekday near the end of a month has no bar, the count can miss the day on which Yahoo changed contract. The clearest case is 2012-10-31. Yahoo has no bar for 2012-10-29 and 2012-10-30, and the harness rolls on 2012-10-26. The first bar after the hole opens 8.7% higher, and that jump stays in the returns. Two Thanksgiving weeks look similar: 2009-11-25 (+15.09%, with an opening gap of 6.5%) and 2003-11-26 (an opening gap of 4.2%). Those two may be real moves. Only single contracts can tell. *Changed after this report:* from protocol 18, the harness moves the rolls of 2012-10-31 and 2009-11-25 to those sessions (#4029). It moves four more: 2006-08-28, 2019-01-28, 2020-12-28 and 2024-11-25. The jump of 2003-11-26 is under its limit of 5%. The figures of this report are from before that.
- **The adjusted series holds each contract to its last day.** So it books the front contract's jumps in its last days as gains, and it takes out the fall to the next contract. On 2022-01-27, the last day of the February contract, the price rose 46.48%, and the next contract opened 30.7% lower. In January 2026 the front month rose 140% in the seven sessions to 2026-01-28, its last day, and the next contract opened 49.8% lower. A trader who rolled a week earlier did not earn those jumps.
- **Volume near a roll:** since 2010, the median bar of the last trading day shows 2.4 times the volume of the day before. The volume of a dying contract should fall. So Yahoo probably gives the next contract's volume a day before it gives that contract's prices.
- **Thin bars:** 15 bars have no volume, and one bar has a high equal to its low.
- **The newest bar.** The volumes of 2026-12-21 and 2026-12-22 are equal, so the last one is probably not final (#3290).
- **Hourly bars** reach back only about 730 days (#1360). The write-up of `natgas-storage-deficit-hourly` found closes that alternate by about 9% from one hour to the next, from 2025-09-23 to 2025-09-26. They look like a mix of two contracts.
- **Splits, dividends and survivorship:** a future has no split or dividend. The contract is alive, so its own history has no survivorship bias.

**What our copy cannot show, and better sources:**

- **Single contracts and the curve** (`norgate-futures`, Norgate Data, paid, high): they would settle each roll day, and show the spread between winter and summer contracts. A test could then roll before the last days of a contract.
- **Quotes and long hourly bars** (`databento-cme`, Databento, paid, high): hourly bars of each contract from 2010, and a quoted spread in place of the range estimate. Three gas strategies already list it under `wanted`.
- **Weather forecasts as issued** (Open-Meteo's archive of the GFS, free, high): #3267 asks for it, and #3398 needs it.
- **Positions of traders in gas** (CFTC Commitments of Traders, free, medium): `cftc-cot` does not cover `NG`. `commodity-hedging-pressure` lists natural gas under `wanted`.
- **European and Asian gas prices** (TTF and JKM futures, medium): [the review of Chiappini and others](../literature/global-natural-gas-integration.md) says that our store has neither.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py NG` through 2026-12-22. They describe the past and test nothing. The profile reads the back-adjusted series of section 3.

- **Return and risk:** the series lost 20.01% a year, at a volatility of 56.51%. Its Sharpe ratio over bills was −0.15 ± 0.19, which is not different from zero. The two facts agree: at this volatility, compounding alone costs about 16% a year.
- **Largest loss:** 99.93%, from 2001-01-09 to 2025-10-16. It has not recovered.
- **Shape:** the skew is +0.80 and the kurtosis 12.43, against 3 for a normal distribution. The tail exponents are 3.48 ± 0.19 for losses and 2.91 ± 0.16 for gains. So the largest jumps are upward, which is a risk for a short position.
- **Autocorrelation:** returns have −0.030, −0.043 and −0.002 at lags 1, 5 and 21, against a standard error of 0.012. The first two are small but more than two standard errors below zero. That error assumes calm, equal days, and `NG` does not have them. Absolute returns have 0.132, 0.201 and 0.135, so volatility clusters.
- **Day of the week:** Thursday has the lowest mean (−0.279% ± 0.103%), 2.7 standard errors below zero. No other day is near two. Thursday is the usual day of the EIA's storage report. But the table has five means that nobody chose in advance, and from 2010 on the Thursday mean is weaker (−0.22% ± 0.13%).
- **Month of the year:** no month is two standard errors from zero. January has the highest mean (+0.119% ± 0.222%) and December the lowest (−0.189% ± 0.175%).
- **Market conditions** (four conditions fitted on `VIXCLS` and `T10Y2Y`): the mean was +0.048% ± 0.062% in condition 1 and below zero in the other three. None is two standard errors from zero.
- **Benchmarks:** the correlation with SPY is 0.051, with a beta of 0.15 ± 0.04. With GLD it is 0.045, with AGG 0.012 and with BTC-USD −0.001. Gas moves almost on its own.
- **Dependency graph:** the latest build has no usable edge for `NG`. The build as of 2020-01-01 suggested one, from `MGC` at a lag of two days. `natgas-follows-micro-gold` traces it to a break in the scale of Yahoo's `MGC` prices.

**The season of risk.** From November to March the volatility was 65% a year, against 50% from April to October. Fourteen of the 20 largest daily moves came in November, January and February. The calmest full year was 2013, at 31%, and the wildest 2022, at 97%.

**The largest moves.** These are adjusted returns of single days. No file in this repo gives a dated cause for them, so this report names none. The note gives only what the bars show.

| Date | Return | Note |
| --- | ---: | --- |
| 2022-01-27 | +46.48% | The last trading day of the February contract |
| 2003-02-24 | +38.23% | Two sessions before the last trading day |
| 2026-01-26 | +28.91% | Two sessions before the last trading day |
| 2026-01-20 | +25.91% | The first session after a long weekend |
| 2026-01-21 | +24.78% | |
| 2018-11-14 | +17.95% | The next day fell 16.52% |
| 2026-02-02 | −25.65% | A Monday, with an opening gap of −14.8% |
| 2022-06-30 | −16.53% | |
| 2018-11-15 | −16.52% | |
| 2022-06-14 | −16.49% | |

**The years.** The adjusted series fell in 17 of the 26 calendar years from 2001 to 2026. Its worst years were 2001 (−82.5%), 2006 (−70.3%) and 2023 (−63.3%). Its best were 2002 (+75.1%) and 2021 (+63.8%). The raw price can mislead for a whole year: in 2024 it rose 44.5%, while the adjusted series fell 36.5%.

**2026.** The adjusted series is up 46.5% this year, all of it from January's jump. It fell 15.8% to 2026-01-16, rose 140% to 2026-01-28, and has fallen 27.6% since then. The raw price is down 2.9%. Its high was $7.46 on 2026-01-28 and its low $2.52 on 2026-04-24.

## 5. What drives it

This report ran without web access. So it gives as drivers only what the project's own files state.

1. **Weather, and its forecast.** Temperature drives the demand for gas. [The review of NOAA's data](../literature/noaa.md) summarises a working paper from its abstract. Forecast temperatures move the daily returns of Henry Hub futures, and observed ones don't. Mu (2007, #2926) finds that weather shocks move both the mean and the volatility of gas futures. The higher risk in winter in section 4 fits this.
2. **Storage.** The theory of storage says that a long position earns more when stocks are low. [The Fundamentals of Commodity Futures Returns](../literature/commodity-futures-fundamentals.md) (Gorton, Hayashi and Rouwenhorst, 2013) reports that result for 31 commodities. The EIA reports US gas storage each week, usually on Thursday at 10:30 New York time. [NGS-STORAGE.md](NGS-STORAGE.md) describes that series.
3. **The storage report as news.** Halova, Kurov and Kucher (2014, #1377) study the surprise in these reports. Our copy has no consensus forecast, so it cannot measure a surprise. On the 884 report days since 2010, the mean absolute return of `NG` was 2.62% ± 0.09%, against 2.48% ± 0.04% on other days. So on daily bars, a report day looks almost like any other.
4. **The shape of the curve.** Section 3 shows it. The next contract costs most over the old one in September and October, before winter. It costs less at the end of January. The curve prices the season, so a holder does not earn it. [Carry](../literature/carry.md) warns that commodity carry "may be tainted by strong seasonal effects".
5. **Oil, only loosely.** [The Weak Tie Between Natural Gas and Oil Prices](../literature/oil-natural-gas-weak-tie.md) (Ramberg and Parsons, 2012) finds a long-run link that shifts over time. The link explains little of the short-run moves.
6. **Exports, only partly.** [Chiappini, Jégourel and Raymond (2019)](../literature/global-natural-gas-integration.md) find that US gas had the weakest link to European and Asian prices. Their sample ends before 2022. [LNG.md](LNG.md) describes Cheniere, whose buyers pay a charge tied to Henry Hub.

**Literature.** Other reviews that the project has and that bear on `NG`:

- [Facts and Fantasies about Commodity Futures](../literature/commodity-futures-facts.md) (Gorton and Rouwenhorst, 2006): a long-run premium in a broad index. `NG` alone lost money.
- [The Goldman roll](../literature/goldman-roll.md) (Mou, 2011): trades ahead of the index funds' roll.
- [Time series momentum](../literature/time-series-momentum.md) (Moskowitz, Ooi and Pedersen, 2012): a 12-month trend rule, scaled by volatility.

These open literature issues bear on gas. This report read none of them:

- Mu (2007), weather, storage and gas prices. (#2926)
- Halova, Kurov and Kucher (2014), inventory reports and energy prices. (#1377)
- Kang, Rouwenhorst and Tang (2020), two premiums in commodity futures. (#1107)
- Basu and Miffre (2013), hedging pressure. (#2193)
- Da, Tang, Tao and Yang (2023), serial dependence in index commodities. (#2394)

This report opened no new literature issue, because it read no new source.

## 6. What the project knows

The numbers are from the records in `backtests/` of 2026-12-16 to 2026-12-24, net of costs.

**Rules on gas alone, or on the three energy futures.** All are rejected.

| Strategy | Rule | Net return a year | Net Sharpe | Largest loss | DSR |
| --- | --- | ---: | ---: | ---: | ---: |
| `natgas-weekend-gap-follow` | For 24 hours, follow a weekend gap of more than 1.5%, else bills | −2.0% | −0.14 | −39% | 0.032 |
| `natgas-storage-deficit-hourly` | Long while storage is below its five-year mean for the week, else short | −51.6% | −0.78 | −85% | 0.113 |
| `natgas-follows-micro-gold` | Each day, long or short by the sign of the two-day return of `MGC` | −92.4% | −4.05 | −100% | 0.000 |
| `energy-futures-midweek-hourly` | `CL`, `HO` and `NG` long from Tuesday's close to Friday's close, else bills | −9.0% | −0.30 | −45% | 0.321 |
| `energy-futures-intraday-momentum` | `CL`, `HO` and `NG` from 14:00 to 15:00, by the sign of their move since the last settlement | −48.9% | −7.86 | −81% | 0.000 |

**Broad books that hold `NG` as one of 14 to 21 futures.** All are rejected.

| Strategy | Net return a year | Net Sharpe | Largest loss | DSR |
| --- | ---: | ---: | ---: | ---: |
| `futures-risk-parity-broad-commodities` | +6.5% | +0.44 | −43% | 0.890 |
| `commodity-futures-calm-half` | +6.6% | +0.39 | −55% | 0.637 |
| `commodity-momentum-long-fifteen` | +5.5% | +0.35 | −57% | 0.049 |
| `commodity-futures-equal-weight-index` | +3.2% | +0.13 | −62% | 0.764 |
| `futures-broad-trend-slow-daily` | +2.6% | +0.10 | −38% | 0.694 |
| `commodity-futures-skewness-quarterly` | +1.4% | +0.03 | −42% | 0.374 |
| `commodity-futures-value-momentum` | −2.3% | −0.32 | −66% | 0.071 |
| `commodity-momentum-sixteen` | −7.2% | −0.60 | −89% | 0.000 |
| `commodity-futures-same-season-quarter-hold` | −6.4% | −0.63 | −84% | 0.000 |
| `commodity-futures-same-season-own-mean` | −7.5% | −0.72 | −86% | 0.000 |
| `commodity-futures-same-season-net-of-mean` | −7.6% | −0.72 | −88% | 0.000 |
| `commodity-futures-same-season-broad` | −9.7% | −0.89 | −93% | 0.000 |
| `commodity-futures-same-season-inverse-vol` | −5.7% | −1.03 | −76% | 0.000 |
| `commodity-futures-weekly-contrarian` | −56.2% | −4.75 | −100% | 0.000 |
| `indexed-commodities-daily-reversal` | −94.9% | −11.38 | −100% | 0.000 |

**Rules that read `NG=F` to trade `LNG`:**

| Strategy | Rule | Net return a year | Net Sharpe | Largest loss | DSR | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `lng-ng-commodity-divergence` | `LNG` while its 126-day return is positive and beats that of `NG=F`, else bills | +9.8% | +0.48 | −46% | 0.992 | candidate |
| `lng-oil-gas-spread-regime` | `LNG` while its 126-day return is positive and crude's beats that of `NG=F`, else bills | +3.9% | +0.20 | −54% | 0.845 | rejected |

**Portfolios that hold `NG` through a member:**

| Portfolio | Member | Net return a year | Net Sharpe | Largest loss | DSR | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `futures-monthly-commodity-trend-relegation-pool` | `commodity-futures-equal-weight-index` | +3.9% | +0.38 | −15% | 0.979 | paper trade |
| `futures-monthly-four-sources-invvol` | `commodity-futures-same-season-broad` | +3.9% | +0.25 | −25% | 0.910 | rejected |

Three lessons matter for `NG`:

- **The storage rule has not had a fair test.** Its sample held about 100 reports and 10 changes of side. The write-up blames roll jumps for most of the loss, on bars that were not back-adjusted. The record above is a later run, and it still lost.
- **Fast rules die of costs, and here the costs are probably wrong.** The weekend rule had a small gain before costs, and costs took 90% of its Sharpe ratio. A true spread near one tick would change these numbers. But the write-ups of `natgas-weekend-gap-follow` and `natgas-follows-micro-gold` both expect a rejection even then.
- **A gas signal has helped only a stock.** `lng-ng-commodity-divergence` is the one unit with a pass that reads gas. It also needs `LNG` itself to be rising, so this does not show that gas alone carries the signal.

**Earlier draws.** Twelve explore draws in futures suggested `NG` among their tickers. Three of them led to a rule on gas alone: `draw-1211053440` to `natgas-storage-deficit-hourly`, `draw-1216013447` to `natgas-follows-micro-gold`, and `draw-1216082149` to `natgas-weekend-gap-follow`. `draw-1224025753`, this one, is the first research draw for `NG`.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-22 the raw front month rose from $3.026 to $3.579, a rise of 18.3%. The back-adjusted series fell 2.3%. The two rolls of the quarter, on 2026-10-29 and 2026-11-27, make the difference. The raw price had its low close of $2.602 on 2026-10-26 and its high of $3.974 on 2026-12-10.

The largest sessions, and the EIA report where one came out that day. Returns are from `scripts/ticker_news.py NG`:

| Session | NG | Less `SPY` | What the project's data show |
| --- | ---: | ---: | --- |
| 2026-10-21 | −5.84% | −6.36% | No dated event |
| 2026-10-23 | −5.58% | −5.06% | No dated event |
| 2026-10-28 | +4.45% | +4.11% | The last trading day of the November contract |
| 2026-11-09 | +7.34% | +4.97% | No dated event |
| 2026-11-18 | +5.11% | +5.42% | No dated event |
| 2026-11-23 | −6.65% | −11.36% | No dated event |
| 2026-12-10 | +8.94% | +11.87% | Storage of 3,811 Bcf, down 23 Bcf, at 10:30 New York time during the session |
| 2026-12-17 | −7.44% | −10.74% | A Thursday, the usual report day. Our copy does not have this report yet |

The script does not adjust for rolls (#4030), so the table leaves out the quarter's two roll sessions. For 2026-10-29 it prints +4.79%, and the back-adjusted return is −2.64%. For 2026-11-27 it prints +6.79%, and the back-adjusted return is −5.01%.

- **Storage.** The EIA's reports showed stocks rising from 3,415 Bcf on 2026-10-01 to 3,882 Bcf on 2026-11-19, the year's high. They then fell to 3,811 Bcf on 2026-12-10. That was 216 Bcf above the mean of the same week in the five years before. The surplus was near zero in late October.
- **The price rose with the surplus.** The largest rise of the quarter came on the day of its largest surplus. So the level of storage does not explain that day. This report read no weather data and no news of gas, so it names no cause.
- **Sentiment:** not applicable. `gdelt` has no series for `NG`.

### Ahead

Known events from 2026-12-23 to the end of 2027Q1 (2027-03-31):

- **Four contract expiries:** the rule in section 1 gives 2026-12-29 (January contract), 2027-01-27 (February), 2027-02-24 (March) and 2027-03-29 (April). These dates are worked out from the rule, not read from CME's calendar. Our series rolls on the next session.
- **The roll from February to March:** the roll of 2027-01-28 is the one that fell most in the past. It opened 30.7% lower in 2022 and 49.8% lower in 2026, but its median gap is only −1.34% (section 3).
- **The EIA's storage report:** usually each Thursday at 10:30 New York time. The reports of the two holiday weeks at the year's end usually move. [NGS-STORAGE.md](NGS-STORAGE.md) explains how. In each year since 2010, storage reached its low in March or early April.

This report found no notice of a change to the contract or of a delisting in the project's data.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial and splits at `data_through`.

- **Storage on daily bars.** Each week after the report, hold `NG` long while storage is below its mean for the same week of the five years before, and bills otherwise. Use the back-adjusted daily bars. The storage series starts in 2010, so the five-year mean starts in 2015. That gives more than 600 reports in place of about 100. Source: [Gorton, Hayashi and Rouwenhorst (2013)](../literature/commodity-futures-fundamentals.md). It is a trial in the family of `natgas-storage-deficit-hourly`. Refuted if `NG`'s mean weekly return in deficit weeks is not above its mean in surplus weeks, after costs. `data_through: 2026-12-22`.
- **Revisions of the weather forecast.** Hold `NG` by the sign of the change in the forecast of heating and cooling degree days for the next weeks. Issue #3398 already fixes this hypothesis, and it waits for the dataset of #3267. Source: [the review of NOAA's data](../literature/noaa.md). Refuted if the change does not predict `NG`'s return over the next week, after costs. `data_through: 2026-12-22`.
- **Smaller positions in winter.** Size a position in `NG` by the inverse of its volatility over the past month, in each broad book that now gives it an equal share. Source: section 4, and the rule of [Time series momentum](../literature/time-series-momentum.md). This is an idea about risk, not return. Refuted if the book's volatility and largest loss are not lower at the same mean exposure. `data_through: 2026-12-22`.
- **Roll before the last week.** Roll `NG` five sessions before the last trading day, and compare the result with the series of section 3. This is a check of the data, not a strategy. It needs `norgate-futures` or `databento-cme`. Source: the jumps of January 2022 and January 2026 in section 3. Refuted, as a cause that matters, if no unit's Sharpe ratio changes by more than its standard error. `data_through: 2026-12-22`.
- **Winter against spring.** Hold the March contract short and the April contract long in January, after a jump in the front month. The thesis is that scarcity fades with the season. Source: the negative gap at the end of January in section 3, whose median is only −1.34%. A few years make its mean, so the prior is weak, and one more jump could cost the short leg a great deal. It needs single contracts. Refuted if the spread's net return is not above zero without January 2022 and January 2026. `data_through: 2026-12-22`.
