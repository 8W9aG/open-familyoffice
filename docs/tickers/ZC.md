---
ticker: ZC
written: 2026-12-12T12:00:00Z
quarter: 2026Q4
data_through: 2026-12-11
driver: ""
summary: >-
  The CBOT corn future. Our copy has daily bars from 2000, but Yahoo joins front-month
  contracts with no adjustment, and the session after each expiry carries a jump that no
  trader earned. Those jumps are on average larger than the series' whole return, and they
  give the July roll the worst days of the history, so the series is not a holder's return.
  No strategy that holds corn as a large share has passed the harness.
sources:
  - "registry/tickers/ZC.yaml: the venue, the multiplier of 50, the listed months H, K, N, U and Z, and Yahoo's roll (#464)"
  - "registry/datasets/yahoo-finance.yaml: the one registered source, symbol ZC=F"
  - "registry/datasets/cftc-cot.yaml and registry/tickers/COT-ZC.yaml, COT-ZC-DISAGG.yaml: the weekly positions in corn and their release rule"
  - "open_familyoffice/costs/costs.py: the ibkr-us-futures commission of USD 0.85 a contract"
  - "open_familyoffice/costs/tax.py: the tax rules for a gain on a future"
---

## 1. What it is

`ZC` is the corn future, listed on the Chicago Board of Trade, part of CME Group (`registry/tickers/ZC.yaml`). This report ran without web access, so it gives only the contract terms that the registry records. It gives no tick size, last trading day, delivery terms or trading hours from CME, because no file in this repo states them.

