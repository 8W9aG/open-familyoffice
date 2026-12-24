---
ticker: SB
written: 2026-12-12T07:45:00Z
quarter: 2026Q4
data_through: 2026-12-11
driver: ""
summary: >-
  The Sugar No. 11 future on ICE Futures U.S. Our copy has daily bars from 2000, but Yahoo
  joins front-month contracts with no adjustment, and the first session after each expiry
  carries a jump that no trader earned. Those jumps explain the series' worst month, March,
  and its best first session, October, so a calendar pattern in this series is suspect. No
  strategy that trades it has passed the harness.
sources:
  - "registry/tickers/SB.yaml: the venue, the multiplier of 1,120, the listed months H, K, N and V, and Yahoo's roll (#464)"
  - "registry/datasets/yahoo-finance.yaml: the one registered source, symbol SB=F"
  - "open_familyoffice/costs/costs.py: the ibkr-us-futures commission of USD 0.85 a contract"
  - "open_familyoffice/costs/tax.py: the tax rules for a gain on a future"
  - "registry/strategies/brl-leads-coffee-sugar-weekly.yaml: Brazil's share of the world's sugar exports, as that unit's description states it"
---

## 1. What it is

`SB` is the Sugar No. 11 future, listed on ICE Futures U.S. (`registry/tickers/SB.yaml`). It is the main world price for raw cane sugar. This report ran without web access, so it gives only the contract terms that the registry records. It gives no contract size in pounds, tick, last trading day or delivery terms from ICE, because no file in this repo states them.

