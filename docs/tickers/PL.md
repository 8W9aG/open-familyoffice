---
ticker: PL
written: 2026-12-16T05:50:00Z
quarter: 2026Q4
data_through: 2026-12-15
driver: ""
summary: >-
  The NYMEX platinum future. Our copy is Yahoo's continuous front month from 1997. It lacks
  about half its bars from 2006 to 2009, and about half of all its bars are flat, with no
  range and often no volume, so the harness's range estimate of the spread is noisy. The
  price more than doubled in 2025, reached its high in January 2026, and has since lost more
  than half of that high. The two strategies that hold platinum while it is cheap against
  gold are the project's best results on it.
sources:
  - "registry/tickers/PL.yaml: the venue, the multiplier of 50, the listed months F, J, N and V, and the harness's roll rule (#464, #2836)"
  - "registry/datasets/yahoo-finance.yaml: the one registered source, symbol PL=F"
  - "open_familyoffice/costs/costs.py: the ibkr-us-futures commission of USD 0.85 a contract"
  - "open_familyoffice/costs/spreads.py: the range estimate of the spread (Abdi and Ranaldo's CHL)"
  - "open_familyoffice/costs/tax.py: the tax rules for a gain on a future"
  - "registry/strategies/platinum-cheap-against-gold.md and registry/strategies/softs-platinum-trend-daily.md: the theses' account of platinum's industrial use and its supply"
  - "docs/tickers/GLD.md: the quarter's news for gold, with its own sources"
  - "Issue #2219: Yahoo's PL=F lacks about half its daily bars from 2006 to 2009"
---

## 1. What it is

`PL` is the platinum future, listed on NYMEX, part of CME Group (`registry/tickers/PL.yaml`). This report ran without web access, so it gives only the contract terms that the registry records. It gives no tick size, trading hours, delivery terms or margin from CME, because no file in this repo states them.

