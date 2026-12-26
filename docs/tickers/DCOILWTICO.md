---
ticker: DCOILWTICO
written: 2026-12-26T19:10:00Z
quarter: 2026Q4
data_through: 2026-12-22
driver: ""
summary: >-
  FRED's daily spot price of West Texas Intermediate crude oil at Cushing, in dollars a barrel.
  Nobody can trade it. It holds almost the same news as the crude future, but it comes out once a
  week, and some of its values are later corrected. Strategies read it as a filter on oil
  shares, a gas exporter and cotton. None of them beat holding the asset.
sources:
  - "Registry dataset fred, series DCOILWTICO (10,340 daily values, 1986-01-02 to 2026-12-22, with ALFRED's vintages from 2011-04-07)"
  - "Registry dataset fred, series T10YIE and GASREGW"
  - "Registry dataset yahoo-finance, symbols CL=F, HO=F, NG=F, USO, XOM, CVX, SPY and CADUSD=X"
  - "Registry dataset macro-calendar, series wpsr.crude and wpsr.cushing"
  - registry/tickers/DCOILWTICO.yaml
  - registry/datasets/fred.yaml
  - registry/graphs/all.json
  - open_familyoffice/store/vintages.py
  - open_familyoffice/rules/interpreter.py
  - open_familyoffice/storage/suspect_data.py
  - "backtests/*.json for the units in section 6"
  - "scripts/ticker_news.py CL, run on 2026-12-26 for the sessions in section 7"
  - "CL.md, sections 1, 3 and 7, for the future, its rolls and the calendar ahead"
  - "HO.md, sections 4 and 7, for the dated news of 2020, 2022 and 2026"
  - papers/dependency-graph/README.md
  - docs/literature/oil-shocks-stock-market.md
  - docs/literature/striking-oil-equity-predictability.md
  - docs/literature/oil-and-stock-markets.md
  - docs/literature/oil-price-shocks-volatility.md
  - docs/literature/commodity-futures-fundamentals.md
  - docs/literature/oil-natural-gas-weak-tie.md
---

## 1. What it is

`DCOILWTICO` is the spot price of West Texas Intermediate (WTI) crude oil at Cushing, Oklahoma, in US dollars a barrel (`registry/tickers/DCOILWTICO.yaml`). A spot price is for oil itself, near today's date. The future `CL` is a price for oil delivered in a later month.

**It is close to the future, but not the same.** From 2000 to 2023 the median distance between the two was a few cents in most years. Since 2024 the spot price has stood above the future, by a median of $0.88 in 2024, $0.69 in 2025 and $1.56 in 2026. Section 3 shows why some of that distance looks like error.

**No rolls.** The series has no contract that expires. So it has none of the jumps of `CL` when Yahoo moves to the next contract ([CL](CL.md), section 3). But nobody earns its changes. A holder of futures also pays or earns the gap at each roll.

**No venue, cost or tax.** The registry marks the series `tradable: false`. The nearest registered holdings are the future `CL` and the fund `USO`, which holds front-month futures.

**Release.** FRED posts one batch of values a week. The store marks most batches as known from the start of a Thursday, UTC. Section 3 gives the delay.

**Method, seasonal adjustment and revisions.** This run was unattended and read no document on how the price is assessed. The store shows no sign of a seasonal adjustment. It does hold corrections (section 3).

## 2. Who runs it

Not applicable. The series is untradable. FRED, of the Federal Reserve Bank of St. Louis, publishes it (section 1).

## 3. The data

The one registered source is `fred`, symbol `DCOILWTICO`: 10,340 daily values from 1986-01-02 to 2026-12-22. The numbers block finds no gap over seven days. The longest is five.

