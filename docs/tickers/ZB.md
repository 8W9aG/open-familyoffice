---
ticker: ZB
written: 2026-12-13T07:30:00Z
quarter: 2026Q4
data_through: 2026-12-11
driver: ""
summary: >-
  The CBOT 30-year US Treasury bond future. Our copy has daily bars from 2000. Yahoo's
  series steps down by about half a percent at most rolls, and up by 10.5% on 2015-03-23,
  when the cheapest-to-deliver bond changed. The harness and this report back-adjust each
  roll. Yahoo keeps the series on the expiring contract through most of each delivery month.
  The bond moves against stocks, and it earns its keep in the project as the bond leg of
  slow risk-parity books, never as a bet on its own.
sources:
  - "registry/tickers/ZB.yaml: the venue, the multiplier of 1,000, the listed months H, M, U and Z, and Yahoo's roll (#464)"
  - "registry/datasets/yahoo-finance.yaml: the one registered price source, symbol ZB=F"
  - "registry/datasets/cftc-cot.yaml, registry/tickers/COT-ZB.yaml and COT-ZB-TFF.yaml: the weekly positions in the bond future and their release rule"
  - "registry/datasets/macro-calendar.yaml: the FOMC, CPI, Employment Situation and 30-year auction dates"
  - "open_familyoffice/costs/costs.py: the ibkr-us-futures commission of USD 0.85 a contract"
  - "open_familyoffice/costs/tax.py: the tax rules for a gain on a future"
  - "Issue #2910: the bar of 2015-03-23 against ZN=F and TLT"
  - "CME Group, The March-June 2015 Treasury Bond Futures Roll: Mind the Gap (2015-01-16), https://www.cmegroup.com/trading/interest-rates/files/mar-15-jun-15-roll-analysis.pdf: the prices and cheapest-to-deliver bonds of ZBH5 and ZBM5"
---