**Contract.** The registry gives a multiplier of 50: one dollar of the quoted price is worth $50 a contract. The listed months are January (F), April (J), July (N) and October (V). The registry's series is Yahoo's continuous front month, `PL=F`. Yahoo does not state its roll day. So the harness rolls on the last business day of the month before each listed month, before first notice (#464). It back-adjusts the series by ratio on the next bar (#2836).

**Size, liquidity and costs.** At the last stored close of 1,284.70, one contract is worth about $64,200. `ibkr-us-futures` (`open_familyoffice/costs/costs.py`) charges $0.85 a contract, about 0.13 basis points of one contract's value. Its notes say that exchange and clearing fees may be extra. The registry gives `PL` no quoted spread, so the harness estimates the spread from each month's daily ranges (`open_familyoffice/costs/spreads.py`). Section 3 shows why that estimate is unreliable for this series. Yahoo's volume is no guide to liquidity here: the median volume of the last 252 bars is zero.

**Tax (`open_familyoffice/costs/tax.py`).** These are the model's rules for a gain on a future:

- **US (2026):** Section 1256. The model taxes 60% of the gain at the long-term rate and 40% at the short-term rate, whatever the holding period.
- **UK (2026/27):** the capital gains rate, after the yearly exemption.
- **Australia (2026-27):** the net capital gain is income. A contract lives for months, so a trade rarely reaches the 12 months that the discount needs.
- **New Zealand (2026-27):** every gain and loss is income.
- **UAE (2026):** no personal tax on gains.

The harness does not cover tax on short positions, so a long-short result is before tax.

## 2. Who runs it

Not applicable: `PL` is a future. NYMEX, part of CME Group, lists it (`registry/tickers/PL.yaml`).

## 3. The data

The one registered source is `yahoo-finance`, symbol `PL=F`: 6,628 daily bars from 1997-10-29 to 2026-12-15.

- **The holes of 2002 to 2009 are the main fault.** The series has 22 gaps of more than 7 days. Four come before 2006, the longest from 2004-04-27 to 2004-07-14 (78 days). The other 18 come from 2005-10-27 to 2009-11-27 (#2219). The store holds 136 bars in 2006, 128 in 2007, 115 in 2008 and 107 in 2009, against about 250 in a full year. Most gaps run from the end of one month to the end of a month two months later, from 2006-07-27 to 2006-09-28 for example. So Yahoo seems to keep only the bars from part of each contract's life in those years. The harness reads a ticker with no bar for 31 days as ended (#1393). So a rule that reads `PL` has no signal in those gaps. Each gap shows as one large move on the bar after it. The fall of 2008 is one move of −38.56%, from 1,750.30 on 2008-07-29 to 1,075.40 on 2008-09-29. Six of the ten largest rises of the whole series are such first bars after a gap. Two are +22.52% on 2008-02-19 and +16.00% on 2009-03-30.
- **Three bad bars in April 2000.** The close went from 497.80 on 2000-04-20 to 565.30 on 2000-04-24 and 775.00 on 2000-04-25, then fell to 438.10 on 2000-04-26. These are a rise of 37.10% and a fall of 43.47%, the largest rise and fall of the history. Each bar had fewer than 2,000 contracts of volume. They are probably a fault, and they put much of the weight in the tails of section 4.
- **Flat bars and no volume.** 3,244 bars, about half the series, have a high equal to the low. 1,804 bars have no volume, more than 100 a year in most years since 2013, and 122 in 2026. The five bars from 2026-12-08 to 2026-12-14 are all flat. A flat bar is probably a settlement price with no trade in the contract that Yahoo follows. The volumes that remain are small: tens of contracts a day in January 2026. So Yahoo may follow a thin contract at times, not the most active one.
- **The spread estimate.** The range estimate reads a flat bar as a zero spread. So its monthly value for `PL` jumps about: 0.0 basis points in March and August 2026, 91.8 in April 2026 and 1.7 in November 2026. Its median from 2016 to 2026 is 14.8 basis points. A cost from this estimate is a guess in either direction.
- **The roll.** The first sessions after the harness's roll days show no jump. Over 115 of them the standard deviation of the raw return is 1.74%, against 1.94% for all days, and their mean is +0.18%. The registry notes that no rule tried shows a clear gap on the roll bars (#2836). *Changed after this report:* from protocol 18, the harness moves five rolls to a jump two sessions earlier (#4029). They are the rolls of 2008-09-29, 2008-12-30, 2009-03-30, 2009-06-29 and 2009-09-29. The figures of this report are from before that.
- **Splits, dividends and survivorship:** a future has no split or dividend. The contract is alive, so its own history has no survivorship bias.

**What our copy cannot show, and better sources:**

- **Single contracts and a stated roll** (`norgate-futures`, Norgate Data, paid, high): they would fill the holes of 2006 to 2009 and give a real range. They would also show real volumes and the futures curve. `es-gold-platinum` and the platinum-against-gold strategies already list it under `wanted`.
- **Positions of traders in this contract** (CFTC Commitments of Traders, free, medium): `cftc-cot` covers gold, silver and copper (`COT-GC`, `COT-SI`, `COT-HG`), and not platinum. Adding `PL` is the cheapest gap to close.
- **A quoted spread** (a quote source, paid, medium): the range estimate fails on flat bars, as above.
- **`gdelt` mentions:** `registry/datasets/gdelt.yaml` gives no alias for `PL`, and `scripts/ticker_news.py PL` finds no mention.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py PL` through 2026-12-15. They describe the past and test nothing. They include the bad bars and the moves across the gaps of section 3.

- **Return and risk:** the series rose 4.20% a year, at a volatility of 29.19%. Its Sharpe ratio over bills was 0.22 ± 0.19.
- **Largest loss:** 72.75%, from 2008-03-05 to 2020-03-19. It recovered in 2,105 days, in the rise of 2025.
- **Shape:** the skew is −1.66 and the kurtosis 93.00, against 3 for a normal distribution. The bad bars of April 2000 and the fall across the gap of 2008 give much of that. The tail exponents are 2.63 ± 0.14 for losses and 2.80 ± 0.15 for gains, so both tails are heavy.
- **Autocorrelation:** the raw returns have a small negative autocorrelation at lag 1 (−0.055) and lag 5 (−0.044), against a standard error of 0.012. The April 2000 bars, a rise followed at once by a fall, push the lag-1 value down. Absolute returns have a lag-1 autocorrelation of 0.271, 0.117 at lag 5 and 0.103 at lag 21, so volatility clusters strongly.
- **Day of the week:** Tuesday has the highest mean, +0.157% ± 0.057%, 2.8 standard errors above zero. The table has five means that nobody chose in advance, and the April 2000 rise of 37.10% fell on a Tuesday. Thursday has the lowest, −0.041% ± 0.047%.
- **Month of the year:** no month is more than 2.1 standard errors from zero. December (+0.173% ± 0.084%) and January (+0.163% ± 0.077%) are the highest, and September (−0.106% ± 0.105%) is the lowest.
- **Market conditions:** in each of the four conditions of `VIXCLS` and `T10Y2Y`, the mean daily return is between +0.015% and +0.044%. No difference is larger than its standard errors.
- **Benchmarks:** the correlation with GLD is 0.489, with a beta of 0.83 ± 0.04. With SPY it is 0.167 (beta 0.27 ± 0.04), with AGG 0.097 and with BTC-USD 0.124. Platinum moves with gold far more than with stocks.
- **Dependency graph:** the latest build has no usable edge for `PL`.

**The largest moves and the years.** The series rose from about 400 in 1997 to a high of 2,251.10 on 2008-03-05. It rose 41.7% in 2000 and 34.2% in both 2003 and 2007. It fell 38.7% in 2008, and rose 55.9% in 2009. After 2010 it fell in most years, down 26.2% in 2015, to a low of 595.90 on 2020-03-19. The sessions of 2020-03-12, 2020-03-16 and 2020-03-18 fell 9.96%, 11.62% and 9.08%. The price was still below 1,000 at the end of 2024. Then it rose 127.6% in 2025, to 2,034.50. It reached the high of the whole history, 2,852.40, on 2026-01-26. The fall after it was as fast: −11.89% on 2026-01-27 and −19.04% on 2026-01-30. Many bars in those weeks are flat with tens of contracts of volume, so some of those moves may be the faults of section 3. This report read no source for the causes of these moves, so it names none.

**2026.** The year began at 2,034.50 and ends, so far, at 1,284.70: −36.9% on the year, and 55% below the high of January. The low of the year is 1,241.40, on 2026-11-25. The ratio of gold's price to platinum's (`GC` over `PL`, from the raw closes) rose from 2.13 at the end of 2025 to 2.89 on 2026-12-15. That is above its mean of 2.57 over the last 756 bars. Its highest value in our copy is 3.59, on 2025-04-22.

## 5. What drives it

This report ran without web access. So it gives as drivers only what the project's own files state, and it names the open questions without answering them.

1. **Industry and the economy.** The thesis of `platinum-cheap-against-gold` says that platinum has much more industrial use than gold, mostly in autocatalysts. So it falls more than gold when the economy is at risk. The beta of 0.83 to GLD and of 0.27 to SPY in section 4 fit a metal between gold and the stock market. This report read no source that measures that use.
2. **Gold, and the ratio between them.** Huang and Kilic (2019) treat the ratio of gold to platinum as a proxy for the risk of a crash. A high ratio is a time of high risk, when stocks should pay more (#2216). Pham and Rudolf (2021, #2217) and Xu, Li and Singh (2022, #2218) test the ratio on industries and other countries. All three are open reviews, and this report read none of them.
3. **Supply.** The thesis of `softs-platinum-trend-daily` says that platinum comes mostly from a few mines in South Africa, whose output changes with power cuts and strikes over months. If so, a shock to supply should move the price over weeks, which is a reason for trend. This report read no source that states it.
4. **The broad commodity premium and the curve.** [Facts and Fantasies about Commodity Futures](../literature/commodity-futures-facts.md) (Gorton and Rouwenhorst, 2006) finds a long-run premium in a broad index of contracts. A trader who holds the front contract and rolls earns or pays the shape of the curve, the carry of [Carry](../literature/carry.md). Our copy has no second contract, so it cannot show platinum's carry.

**Literature.** Other reviews that the project has and that bear on `PL`:

- [Time series momentum](../literature/time-series-momentum.md) and [Advanced Futures Trading Strategies](../literature/advanced-futures-trading-strategies.md): the trend rules behind `softs-platinum-trend-daily` and the trend gate of `platinum-cheap-against-gold-uptrend`.
- [Value and Momentum Everywhere](../literature/value-momentum-everywhere.md) (Asness, Moskowitz and Pedersen, 2013): the source of `commodity-futures-value-momentum`.
- [Volatility-managed portfolios](../literature/volatility-managed-portfolios.md) (Moreira and Muir, 2017) and [its reply](../literature/volatility-managed-portfolios-reply.md): the source of the two volatility-managed softs strategies.
- [The Goldman roll](../literature/goldman-roll.md) (Mou, 2011): trades ahead of the index funds' roll.

These open literature issues bear on platinum. This report read none of them:

- Huang and Kilic (2019), gold, platinum and expected stock returns. (#2216)
- Pham and Rudolf (2021), gold, platinum and industry returns. (#2217)
- Xu, Li and Singh (2022), the ratio in other countries. (#2218)
- Baur and Kuck (2020), the timing of the flight to gold. (#2370)
- Basu and Miffre (2013), hedging pressure. (#2193)
- Fernandez-Perez, Frijns, Fuertes and Miffre (2018), the skewness of commodity futures returns. (#2030)
- Bianchi, Drew and Fan (2016), commodity momentum. (#1621)

This report opened no new issue, because it read no new source.

## 6. What the project knows

Twelve strategies use `PL`. No portfolio uses it. Two are **paper trade**, one is a **candidate** and nine are **rejected**. The numbers are from the records in `backtests/` of 2026-12-15.

| Strategy | Rule | Net return a year | Net Sharpe | Largest loss | DSR | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `platinum-cheap-against-gold` | Each month, `PL` long while `GC` over `PL` is above its 756-bar mean, else bills | +9.3% | +0.42 | −63% | 0.978 | paper trade |
| `platinum-cheap-against-gold-uptrend` | The same, and only while `PL`'s 252-bar return is positive | +7.3% | +0.40 | −46% | 0.972 | paper trade |
| `es-gold-platinum` | Each month, `ES` long while `GC` over `PL` is above its 756-bar mean, else bills | +6.3% | +0.37 | −55% | 0.965 | candidate |
| `futures-risk-parity-broad-commodities` | Each week, index and bond futures and 15 commodities long, inverse to volatility | +6.8% | +0.46 | −43% | 0.909 | rejected |
| `commodity-momentum-long-fifteen` | Each quarter, up to five of 15 commodities with a positive 252-day return, by risk-adjusted return | +5.7% | +0.37 | −56% | 0.064 | rejected |
| `volatility-managed-softs-metals` | Each month, five softs, `PL` and micro gold long, scaled to 15% volatility | +3.8% | +0.17 | −75% | 0.798 | rejected |
| `volatility-managed-softs-platinum` | The same without micro gold | +3.0% | +0.12 | −77% | 0.716 | rejected |
| `commodity-futures-value-momentum` | Each quarter, weights by the combined rank of five-year value and 12-1 momentum | −2.2% | −0.30 | −66% | 0.081 | rejected |
| `softs-platinum-trend-daily` | `CC`, `SB` and `PL` long or short by a 16/64-day trend, Carver's sizing | −4.5% | −0.31 | −90% | 0.048 | rejected |
| `commodity-futures-same-season-inverse-vol` | Each month, long the futures with the best past returns in the next three months, short the rest, at equal risk | −5.6% | −1.02 | −75% | 0.000 | rejected |
| `commodity-momentum-sixteen` | Each quarter, the four best of 16 futures over 252 days long, the four worst short | −7.0% | −0.59 | −89% | 0.000 | rejected |
| `commodity-futures-same-season-broad` | The same-season signal, four long and four short in equal shares | −9.5% | −0.88 | −92% | 0.000 | rejected |

Three lessons matter for `PL`:

- **The ratio to gold is the one signal that held.** All three strategies that read `GC` over `PL` passed the deflated Sharpe ratio. Their source is Huang and Kilic (2019), and the harness splits at 2019-12-31. `platinum-cheap-against-gold` had a Sharpe ratio of +0.40 before the split and +0.67 after it, against +0.20 and +0.34 for `PL` held. Its revision with a trend gate was better before (+0.67) and worse after (+0.31), and failed the `after the source` check. `es-gold-platinum` earned less than `ES` held, before and after.
- **The holes of 2006 to 2009 cost the ratio rules.** The write-up of `es-gold-platinum` counts 13 of its 280 monthly decisions with no platinum price, and it held bills at those. At 7 of them the last known price would have opened the gate. So the recorded results of the ratio rules are probably worse than full data would give.
- **Platinum in a basket or a cross-section added nothing that survived.** The momentum, same-season and value-momentum books all failed, and the daily trend book lost to costs. The best of the baskets, the risk-parity book, passed none of the tests that a verdict above `rejected` needs.

**Earlier draws.** Twelve explore draws in futures listed `PL` among their suggested tickers: `draw-1207205142`, `draw-1208172640`, `draw-1209085347`, `draw-1209210313`, `draw-1209213453`, `draw-1210044103`, `draw-1211005553` (which led to `volatility-managed-softs-metals`), `draw-1211053440`, `draw-1212005628`, `draw-1212094748`, `draw-1212233142` and `draw-1213061421` (which led to `platinum-cheap-against-gold`). `draw-1214211247` revised it into `platinum-cheap-against-gold-uptrend`. `draw-1216051914`, this one, is the first research draw for `PL`.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-15, `PL` fell 24.5%, from 1,702.30 to 1,284.70, over 55 sessions. Its high of the quarter was 1,706.90 on 2026-10-05, and its low 1,241.40 on 2026-11-25. Gold's future `GC` fell 11.2% in the same span, so platinum fell more than twice as far. The ratio of gold to platinum rose from 2.46 to 2.89.

[GLD](GLD.md)'s report gives the quarter's news for gold, with its sources: the market came to expect more increases in rates from the Fed. Its dated events are the October FOMC (2026-10-28) and a 14-month low in gold after the close of 2026-11-17. The last is the Fed's increase of 25 basis points on 2026-12-09. Those sources are about gold, not platinum. This report read no news of platinum itself.

The largest sessions of the quarter, from `scripts/ticker_news.py PL`:

| Session | PL | Less `SPY` |
| --- | ---: | ---: |
| 2026-10-22 | −3.57% | −2.39% |
| 2026-10-30 | −3.80% | −2.03% |
| 2026-11-04 | +4.80% | +3.14% |
| 2026-11-18 | −4.63% | −4.33% |
| 2026-11-20 | −4.32% | −0.68% |
| 2026-11-24 | −4.87% | −4.39% |
| 2026-11-27 | +5.84% | +4.22% |
| 2026-12-10 | −3.87% | −0.93% |

Each return is the whole session's. Five of these sessions are ones in which GLD's report gives a large move of gold: 2026-10-30, 2026-11-04, 2026-11-18, 2026-11-20 and 2026-12-10. On 2026-11-18, the session after gold's 14-month low, `PL` fell 4.63%. Platinum moved in the same direction as gold on each of them. The rise of 5.84% on 2026-11-27 and the fall of 4.87% on 2026-11-24 have no event in any source that this report read. The bars of December are flat, so the last week's prices are settlements with no trade in our copy.

Sentiment: not applicable. `gdelt` has no series for `PL`.

### Ahead

Known events from 2026-12-16 to the end of 2027Q1 (2027-03-31):

- **Contract rolls:** the registry lists January, April, July and October. The harness rolls from the January 2027 contract to April on 2026-12-31, the last business day of December, and from April to July on 2027-03-31 (`registry/tickers/PL.yaml`). This report did not find CME's first notice or last trading days.
- **The ratio rules:** on 2026-12-15 the ratio of gold to platinum, 2.89 on raw closes, is above its mean of 2.57 over 756 bars. If that holds at the start of January, `platinum-cheap-against-gold` holds `PL`. `PL`'s 252-bar return is about −31% (from 1,870.10 on 2025-12-16), so the trend gate of `platinum-cheap-against-gold-uptrend` keeps it in bills. The harness reads back-adjusted series, so its values differ a little from these raw ones.
- **The FOMC:** GLD's report says that the market expects more increases in 2027. `open_familyoffice/data/macro/fomc.py` does not yet hold the 2027 dates.

This report found no notice of a change to the contract or of a delisting.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial and splits at `data_through`.

- **Fill the holes before more ratio rules.** Rerun `platinum-cheap-against-gold` and `es-gold-platinum` with the last known `PL` price carried through the gaps of 2006 to 2009, in place of the 31-day end rule. Count it as a trial in each family. This is a fix to the data, not a strategy. Source: #2219 and the write-up of `es-gold-platinum`. Refuted if neither result's Sharpe ratio before 2010 changes by more than its standard error. `data_through: 2026-12-15`.
- **Hedgers' positions in platinum.** Add `PL` to `cftc-cot`. Then, each week after the release, compare the managed money's net long position with its range over the past three years. Hold `PL` long when it is in the bottom fifth, and bills otherwise. Source: Basu and Miffre (2013, #2193), which needs its review first. Refuted if, after costs, `PL`'s mean weekly return in the weeks held is not above its mean in the other weeks. Also refuted if the rule fails the deflated Sharpe ratio. `data_through: 2026-12-15`.
- **The ratio as a gate on other cyclical metals.** Each month, hold `HG` long while `GC` over `PL` is above its 756-bar mean, else bills. This tests whether the result of `platinum-cheap-against-gold` comes from platinum being cheap or from the state of risk that Huang and Kilic (2019) describe. It is a new trial in that family. Source: #2216 and #2217, which need their reviews first. Refuted if the net Sharpe ratio is not above `HG` held, or if the rule fails the deflated Sharpe ratio. `data_through: 2026-12-15`.
- **Platinum's beta to gold after large gold moves.** In the quarter, `PL` moved with gold on each of gold's large days. Each day after `GC` moved by more than two standard deviations of its 63-day volatility, hold `PL` in the same direction for five days, and bills otherwise. Source: section 7 and the GLD beta of section 4. Refuted if the net Sharpe ratio after 2026-12-15 is not above zero, or if the rule fails the deflated Sharpe ratio. The range estimate of the spread is unreliable (section 3), so test it also at a fixed spread of 15 basis points. `data_through: 2026-12-15`.