**Contract.** The registry gives a multiplier of 1,120: one point of the quoted price is worth $1,120 a contract. ICE lists contracts for four months: March (H), May (K), July (N) and October (V). The registry's series is Yahoo's continuous front month, `SB=F`. Yahoo moves it to the next contract near expiry and does not state the day (#464).

**Size, liquidity and costs.** At the last stored close of 17.53, one contract is worth about $19,600. That is small next to most of the registry's futures. The median day of the last 252 bars traded about 69,400 contracts. `ibkr-us-futures` (`open_familyoffice/costs/costs.py`) charges $0.85 a contract, about 0.4 basis points of one contract's value. Its notes say that exchange and clearing fees may be extra. The registry gives `SB` no quoted spread, so the harness estimates the spread from the bar's range. A position held through an expiry also pays for a roll: one contract sold and the next one bought, four times a year.

**Tax (`open_familyoffice/costs/tax.py`).** These are the model's rules for a gain on a future:

- **US (2026):** Section 1256. The model taxes 60% of the gain at the long-term rate and 40% at the short-term rate, whatever the holding period.
- **UK (2026/27):** the capital gains rate, after the yearly exemption.
- **Australia (2026-27):** the net capital gain is income. A contract lives for months, so a trade rarely reaches the 12 months that the discount needs.
- **New Zealand (2026-27):** every gain and loss is income.
- **UAE (2026):** no personal tax on gains.

The harness does not cover tax on short positions, so a long-short result is before tax.

## 2. Who runs it

Not applicable: `SB` is a future. ICE Futures U.S. lists it (`registry/tickers/SB.yaml`).

## 3. The data

The one registered source is `yahoo-finance`, symbol `SB=F`: 6,719 daily bars from 2000-03-01 to 2026-12-11. No gap is longer than 7 days. The longest is the market's closure from 2001-09-10 to 2001-09-17.

- **The roll is the main fault.** Yahoo puts one front-month contract after another, with no adjustment (#464). When two contracts have different prices, the switch looks like a return that no one could earn or lose.
- **The fault is plain in this series.** The first session of March, May, July and October follows the expiry of the contract before it. Over 108 such sessions the standard deviation of the return is 5.65%, against 1.93% for the first session of the other months. Their mean is +0.59%. Each of the four has its own sign, which is what a curve with a steady shape would give:

  | First session of | n | Mean | Median | Rises |
  | --- | ---: | ---: | ---: | ---: |
  | March (to the May contract) | 27 | −1.89% | −2.36% | 8 |
  | May (to July) | 27 | +0.90% | +0.31% | 14 |
  | July (to October) | 27 | +0.57% | +1.75% | 16 |
  | October (to March) | 27 | +2.78% | +3.87% | 21 |

  Five of the 12 best days in the whole series are the first session of October. The store has no single contracts to prove that these are roll jumps. But no other cause would repeat on the same day each year. If they are roll jumps, about 2.4 points a year of the series' 4.73% are a price gap, not a return. That is four rolls at a mean of +0.59%.
- **One bad bar.** On 2000-04-28 the bar has no volume and a close of 5.16, between closes of 6.18 and 6.53. The series falls 16.5% and then rises 26.6%. These are the worst day and the best day of the history, and both are probably a fault.
- **Thin and stale volume:** 98 bars have no volume, seven of them in 2025. The volume repeats the day before's exactly 78 times. The last case is 48,222 contracts on both 2026-12-09 and 2026-12-10, so treat Yahoo's latest volumes as unchecked.
- **Splits, dividends and survivorship:** a future has no split or dividend. The contract is alive, so its own history has no survivorship bias.

**What our copy cannot show, and better sources:**

- **Single contracts and a stated roll** (`norgate-futures`, Norgate Data, paid, high): they would remove the roll jumps. They would also give the futures curve, which is the carry of section 5.
- **Positions of traders in this contract** (CFTC Commitments of Traders, free, medium): `cftc-cot` covers 13 futures, and `SB` is not one of them. Sugar has a large group of commercial hedgers, so this is the cheapest gap to close.
- **A quoted spread** (a quote source, paid, medium): the harness now estimates the spread from the bar's range.
- **`gdelt` mentions:** `registry/datasets/gdelt.yaml` gives no alias for `SB`, so the project has no news count for sugar.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py SB` through 2026-12-11. They describe the past and test nothing. They all include the roll jumps of section 3, so they are not the returns of a trader who held the contract.

- **Return and risk:** the series rose 4.73% a year, at a volatility of 32.81%. Its Sharpe ratio over bills was 0.24 ± 0.19.
- **Largest loss:** 73.92%, from the series' high of 35.31 on 2011-02-02 to 2020-04-27. It has not recovered: the last close of 17.53 is half the high.
- **Shape:** the skew is +0.24 and the kurtosis 9.96, against 3 for a normal distribution. The tail exponents are 2.96 ± 0.16 for losses and 3.34 ± 0.18 for gains. Both tails are heavy, and the gains' tail a little less so. The bad bar of 2000 and the roll jumps put part of that weight there.
- **Autocorrelation:** returns show none at lags 1, 5 and 21 (−0.014, −0.020 and −0.016, standard error 0.012). Absolute returns do (0.139, 0.096 and 0.054), so volatility clusters, but less than in `HO`.
- **Day of the week:** no day is two standard errors from zero. Tuesday has the highest mean (+0.089% ± 0.053%), and Thursday the lowest (−0.014% ± 0.058%).
- **Month of the year:** March has the lowest mean (−0.262% ± 0.093%), 2.8 standard errors below zero. The table has 12 means that nobody chose in advance. Its first session is the roll to the May contract (section 3). Without that session the mean is −0.184% ± 0.086%. So the roll does not explain all of it, but Yahoo may roll a day or more before March. June has the highest ratio (+0.195% ± 0.085%).
- **Market conditions:** the mean was +0.052% ± 0.040% in condition 1 and −0.215% ± 0.133% in condition 3, with daily standard deviations of 2.122% and 2.313%. Condition 3 holds only 4.5% of the days.
- **Benchmarks:** the correlation with SPY is 0.090, with a beta of 0.15 ± 0.03. With GLD it is 0.111, with AGG 0.009 and with BTC-USD 0.042. Sugar moves almost on its own.
- **Dependency graph:** the latest build has no usable edge for `SB`.

**The largest moves and the years.** The calendar years swing widely: +128% in 2009, +62% in 2005 and +59% in 2004, against −28% in 2001 and 2011 and −26% in 2003. The series rose from 4.96 in March 2000 to its high of 35.31 in February 2011, the end of the run that began in 2009. Then it fell for nine years. This report read no source for the causes of these moves, so it names none. Most of the largest single days are first sessions of a listed month: 2008-07-01 (+13.95%), 2008-10-01 (+12.70%), 2018-10-01 (+11.42%), 2002-07-01 (−12.69%) and 2011-03-01 (−10.00%). The largest days that are not are 2010-11-12 (−11.63%) and 2010-11-11 (−9.60%), 2008-03-17 (−10.71%) and 2016-02-23 (+11.02%).

**2026.** 2025 ended at 15.01, and the year's low was 13.31 on 2026-04-17. The high was 21.13 on 2026-10-15. The last close is 17.53, up 16.8% on the year.

## 5. What drives it

This report ran without web access. So it gives as drivers only what the project's own files state, and it names the open questions without answering them.

1. **Brazil.** Brazil exports more sugar than any other country (`brl-leads-coffee-sugar-weekly`'s description). Its currency is `DEXBZUS` in the registry. A weaker real raises its growers' prices in reals, so it may lower the price in dollars. `brl-leads-coffee-sugar-weekly` tested a one-week lead from the real and found nothing that survived costs (section 6).
2. **The futures curve.** The roll jumps of section 3 show that the curve has a steady shape across the four listed months. The May contract is usually below the March, and the March below the October before it. A trader who holds the front contract and rolls earns or pays that shape. That is the carry of [Carry](../literature/carry.md).
3. **The broad commodity premium.** [Facts and Fantasies about Commodity Futures](../literature/commodity-futures-facts.md) (Gorton and Rouwenhorst, 2006) finds a long-run premium in a broad index of contracts, of which sugar is one.
4. **Index rolls.** [The Goldman roll](../literature/goldman-roll.md) (Mou, 2011) studies trades ahead of the index funds' roll. Sugar is in both big indices (`indexed-commodities-daily-reversal`'s description).

**Literature.** Other reviews that the project has and that bear on `SB`:

- [Value and Momentum Everywhere](../literature/value-momentum-everywhere.md) (Asness, Moskowitz and Pedersen, 2013): the source of `commodity-futures-value-momentum`.
- [Time series momentum](../literature/time-series-momentum.md) and [Advanced Futures Trading Strategies](../literature/advanced-futures-trading-strategies.md): the trend rules behind `softs-platinum-trend-daily`.
- [Volatility-managed portfolios](../literature/volatility-managed-portfolios.md) (Moreira and Muir, 2017) and [its reply](../literature/volatility-managed-portfolios-reply.md): the source of the two volatility-managed softs strategies.

These open literature issues bear on sugar. This report read none of them:

- Chen, Rogoff and Rossi (2010), exchange rates and commodity prices. (#1587)
- Chen and Rogoff (2003), commodity currencies. (#2059)
- Basu and Miffre (2013), hedging pressure. (#2193)
- Kang, Rouwenhorst and Tang (2020), two premiums in commodity futures. (#1107)
- Gorton, Hayashi and Rouwenhorst (2013), the fundamentals of commodity futures returns. (#1486)
- Two papers on commodity momentum. (#1071 and #1148)
- Da, Tang, Tao and Yang (2023), serial dependence in index commodities. (#2394)

This report opened no new issue, because it read no new source.

## 6. What the project knows

Ten strategies use `SB`. No portfolio uses it. All ten are **rejected**. The numbers are from the records in `backtests/` of 2026-12-09 to 2026-12-12.

| Strategy | Rule | Net return a year | Net Sharpe | Largest loss | DSR |
| --- | --- | ---: | ---: | ---: | ---: |
| `brl-leads-coffee-sugar-weekly` | Each week, `KC` and `SB` long after the real rose over five days, short after it fell | −24.2% | −0.99 | −100% | 0.000 |
| `softs-platinum-trend-daily` | `CC`, `SB` and `PL` long or short by a 16/64-day trend, Carver's sizing | −5.5% | −0.43 | −92% | 0.011 |
| `indexed-commodities-daily-reversal` | Fourteen index futures against the sign of their summed daily return | −95.2% | −11.82 | −100% | 0.000 |
| `commodity-momentum-sixteen` | Each quarter, the four best of 16 futures over 252 days long, the four worst short | −12.2% | −0.89 | −97% | 0.000 |
| `commodity-futures-same-season-broad` | Each month, long the four futures with the best past returns in the next three calendar months, short the four worst | +1.2% | +0.02 | −39% | 0.191 |
| `commodity-futures-same-season-inverse-vol` | The same signal across all 16, at equal risk | −0.5% | −0.25 | −25% | 0.017 |
| `commodity-futures-value-momentum` | Each quarter, weights by the combined rank of five-year value and 12-1 momentum | +2.0% | +0.07 | −39% | 0.634 |
| `futures-risk-parity-broad-commodities` | Each week, index and bond futures and 15 commodities long, inverse to volatility | +7.3% | +0.40 | −44% | 0.874 |
| `volatility-managed-softs-metals` | Each month, five softs and micro gold long, scaled to 15% volatility | +6.2% | +0.30 | −67% | 0.940 |
| `volatility-managed-softs-platinum` | The same without micro gold | +5.4% | +0.26 | −69% | 0.909 |

Three lessons matter for `SB`:

- **Fast rules die of costs.** The daily reversal, the weekly real rule and the daily trend all had a Sharpe ratio of about +0.1 or less before costs. The harness's trading-speed check gives these numbers. Costs then took everything. A rule on sugar that trades each day or week needs a large edge before costs.
- **A calendar pattern in this series is suspect.** The same-season strategies rank contracts by their past returns in the same calendar months. Section 3 shows that the first sessions of March and October carry a roll jump of a fixed sign each year. Their Sharpe ratios were positive up to the source's sample end in July 2011 (+0.75 and +0.19) and negative after it (−0.08 and −0.13).
- **The slow long books came closest.** The volatility-managed softs baskets reached a DSR of 0.940 and 0.909, against 0.95, and were positive both before and after 2015-12-31. Their benchmark is the same basket held at a fixed weight. Without micro gold, that basket earned a Sharpe ratio of +0.34, so the scaling did not help.

**Earlier draws.** Four explore draws in futures listed `SB` among their suggested tickers: `draw-1209085347`, `draw-1209142620` (which led to `indexed-commodities-daily-reversal`), `draw-1209210313` and `draw-1209213453`. `draw-1212071456`, this one, is the first research draw for `SB`.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-11, `SB` fell 0.6%, from 17.63 to 17.53, over 51 sessions. It rose to the year's high of 21.13 on 2026-10-15 and then fell to 17.03 on 2026-11-20.

The largest sessions of the quarter, from `scripts/ticker_news.py SB`:

| Session | SB | Less `SPY` |
| --- | ---: | ---: |
| 2026-10-01 | +7.43% | +7.25% |
| 2026-10-02 | +5.23% | +4.49% |
| 2026-10-05 | +4.01% | +3.34% |
| 2026-10-15 | +1.39% | +1.11% |
| 2026-10-26 | −5.63% | −6.34% |
| 2026-11-19 | −4.88% | −2.92% |

Each return is the whole session's. The session of 2026-10-01 is the first of October, the day of the roll from the October to the March contract (section 3). Its rise is probably in part a roll jump, so the quarter's rise into mid-October is smaller for a trader who held a contract. This report ran without web access and read no news of these sessions, so it names no cause for the others.

Sentiment: not applicable. `gdelt` has no series for `SB`.

### Ahead

Known events from 2026-12-12 to the end of 2027Q1 (2027-03-31):

- **Contract expiry:** the March 2027 contract is the front month now (`registry/tickers/SB.yaml` lists March, May, July and October). Our series moves from it to May at about the end of February. This report did not find ICE's last trading day. Expect a roll jump in our series in the first session of March 2027 or a day or two before it. Over 27 years that roll had a median of −2.36% (section 3).
- **No release with a date.** The registry has no scheduled report that moves sugar: no crop report, and no Commitments of Traders series for it.

This report found no notice of a change to the contract or of a delisting.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial and splits at `data_through`.

- **Measure the roll before any calendar rule.** Write a check in the harness that flags, for each continuous futures series, the first session after each listed month's expiry. Report the mean and standard deviation of those sessions against the others, as section 3 does by hand. Then rerun `commodity-futures-same-season-broad` with those sessions' returns set to zero. This is a fix to the data, not a strategy. Source: section 3 and #464. Refuted if the rerun's Sharpe ratio before July 2011 does not change. `data_through: 2026-12-11`.
- **Sugar's carry on single contracts.** Each month, hold `SB` long when the next contract costs less than the front contract, and short when it costs more. Hold it at a fixed risk. The roll jumps of section 3 say that this slope changes sign through the year, so the rule would trade with the season. Source: [Carry](../literature/carry.md) and section 3. It needs single contracts (`norgate-futures`), because Yahoo's series gives no second contract. Refuted if the net Sharpe ratio is not above zero, or if the rule fails the deflated Sharpe ratio. `data_through: 2026-12-11`.
- **Hedgers' positions in sugar.** Add `SB` to `cftc-cot`. Then, each week after the release, compare commercial hedgers' net short position with its mean over the past three years. Hold `SB` long when it is above the mean, and bills otherwise. Source: Basu and Miffre (2013, #2193), which needs its review first. Refuted if, after costs, `SB`'s mean weekly return in the weeks held is not above its mean in the other weeks. `data_through: 2026-12-11`.
- **The real at a slow pace.** Hold `SB` short for a month after `DEXBZUS` rose by more than one standard deviation over the past month. That is, after the real weakened. Hold it long after it fell as far. The weekly rule failed on costs, not only on signal, so a monthly rule trades far less. Source: Chen, Rogoff and Rossi (2010, #1587), which needs its review first, and `brl-leads-coffee-sugar-weekly`. It is a revision in that unit's family. Refuted if the net Sharpe ratio after August 2010 is not above zero, or if it fails the deflated Sharpe ratio. `data_through: 2026-12-11`.