**Contract.** The price is quoted in cents a bushel. The registry gives a multiplier of 50: one cent of the quoted price is worth $50 a contract. CBOT lists contracts for five months: March (H), May (K), July (N), September (U) and December (Z). The registry's series is Yahoo's continuous front month, `ZC=F`. Yahoo moves it to the next contract near expiry and does not state the day (#464). Section 3 finds the day from the data.

**Size, liquidity and costs.** At the last stored close of 444.50 cents, one contract is worth about $22,200. The median day of the last 252 bars traded about 180,900 contracts. `ibkr-us-futures` (`open_familyoffice/costs/costs.py`) charges $0.85 a contract, about 0.4 basis points of one contract's value. Its notes say that exchange and clearing fees may be extra. The registry gives `ZC` no quoted spread, so the harness estimates the spread from the bar's range. A position held through an expiry also pays for a roll: one contract sold and the next one bought, five times a year.

**Tax (`open_familyoffice/costs/tax.py`).** These are the model's rules for a gain on a future:

- **US (2026):** Section 1256. The model taxes 60% of the gain at the long-term rate and 40% at the short-term rate, whatever the holding period.
- **UK (2026/27):** the capital gains rate, after the yearly exemption.
- **Australia (2026-27):** the net capital gain is income. A contract lives for months, so a trade rarely reaches the 12 months that the discount needs.
- **New Zealand (2026-27):** every gain and loss is income.
- **UAE (2026):** no personal tax on gains.

The harness does not cover tax on short positions, so a long-short result is before tax.

## 2. Who runs it

Not applicable: `ZC` is a future. The Chicago Board of Trade, part of CME Group, lists it (`registry/tickers/ZC.yaml`).

## 3. The data

The one registered source is `yahoo-finance`, symbol `ZC=F`: 6,608 daily bars from 2000-07-17 to 2026-12-11. Two gaps are longer than 7 days, both at the start: 2000-12-04 to 2000-12-18 and 2001-01-02 to 2001-01-16. Yahoo has no bars for those days.

- **The roll is the main fault.** Yahoo puts one front-month contract after another, with no adjustment (#464). When two contracts have different prices, the switch looks like a return that no one could earn or lose. `time-series-momentum-futures-slow` dropped `ZC` for this reason.
- **The fault is plain in this series.** Take the first session after the business day before the 15th of each listed month. Over 131 such sessions the standard deviation of the return is 4.71%, against 1.65% for all other sessions. Their mean is +1.00%, against +0.01%. The sessions on either side of them have standard deviations of 1.84% and 1.66%, so the jump falls on that one session. Each of the five has its own sign, which is what a curve with a steady shape would give:

  | Session after the expiry of | n | Mean | Median | Rises |
  | --- | ---: | ---: | ---: | ---: |
  | March (to the May contract) | 26 | +1.46% | +1.70% | 19 |
  | May (to July) | 26 | +1.01% | +1.77% | 18 |
  | July (to September) | 26 | −3.13% | −2.05% | 9 |
  | September (to December) | 27 | +3.23% | +3.26% | 22 |
  | December (to March) | 26 | +2.33% | +2.09% | 22 |

  The store has no single contracts to prove that these are roll jumps. But no other cause would repeat on the same day each year. If they are roll jumps, the five add about 4.9 points a year, more than the series' whole return of 3.50% a year (section 4). A trader who held the front contract and rolled it would then have earned less than nothing over the history.
- **The July roll gives the worst days.** The four worst days of the history are all the session after the July expiry: 2013-07-15 (−23.56%), 2021-07-15 (−17.39%), 2023-07-17 (−16.76%) and 2022-07-15 (−13.06%). In those years the September contract was far below the July.
- **Yahoo can stay on an expiring contract.** In 2026, the volume fell to a few hundred contracts a day from 2026-09-08 to 2026-09-11, and again from 2026-11-30 to 2026-12-10. It came back to about 200,000 on 2026-09-14 and 2026-12-11. So for about two weeks before an expiry the series can price a thin contract that few hold. The last bar, 2026-12-11, has the volume of an active contract, so it is probably already the March 2027 contract. Its +2.95% is then in part a roll jump, a session earlier than the rule above finds.
- **Volume:** 11 bars have no volume, six of them since 2025. The volume repeats the day before's exactly 189 times. Treat Yahoo's volumes as unchecked.
- **Splits, dividends and survivorship:** a future has no split or dividend. The contract is alive, so its own history has no survivorship bias.

**What our copy cannot show, and better sources:**

- **Single contracts and a stated roll** (`norgate-futures`, Norgate Data, paid, high): they would remove the roll jumps. They would also give the futures curve, which is the carry of section 5. `futures-monthly-trend-sides-equal` already lists this dataset under `wanted` for `ZC`.
- **A quoted spread** (a quote source, paid, medium): the harness now estimates the spread from the bar's range.
- **Crop and stock reports** (USDA, free, medium): the registry has no crop report, so the project cannot date the news that moves corn.
- **`gdelt` mentions:** `registry/datasets/gdelt.yaml` gives no alias for `ZC`, so the project has no news count for corn.

The project does have corn's positions by type of trader. `cftc-cot` holds `COT-ZC` (the legacy report, from 1998) and `COT-ZC-DISAGG` (producers, swap dealers and managed money, from June 2006). Each report is known only from its release, as `registry/datasets/cftc-cot.yaml` sets out.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py ZC` through 2026-12-11. They describe the past and test nothing. They all include the roll jumps of section 3, so they are not the returns of a trader who held the contract.

- **Return and risk:** the series rose 3.50% a year, at a volatility of 27.99%. Its Sharpe ratio over bills was 0.20 ± 0.19.
- **Largest loss:** 63.73%, from the series' high of 831.25 on 2012-08-21 to 301.50 on 2016-08-31. It has not recovered: the last close of 444.50 is about half the high.
- **Shape:** the skew is −0.50 and the kurtosis 13.03, against 3 for a normal distribution. The tail exponents are 2.66 ± 0.15 for losses and 3.00 ± 0.16 for gains, so the losses' tail is the heavier. The July roll jumps put much of that weight there.
- **Autocorrelation:** returns show none at lags 1, 5 and 21 (0.016, −0.014 and 0.002, standard error 0.012). Absolute returns do (0.144, 0.142 and 0.105), so volatility clusters, and slowly: the lag-21 value is still large.
- **Day of the week:** no day is two standard errors from zero. Wednesday has the highest mean (+0.066% ± 0.044%), and Tuesday the lowest (+0.000% ± 0.047%).
- **Month of the year:** December has the highest mean (+0.259% ± 0.063%), 4.1 standard errors above zero. July has the lowest (−0.176% ± 0.111%), and June the next (−0.128% ± 0.086%). The table has 12 means that nobody chose in advance. December and July each hold a roll of section 3, of +2.33% and −3.13% on average. Spread over the month's sessions, the roll gives about +0.11 points of December's mean and −0.14 points of July's. June holds no roll. Its last session is large in some years: 2009-06-30 (−7.76%), 2010-06-30 (+9.00%), 2011-06-30 (−9.89%) and 2015-06-30 (+8.02%). Without the last session of each June, June's mean is −0.102%.
- **Market conditions:** the mean was +0.038% ± 0.035% in condition 1 and −0.014% ± 0.063% in condition 4, with daily standard deviations of 1.846% and 1.788%. No condition is far from the others.
- **Benchmarks:** the correlation with SPY is 0.095, with a beta of 0.14 ± 0.02. With GLD it is 0.141, with AGG −0.001 and with BTC-USD 0.045. Corn moves almost on its own.
- **Dependency graph:** the latest build has no usable edge for `ZC`.

**The largest moves and the years.** The calendar years swing widely: +81% in 2006 and +52% in 2010, against −40% in 2013 and −31% in 2023. The series rose from its low of 174.75 on 2000-08-11 to its high of 831.25 on 2012-08-21, and then fell for four years. This report read no source for the causes of these moves, so it names none. Apart from the July rolls, the largest days are 2009-09-15 (+13.61%), 2006-09-15 (+8.41%) and 2023-07-13 (+7.96%). The first two are the session after the September expiry, so they are probably roll jumps as well. Others fall in the crash of late 2008: 2008-10-29 (+7.68%), 2008-12-05 (−7.78%) and 2008-12-08 (+7.07%).

**2026.** 2025 ended at 440.25. The year's low was 402.00 on 2026-06-29 and the high 543.00 on 2026-09-21. The last close is 444.50, up 1.0% on the year.

## 5. What drives it

This report ran without web access. So it gives as drivers only what the project's own files state, and it names the open questions without answering them.

1. **The crop year.** The roll jumps of section 3 show a steady curve: the September contract usually below the July, and the December above the September. That is the shape of a curve that changes from one harvest to the next. `futures-weekly-breakout`'s thesis names a drought or a USDA crop surprise as the shocks that move grain futures. The project has no crop data to test this (section 3).
2. **The futures curve.** A trader who holds the front contract and rolls earns or pays the curve's shape. Over the history, the jumps say that corn's curve sloped up more often than down, so the holder paid. That is the carry of [Carry](../literature/carry.md).
3. **The broad commodity premium.** [Facts and Fantasies about Commodity Futures](../literature/commodity-futures-facts.md) (Gorton and Rouwenhorst, 2006) finds a long-run premium in a broad index of contracts, of which corn is one.
4. **Index rolls.** [The Goldman roll](../literature/goldman-roll.md) (Mou, 2011) studies trades ahead of the index funds' roll. Corn is in the index set of `indexed-commodities-daily-reversal`.
5. **Feed and substitutes.** Corn is a feed for hogs and a substitute for wheat. `hog-corn-ratio-low` reads the hog-to-corn price ratio, after Liu (2005), and `wheat-corn-reversion` trades the wheat-to-corn ratio, after [Pairs trading](../literature/pairs-trading.md) (Gatev, Goetzmann and Rouwenhorst, 2006).

**Literature.** Other reviews that the project has and that bear on `ZC`:

- [Value and Momentum Everywhere](../literature/value-momentum-everywhere.md) (Asness, Moskowitz and Pedersen, 2013): the source of `commodity-value` and `commodity-futures-value-momentum`.
- [Time series momentum](../literature/time-series-momentum.md) and [Advanced Futures Trading Strategies](../literature/advanced-futures-trading-strategies.md): the trend rules of the `time-series-momentum` family.
- [Volatility-managed portfolios](../literature/volatility-managed-portfolios.md) (Moreira and Muir, 2017): the source of `commodity-momentum-vol-managed`.

These open literature issues bear on corn. This report read none of them:

- Liu (2005), price relations among hog, corn and soybean meal futures: the source of `hog-corn-ratio-low`. (#2821)
- Basu and Miffre (2013) and de Roon, Nijman and Veld (2000), hedging pressure. (#2193 and #1630)
- Gorton, Hayashi and Rouwenhorst (2013), the fundamentals of commodity futures returns. (#1486)
- Hong and Yogo (2012), futures market interest: the source of `commodity-open-interest-growth`. (#1792)
- Keloharju, Linnainmaa and Nyberg (2016), return seasonalities: the source of the same-season strategies. (#1651)
- Jensen, Johnson and Mercer (2000), commodity futures and monetary policy: the source of `commodity-futures-restrictive-policy`. (#1957)
- Fuertes, Miffre and Fernandez-Perez (2015), momentum, term structure and idiosyncratic volatility. (#1544)
- Da, Tang, Tao and Yang (2023), serial dependence in index commodities. (#2394)

This report opened no new issue, because it read no new source.

## 6. What the project knows

Twenty-two strategies hold `ZC`. Two more read corn's data and never hold it. One portfolio holds it through a member. The numbers are from the records in `backtests/` of 2026-12-12.

**Strategies that hold `ZC`.** All are **rejected**.

| Strategy | Rule | Net return a year | Net Sharpe | Largest loss | DSR |
| --- | --- | ---: | ---: | ---: | ---: |
| `wheat-corn-reversion` | Each week, the wheat or corn future with the lower 12-month return long, the other short | +0.3% | −0.03 | −43% | 0.435 |
| `commodity-futures-same-month` | Each month, eight futures ranked by their past returns in the same calendar month | −5.4% | −0.43 | −78% | 0.001 |
| `commodity-futures-same-season` | The same over the next three calendar months | −0.6% | −0.09 | −63% | 0.082 |
| `commodity-futures-same-season-broad` | The same across 16 futures | +1.2% | +0.02 | −39% | 0.188 |
| `commodity-futures-same-season-inverse-vol` | The same across 16, at equal risk | −0.5% | −0.26 | −25% | 0.015 |
| `commodity-futures-restrictive-policy` | Each quarter, eight futures long while the funds rate is above its value a year before | +3.8% | +0.27 | −13% | 0.736 |
| `commodity-futures-rising-bill-yield` | Each quarter, eight futures long while the bill yield is above its value a quarter before | +0.5% | −0.14 | −30% | 0.068 |
| `commodity-value` | Each quarter, the two cheapest of eight futures by five-year value long, the two dearest short | +3.8% | +0.21 | −39% | 0.829 |
| `commodity-futures-value-momentum` | Each quarter, 16 futures weighted by value and momentum ranks | +2.0% | +0.08 | −39% | 0.638 |
| `commodity-hedging-pressure` | Each day, the two of eight futures with the most hedgers' short pressure long, the two with the least short | −5.7% | −0.48 | −87% | 0.000 |
| `commodity-hedgers-weekly-trades` | Each week, eight futures sorted by the change in hedgers' net long position | −41.5% | −3.59 | −100% | 0.000 |
| `commodity-momentum-long-broad` | Each quarter, up to three of seven futures with a positive 252-day return long | +3.9% | +0.21 | −75% | 0.006 |
| `commodity-momentum-sixteen` | Each quarter, the four best of 16 futures long, the four worst short | −12.2% | −0.94 | −97% | 0.000 |
| `commodity-momentum-tsmom` | Seven futures, each long while its own trend is up | +5.0% | +0.36 | −51% | 0.035 |
| `commodity-momentum-tsmom-sized` | The same, sized by volatility | +4.1% | +0.38 | −25% | 0.044 |
| `commodity-momentum-vol-managed` | Seven futures by momentum, scaled to a fixed volatility | +3.6% | +0.21 | −53% | 0.007 |
| `time-series-momentum-futures-long` | Eight CME futures, each long while its 252-day return is positive | +4.7% | +0.41 | −15% | 0.473 |
| `time-series-momentum-futures-slots` | The same in fixed 1/8 slots | +5.2% | +0.52 | −16% | 0.675 |
| `time-series-momentum-futures-vote` | The same by a vote of several lookbacks | +4.2% | +0.40 | −23% | 0.440 |
| `futures-weekly-breakout` | Each week, five futures long after an upper breakout | −0.6% | −0.27 | −47% | 0.087 |
| `futures-risk-parity-broad-commodities` | Each week, index and bond futures and 15 commodities long, inverse to volatility | +7.3% | +0.49 | −43% | 0.931 |
| `indexed-commodities-daily-reversal` | Fourteen index futures against the sign of their summed daily return | −94.9% | −11.35 | −100% | 0.000 |

**Units that read `ZC` or name it.**

- `hog-corn-ratio-low` holds lean hogs (`HE`) each quarter while the hog-to-corn price ratio is below its three-year mean. It reads `ZC` and never holds it. It is a **paper trade**: net Sharpe +0.45, +12.1% a year, a largest loss of 58% and a DSR of 0.984.
- `commodity-open-interest-growth` reads corn's open interest from `cftc-cot`, with wheat's and soybeans', as one of four sectors. It holds commodity funds, not `ZC`. It is **rejected**, with a DSR of 0.945 against 0.95.
- `futures-monthly-trend-sides-equal` is a **candidate** portfolio: net Sharpe +0.42, a largest loss of 17% and a DSR of 0.993. It holds `ZC` through `time-series-momentum-futures-slots`, one slot in eight of half its capital, and it lists back-adjusted `ZC` under `wanted`.

Three lessons matter for `ZC`:

- **Corn is small or absent in what passed.** `hog-corn-ratio-low` uses corn as a price of feed and holds hogs, so it never pays corn's roll. `futures-monthly-trend-sides-equal` holds corn in at most a sixteenth of its capital. No strategy with corn as a large share has passed.
- **A calendar pattern in this series is suspect.** The four same-month and same-season strategies rank contracts by their past returns in the same calendar months. Section 3 shows that the session after each expiry carries a roll jump of a fixed sign each year. The mean jump is −3.13% in July and +3.23% in September. All four are rejected, and three lost money after costs.
- **Fast rules die of costs.** The daily reversal and the weekly hedgers' rule lost almost all their capital. The slow long books, such as `futures-risk-parity-broad-commodities` (DSR 0.931) and `commodity-value` (DSR 0.829), came closest.

**Earlier draws.** Two explore draws in weekly futures listed `ZC` among their suggested tickers: `draw-1202093839` and `draw-1202094602`. Their write-ups are `futures-weekly-breakout` and `wheat-corn-reversion`. `draw-1212114400`, this one, is the first research draw for `ZC`.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-11, `ZC` fell 11.2%, from 500.75 to 444.50, over 51 sessions. Its high of the quarter was 508.00 on 2026-10-06, and its low 431.75 on 2026-12-10, the session before the last.

The largest sessions of the quarter, from `scripts/ticker_news.py ZC`:

| Session | ZC | Less `SPY` |
| --- | ---: | ---: |
| 2026-10-06 | +2.16% | +1.61% |
| 2026-10-09 | −4.10% | −4.70% |
| 2026-11-10 | +2.22% | +2.59% |
| 2026-11-18 | −2.52% | −2.21% |
| 2026-12-11 | +2.95% | +2.70% |

Each return is the whole session's. The session of 2026-12-11 is probably the roll from the December to the March contract (section 3). So part of its rise is a roll jump. Then the quarter's fall is larger for a trader who held a contract. This report ran without web access and read no news of these sessions, so it names no cause for the others. The registry has no crop report to date them.

Sentiment: not applicable. `gdelt` has no series for `ZC`.

### Ahead

Known events from 2026-12-12 to the end of 2027Q1 (2027-03-31):

- **Contract expiry:** the December 2026 contract expires in mid-December, and our series probably holds the March 2027 contract from 2026-12-11 (section 3). The next roll is from March to May, in mid-March 2027. This report did not find CBOT's last trading day. Expect a roll jump in our series in the session after the business day before 2027-03-15, or earlier if Yahoo rolls early again. Over 26 years that roll had a median of +1.70% (section 3).
- **Commitments of Traders:** `cftc-cot` releases corn's positions each week, on the Friday after the Tuesday of the report, or later in a holiday week (`registry/datasets/cftc-cot.yaml`).
- **No crop release with a date.** The registry has no crop or stock report for corn.

This report found no notice of a change to the contract or of a delisting.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial and splits at `data_through`.

- **Measure the roll before any calendar rule.** Write a check in the harness that flags the session after each listed month's expiry in each continuous futures series. It also flags the sessions where Yahoo's volume shows an early roll. Report the mean and standard deviation of those sessions against the others, as section 3 does by hand. Then rerun `commodity-futures-same-season-broad` with those sessions' returns set to zero. This is a fix to the data, not a strategy. Source: section 3 and #464. Refuted if the rerun's Sharpe ratio does not change. `data_through: 2026-12-11`.
- **Corn's carry from the crop year.** Hold `ZC` short from the May expiry to the July expiry, when the curve is about to fall to the new crop, and bills otherwise. A trader who holds a single contract earns the change in that contract's price, not the jump of section 3. So the rule needs single contracts (`norgate-futures`) to test. Source: [Carry](../literature/carry.md) and section 3. Refuted if the net Sharpe ratio on single contracts is not above zero, or if the rule fails the deflated Sharpe ratio. `data_through: 2026-12-11`.
- **Hedgers' positions in corn alone.** Each week after the release, compare producers' net short position in `COT-ZC-DISAGG` with its mean over the past three years. Hold `ZC` long when it is above the mean, and bills otherwise. One contract trades far less than `commodity-hedging-pressure`'s daily cross-section, which costs killed. Source: Basu and Miffre (2013, #2193), which needs its review first. It is a revision in the `soybean-hedging-pressure` family. Refuted if, after costs, `ZC`'s mean weekly return in the weeks held is not above its mean in the other weeks. `data_through: 2026-12-11`.
- **The feed ratio for a second livestock contract.** `hog-corn-ratio-low` reads corn as the price of feed for hogs. Test the same rule on live cattle (`LE`) against `ZC`, with the window and threshold of `hog-corn-ratio-low` fixed in advance. Source: Liu (2005, #2821), which needs its review first. It is a trial in the `hog-corn-ratio-low` family. Refuted if the net Sharpe ratio is not above `LE` bought and held, or if it fails the deflated Sharpe ratio. `data_through: 2026-12-11`.
