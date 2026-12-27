---
ticker: HE
written: 2026-12-24T00:44:21Z
quarter: 2026Q4
data_through: 2026-12-22
driver: ""
summary: >-
  The CME lean hog future. Its front month jumps at most rolls, because hog contracts for the
  summer trade above those for the autumn and winter. The harness takes these jumps out, but
  seven of them sit one session away from its roll day and stay in. They account for almost the
  whole gain of our 26-year series. The one rule built for hogs alone, on the hog-corn ratio,
  lost its paper-trade verdict once the roll jumps were removed.
sources:
  - "registry/tickers/HE.yaml: the venue, the multiplier of 400, the listed months, and the harness's roll rule (#464, #2836)"
  - "registry/datasets/yahoo-finance.yaml: the one registered source, symbol HE=F"
  - "open_familyoffice/costs/costs.py: the ibkr-us-futures commission of USD 0.85 a contract"
  - "open_familyoffice/costs/spreads.py: the range estimate of the spread"
  - "open_familyoffice/costs/tax.py: the tax rules for a gain on a future"
  - "papers/hog-corn-ratio-low/README.md: the roll gaps by contract month, and the hog cycle"
  - "registry/strategies/softs-hogs-intraday-momentum.md: the hours of the day session, and the hourly bars near a roll"
---

## 1. What it is

`HE` is the lean hog future, listed on CME, part of CME Group (`registry/tickers/HE.yaml`). This report ran without web access, so it gives only the contract terms that this repo records. It gives no contract size in pounds, tick, price limit, margin or settlement terms, because no file here states them with a source.

