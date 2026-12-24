---
ticker: CC
written: 2026-12-18T04:55:00Z
quarter: 2026Q4
data_through: 2026-12-17
driver: ""
summary: >-
  The cocoa future on ICE Futures U.S. Our copy has daily bars from 2000, back-adjusted at
  each roll. The series is calm for two decades, then rises almost fivefold in 2024 and loses
  three quarters of its value by February 2026. In 2024 the next contract was much cheaper
  than the front one, so a holder who rolled earned more than the front month's price shows.
  No strategy that trades cocoa has passed the harness.
sources:
  - "registry/tickers/CC.yaml: the venue, the multiplier of 10, the listed months H, K, N, U and Z, Yahoo's roll and the last trading day 11 business days before the last business day of the month (#464, #2836)"
  - "registry/datasets/yahoo-finance.yaml: the one registered source, symbol CC=F"
  - "open_familyoffice/storage/futures_rolls.py: the ratio back-adjustment at each roll bar"
  - "open_familyoffice/costs/costs.py: the ibkr-us-futures commission of USD 0.85 a contract"
  - "open_familyoffice/costs/tax.py: the tax rules for a gain on a future"
  - "registry/strategies/softs-hogs-intraday-momentum.md: the ICE cocoa session of about 04:45 to 13:30 New York time, and a tick of 1 to 2 bp"
  - "registry/strategies/perennial-softs-five-year-value.md: a cocoa tree takes three to five years to bear"
  - "registry/graphs/suggested-edges.json: the edges into CC=F in the build as of 2020-01-01"
---

## 1. What it is

`CC` is the cocoa future, listed on ICE Futures U.S. (`registry/tickers/CC.yaml`). This report ran without web access, so it gives only the contract terms that the repo records. It gives no tick size from ICE, no delivery terms and no grade of the beans.

**Contract.** The registry gives a multiplier of 10: one point of the quoted price, in dollars a tonne, is worth $10 a contract. ICE lists five months: March (H), May (K), July (N), September (U) and December (Z). The last trading day is 11 business days before the last business day of the contract month. The registry's series is Yahoo's continuous front month, `CC=F`. Yahoo moves it to the next contract after that last trading day (`registry/tickers/CC.yaml`).

**Hours.** ICE trades cocoa from about 04:45 to 13:30 New York time, so the market is shut for about 15 hours each weekday (`softs-hogs-intraday-momentum`'s write-up).

**Size, liquidity and costs.** At the last stored close of 5,420, one contract is worth about $54,200. The median day of the last 252 bars traded about 13,800 contracts, but Yahoo's volume for cocoa is poor (section 3). `ibkr-us-futures` (`open_familyoffice/costs/costs.py`) charges $0.85 a contract, about 0.2 basis points of one contract's value. Its notes say that exchange and clearing fees may be extra. The registry gives `CC` no quoted spread, so the harness estimates the spread from the bar's range. One tick is about 1 to 2 basis points of the price (`softs-hogs-intraday-momentum`'s write-up). A position held through an expiry also pays for a roll, five times a year.

**Tax (`open_familyoffice/costs/tax.py`).** These are the model's rules for a gain on a future:

- **US (2026):** Section 1256. The model taxes 60% of the gain at the long-term rate and 40% at the short-term rate, whatever the holding period.
- **UK (2026/27):** the capital gains rate, after the yearly exemption.
- **Australia (2026-27):** the net capital gain is income. A contract lives for months, so a trade rarely reaches the 12 months that the discount needs.
- **New Zealand (2026-27):** every gain and loss is income.
- **UAE (2026):** no personal tax on gains.

The harness does not cover tax on short positions, so a long-short result is before tax.

## 2. Who runs it

Not applicable: `CC` is a future. ICE Futures U.S. lists it (`registry/tickers/CC.yaml`).

## 3. The data

The one registered source is `yahoo-finance`, symbol `CC=F`: 6,762 daily bars from 2000-01-03 to 2026-12-17. No gap is longer than 7 days. The longest is the market's closure from 2001-09-11 to 2001-09-17.