**Revised 2026-12-13 (#2910).** The first version called the bar of 2015-03-23 a bad bar. It is a real roll, and sections 1, 3, 4, 6, 7 and 8 now give the back-adjusted series that the harness reads since #2836. Section 3 also fixes where the rolls fall: Yahoo's volume moves to the next contract one session before its prices do.

## 1. What it is

`ZB` is the 30-year US Treasury bond future, listed on the Chicago Board of Trade, part of CME Group (`registry/tickers/ZB.yaml`). A buyer agrees to take a Treasury bond at the contract's expiry, so the price moves inversely with long-term US yields. This report ran without web access, so it gives only the contract terms that the registry records. No file in this repo states CME's tick size, deliverable bonds, conversion factors, first notice day, last trading day or trading hours. So this report gives none of them.

**Contract.** The price is quoted in points of par, in 32nds. The registry gives a multiplier of 1,000: one point of the quoted price is worth $1,000 a contract. CBOT lists four months: March (H), June (M), September (U) and December (Z). The registry's series is Yahoo's continuous front month, `ZB=F`. Yahoo moves it to the next contract after the last trading day, the 7th business day before the last business day of the contract month. The harness back-adjusts it by ratio on the first bar after that day (`registry/tickers/ZB.yaml`, #464, #2836). Section 3 checks the day against the data.

**Size, liquidity and costs.** At the last stored close of 108.40625, one contract is worth about $108,400. The median day of the last 252 bars traded about 447,900 contracts. `ibkr-us-futures` (`open_familyoffice/costs/costs.py`) charges $0.85 a contract, under 0.1 basis points of one contract's value. Its notes say that exchange and clearing fees may be extra. The registry gives `ZB` no quoted spread, so the harness estimates the spread from the bar's range. A position held through an expiry also pays for a roll, four times a year.

**A future's return is already over financing.** The buyer pays nothing up front and posts margin, which can earn the bill rate. So a change in the future's price is a return over financing, as `bond-etf-tsmom-12m`'s `wanted` entry for `ZN` and `ZB` says. The profile's Sharpe ratio over `DTB3` (section 4) subtracts the bill rate from that return again. It understates a holder who keeps the margin in bills.

**Tax (`open_familyoffice/costs/tax.py`).** These are the model's rules for a gain on a future:

- **US (2026):** Section 1256. The model taxes 60% of the gain at the long-term rate and 40% at the short-term rate, whatever the holding period.
- **UK (2026/27):** the capital gains rate, after the yearly exemption.
- **Australia (2026-27):** the net capital gain is income. A contract lives for months, so a trade rarely reaches the 12 months that the discount needs.
- **New Zealand (2026-27):** every gain and loss is income.
- **UAE (2026):** no personal tax on gains.

The harness does not cover tax on short positions, so a long-short result is before tax.

## 2. Who runs it

Not applicable: `ZB` is a future. The Chicago Board of Trade, part of CME Group, lists it (`registry/tickers/ZB.yaml`). The US Treasury issues the bonds that it delivers. `AUCTION-BOND-30Y` records the Treasury's 30-year auctions ([its report](AUCTION-BOND-30Y.md)).

## 3. The data

The one registered price source is `yahoo-finance`, symbol `ZB=F`: 6,593 daily bars from 2000-09-21 to 2026-12-11. No gap is longer than 7 days. The longest, of 5 days, is 2012-10-26 to 2012-10-31.

- **The roll of 2015-03-23 is real (#2910).** The raw series rises 10.39% that session, from 148.59 to 164.03, while `ZN` fell 0.29% and `TLT` fell 0.12%. The gap is between two contracts. CME Group's note *Mind the Gap* (2015-01-16) gives ZBH5 at 149-22 and ZBM5 at 167-08 on 2015-01-15, 17-18 points apart. The exchange took the 5-3/8% bond of February 2031 out of the June, September and December 2015 baskets. So the cheapest to deliver moved from the 6.25% of May 2030 to the 4.5% of February 2036. Those bonds had 15 and 21 years to maturity. No bonds mature in between, because the Treasury issued no 30-year bond from 2001 to 2006. Yahoo's close of 150.09 on 2015-01-15 is near the note's ZBH5, so the bars before the roll are the March contract. ZBH5's last trading day was 2015-03-20, so the harness's roll rule adjusts on exactly this bar. Back-adjusted, the session's move is −0.11%. The store keeps every bar, and no bar needs a change.
- **The volume moves a session before the prices.** In 93 of the 104 rolls, the volume rises tenfold on the bar before the price gap. The first version of this report took that bar as the switch, and so measured the wrong session.
- **The rolls step down.** On the harness's roll bars, the gap from the last close to the open has a median of −0.68%. Of the 104 gaps, 82 are negative. Without 2015, the mean is −0.53% with a standard deviation of 0.64%. The next contract usually trades below the expiring one. That fits the carry of a bond that yields more than the short rate. Without back-adjustment, these gaps take about 2.1% a year from the series. The one gap of +10.5% in 2015 puts some of it back, so the raw series rose only 0.37% a year. Like corn ([ZC](ZC.md)), the bond future has a roll gap of a steady sign. The harness removes it (#2836).

  | Roll in | n | Mean gap | Median gap | Rises | Days of the month |
  | --- | ---: | ---: | ---: | ---: | --- |
  | March (to June) | 26 | −0.11% | −0.88% | 6 | 20th to 23rd |
  | June (to September) | 26 | −0.70% | −0.78% | 4 | 20th to 22nd |
  | September (to December) | 26 | −0.51% | −0.51% | 5 | 20th to 22nd |
  | December (to March) | 26 | −0.39% | −0.41% | 6 | 20th to 22nd |

  March's mean holds the gap of 2015. Without it, the March mean is −0.54%.

- **Yahoo stays on the contract in delivery.** Near the end of the month before delivery, the volume falls from about a million contracts a day. Before the switch it is tens a day: 14 contracts on 2026-09-18, and 2 on 2020-03-19. The switch comes late in the delivery month, from the 15th to the 22nd in most years. So for about three weeks each quarter the series prices a contract that few hold. In the last three years, 109 of 743 bars had a volume under 5,000.
- **The high is a thin bar.** The series' high, 186.94 on 2020-03-09, has a volume of 962. The worst days of March 2020 have volumes of 169 to 2,469 (section 4). The switch bar of 2020-03-20 opens at 190 with a high of 200, against a close of 177.31.
- **The last bars are the December contract.** From 2026-11-30 the volume is a few thousand contracts a day or less, and 737 on both 2026-12-10 and 2026-12-11. So the last bar, 2026-12-11, is the December 2026 contract in its delivery month, and its volume probably repeats the day before's.
- **Volume:** 11 bars have no volume, six of them since 2025. The volume repeats the day before's exactly 25 times. Treat Yahoo's volumes as unchecked.
- **Splits, dividends and survivorship:** a future has no split or dividend. The contract is alive, so its own history has no survivorship bias.

**Positions.** `cftc-cot` holds the bond future's positions by type of trader: `COT-ZB` (the legacy report) and `COT-ZB-TFF` (dealers, asset managers and leveraged money, from June 2006). Each report is known only from its release, as `registry/datasets/cftc-cot.yaml` sets out. In the last release in our copy, at 2026-11-30, leveraged money was net short 90,455 contracts. That is near the middle of its history: its largest net short was 595,139 contracts, at 2024-09-20, and its largest net long 76,212, at 2007-11-30.

**What our copy cannot show, and better sources:**

- **Single contracts and a stated roll** (`norgate-futures`, Norgate Data, paid, high): they would remove the weeks in a thin contract. A rule could also choose its own roll day. `bond-futures-term-spread` and `time-series-momentum-futures-slow` already list such data under `wanted` for `ZB`.
- **The cheapest-to-deliver bond and its conversion factor** (CME, free, medium): the future follows the bond that is cheapest to deliver, not a fixed 30-year bond. Without it, the project cannot turn the future's price into a yield.
- **The 30-year yield** (FRED `DGS30`, free, medium): the registry has the 10-year yield (`DGS10`) and shorter, but not the 30-year. [The DGS10 report](DGS10.md) lists the same want.
- **A quoted spread** (a quote source, paid, medium): the harness now estimates the spread from the bar's range.
- **Hourly bars before 2024** (a futures data vendor, paid, medium): Yahoo keeps about 730 days of hourly bars. `treasury-futures-intraday-momentum` and `tlt-daytime-session` list this want.
- **`gdelt` mentions:** `scripts/ticker_news.py ZB` finds no mention of this ticker, so the project has no news count for the bond future.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py ZB` through 2026-12-11, on the series back-adjusted at each roll as the harness reads it (#2836, #2910). They describe the past and test nothing. They include the thin weeks of section 3.

- **Return and risk:** the series rose 2.12% a year, at a volatility of 10.29%. Its Sharpe ratio over bills was +0.07 ± 0.20. Section 1 explains why that subtracts the bill rate twice. The raw series, with its roll gaps, rose only 0.37% a year (section 3).
- **Largest loss:** 41.79%, from the high on 2020-03-09 to the low of 102.19 on 2026-10-05. It has not recovered: the last close of 108.41 is 38% below the high. The high is a thin bar (section 3), so the loss from the active contract is somewhat smaller.
- **Shape:** the skew is −0.07 and the kurtosis 4.89, against 3 for a normal distribution. The tail exponents are 3.51 ± 0.19 for losses and 3.41 ± 0.19 for gains. Both tails are heavier than a normal's, and about as heavy as each other.
- **Autocorrelation:** returns show none at lags 1, 5 and 21 (−0.016, −0.008 and −0.005, standard error 0.012). Absolute returns do (0.142, 0.143 and 0.120), so volatility clusters, and slowly.
- **Day of the week:** no day's mean is two standard errors from zero. Tuesday and Friday have the highest (+0.021% and +0.020%, each with a standard error of 0.018%). One Sunday bar of −0.761% is a fault of the timestamp.
- **Month of the year:** August has the highest mean (+0.070% ± 0.027%), 2.6 standard errors above zero. October has the lowest (−0.034% ± 0.026%), and November the next highest (+0.050% ± 0.029%). The table has 12 means that nobody chose in advance. Chance gives one of them at 2.6 standard errors in about one table in ten.
- **Market conditions:** the bond did best in the turbulent conditions. The mean was +0.081% ± 0.046% in condition 3 (4.3% of days) and +0.044% ± 0.030% in condition 4 (12.4% of days). It was +0.003% and +0.000% in the calm conditions 1 and 2. The daily standard deviation rose from 0.59% and 0.62% in the calm conditions to 0.85% in condition 4.
- **Benchmarks:** the correlation with `SPY` is −0.264, with a beta of −0.14 ± 0.01, so the bond tended to rise when stocks fell. With `AGG` it is 0.707, with a beta of 1.40 ± 0.18: the long bond moves like a bond fund with more duration. With `GLD` it is 0.167, and with `BTC-USD` 0.003.
- **Dependency graph:** the latest build has no usable edge for `ZB`.

**The largest moves and the years.** The back-adjusted series rose from its low on 2000-10-04 to its high on 2020-03-09, and it has fallen since. The calendar years with the largest rises are 2008 (+22.7%), 2011 (+21.9%) and 2014 (+16.8%). The largest falls are 2022 (−22.3%), 2009 (−12.1%) and 2024 (−9.7%). 2022 is the worst year and the start of the long loss. From 2021 to 2024 the series lost in each year.

Some of the largest days fall on scheduled news in `macro-calendar`:

- 2009-03-18 (+4.06%): an FOMC statement at 14:15 ET, and the CPI release that morning.
- 2013-06-20 (−1.04%): the session after the FOMC statement of 2013-06-19 at 14:00 ET. It is also a roll bar: the raw series fell 2.70%, of which 1.68% was the gap to the next contract.
- 2022-11-10 (+3.73%): a CPI release at 08:30 ET.
- 2023-03-10 (+2.66%): an Employment Situation release at 08:30 ET.

The largest falls are 2020-03-17 (−4.03%), 2020-03-18 (−3.27%) and 2020-03-10 (−3.21%), all on the thin March 2020 contract. The FOMC's unscheduled action of 2020-03-15 falls between them. The fall of 2008-09-19 (−2.91%) comes the session before the harness's roll bar of 2008-09-22. So it may hold part of a switch that Yahoo made a session early, which the roll rule does not adjust. This report read no source for the causes of other moves, so it names none.

**2026.** Back-adjusted, 2025 ended at 112.70. The year's high was 115.90 on 2026-02-27 and the low 102.19 on 2026-10-05. The last close is 108.41, down 3.8% on the year.

## 5. What drives it

This report ran without web access. So it gives as drivers only what the project's own files state.

1. **Long-term yields.** The future's price moves inversely with the yield of the bond that is cheapest to deliver. The yield is the expected path of short rates plus a term premium. [Bond risk premia](../literature/bond-risk-premia.md) (Cochrane and Piazzesi, 2005) finds one combination of forward rates that forecasts bonds' excess returns, and longer bonds load more on it. `bond-risk-premia` tests that factor on `TLT`.
2. **The slope of the curve.** `bond-futures-term-spread` holds `ZB` while the 10-year less 3-month spread is above its five-year mean, after Campbell and Shiller (1991). `treasury-curve-carry` holds `IEF` and `TLT` while the curve slopes up. Both rest on [Carry](../literature/carry.md) (Koijen, Moskowitz, Pedersen and Vrugt, 2018), whose bond carry is the yield over the short rate plus the roll-down.
3. **Flight to quality.** The negative beta to `SPY` and the higher means in the turbulent conditions of section 4 fit a bond that investors buy when stocks fall. `tlt-vix-flight-to-quality` tests it on `TLT`. Open issue #1508 (Connolly, Stivers and Sun, 2005) covers the link of stock uncertainty to the stock-bond relation.
4. **Leverage aversion.** [Leverage Aversion and Risk Parity](../literature/leverage-aversion-risk-parity.md) (Asness, Frazzini and Pedersen, 2012) argues that safe assets such as bonds earn more for their risk. The cause is that many investors won't borrow. Risk parity holds more of them. This is the role in which `ZB` passes the harness (section 6).
5. **Scheduled news.** The FOMC, CPI and Employment Situation dates of `macro-calendar` match some of the largest days (section 4). [The pre-FOMC drift](../literature/pre-fomc-drift.md) (Lucca and Moench, 2015) finds no pre-announcement drift in Treasuries. Open issue #1578 (Jones, Lamont and Lumsdaine, 1998) covers macro news and bond volatility.
6. **Supply.** The Treasury auctions a 30-year bond each month ([AUCTION-BOND-30Y](AUCTION-BOND-30Y.md)). Open issue #1810 (Fleming, Liu and Nguyen, 2026) covers price pressure around auctions, and #1767 (D'Amico and King, 2013) the Fed's purchases.

**Literature.** Other reviews that the project has and that bear on `ZB`:

- [Time series momentum](../literature/time-series-momentum.md) and [Advanced Futures Trading Strategies](../literature/advanced-futures-trading-strategies.md): the trend rules of the `time-series-momentum` family, which hold `ZB`.
- [Value and Momentum Everywhere](../literature/value-momentum-everywhere.md) (Asness, Moskowitz and Pedersen, 2013): the bond value of `treasury-value-5y`.
- [Market intraday momentum](../literature/market-intraday-momentum.md): the intraday rule of `treasury-futures-intraday-momentum`.

These open literature issues also bear on the long bond. This report read none of them. They are Ludvigson and Ng (2009), macro factors in bond risk premia (#1704). They are also Clare, Seaton, Smith and Thomas (2016), risk parity and trend following (#2033).

This report opened no literature issue, because it read no new source. It opened #2910 for the bar of 2015-03-23, which turned out to be a real roll (section 3).

## 6. What the project knows

Fifteen strategies hold `ZB`, and two candidate portfolios hold it through a member. Three more strategies name `ZB` only under `wanted` and hold `TLT` or bond funds. The numbers are from the records in `backtests/`, as #2933 reran them on 2026-12-13 with each future back-adjusted at its rolls (#2836). The first version of this report gave the runs before that, on the raw series.

**Strategies that hold `ZB`.**

| Strategy | Rule | Net return a year | Net Sharpe | Largest loss | DSR | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `futures-risk-parity-commodities-vol-target` | Each week, ES, NQ, ZN, ZB, GC and HG by inverse volatility, at a 10% volatility target | +8.8% | +0.70 | −31% | 0.998 | paper trade |
| `futures-risk-parity-commodities` | The same six, by inverse volatility, at a gross of 1 | +6.4% | +0.69 | −21% | 0.998 | candidate |
| `futures-risk-parity-slow-weights` | ES, NQ, ZN and ZB, by 252-day inverse volatility | +5.3% | +0.57 | −22% | 0.988 | candidate |
| `futures-risk-parity-trend-filter` | The same four, each only while its 252-day return is positive | +5.0% | +0.53 | −14% | 0.981 | candidate |
| `futures-risk-parity-vol-target` | The same four, at 2x gross and a 10% volatility target | +6.9% | +0.54 | −28% | 0.970 | candidate |
| `futures-risk-parity-unlevered` | The same four, at a gross of 1 | +4.9% | +0.50 | −22% | 0.956 | candidate |
| `futures-risk-parity-broad-commodities` | ES, NQ, ZN, ZB and 15 commodities, by inverse volatility | +6.8% | +0.45 | −43% | 0.906 | rejected |
| `time-series-momentum-futures-slots` | Eight CME futures, each long while its 252-day return is positive, in 1/8 slots | +6.0% | +0.66 | −16% | 0.848 | rejected |
| `time-series-momentum-futures-vote` | Eight CME futures, by a vote of three lookbacks | +4.9% | +0.52 | −14% | 0.639 | rejected |
| `time-series-momentum-futures-long` | Eight CME futures, each long while its 252-day return is positive | +5.2% | +0.50 | −15% | 0.605 | rejected |
| `time-series-momentum-futures-slow` | Seven CME futures, the same | +5.2% | +0.46 | −20% | 0.532 | rejected |
| `bond-futures-term-spread` | Each quarter, ZB while the 10-year less 3-month spread is above its five-year mean | +3.2% | +0.21 | −25% | 0.863 | rejected |
| `futures-dual-ma-trend` | Five futures, each long while its 50-day average is above its 200-day | +2.4% | +0.12 | −17% | 0.727 | rejected |
| `treasury-value-5y` | Each quarter, ZN and ZB while the 10-year yield is above its value five years before | +1.6% | −0.04 | −17% | 0.420 | rejected |
| `treasury-futures-intraday-momentum` | ZN and ZB from 14:00 to the 15:00 settlement, on the sign of the day's return to 13:00 | −6.4% | −6.30 | −16% | 0.000 | rejected |

**Portfolios.** `futures-weekly-three-families-minvar` (net Sharpe +0.61, DSR 0.999) holds `ZB` through `futures-risk-parity-commodities-vol-target`. `futures-monthly-trend-sides-equal` (net Sharpe +0.48, DSR 0.998) holds it through `time-series-momentum-futures-slots`. Both are **candidates**.

**Units that name `ZB` only under `wanted`.** `bond-etf-tsmom-12m` (DSR 0.792), `fomc-tokyo-london-tlt` (DSR 0.558) and `tlt-daytime-session` (DSR 0.048) hold `TLT` or bond funds and want `ZB`'s settlements or hourly bars. All three are **rejected**.

Three lessons matter for `ZB`:

- **The bond passes as ballast, not as a bet.** The six books that pass hold `ZB` for its low correlation with stocks, at a weight set by its risk. Each rule that times the bond alone failed: on the curve's slope, on value, on trend and intraday.
- **The back-adjustment turned the four-contract books.** On the raw series, the risk-parity books of ES, NQ, ZN and ZB alone all missed, with DSRs from 0.741 to 0.816. Back-adjusted, all four pass, with DSRs from 0.956 to 0.988. The raw series charged each holder of a future a roll gap that no one paid, of about 2.1% a year for `ZB` (section 3).
- **The roll of 2015-03-23 is no longer a return.** The raw series gave each rule that held `ZB` that session a gain of 10%. Since #2836 the harness back-adjusts it away (#2910).

**Earlier draws.** No earlier draw named `ZB` as its unit. `draw-1213061715`, this one, is the first research draw for `ZB`.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-11, `ZB` rose 5.60%, from 102.66 to 108.41, over 52 sessions. Its low of the quarter was 102.19 on 2026-10-05, which is also the low of the series since 2020. Its high was 108.66 on 2026-11-05. From 2026-11-30 the series is on the thin December contract (section 3), so the quarter's last nine bars are not the active contract.

The scheduled news of the quarter, from `macro-calendar`, and the sessions that took it, from `scripts/ticker_news.py ZB --benchmark AGG`. Each release came out during the bond future's session, so the same day's session took it.

| Session | News (time ET) | ZB | Less `AGG` |
| --- | --- | ---: | ---: |
| 2026-10-02 | Employment Situation (08:30) | −0.30% | −0.12% |
| 2026-10-08 | 30-year bond auction, a reopening of $22 billion (13:00) | +0.83% | +0.49% |
| 2026-10-14 | CPI (08:30) | +0.42% | +0.31% |
| 2026-10-28 | FOMC statement (14:00) | −0.67% | −0.46% |
| 2026-11-06 | Employment Situation (08:30) | −0.17% | −0.10% |
| 2026-11-10 | CPI (08:30) | −1.21% | −0.48% |
| 2026-11-12 | 30-year bond auction, a new issue of $25 billion (13:00) | −1.05% | −0.40% |
| 2026-12-04 | Employment Situation (08:30) | +0.53% | +0.16% |
| 2026-12-09 | FOMC statement with projections (14:00) | +0.79% | +0.42% |
| 2026-12-10 | CPI (08:30), and a 30-year reopening of $22 billion (13:00) | +0.06% | −0.13% |

The quarter's largest sessions were 2026-10-22 (+2.10%, +1.24% less `AGG`) and 2026-12-01 (−1.42%, −0.41% less `AGG`). Neither falls on a scheduled date in `macro-calendar`. This report ran without web access and read no news of those sessions, so it names no cause for them. `macro-calendar` gives an auction's close time as 13:00 ET where its source gives none.

Sentiment: not applicable. `gdelt` has no series for `ZB`.

### Ahead

Known events from 2026-12-12 to the end of 2027Q1 (2027-03-31):

- **Contract switch:** our series is on the December 2026 contract. In the last 26 years, Yahoo's prices moved to the March contract between the 20th and the 22nd of December. Its volume moved a session earlier (section 3). Expect the price switch around 2026-12-22. Over 26 years the gap to the March contract had a mean of −0.39% and a median of −0.41%. The harness back-adjusts it.
- **The next switch,** from March to June, around 2027-03-22. Without 2015, its gap had a mean of −0.54% over 25 years. Our series will be on the thin March contract for most of March.
- **FOMC statements:** 2027-01-27 and 2027-03-17, the second with projections. `macro-calendar` counts them as known from 2027-01-01.
- **Data releases and auctions:** CPI, the Employment Situation and the 30-year auction come each month. `macro-calendar` stores only days that have passed, so this report gives no dates for them.
- **Commitments of Traders:** `cftc-cot` releases the bond future's positions each week, on the Friday after the Tuesday of the report, or later in a holiday week (`registry/datasets/cftc-cot.yaml`).

This report found no notice of a change to the contract or of a delisting.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial and splits at `data_through`.

- **Leave before delivery.** Build a `ZB` series that moves to the next contract at the end of the month before delivery, from single contracts. Rerun `futures-risk-parity-commodities` and `time-series-momentum-futures-slots` on it. This is a fix to the data, not a strategy. The bar of 2015-03-23 needs no fix (#2910). Source: section 3 and #464. Refuted if neither rerun's net Sharpe ratio changes by more than 0.02. `data_through: 2026-12-11`.
- **Hold the bond in turbulent conditions.** Hold `ZB` while `conditions.py`'s filtered market condition, known at the prior close, is 3 or 4, and bills otherwise. The condition model is fitted on the past only. It names `tlt-vix-flight-to-quality` as its family, with the future in place of the fund. Source: section 4's market conditions, and #1508, which needs its review first. Refuted if the net Sharpe ratio is not above `ZB` bought and held, or if the rule fails the deflated Sharpe ratio. `data_through: 2026-12-11`.
- **Leveraged money's position in the long bond.** Each week after the release, compare leveraged money's net position in `COT-ZB-TFF`, as a share of open interest, with its mean over the past 52 reports. Hold `ZB` long when the share is below the mean, against the crowd, and bills otherwise. `ief-treasury-hedging-pressure` read the 10-year note's speculators and held `IEF` with them, and was rejected (DSR 0.775). This tests the other sign on the other contract, so it names `ief-treasury-hedging-pressure` as its family. Source: section 3, and Basu and Miffre (2013, #2193), which needs its review first. Refuted if, after costs, `ZB`'s mean weekly return in the weeks held is not above its mean in the other weeks. `data_through: 2026-12-11`.
- **The bond's risk share in a futures book.** Rerun `futures-risk-parity-commodities` with `ZB` dropped and `ZN` kept, and with `ZN` dropped and `ZB` kept, with no other change. This asks whether the 30-year bond adds to the book's edge over the 10-year note. Source: section 6 and [Leverage Aversion and Risk Parity](../literature/leverage-aversion-risk-parity.md). Each rerun is a trial in the `futures-risk-parity-vol-target` family. Refuted, for `ZB`, if the book without `ZB` has a net Sharpe ratio at least as high as the book with it. `data_through: 2026-12-11`.