- **The values are old when they arrive.** Since 2012, the median value became known 7 days after its date. At 14:30 UTC on a Wednesday, the newest known value is typically 9 days old. On a Thursday it is 3 days old. Until early August 2026 a batch usually ended with Monday's value. Since the batch of 2026-08-13 it has ended with Tuesday's, so the newest value is a day fresher.
- **Some batches came very late.** Seventeen values from 2024-05-31 to 2024-06-25 took 16 to 41 days. A few single days around holidays took over 50, such as 2019-11-29 with 104.
- **The first 62% of the history has no true release date.** ALFRED's first vintage is 2011-04-07. It holds 6,373 values, up to 2011-04-05. For those the harness estimates the release, as the value's date plus the usual lag for its weekday (`open_familyoffice/store/vintages.py`).
- **It is corrected.** Of the 10,340 dates, 33 have had more than one value. Most are from September to December 2011. Three groups matter more:
  - **March 2020:** the first values for 2020-03-18 to 2020-03-23 were each the value of the day before. FRED corrected them on 2020-04-02. The vintage of 2020-04-23 brought the errors back, and that of 2020-04-30 removed them again.
  - **2021-09-27:** the value went from 73.43 to 75.54 a week later.
  - **October 2026:** the values for 2026-10-12 to 2026-10-14 were cut by $3.74 to $5.57 in the vintage of 2026-10-22. The next point says why the cut looks wrong.
- **Some recent values look wrong.** The spot price should move with the future. In these cases it did not:

| Date | Spot | `CL`, unadjusted | Spot less `CL` | Same gap on the days around it |
| --- | ---: | ---: | ---: | --- |
| 2026-09-25 | 85.23 | 92.41 | −7.18 | +1.27 the day before, +6.77 the next |
| 2026-10-12 | 94.99 | 93.74 | +1.25 | +6.88 on 2026-10-09 |
| 2026-10-13 | 95.39 | 94.14 | +1.25 | the first value, 100.86, gave +6.72 |
| 2026-10-14 | 96.34 | 95.09 | +1.25 | +6.74 on 2026-10-15 |

  This is an inference from the gaps. No source here says that they are errors. If it is right, three of the largest moves in section 4 and the quarter's largest rise are partly errors.

- **The negative value.** The value of 2020-04-20 is −36.98, the only one at or below zero. A percentage change that starts or ends there means nothing. The rule grammar's `return` refuses a start of zero, but not one below zero (#1090). So a 63-value return read at 2020-07-20 is −210%, although the price rose. The same fault falls on 2020-05-19 for 21 values and on 2020-10-16 for 126.
- **The harness uses it to check `CL`.** `open_familyoffice/storage/suspect_data.py` lists it as a peer of the future, so an error in either can raise a question about the other.

**What our copy cannot show, and better sources:**