- **The roll.** Yahoo puts one front-month contract after another. The harness finds each roll bar from the last-trading-day rule in `registry/tickers/CC.yaml`, and back-adjusts the series by ratio on that bar (#464, #2836, `open_familyoffice/storage/futures_rolls.py`). The numbers in section 4 use this adjusted series. The series has 134 roll bars, five a year.
- **The roll gap is large in cocoa.** On a roll bar, the median gap from the last close to the open is 1.45%. On other bars it is 0.47%, about three times smaller. Without the adjustment, the standard deviation of a roll bar's return is 4.05%, with a mean of −0.27%. With it, it is 1.91%, against 2.16% on other bars.
- **2024 shows why the adjustment matters.** The next contract was far below the front one. The unadjusted roll bars of 2024-05-16 and 2024-09-16 fell 18.45% and 22.94%. Adjusted, they were −6.37% and +1.00%. So the front month's price rose 178% in 2024, but the adjusted series, which is what a holder who rolled earned, rose 384%.
- **The adjustment also removes a real move.** The ratio is the open over the last close. So on a roll bar, it removes the night's real move as well as the gap between the contracts. On 16 roll bars the two returns differ by more than 4 points.
- **The latest roll is not adjusted yet.** The rule can't fix a month's last trading day until the month ends. So the December 2026 contract's roll, which falls in the middle of December, is still in the returns as a raw jump. The bars of 2026-12-16 and 2026-12-17 opened 0.9% and 1.8% above the close before. One of them is probably the roll.
- **Volume is unreliable.** 548 bars have no volume, and 1,900 more have fewer than 500 contracts. Bars with no volume are most common from 2018 to 2021 (30 to 56 a year) and again in 2025 and 2026 (50 and 41). The volume repeats the day before's exactly 205 times, the last time on 2026-12-16. The bar of 2026-12-17 shows no volume, so treat its close of 5,420 as an early quote, not as a settlement.
- **Revisions.** The store kept more than one copy of nine bars from 2026-12-04 to 2026-12-16, with different closes. The profile reads the newest copy. A rule that read the first copy on the day saw a different close.
- **Splits, dividends and survivorship:** a future has no split or dividend. The contract is alive, so its own history has no survivorship bias.

**What our copy cannot show, and better sources:**

- **Single contracts and the curve** (`norgate-futures`, Norgate Data, paid, high): they would give each contract's own price and the spread at each roll. Then the roll gap and the night's move would come apart, and the carry of section 5 could be measured.
- **Positions of traders in cocoa** (CFTC Commitments of Traders, free, medium): `cftc-cot` does not cover cocoa. `commodity-hedging-pressure` lists cocoa among the reports it wants.
- **Long hourly bars and quotes** (`databento-ice-us`, Databento, paid, medium): Yahoo keeps about 730 days of hourly bars. `softs-closed-hours-premium` wants them.
- **`gdelt` mentions:** `registry/datasets/gdelt.yaml` gives no alias for `CC`, so the project has no news count for cocoa.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py CC` through 2026-12-17, on the back-adjusted series. They describe the past and test nothing.

- **Return and risk:** the series rose 9.02% a year, at a volatility of 34.14%. Its Sharpe ratio over bills was 0.37 ± 0.19. Most of the return came in 2023 and 2024 (below).
- **Largest loss:** 75.72%, from the high of 2024-12-18 to 2026-02-27. It has not recovered.
- **Shape:** the skew is +0.01 and the kurtosis 6.87, against 3 for a normal distribution. The tail exponents are 2.92 ± 0.16 for losses and 2.86 ± 0.16 for gains, so both tails are heavy and about equal.
- **Autocorrelation:** returns show none at lags 1, 5 and 21 (+0.007, −0.001 and −0.023, standard error 0.012). Absolute returns do (0.146, 0.126 and 0.122), and they decay slowly. Volatility clusters, and a calm or a wild spell lasts for months.
- **Day of the week:** Tuesday has the highest mean (+0.133% ± 0.057%), and Monday the lowest (−0.044% ± 0.068%). Tuesday's mean is 2.3 standard errors above zero, but the table has five means that nobody chose in advance.
- **Month of the year:** no month is two standard errors from zero. October has the lowest mean (−0.114% ± 0.078%), and April the highest (+0.153% ± 0.096%).
- **Market conditions** (four conditions fitted on VIXCLS and T10Y2Y): the mean was +0.020% ± 0.034% in condition 1 and +0.105% ± 0.045% in condition 2. In condition 3 it was +0.251% ± 0.147%. Condition 3 holds 4.5% of the days. The daily standard deviation was 1.810% in condition 1 and 2.399% to 2.559% in conditions 2 and 3.
- **Benchmarks:** the correlation with SPY is 0.100, with a beta of 0.18 ± 0.03. With GLD it is 0.103, with AGG −0.012 and with BTC-USD 0.010. Cocoa moves almost on its own.
- **Dependency graph:** the latest build has no usable edge for `CC`. The build as of 2020-01-01 had two daily edges into it (`registry/graphs/suggested-edges.json`). `MGC` led it by four days with a negative sign. `DBA` led it by one day with a positive sign. `graph-multileg-fixed` and its family traded the `MGC` edge after 2020 and lost (section 6).

**The years.** From 2000 to 2022 the series moved like other commodities. It rose 64% in 2001, 56% in 2002 and 44% in 2008. It fell 36% in 2011 and 33% in 2016. Then it rose 77% in 2023 and 384% in 2024. The front month's close went from 2,564 on 2023-02-10 to 12,565 on 2024-12-18, the high of the history. It fell 43% in 2025, and it is down 19% in 2026 to `data_through`. The fall was fastest in early 2026: from 6,077 on 2026-01-05 to 2,798 on 2026-02-27, 54% in eight weeks. Since then it moved between about 4,700 and 5,900. This report read no source for the causes of these moves, so it names none.

**The largest days.** All but two of the 16 largest daily moves are from 2024 to 2026. The worst were 2024-05-13 (−17.47%), 2025-06-20 (−12.61%), 2026-01-09 (−12.05%) and 2025-02-21 (−11.33%). The best were 2024-12-30 (+13.66%), 2026-07-06 (+13.19%), 2026-05-11 (+12.62%) and 2020-11-16 (+12.18%). None of these is a roll bar.

## 5. What drives it

This report ran without web access. So it gives as drivers only what the project's own files state, and it names the open questions without answering them.

1. **A slow supply answer.** A cocoa tree takes three to five years to bear (`perennial-softs-five-year-value`'s thesis). A high price brings planting that adds supply years later, and a low price brings less. `perennial-softs-five-year-value` and `perennial-softs-value-turning` tested this cycle and did not pass (section 6).
2. **The futures curve.** Section 3 shows that the next contract was far below the front one in 2024. It also shows that the roll gap is three times the gap on other days. A holder who rolls earns that shape. That is the carry of [Carry](../literature/carry.md). Our copy can't measure it month by month without single contracts.
3. **The broad commodity premium.** [Facts and Fantasies about Commodity Futures](../literature/commodity-futures-facts.md) (Gorton and Rouwenhorst, 2006) finds a long-run premium in a broad basket of contracts. `commodity-futures-equal-weight-index` tested it with cocoa as one of 15.
4. **Trend and volatility.** Cocoa's absolute returns stay high for months (section 4). That is the ground of the trend rules in [Time series momentum](../literature/time-series-momentum.md) and [Advanced Futures Trading Strategies](../literature/advanced-futures-trading-strategies.md). It is also the ground of the volatility scaling in [Volatility-managed portfolios](../literature/volatility-managed-portfolios.md) and [its reply](../literature/volatility-managed-portfolios-reply.md).
5. **The trading day.** ICE's long daily closure (section 1) is the ground of two hourly rules on cocoa. Their sources are [Market intraday momentum](../literature/market-intraday-momentum.md) and [the overnight and intraday tug of war](../literature/overnight-intraday-tug-of-war.md).

**Literature.** [Value and Momentum Everywhere](../literature/value-momentum-everywhere.md) (Asness, Moskowitz and Pedersen, 2013) is the source of `commodity-futures-value-momentum`. [The Goldman roll](../literature/goldman-roll.md) (Mou, 2011) studies trades ahead of the index funds' roll.

These open literature issues bear on cocoa. This report read none of them:

- Basu and Miffre (2013), hedging pressure. (#2193)
- Kang, Rouwenhorst and Tang (2020), two premiums in commodity futures. (#1107)
- Gorton, Hayashi and Rouwenhorst (2013), the fundamentals of commodity futures returns. (#1486)
- Two papers on commodity momentum. (#1071 and #1148)
- Da, Tang, Tao and Yang (2023), serial dependence in index commodities. (#2394)

This report opened no new issue, because it read no new source.

## 6. What the project knows

Twenty-one strategies trade `CC`, and all are **rejected**. Two portfolios hold strategies that trade it. The numbers are from the records in `backtests/` of 2026-12-16 to 2026-12-18.

| Strategy | Rule | Net return a year | Net Sharpe | Largest loss | DSR |
| --- | --- | ---: | ---: | ---: | ---: |
| `commodity-futures-equal-weight-index` | Each month, 15 commodity futures long in equal shares | +3.5% | +0.15 | −62% | 0.797 |
| `futures-risk-parity-broad-commodities` | Each week, index and bond futures and 15 commodities long, inverse to volatility | +6.8% | +0.46 | −43% | 0.909 |
| `volatility-managed-softs-metals` | Each month, four softs, platinum and micro gold long, scaled to 15% volatility | +3.8% | +0.17 | −75% | 0.798 |
| `volatility-managed-softs-platinum` | The same without micro gold | +3.0% | +0.12 | −77% | 0.716 |
| `perennial-softs-five-year-value` | Each quarter, `KC`, `SB` and `CC` each long while below its mean of five years ago | +4.4% | +0.22 | −51% | 0.801 |
| `perennial-softs-value-turning` | The same, and only while its 12-1 momentum is positive | +5.7% | +0.30 | −44% | 0.894 |
| `commodity-momentum-long-fifteen` | Each quarter, up to five of 15 futures with the best positive return over volatility long, else bills | +5.7% | +0.37 | −56% | 0.064 |
| `commodity-momentum-sixteen` | Each quarter, the four best of 16 futures long, the four worst short | −7.0% | −0.59 | −89% | 0.000 |
| `commodity-futures-value-momentum` | Each quarter, 16 futures long or short by the sum of their value and 12-1 momentum ranks | −2.2% | −0.30 | −66% | 0.082 |
| `commodity-futures-same-season-broad` | Each month, long the four futures with the best past returns in the next three months, short the four worst | −9.4% | −0.86 | −92% | 0.000 |
| `commodity-futures-same-season-inverse-vol` | The same signal across all 16, at equal risk | −5.5% | −1.01 | −75% | 0.000 |
| `commodity-futures-same-season-net-of-mean` | The same signal, measured against each future's own five-year mean in past years | −7.2% | −0.69 | −88% | 0.000 |
| `commodity-futures-same-season-own-mean` | The same signal, against each future's own five-year mean | −7.1% | −0.69 | −86% | 0.000 |
| `commodity-futures-weekly-contrarian` | Each week, 16 futures against their past week's return less its mean, half long and half short | −55.7% | −4.69 | −100% | 0.000 |
| `softs-platinum-trend-daily` | `CC`, `SB` and `PL` long or short by a 16/64-day trend, Carver's sizing | −4.5% | −0.31 | −90% | 0.048 |
| `graph-multileg-fixed` | Each day, `CC` against `MGC` by `MGC`'s 4-day return, at equal risk | −24.8% | −1.48 | −99% | 0.000 |
| `graph-multileg-sprt-smooth` | The same, sized by a sequential test, smooth steps | −8.1% | −1.51 | −72% | 0.000 |
| `graph-multileg-sprt-stepped` | The same, sized by a sequential test, coarse steps | −6.7% | −1.32 | −69% | 0.001 |
| `graph-singleleg-fixed` | Each day, `CC` alone by `MGC`'s 4-day return | −42.4% | −1.43 | −100% | 0.000 |
| `softs-closed-hours-premium` | `KC` and `CC` long from 13:00 through ICE's closure | −98.3% | −12.27 | −100% | 0.000 |
| `softs-hogs-intraday-momentum` | `CT`, `CC` and `HE` in the 13:00 bar, by the sign of the morning gap | −99.4% | −14.02 | −100% | 0.000 |

| Portfolio | Members that trade `CC` | Net return a year | Net Sharpe | Largest loss | DSR | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `futures-monthly-earning-families-hrp` | `volatility-managed-softs-metals` | +5.7% | +0.45 | −24% | 0.993 | paper trade |
| `futures-monthly-four-sources-invvol` | `commodity-futures-same-season-broad`, `volatility-managed-softs-metals` | +4.1% | +0.27 | −25% | 0.925 | rejected |

Three lessons matter for `CC`:

- **Fast rules die of costs.** The hourly rules, the weekly contrarian rule and the daily graph rules all lost nearly everything. The graph rules traded an edge of the 2020 build after 2020, and it did not hold. A rule on cocoa that trades each hour or day needs a large edge before costs.
- **The slow long books came closest.** The broad risk-parity book and the value rules on the softs reached a DSR of 0.80 to 0.91, against 0.95. They hold cocoa long for months, so they carried the 2024 rise. The one portfolio with a paper-trade verdict holds cocoa only through `volatility-managed-softs-metals`, at a small weight.
- **The calendar rules all failed.** The four same-season strategies lost 5% to 9% a year.

**Earlier draws.** Six explore draws in futures suggested `CC` among their tickers: `draw-1209142620`, `draw-1209210313`, `draw-1209213453`, `draw-1210044103`, `draw-1210094757` (which led to `softs-hogs-intraday-momentum`) and `draw-1211005553` (which led to the two volatility-managed softs strategies). `draw-1218045132`, this one, is the first research draw for `CC`.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-17, `CC` rose 1.0%, from 5,367 to 5,420. It rose to the quarter's high of 5,867 on 2026-10-05, fell to its low of 4,742 on 2026-11-10, and then rose again. The last two sessions may hold the December roll, which the harness has not adjusted yet (section 3).

The largest sessions of the quarter, from `scripts/ticker_news.py CC`:

| Session | CC | Less `SPY` |
| --- | ---: | ---: |
| 2026-10-02 | +5.37% | +4.63% |
| 2026-11-05 | −5.04% | −0.63% |
| 2026-11-10 | −5.24% | −4.87% |
| 2026-11-30 | −5.78% | −6.41% |
| 2026-12-02 | +4.45% | +4.48% |
| 2026-12-17 | +4.33% | +1.03% |

Each return is the whole session's. The session of 2026-12-17 is the last bar, and it shows no volume. Its open was 1.8% above the close before it, so part of its rise may be the roll. This report ran without web access and read no news of these sessions, so it names no cause for them.

Sentiment: not applicable. `gdelt` has no series for `CC`.

### Ahead

Known events from 2026-12-18 to the end of 2027Q1 (2027-03-31):

- **The harness adjusts the December roll at the month's end.** After 2026-12-31 it can fix the December contract's last trading day, and it then back-adjusts the series at the roll bar. The returns of mid-December 2026 will change then (section 3).
- **The March 2027 roll.** The March contract's last trading day is 11 business days before the last business day of March 2027 (`registry/tickers/CC.yaml`). So our series moves to May in the middle of March.
- **No release with a date.** The registry has no scheduled report that moves cocoa: no crop report, and no Commitments of Traders series for it.

This report found no notice of a change to the contract or of a delisting.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial and splits at `data_through`.

- **Cocoa's carry on single contracts.** Each month, hold `CC` long when the next contract costs less than the front one, and bills otherwise, at a fixed risk. Section 3 shows that the curve was steep in 2024, when the series rose most. Source: [Carry](../literature/carry.md) and section 3. It needs single contracts (`norgate-futures`), because Yahoo's series gives no second contract. Refuted if the net Sharpe ratio after `data_through` is not above that of `CC` held all the time, or if the rule fails the deflated Sharpe ratio. `data_through: 2026-12-17`.
- **The roll gap as a curve proxy.** Without single contracts, use the last roll bar's gap from close to open, which the harness already finds, as a sign of the curve's slope. Hold `CC` long until the next roll after a roll that opened below the close, and bills otherwise. Source: section 3 and [Carry](../literature/carry.md). The gap holds the night's move too, so it is a noisy proxy. Refuted if the net Sharpe ratio is not above `CC` held all the time, or if the rule fails the deflated Sharpe ratio. `data_through: 2026-12-17`.
- **Hedgers' positions in cocoa.** Add cocoa to `cftc-cot`. Then, each week after the release, compare commercial hedgers' net short position with its mean over the past three years. Hold `CC` long when it is above the mean, and bills otherwise. Source: Basu and Miffre (2013, #2193), which needs its review first. Refuted if, after costs, `CC`'s mean weekly return in the weeks held is not above its mean in the other weeks. `data_through: 2026-12-17`.
- **Volatility regimes in cocoa alone.** Cocoa's absolute returns stay high for months (section 4). Hold `CC` long, scaled each month to a fixed volatility over the past 63 days, against `CC` held at a fixed weight. It is a revision in `volatility-managed-softs-metals`'s family, which did not beat its fixed-weight basket. Source: [Volatility-managed portfolios](../literature/volatility-managed-portfolios.md) and [its reply](../literature/volatility-managed-portfolios-reply.md). Refuted if the net Sharpe ratio is not above `CC` held at a fixed weight after `data_through`, or if the rule fails the deflated Sharpe ratio. `data_through: 2026-12-17`.