**Contract.** The registry gives a multiplier of 400: one point of the quoted price is worth $400 a contract. The listed months are February (G), April (J), May (K), June (M), July (N), August (Q), October (V) and December (Z). The last trading day is the 10th business day of the contract month. The registry's series is Yahoo's continuous front month, `HE=F`. The harness back-adjusts it by ratio on the first bar after the last trading day (#2836).

**Hours.** The write-up of `softs-hogs-intraday-momentum` gives a day session from 09:30 to 14:05 New York time. So the market is closed for about 19 hours between sessions.

**Size, liquidity and costs.** At the last stored close of 57.925, one contract is worth about $23,200. The median day of the last 252 bars traded about 11,200 contracts of the front month. `ibkr-us-futures` (`open_familyoffice/costs/costs.py`) charges $0.85 a contract, about 0.4 basis points of one contract's value. Its notes say that exchange and clearing fees may be extra. The registry gives `HE` no quoted spread, so the harness estimates the spread from the bars' ranges (`open_familyoffice/costs/spreads.py`). A position held all year also rolls eight times, and each roll pays two fills.

**Tax (`open_familyoffice/costs/tax.py`).** These are the model's rules for a gain on a future:

- **US (2026):** Section 1256. The model taxes 60% of the gain at the long-term rate and 40% at the short-term rate, whatever the holding period.
- **UK (2026/27):** the capital gains rate, after the yearly exemption.
- **Australia (2026-27):** the net capital gain is income. A contract lives for months, so a trade rarely reaches the 12 months that the discount needs.
- **New Zealand (2026-27):** every gain and loss is income.
- **UAE (2026):** no personal tax on gains.

The harness does not cover tax on short positions, so a long-short result is before tax.

## 2. Who runs it

Not applicable: `HE` is a future. CME, part of CME Group, lists it (`registry/tickers/HE.yaml`).

## 3. The data

The one registered source is `yahoo-finance`, symbol `HE=F`: 6,538 daily bars from 2000-12-15 to 2026-12-22. No gap is longer than 7 days.

- **The roll is the main fault of the raw series.** Yahoo puts one front-month contract after another, with no adjustment. The gap from the last close to the first open of the next contract is not a return. On the harness's 208 roll bars, the raw daily return has a standard deviation of 9.57%. After the adjustment it is 1.50%, near the 1.61% of the other bars. The gaps have a seasonal shape:

  | Roll after the last trading day in | n | Mean gap | Median gap | Rises |
  | --- | ---: | ---: | ---: | ---: |
  | February (to the April contract) | 26 | +5.54% | +6.47% | 22 |
  | April (to May) | 26 | +7.95% | +8.55% | 24 |
  | May (to June) | 26 | +3.50% | +4.92% | 19 |
  | June (to July) | 26 | +1.97% | +1.34% | 18 |
  | July (to August) | 26 | −1.29% | −2.16% | 11 |
  | August (to October) | 26 | −13.65% | −14.73% | 1 |
  | October (to December) | 26 | −6.59% | −6.38% | 6 |
  | December (to February) | 26 | +4.86% | +4.55% | 22 |

- **Seven roll jumps are still in the adjusted series (#4029).** The harness counts ten bars of the series to find the last trading day. In a month where a weekday has no bar, the count can be a session away from the day on which Yahoo changed contract. The adjustment then takes out a small overnight move, and the true gap stays. The seven sessions are 2003-04-17 (+12.33%), 2003-10-20 (+6.51%), 2005-02-17 (+8.83%), 2006-04-17 (+16.92%), 2010-04-16 (+11.62%), 2016-10-17 (−20.91%) and 2018-12-17 (+16.15%). Each month lacks at least one weekday's bar, and almost the whole move is in the opening gap. *Fixed after this report:* from protocol 18, each of these rolls moves to the session with the jump (#4029). The figures of this report are from before that.
- **Those seven sessions make the return.** The adjusted series has a total log return of 0.487 over 26 years. The seven add 0.445 of it. Without them, the series gains about 0.2% a year, not the 1.89% of section 4.
- **The first years are thin.** 855 bars have no volume, and 843 of them come before 2006. 586 bars have a high equal to the low, all before 2008. In 2002 to 2004 almost no bar has a volume. So a range estimate of the spread, or a fill at the close, means little before 2006. The rise of 15.94% on 2002-11-29, with no volume, is probably a fault as well.
- **The front month is thin before each expiry.** Yahoo stays on the old contract to its last trading day. In 2026 the volume fell from 71,661 contracts on 2026-11-09 to about 4,000 on 2026-12-11. So for about two weeks before a roll the series prices a contract that few traders still hold.
- **The newest bar.** The first Close that Yahoo gives for the newest bar can belong to another contract. The store leaves that bar out until a later weekday's bar exists (#3741). That issue measured a median error of 902 basis points for `HE`, the largest of its table. The volumes of 2026-12-21 and 2026-12-22 are equal, so the last one is probably not final (#3290).
- **Hourly bars mix two contracts near a roll.** The write-up of `softs-hogs-intraday-momentum` shows `HE=F` jumping between about 77 and 93 from one hour to the next on 2024-08-01.
- **Splits, dividends and survivorship:** a future has no split or dividend. The contract is alive, so its own history has no survivorship bias.

**What our copy cannot show, and better sources:**

- **Single contracts and a stated roll** (`norgate-futures`, Norgate Data, paid, high): they would remove every roll jump and add the hog cycles before 2000. They would also give the futures curve. `hog-corn-ratio-low` already lists this dataset under `wanted`. `databento-cme` (paid) also keeps every contract, from June 2010.
- **Positions of traders in hogs** (CFTC Commitments of Traders, free, medium): `cftc-cot` covers 13 futures, and `HE` is not one of them. `commodity-hedging-pressure` already lists lean hogs under `wanted`.
- **Hog supply** (USDA, free, high): the registry has no count of the herd, of slaughter, or of pork in cold storage. So the project cannot date the news that moves hogs.
- **A quoted spread** (a quote source, paid, medium): the range estimate is rough for futures (#1659).
- **`gdelt` mentions:** `gdelt` has no series for `HE`, so the project has no news count for hogs.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py HE` through 2026-12-22. They describe the past and test nothing. The profile reads the back-adjusted series, so it still includes the seven jumps of section 3.

- **Return and risk:** the series rose 1.89% a year, at a volatility of 25.48%. Its Sharpe ratio over bills was 0.13 ± 0.20, which is not different from zero.
- **Largest loss:** 80.70%, from 2007-02-13 to 2020-04-03. It took 1,987 days more to recover.
- **Shape:** the skew is +0.31 and the kurtosis 15.32, against 3 for a normal distribution. The tail exponents are 3.02 ± 0.17 for losses and 2.83 ± 0.16 for gains. Both tails are heavy. The jumps of section 3 put part of that weight there.
- **Autocorrelation:** the return at lag 1 is 0.087, against a standard error of 0.012. `SB` and `ZC` show none at this lag. The seven jumps do not cause it: without the jumps next to roll bars it is 0.094, and from 2006 it is 0.098. The value at lag 21 is −0.023. Absolute returns have 0.179, 0.138 and 0.133 at lags 1, 5 and 21, so volatility clusters and fades slowly.
- **Day of the week:** no day is two standard errors from zero. Friday has the highest mean (+0.075% ± 0.044%) and Monday the lowest (−0.059% ± 0.050%).
- **Month of the year:** September has the highest mean (+0.170% ± 0.075%), 2.3 standard errors above zero. It holds no roll. No other month reaches two standard errors. The table has 12 means that nobody chose in advance, so one at this level is no surprise.
- **Market conditions** (four conditions fitted on `VIXCLS` and `T10Y2Y`): the mean was +0.105% ± 0.028% in condition 1, 3.7 standard errors above zero. It was below zero in the other three: −0.022%, −0.101% and −0.063%. Condition 1 holds 40.1% of the days. This split was found after a read of the whole history.
- **Benchmarks:** the correlation with SPY is 0.045, with a beta of 0.06 ± 0.02. With GLD it is 0.021, with AGG −0.025 and with BTC-USD 0.014. Hogs move almost on their own.
- **Dependency graph:** the latest build has no usable edge for `HE`. The build as of 2020-01-01 suggested two, both with a negative sign. They are `MGC` at a lag of three days, and the traffic volume `TRFVOLUSM227NFWA` at a lag of five months. Neither is in the latest build.

**The largest moves and the years.** Apart from the jumps of section 3, most of the largest sessions fall in the spring of 2020. They include 2020-04-03 (−10.01%), 2020-04-02 (−9.15%), 2020-04-21 (+9.05%), 2020-03-17 (+8.34%) and 2020-04-23 (+7.94%). The series' low of the whole loss is in the same weeks, on 2020-04-03. This report read no source for the cause of these moves, so it names none. The adjusted calendar years swing widely: +47% in 2021 and +26% in 2010, against −36% in 2009, −33% in 2007 and −28% in 2019. The +132% of 2004 comes from bars with almost no volume, so don't rely on it.

**2026.** The adjusted series fell 37.1% from the end of 2025, its worst calendar year so far. On raw closes, the high was 103.10 on 2026-07-28 and the low 49.92 on 2026-11-25. On the adjusted series, the high of the whole history was on 2026-03-04.

## 5. What drives it

This report ran without web access. So it gives as drivers only what the project's own files state.

1. **The hog cycle and feed.** The thesis of `hog-corn-ratio-low` says that corn is most of the feed cost of a hog. When hogs are cheap against corn, farmers cut the herd, and supply falls some quarters later. The [paper on that rule](../../papers/hog-corn-ratio-low/README.md) finds weak evidence of timing once the roll gaps are out. Random quarters of the same seasons matched the rule's in 6.1% of draws. This report read no source that measures the cycle.
2. **The season.** The gaps of section 3 show the curve's shape. Contracts for the spring and summer trade above the ones before them. Contracts for October and December trade below. The market expects that shape, so it is not a return. [Carry](../literature/carry.md) warns that commodity carry "may be tainted by strong seasonal effects".
3. **Inventories.** [The Fundamentals of Commodity Futures Returns](../literature/commodity-futures-fundamentals.md) (Gorton, Hayashi and Rouwenhorst, 2013) finds that low inventories come before higher returns. The project has no inventory series for pork, so it cannot test this on `HE`.
4. **The broad commodity premium.** [Facts and Fantasies about Commodity Futures](../literature/commodity-futures-facts.md) (Gorton and Rouwenhorst, 2006) finds a long-run premium in a broad index of contracts. `HE` alone, without the seven jumps, shows almost none.
5. **Index rolls.** [The Goldman roll](../literature/goldman-roll.md) (Mou, 2011) studies trades ahead of the index funds' roll. Its livestock portfolio earned 0.42% a month before costs from 2000 to 2010, the highest mean of its four sectors. `HE` is in both big indices (the write-up of `indexed-commodities-daily-reversal`).

**Literature.** Other reviews that the project has and that bear on `HE`:

- [Value and Momentum Everywhere](../literature/value-momentum-everywhere.md) (Asness, Moskowitz and Pedersen, 2013): the source of `commodity-futures-value-momentum`.
- [Time series momentum](../literature/time-series-momentum.md) and [Advanced Futures Trading Strategies](../literature/advanced-futures-trading-strategies.md): the trend rules behind `futures-broad-trend-slow-daily`.
- [Market intraday momentum](../literature/market-intraday-momentum.md) (Gao, Han, Li and Zhou, 2018): the source of `softs-hogs-intraday-momentum`.

These open literature issues bear on hogs. This report read none of them:

- Liu (2005), price relations among hog, corn and soybean meal futures. (#2821)
- Basu and Miffre (2013), hedging pressure. (#2193)
- Kang, Rouwenhorst and Tang (2020), two premiums in commodity futures. (#1107)
- Da, Tang, Tao and Yang (2023), serial dependence in index commodities. (#2394)
- Two papers on commodity momentum. (#1071 and #1148)

This report opened no new literature issue, because it read no new source.

## 6. What the project knows

Seventeen strategies hold `HE`, and all are **rejected**. Two portfolios hold it through a member. The numbers are from the records in `backtests/` of 2026-12-16 to 2026-12-23.

| Strategy | Rule | Net return a year | Net Sharpe | Largest loss | DSR |
| --- | --- | ---: | ---: | ---: | ---: |
| `hog-corn-ratio-low` | Each quarter, `HE` long while the hog-corn price ratio is below its three-year mean, else bills | +2.2% | +0.10 | −71% | 0.685 |
| `softs-hogs-intraday-momentum` | `CT`, `CC` and `HE` in the 13:00 bar, by the sign of the morning gap | −99.5% | −14.09 | −100% | 0.000 |
| `futures-risk-parity-broad-commodities` | Each week, index and bond futures and 15 commodities long, inverse to volatility | +6.5% | +0.44 | −44% | 0.887 |
| `commodity-futures-calm-half` | Each quarter, the eight of 16 futures with the lowest volatility long | +6.6% | +0.39 | −55% | 0.635 |
| `commodity-momentum-long-fifteen` | Each quarter, up to five of 15 futures with the best positive return over volatility long, else bills | +5.4% | +0.35 | −57% | 0.049 |
| `commodity-futures-equal-weight-index` | Each month, 15 commodity futures long in equal shares | +3.1% | +0.13 | −62% | 0.762 |
| `futures-broad-trend-slow-daily` | Each day, 21 futures long or short by a 64/256-day trend | +2.6% | +0.10 | −38% | 0.694 |
| `commodity-futures-skewness-quarterly` | Each quarter, the four futures with the most negative skew long, the four with the most positive short | +1.3% | +0.03 | −43% | 0.374 |
| `commodity-futures-value-momentum` | Each quarter, 16 futures long or short by their value and 12-1 momentum ranks | −2.3% | −0.32 | −66% | 0.071 |
| `commodity-momentum-sixteen` | Each quarter, the four best of 16 futures long, the four worst short | −7.2% | −0.60 | −89% | 0.000 |
| `commodity-futures-same-season-broad` | Each month, long the four futures with the best past returns in the next three months, short the four worst | −9.7% | −0.89 | −93% | 0.000 |
| `commodity-futures-same-season-inverse-vol` | The same signal across all 16, at equal risk | −5.7% | −1.03 | −76% | 0.000 |
| `commodity-futures-same-season-net-of-mean` | The same signal, net of each future's five-year drift | −7.6% | −0.73 | −88% | 0.000 |
| `commodity-futures-same-season-own-mean` | The same signal, against each future's own five-year mean | −7.5% | −0.72 | −87% | 0.000 |
| `commodity-futures-same-season-quarter-hold` | The same signal against each future's own five-year mean, held for a quarter | −6.4% | −0.63 | −84% | 0.000 |
| `commodity-futures-weekly-contrarian` | Each week, 16 futures against their past week's return less its mean | −56.2% | −4.75 | −100% | 0.000 |
| `indexed-commodities-daily-reversal` | Each day, 14 index futures against the sign of their summed return | −94.9% | −11.39 | −100% | 0.000 |

| Portfolio | Member that trades `HE` | Net return a year | Net Sharpe | Largest loss | DSR | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `futures-monthly-commodity-trend-relegation-pool` | `commodity-futures-equal-weight-index` | +3.9% | +0.38 | −15% | 0.979 | paper trade |
| `futures-monthly-four-sources-invvol` | `commodity-futures-same-season-broad` | +3.9% | +0.25 | −25% | 0.910 | rejected |

Three lessons matter for `HE`:

- **A result on hogs must be checked against the rolls.** On Yahoo's raw prices, `hog-corn-ratio-low` had a Sharpe ratio of +0.45, a DSR of 0.984 and the verdict "paper trade". After the back-adjustment (#2836) it has the row above. The seven jumps of section 3 are still in its prices.
- **Fast rules die of costs.** The hourly, daily and weekly rules that trade against or with the last move lost everything.
- **The slow long books came closest, and hogs are a small part of them.** No strategy with `HE` as a large share has passed. The one portfolio with a paper-trade verdict holds hogs only as one of 15 equal shares in one of its four members.

**Earlier draws.** 34 explore draws in futures suggested `HE` among their tickers. `draw-1212094748` led to `hog-corn-ratio-low`, `draw-1210094757` to `softs-hogs-intraday-momentum`, and `draw-1207205142` to `commodity-futures-value-momentum`. `draw-1224003916`, this one, is the first research draw for `HE`.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-22, the back-adjusted `HE` fell 22.9% over 58 sessions. The raw front month went from 78.72 to 57.92, which includes two rolls. The fall came in two steps: from 2026-10-27 to 2026-11-06, and from 2026-11-17 to the low of 49.92 on 2026-11-25. The price then rose to 59.70 on 2026-12-15, and part of that is the roll to the February contract.

The largest sessions of the quarter, from `scripts/ticker_news.py HE`:

| Session | HE | Less `SPY` |
| --- | ---: | ---: |
| 2026-10-27 | −4.10% | −4.66% |
| 2026-10-28 | −5.52% | −5.87% |
| 2026-11-05 | −4.26% | +0.15% |
| 2026-11-09 | +4.39% | +2.02% |
| 2026-11-17 | −4.07% | −3.05% |
| 2026-11-18 | −3.30% | −2.99% |
| 2026-11-25 | −3.62% | −3.33% |
| 2026-11-30 | +3.43% | +2.80% |
| 2026-12-01 | +4.27% | +3.43% |
| 2026-12-02 | −3.82% | −3.79% |

Each return is the whole session's. The script does not adjust for rolls (#4030), so the table leaves out the quarter's two roll sessions. For 2026-10-15 it prints −11.88%, and the back-adjusted return is +0.87%. For 2026-12-15 it prints +7.37%, and the back-adjusted return is −1.73%.

This report ran without web access and read no news of hogs, so it names no cause for these moves. On 2026-11-05 `SPY` fell about as much as `HE`. On the other days hogs moved mostly on their own.

Sentiment: not applicable. `gdelt` has no series for `HE`.

### Ahead

Known events from 2026-12-23 to the end of 2027Q1 (2027-03-31):

- **One contract roll:** the front month is now February 2027. By the registry's rule, its last trading day is the 10th business day of February, 2027-02-12. The series then moves to April. Over 26 years that roll had a mean gap of +5.54%, and no trader earns it. There is no March contract, so the April contract stays the front month to the end of the quarter.
- **The hog-corn rule:** on 2026-12-21 the ratio of `HE` to `ZC` was 0.42 standard deviations below its mean over 756 bars. If it is still below the mean at the start of January, `hog-corn-ratio-low` holds `HE` for the quarter.
- **No release with a date.** The registry has no scheduled report on hogs, so this report gives no dates for the USDA's reports.

This report found no notice of a change to the contract or of a delisting.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial and splits at `data_through`.

- **Fix the seven rolls, then rerun the hog rules.** Move each roll to the session on which Yahoo changed contract (#4029), and rerun `hog-corn-ratio-low` and the same-season strategies. This is a fix to the data, not a strategy. Source: section 3. Refuted, as a cause that matters, if no unit's Sharpe ratio changes by more than its standard error. `data_through: 2026-12-22`.
- **One-day continuation in hogs.** Each day, hold `HE` in the direction of its last daily return. Do so only when that return is larger than one standard deviation of its past 63 days. Hold bills otherwise. Source: the autocorrelation of 0.087 at lag 1 in section 4. Thin trade or stale closes could cause it, and then nobody could earn it. Fill at the next session's open to test that. Refuted if the net Sharpe ratio is not above zero from 2006, or if the rule fails the deflated Sharpe ratio. `data_through: 2026-12-22`.
- **Hedgers' positions in hogs.** Add `HE` to `cftc-cot`. Then, each week after the release, compare the commercial traders' net short position with its mean over the past three years. Hold `HE` long when it is above the mean, and bills otherwise. Source: Basu and Miffre (2013, #2193), which needs its review first. Gorton, Hayashi and Rouwenhorst (2013) found no such power in positions, so the prior is weak. Refuted if, after costs, the mean weekly return in the weeks held is not above the mean in the other weeks. `data_through: 2026-12-22`.
- **The index roll in livestock.** On single contracts, sell the front month of `HE` and `LE` and buy the next one in the days before the index funds roll. Close the spread as they roll. Source: [The Goldman roll](../literature/goldman-roll.md), whose sample ends in March 2010. It needs `norgate-futures` or `databento-cme`. Refuted if the spread's net return after March 2010 is not above zero. `data_through: 2026-12-22`.