- **A price known the same day** (`CL`, already registered, free, high): its return moves with that of the spot price. The correlation is 0.92 over one day and 0.99 over 21 values. It needs no wait of a week. Its roll is adjusted in the harness.
- **Brent spot** (FRED, free, medium): it would show whether a move is about world oil or about Cushing (#3337).
- **The curve** (`norgate-futures`, paid, high): single contracts would show whether the spot price's premium is real, because the nearest contracts would show it too.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py DCOILWTICO` through 2026-12-22. The levels by date, the largest moves and the links come from the same store. They describe the past and test nothing. The block gives changes in dollars, not in percent, because one value is below zero.

- **Level:** the mean is $49.00 and the median $44.67. The high is $145.31, on 2008-07-03. The low is −$36.98, on 2020-04-20, and the lowest value above zero is $8.91, the day after. On 2026-12-22 it was $86.64, higher than on 86% of the days.
- **Changes:** the mean change is 0.0059 a day, and the standard deviation 1.5485. Leaving out the days next to a negative price, the daily percentage volatility is about 2.7%, or 43% a year.
- **Largest fall:** $182.29, from 2008-07-03 to 2020-04-20. The price has not gone back to its high.
- **Shape:** the skew is −2.26 and the kurtosis 245.02, against 3 for a normal distribution. Two days make most of that. Without 2020-04-20 and 2020-04-21, the kurtosis is 20.9. The tail exponents are 2.21 ± 0.10 for falls and 2.49 ± 0.11 for rises, so large moves are common on both sides.
- **Autocorrelation:** −0.117 at lag 1, against a standard error of 0.010. This also comes mainly from April 2020, when a fall of $55.29 was followed by a rise of $45.89. Without those two days it is −0.034. The size of the change correlates at 0.406, 0.254 and 0.235 at lags 1, 5 and 21, so wild spells last.
- **Calendar:** no weekday's mean is as much as two standard errors from zero. November has the lowest monthly mean, −0.117 ± 0.047. It is one of 17 means on one history.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y`. The standard deviation is highest in condition 2, 2.122, and lowest in condition 4, 1.056. No mean is more than one standard error from zero. So turbulence in stocks and dollar moves in oil are different things.
- **Benchmarks:** the correlation is 0.130 with `SPY`, 0.155 with `GLD`, −0.054 with `AGG` and 0.031 with `BTC-USD`.
- **Dependency graph:** the latest build holds the series and finds no usable edge into or out of it.

**The links change with the period.** The table gives the correlation of the daily percentage change with the other asset's return on the same day. For `T10YIE` it uses the change in the rate.

| Period | `CL` | `XOM` | `CVX` | `HO` | `NG` | `CADUSD` | `T10YIE` | `SPY` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2000 to 2007 | 0.89 | 0.21 | 0.27 | 0.75 | 0.32 | 0.21 | 0.17 | −0.02 |
| 2008 to 2013 | 0.93 | 0.43 | 0.49 | 0.78 | 0.22 | 0.47 | 0.38 | 0.40 |
| 2014 to 2019 | 0.96 | 0.47 | 0.50 | 0.80 | 0.10 | 0.44 | 0.35 | 0.26 |
| 2020 to 2022 | 0.91 | 0.38 | 0.33 | 0.54 | 0.10 | 0.28 | 0.19 | 0.16 |
| 2023 to 2026 | 0.96 | 0.57 | 0.52 | 0.74 | 0.08 | 0.15 | 0.34 | −0.04 |

`CADUSD` starts in September 2003 and `T10YIE` in January 2003. The series here are the raw closes, with no adjustment for `CL`'s rolls.

- **Oil and stocks have no stable link.** The correlation with `SPY` was 0.40 from 2008 to 2013, and is about zero since 2023.
- **Oil shares now follow oil more than before.** `XOM` went from 0.21 to 0.57.
- **Natural gas went its own way.** The link with `NG` fell from 0.32 to 0.08.

**Regimes and the largest moves.** The data give the dates. The causes come from `HO.md`, where it names one.

- **1986 to 1999, low:** the price stayed between $10.25 and $41.07. The peak was on 1990-10-11. On 1991-01-17 it fell 33.4%, the largest percentage fall between two prices above zero.
- **2000 to 2008, the climb:** it rose from under $30 to $145.31, and ended 2008 at $44.60.
- **2011 to mid-2014, high:** it was mostly between $75 and $113. It was $107.95 on 2014-06-20.
- **Late 2014 to 2016, the slump:** it fell to $26.19 on 2016-02-11.
- **2020, the collapse:** `HO.md` names the price war between Saudi Arabia and Russia for the fall of 24.5% on 2020-03-09. The value of −$36.98 came on 2020-04-20.
- **2022, the spike:** it reached $123.64 on 2022-03-08, after Russia's invasion of Ukraine (`HO.md`), and fell $14.83 the next day.
- **2026, the wildest year in dollars since 2020:** it went from $56.01 on 2026-01-07 to $114.58 on 2026-04-07. The next day it fell $18.41, on a ceasefire between the US and Iran (`HO.md`). It was at $70.56 at the end of June and $97.18 at the end of September.

The largest falls in dollars after 2020-04-20 are −18.41 (2026-04-08), −14.83 (2022-03-09), −14.76 (2008-09-23), −10.94 (2026-03-10) and −10.77 (1991-01-17). The fall of 10.65 on 2026-09-25 comes next, and section 3 doubts it. After the rebound of 2020-04-21, the largest rises are +18.56 (2008-09-22), +14.14 (2026-09-28, also in doubt), +11.33 (2026-04-02) and +10.58 (2008-06-06).

**Hindsight.** The regimes above were drawn after the fact, from the finished chart. No rule could have named them at the time.

## 5. What drives it

- **Stocks of oil.** Gorton, Hayashi and Rouwenhorst find that low stocks go with higher later returns on commodity futures ([review](../literature/commodity-futures-fundamentals.md)). When oil is scarce, having it now is worth more than having it later. Then the spot price rises above the future. The EIA's weekly report gives the stocks of the whole country (`WPSR-CRUDE`) and those at Cushing (`WPSR-CUSHING`), where this price is set.
- **Supply and demand shocks.** Kilian and Park split oil moves into supply shocks, world demand shocks and precautionary demand shocks ([review](../literature/oil-shocks-stock-market.md)). The price alone can't tell them apart. The changing link with `SPY` in section 4 fits that view, but does not test it.
- **War and policy.** The news of 2020, 2022 and 2026 in section 4 moved the price by a large amount in one day.

**What the price is said to drive:**

- **Stocks.** Jones and Kaul find that US stocks react to oil shocks through real cash flows ([review](../literature/oil-and-stock-markets.md)). Driesprong, Jacobsen and Maat find that a rise in oil forecasts lower stock returns a month later ([review](../literature/striking-oil-equity-predictability.md)). Sadorsky finds that oil's volatility also hurts stocks ([review](../literature/oil-price-shocks-volatility.md)).
- **Consumer prices.** The project's first dependency graph found that crude oil, both spot and future, forecasts consumer prices ([paper](../../papers/dependency-graph/README.md)). Two methods agreed on it. The later build has no usable edge for this series (section 4), so treat it as weak.
- **Natural gas.** Ramberg and Parsons find a tie between oil and gas that shifts over time ([review](../literature/oil-natural-gas-weak-tie.md)). Section 4 shows the daily link fading.

**Literature still to review.** This run read no web page. Each of these has an open issue, so this report opened none:

- **#4344:** Baumeister, Kilian and Zhou, on whether product spreads forecast the price of oil.
- **#1517:** Ye and Karali (2016), on what stock reports tell crude futures.
- **#2585:** Ferraro, Rogoff and Rossi (2015), on oil and exchange rates.

## 6. What the project knows

No unit trades `DCOILWTICO`: it is untradable. Nine strategies read it. The numbers come from `backtests/` on 2026-12-26. Returns are net of costs and before UK tax.

| Strategy | Rule | Span | Return a year | Sharpe | Benchmark's Sharpe | Largest loss | Null p | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `xom-oil-demand-shock-regime` | Each week, `XOM` while oil and `SPY` both rose over 63 values | 1993–2026 | +2.0% | +0.01 | +0.43 | −62.4% | 0.99 | **rejected** |
| `xom-oil-equity-lead-lag` | Each week, `XOM` while oil rose over 21 and 63 values | 1986–2026 | +2.9% | +0.04 | +0.46 | −38.2% | 0.99 | **rejected** |
| `xom-refining-crack-margin-regime` | Each week, `XOM` in its own uptrend while `HO` beat oil over 63 values | 2000–2026 | −1.7% | −0.31 | +0.38 | −59.1% | 1.00 | **rejected** |
| `pbr-wti-oil-lead-lag` | Each week, `PBR` while oil rose over 21 values | 2000–2026 | +2.0% | +0.10 | +0.39 | −76.4% | 0.92 | **rejected** |
| `pbr-wti-crude-trend` | Each week, `PBR` in its own uptrend while oil rose over 63 values | 2001–2026 | −0.6% | −0.06 | +0.39 | −65.9% | 0.98 | **rejected** |
| `pbr-xom-cointegration-reversion` | Each week, `PBR` after it lagged `XOM`, while oil rose over 126 values | 2000–2026 | −1.9% | −0.19 | +0.39 | −72.2% | 0.98 | **rejected** |
| `shel-oil-crack-refining-proxy` | Each week, `SHEL` in its own uptrend while retail gasoline beat oil | 1990–2026 | −0.2% | −0.23 | +0.35 | −47.4% | 1.00 | **rejected** |
| `lng-oil-gas-spread-regime` | Each week, `LNG` in its own uptrend while oil beat `NG` over 126 values | 2001–2026 | +3.9% | +0.20 | +0.63 | −54.0% | 0.94 | **rejected** |
| `cotton-follows-crude-quarter` | Each month, `CT` while oil rose over 63 values | 2000–2026 | −4.9% | −0.22 | −0.15 | −84.8% | 0.79 | **rejected** |

Each rule holds bills when its condition fails. The benchmark is the same asset bought and held. The null p-value compares each rule with random spells in the market of the same total length. A small one says that the rule chose its days better than chance.

What they found:

- **A rise in oil did not say when to hold an asset.** Every null p-value is at least 0.79, so none of the rules chose better days than chance. For the eight on shares, it is at least 0.92.
- **Each rule on shares did worse than its asset.** They held shares on 25% to 54% of the days, and each had a lower Sharpe ratio than its benchmark.
- **The link in section 4 is within the same day.** `XOM` moved with oil at 0.57 since 2023. But over the whole history, today's change in oil has a correlation of 0.002 with `XOM`'s return the next day. The rules read a price that is days old, so little was left for them.
- **One rule used it for the lack of a roll.** `hyg-crude-oil-slump-exit` read `CL` and named this series as the untried alternative, because `CL`'s adjusted price falls by more than the spot price in a glut.

**Portfolios.** No portfolio holds any of the nine.

**Rules on crude itself** read `CL`, `USO` or the EIA's stocks, not this series. [CL](CL.md) and [WPSR-CRUDE](WPSR-CRUDE.md) list them.

**Graphs.** The series was one of the 33 members of the first dependency graph. That paper dropped a link from `CL` to this series, because it came only from the delay of FRED's release. The build of 2026-12-15 holds it among 292 members.

**Earlier draws.** `draw-1216195731` gave the cotton rule. The other eight came from the deep dives on `PBR`, `XOM`, `LNG` and `SHEL`, not from draws. This draw, `draw-1226190036`, is the first research draw on the series.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-22 the price fell from $97.18 to $86.64, or 10.8%. It rose first, to $110.01 on 2026-10-19. Then it fell to $77.73 on 2026-12-15, and gained 11.5% in the last five values.

The table gives ten of the largest moves. The returns of `CL` come from `scripts/ticker_news.py CL`, against `SPY`, and are not adjusted for rolls. This run read no outside source, so it names an event only where the project's data date one.

| Session | What the project's data show | Change in spot | `CL` that session | Less `SPY` |
| --- | --- | ---: | ---: | ---: |
| 2026-10-15 | The EIA's weekly report: US stocks down 8.6 million barrels | +8.37 | +3.03% | +2.74% |
| 2026-10-23 | No dated event | +5.45 | +3.82% | +4.34% |
| 2026-10-26 | No dated event | −4.47 | −1.46% | −2.17% |
| 2026-11-02 | No dated event | −7.50 | −7.36% | −6.88% |
| 2026-11-04 | The EIA's weekly report: US stocks down 0.9 million barrels | −7.91 | −8.29% | −9.95% |
| 2026-11-09 | No dated event | −3.97 | −4.38% | −6.75% |
| 2026-11-23 | A roll of `CL` to the next contract | −6.17 | −4.54% | −9.25% |
| 2026-12-01 | No dated event | +3.95 | +4.87% | +4.03% |
| 2026-12-11 | No dated event | −4.75 | −5.75% | −6.00% |
| 2026-12-17 | No dated event | +3.57 | +4.05% | +0.74% |

- **The rise of 2026-10-15 is partly an error, or looks like one.** The spot price rose 8.7% and the future 3.0%. The first value for the day before was 101.91, and the correction cut it to 96.34 (section 3). From the first value, the rise is $2.80, or 2.7%.
- **The spot premium came and went.** The median distance above `CL` was $6.40 in October, $3.54 in November and $1.88 in December to date. From 2011 to 2023 it was near zero in most years.
- **Stocks at Cushing were low and rose a little.** They went from 24.3 million barrels in the report of 2026-09-30 to 27.6 million on 2026-10-21, and were at 25.5 million on 2026-12-23 (`WPSR-CUSHING`). US stocks fell from 427.3 to 409.8 million by 2026-11-04, and were at 423.3 million on 2026-12-23 (`WPSR-CRUDE`).
- **Retail gasoline fell all quarter.** `GASREGW` went from $4.47 a gallon on 2026-09-28 to $3.32 on 2026-12-21, a larger fall than that of oil.
- **OPEC+:** on 2026-11-29, a Sunday, the group put off its decision on 2027 production (`HO.md`). The spot price fell $0.67 on 2026-11-30.
- **Sentiment:** not applicable. `gdelt` has no series for `DCOILWTICO`.

### Ahead

From 2026-12-22 to the end of 2027Q1 (2027-03-31):

- **Weekly batches.** The next should hold the values to 2026-12-29. A batch usually counts as known from a Thursday. In the past, holiday weeks often came later.
- **The EIA's weekly report:** usually Wednesday at 10:30 ET. `HO.md` gives two releases that move to Thursday at 12:00 ET: 2027-01-21 and 2027-02-18.
- **The EIA's monthly outlook:** 2027-01-12, 2027-02-09 and 2027-03-09 (`HO.md`).
- **OPEC+:** talks with its consultants should end by the end of March 2027, before the decision of 2027-06-06 (`HO.md`).
- **The rules, on the value of 2026-12-22:** the price is 1.1% below its value 21 values before and 7.2% below that of 63 values before. It is 21.3% above that of 126 values before. So `xom-oil-demand-shock-regime`, `xom-oil-equity-lead-lag`, `pbr-wti-oil-lead-lag`, `pbr-wti-crude-trend` and `cotton-follows-crude-quarter` would all hold bills.
- **Corrections:** FRED could still correct the values of 2026-09-25 and 2026-10-12 to 2026-10-14. That would change the 63-value return in the weeks when one of them is its start. This report knows of no planned change to the series.

## 8. Ideas

These are ideas to test, not edges. Each comes after a read of the whole history, so it counts as a trial when an explore draw builds it. Nine rules on the direction of this price have failed. So none of these holds an asset only because oil rose.

- **Read the future in place of the spot price.** Rerun `xom-oil-equity-lead-lag` with `CL` as the signal, which is known the same day. It joins that rule's family. This tests whether the delay of up to 9 days killed the rule, or the claim was wrong. Source: the delay in section 3, and Driesprong, Jacobsen and Maat ([review](../literature/striking-oil-equity-predictability.md)). Refuted if the net Sharpe ratio is not above that of `XOM` bought and held. The next-day correlation of 0.002 in section 6 is a reason for doubt. `data_through: 2026-12-22`.
- **Leave stocks after a rise in oil that stocks did not share.** Each month, hold `SPY`, but hold bills if `CL` rose and `SPY` fell over the last 63 sessions. That pair stands for a supply or precautionary shock. Source: Kilian and Park ([review](../literature/oil-shocks-stock-market.md)), whose sample ends in December 2006. Refuted if the net Sharpe ratio after 2006 is not above that of `SPY`. Also refuted if a rule that reads only the fall in `SPY` does as well, because then oil adds nothing. `data_through: 2026-12-22`.
- **Forecast retail gasoline from crude, for contracts on consumer prices.** First regress the weekly change in `GASREGW` on the changes in `CL` over the four weeks before. Then use the forecast in the family of `kalshi-cpi-gasoline-month-momentum`, which reads gasoline's own past. Source: the link from oil to consumer prices in the project's [paper](../../papers/dependency-graph/README.md). Refuted if the forecast error, out of sample, is not below that of a forecast from gasoline's own past changes. `data_through: 2026-12-22`.
- **Hold crude while the spot price is above the future.** Each week, hold `CL` while the median of spot less `CL` over the last 21 known values is above $1, else bills. A premium for oil now is a sign of low stocks. Source: Gorton, Hayashi and Rouwenhorst ([review](../literature/commodity-futures-fundamentals.md)), published in 2013. Refuted if `CL`'s mean weekly return in premium weeks is not above that in other weeks, after costs. The premium is rare before 2024 and some of it may be error, so the test has little power. The curve from single contracts would be a better signal. `data_through: 2026-12-22`.
