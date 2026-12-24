---
ticker: CL
written: 2026-12-16T16:52:00Z
quarter: 2026Q4
data_through: 2026-12-15
driver: ""
summary: >-
  The WTI light sweet crude oil future on NYMEX, the main US price of crude oil. Our copy is
  Yahoo's front-month series from 2000, which the harness back-adjusts at each roll. Its
  history holds the negative close of April 2020 and the shocks of 2026. Every strategy in the
  project that holds or reads it is rejected, but the trend rule that holds it is a member of
  portfolios that are candidates.
sources:
  - registry/tickers/CL.yaml
  - registry/datasets/yahoo-finance.yaml
  - registry/datasets/macro-calendar.yaml
  - registry/datasets/cftc-cot.yaml
  - open_familyoffice/storage/futures_rolls.py
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - "Registry dataset yahoo-finance, symbol CL=F (6,610 daily bars from 2000-08-23 to 2026-12-15)"
  - "Registry dataset macro-calendar, symbols wpsr.crude and wpsr.release (EIA Weekly Petroleum Status Report)"
  - "Registry dataset cftc-cot, symbol legacy.CL"
  - "backtests/*.json for the units in section 6"
  - docs/tickers/HO.md
  - docs/tickers/COT-CL.md
  - docs/tickers/APA.md
  - docs/tickers/SLB.md
  - docs/tickers/CADUSD.md
  - docs/literature/commodity-futures-facts.md
  - docs/literature/carry.md
  - docs/literature/goldman-roll.md
  - docs/literature/time-series-momentum.md
---

## 1. What it is

`CL` is the light sweet crude oil future on NYMEX, part of CME Group (`registry/tickers/CL.yaml`). Its crude is West Texas Intermediate (WTI), so it is the main US price of crude oil. Other prices in the registry move with it, such as the heating oil future `HO` and the shares of oil producers like `APA`.

**Contract.** One contract is 1,000 barrels, priced in dollars a barrel. There is a contract for every month (`registry/tickers/CL.yaml`). A contract stops trading 3 business days before the 25th of the month before its delivery month. When the 25th is not a business day, it stops 4 business days before. So the December contract stopped on 2026-11-20, and the January 2027 contract stops on 2026-12-21. The registry gives this rule. This report read no CME page, so it gives no tick size or delivery terms.

**Size, liquidity and costs.** At the last stored close of $75.90, one contract is worth about $75,900. That is large for a small account. The median day of the last 252 bars traded about 281,000 contracts. `ibkr-us-futures` (`open_familyoffice/costs/costs.py`) charges $0.85 a contract, and its notes say that exchange and clearing fees may be extra. A position held through a roll also pays for a second trade: one contract sold and the next one bought.

**Tax (`open_familyoffice/costs/tax.py`).** These are the model's rules for a gain on a future:

- **US (2026):** Section 1256. The model taxes 60% of the gain at the long-term rate and 40% at the short-term rate, whatever the holding period.
- **UK (2026/27):** the capital gains rate, after the yearly exemption.
- **Australia (2026-27):** the net capital gain is income. A contract lives for about a month at the front, so a trade rarely reaches the 12 months that the discount needs.
- **New Zealand (2026-27):** every gain and loss is income.
- **UAE (2026):** no personal tax on gains.

The harness does not cover tax on short positions, so a long-short result is before tax.

## 2. Who runs it

Not applicable to people. `CL` is a future, and the exchange that lists it is NYMEX, part of CME Group (`registry/tickers/CL.yaml`). The exchange sets the contract's terms and the last trading day of section 1.

## 3. The data

The one registered source is `yahoo-finance`, symbol `CL=F`. The store has 6,610 daily bars from 2000-08-23 to 2026-12-15. No gap is longer than 7 days, and the longest is 5, from 2000-11-22 to 2000-11-27.

- **The roll.** Yahoo puts one front-month contract after another. It moves to the next contract after the last trading day of section 1. The harness finds that day from the rule in `registry/tickers/CL.yaml`, and back-adjusts the series by ratio on the first bar after it (#464, #2836, `open_familyoffice/storage/futures_rolls.py`). It scales every earlier bar by that bar's open over the last close. The numbers in section 4 use this adjusted series. The series has 315 roll bars.
- **The roll gap is real.** On a roll bar, the median gap from the last close to the open is 0.74%. On other bars it is 0.24%, about three times smaller. Without the adjustment, the standard deviation of a roll bar's return is 3.82%. With it, it is 2.32%, against 2.63% on other bars.
- **The adjustment also removes a real move.** The ratio is the open over the last close. So on a roll bar, it removes the night's real move as well as the gap between the contracts. A large night move on a roll bar then shows as a different return. On 2026-03-23 the unadjusted return was −10.36% and the adjusted −12.32%. On 2025-06-23 they were −8.57% and −12.17%.
- **The negative close.** The bar of 2020-04-20 closed at −$37.63. It was the last full session but one of the May 2020 contract, which stopped on 2020-04-21. A ratio means nothing on a price below zero. So the profile drops that bar, and its return from 2020-04-17 to 2020-04-21 is −45.21%, the worst in the series. A strategy that reads `CL` returns sees the same hole. `metals-weekly-reversal` left `CL` out for this reason (#1069).
- **Sunday bars.** From late November 2026, Yahoo gives a small bar stamped on a Sunday: 2026-11-29, 2026-12-06 and 2026-12-13. The bar of 2026-12-13 traded 2,723 contracts. The roll rule counts a Sunday bar as a session. So a Sunday bar in the three sessions before the 25th moves the roll one bar late. Then the real jump stays in the returns (#3275).
- **The last bars are not full sessions.** The bar of 2026-12-14 shows the same volume as the bar of 2026-12-11, 304,479 contracts, so some of its fields may be stale. The bar of 2026-12-15 traded 1,117 contracts. So treat its close of $75.90 as an early quote, not as a settlement.
- **Thin bars:** 13 bars have no volume, and 15 have fewer than 500 contracts.
- **Splits, dividends and survivorship:** a future has no split or dividend. The contract is alive, so its own history has no survivorship bias.

**What our copy can't show, and better sources:**

- **Single contracts and the curve** (`norgate-futures`, paid, high): they would give each contract's own price, the spread at each roll and the shape of the curve. Then the roll gap and the night's move would come apart. `crude-roll-yield-filter` had to infer the curve from `USO` against `CL`.
- **Quotes** (`databento-cme`, paid, medium): they would measure the spread on a trade and on a roll, and give long hourly bars. Yahoo keeps about 730 days of hourly bars (#1360).
- **Brent and gasoline futures** (Yahoo `BZ=F` and `RB=F`, free, medium): the registry has neither. Brent against WTI is the main spread between world and US crude, and gasoline is the other half of the refining margin.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py CL` through 2026-12-15. They describe the past and test nothing. They use the back-adjusted series of section 3, so they are near the returns of a trader who rolled the front contract.

- **Return and risk:** the series rose 1.34% a year, at a volatility of 41.40%. Its Sharpe ratio over bills was 0.20 ± 0.19. The unadjusted price rose from $32.05 to $75.90 over the same years, so the rolls cost a large part of the price's rise.
- **Largest loss:** 97.73%, from 2008-07-03 to 2020-04-28. It has not recovered. The unadjusted price had its highest close, $145.29, on 2008-07-03.
- **Shape:** the skew is −0.66 and the kurtosis 27.43, against 3 for a normal distribution. The days of March and April 2020 make most of the kurtosis. The tail exponents are 2.76 ± 0.15 for losses and 2.70 ± 0.15 for gains, so both tails are heavy.
- **Autocorrelation:** returns show almost none at lags 1, 5 and 21 (−0.011, −0.008 and −0.024, standard error 0.012). Absolute returns do (0.243, 0.223 and 0.193), so volatility clusters, and a calm or wild month tends to go on.
- **Day of the week:** Monday has the lowest mean (−0.131% ± 0.077%), and Thursday (+0.162% ± 0.073%) and Friday (+0.173% ± 0.064%) the highest. Friday is 2.7 standard errors from zero, in a table of 17 means that nobody chose in advance. `HO`'s report shows the same low Monday, but the two futures move together, so this does not confirm it.
- **Month of the year:** no month is two standard errors from zero. February has the highest mean (+0.186% ± 0.109%) and November the lowest (−0.175% ± 0.111%). The means fall from spring to the year's end.
- **Market conditions** (four conditions fitted on VIXCLS and T10Y2Y): the mean was +0.041% ± 0.040% in condition 1 and −0.371% ± 0.255% in condition 3. Condition 3 holds 4.3% of the days, with a daily standard deviation of 4.310%, against 2.068% in condition 1.
- **Benchmarks:** the correlation with SPY is 0.200, with a beta of 0.43 ± 0.05. With GLD it is 0.155, with AGG −0.043 and with BTC-USD 0.047.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** These are the back-adjusted returns of single days. The report read no outside source for this draw, so it names a cause only where a file in this repo gives one.

| Date | Return | Note |
| --- | ---: | --- |
| 2020-04-21 | −45.21% | From 2020-04-17, over the negative close of 2020-04-20 (section 3) |
| 2020-03-09 | −24.59% | |
| 2020-04-27 | −24.56% | |
| 2020-03-18 | −24.42% | |
| 2026-04-08 | −16.41% | `HO.md` names a two-week ceasefire between the US and Iran, with a conditional reopening of the Strait of Hormuz |
| 2001-09-24 | −15.25% | |
| 2020-04-30 | +25.10% | |
| 2020-04-02 | +24.67% | |
| 2020-03-19 | +23.81% | |
| 2008-09-22 | +15.66% | |

Four of the ten largest falls and the six largest rises came in March, April and May 2020.

**2026.** The unadjusted price closed at $57.42 on 2025-12-31. Its lowest close of the year was $55.99 on 2026-01-07, and its highest $112.95 on 2026-04-07. March and April 2026 held nine days with moves of more than 7%, up and down. The price closed at $101.38 at the end of March, $69.50 at the end of June and $90.42 at the end of September.

## 5. What drives it

1. **Stocks of crude and the theory of storage.** When stocks are low, holders of crude value it now more than later. Then the curve slopes down (backwardation), and a long roll earns the gap. When stocks are high, the curve slopes up (contango) and a long roll pays it. Gorton, Hayashi and Rouwenhorst (2013) study this link across commodity futures (#1486, no review yet). The EIA's weekly report gives US commercial crude stocks (`WPSR-CRUDE`) and the stocks at Cushing, Oklahoma (`WPSR-CUSHING`). Section 3 shows why this matters for our series: the rolls cost a large part of the price's rise from 2000.
2. **Supply shocks and policy.** `HO.md` reports, from dated sources, that news about the Strait of Hormuz moved oil by more than 10% in a day in 2026. It also reports that on 2026-11-29 OPEC+ put off its decision on 2027 production to 2027-06-06.
3. **Speculators' positions.** The CFTC's weekly report gives the positions of each type of trader in `CL` (`COT-CL`, `COT-CL-DISAGG`). `COT-CL.md` describes them. The idea of hedging pressure is that hedgers pay speculators to take their risk (#1630, #2193, no reviews yet).
4. **Index investors.** The large commodity indices hold crude futures and roll them on fixed days. [The Goldman roll](../literature/goldman-roll.md) (Mou, 2011) finds that the calendar spreads moved on those days from 2000 to 2010. Da, Tang, Tao and Yang (2023) link index investing to the daily reversal of commodity returns (#2394, no review yet). `indexed-commodities-daily-reversal` tested it here (section 6).
5. **Links to other markets.** Driesprong, Jacobsen and Maat (2008) report that a rise in oil lowers later stock returns (#1557, no review yet). Ferraro, Rogoff and Rossi (2015) ask whether oil forecasts the Canadian dollar (#2585, no review yet). `CADUSD.md`, `APA.md` and `SLB.md` describe how those prices moved with `CL` in 2026.

**Literature.** Reviews that the project has:

- [Facts and Fantasies about Commodity Futures](../literature/commodity-futures-facts.md) (Gorton and Rouwenhorst, 2006): the long-run premium of a broad commodity index. The authors' follow-up finds a smaller premium after 2004.
- [Carry](../literature/carry.md) (Koijen, Moskowitz, Pedersen and Vrugt, 2018): carry, the return if prices stay unchanged, predicts returns in commodities too. Returns must come from contracts that someone could trade.
- [The Goldman roll](../literature/goldman-roll.md) (Mou, 2011): trades ahead of the index roll.
- [Time Series Momentum](../literature/time-series-momentum.md) (Moskowitz, Ooi and Pedersen, 2012): a 12-month trend rule, scaled by volatility, across futures. It is the source of `time-series-momentum`, the one rule that holds `CL` and is a member of candidate portfolios.

This report found no strong source to add that the open issues above do not cover, so it opened no literature issue.

## 6. What the project knows

The project has 24 strategies that hold or read `CL`. Each one is **rejected**. The numbers are from the records in `backtests/`, net of costs.

**Rules on crude oil alone, or on crude and heating oil:**

| Strategy | Rule | Net return a year | Net Sharpe | Largest loss |
| --- | --- | ---: | ---: | ---: |
| `crude-eia-report-drift-hourly` | After the EIA's weekly report, follow `CL`'s four-hour move to 16:00 ET | −12.4% | −1.95 | −32.1% |
| `crude-eia-report-fade-hourly` | After the same report, fade that move | −8.0% | −1.39 | −22.9% |
| `energy-futures-intraday-momentum` | Hold `CL`, `HO` and `NG` from 14:00 to 15:00 by the sign of their move since the last settlement | −48.0% | −7.71 | −80.0% |
| `crude-roll-yield-filter` | Hold `USO` while its 63-day return beats `CL`'s, else bills | −8.0% | −0.30 | −97.0% |
| `crack-spread-fade-ho-cl-daily` | Fade the `HO`–`CL` spread past 1.5 z-scores | −9.7% | −0.91 | −93.2% |
| `crack-spread-fade-ho-cl-stocks-daily` | The same, only when distillate stocks don't explain the stretch | +0.1% | −0.39 | −22.3% |
| `distillate-stocks-low-ho-cl-weekly` | `HO` long and `CL` short while distillate stocks are low | −2.2% | −0.29 | −41.8% |

**Rules that read `CL` to trade something else:** `nasdaq-futures-after-oil-falls` held `NQ` after a fall in `CL` (+1.2% a year, Sharpe +0.06). `cad-follows-crude-eia-reaction` held `CADUSD` by the sign of `CL`'s move after the EIA report (+3.7% a year against bills' +4.2%, Sharpe −0.43).

**Cross-sections and trends that hold `CL` as one of 4 to 16 futures:** `commodity-momentum`, `commodity-momentum-sixteen`, `commodity-value`, `commodity-futures-value-momentum`, `commodity-futures-same-month`, `commodity-futures-same-season`, `commodity-futures-same-season-broad`, `commodity-futures-same-season-inverse-vol`, `commodity-hedging-pressure`, `commodity-hedgers-weekly-trades`, `commodity-futures-bill-yield-cycle`, `commodity-futures-rising-bill-yield`, `commodity-futures-restrictive-policy`, `indexed-commodities-daily-reversal` and `time-series-momentum`. Their net Sharpe ratios run from −11.32 (`indexed-commodities-daily-reversal`) to +0.32 (`time-series-momentum`, +5.6% a year).

**Portfolios.** `time-series-momentum` is a member of portfolios whose verdict is better than its own. `futures-monthly-earning-families-hrp` is a **paper trade** (Sharpe +0.45). `hrp-long-trend-four-sleeves`, `inverse-volatility`, `futures-monthly-trend-sides-equal`, `hierarchical-risk-parity` and `shrunk-min-variance` are **candidates**, with Sharpe ratios from +0.31 to +0.61. Each other portfolio with a member that uses `CL` is rejected.

Three lessons matter for `CL`:

- **The weekly stock report gave no edge in the hours after it.** Both following and fading the move lost, in a short hourly sample from 2024.
- **The roll and the negative close hurt the cross-sections.** Their write-ups name the roll jumps of #464. The harness now adjusts each roll (#2836), but the negative close of 2020-04-20 still breaks a return in the adjusted series (section 3).
- **Crude adds to a trend book, not as a rule of its own.** The one unit that holds `CL` and helps a portfolio is the trend rule.

**Earlier draws.** Thirteen explore draws in futures, from `draw-1201221005` to `draw-1204101302`, listed `CL` among their suggested tickers. The first led to `commodity-momentum`, and `draw-1203101925` led to `commodity-futures-same-month`. This draw, `draw-1216164708`, is the first research draw for `CL`.

## 7. This quarter

### The quarter's news

From 2026-10-01 to 2026-12-15, the unadjusted price fell from $90.42 to $75.90, a fall of 16.1%. The back-adjusted series fell 12.7%. The gap is the two rolls of the quarter, on 2026-10-21 and 2026-11-23. The highest close of the quarter was $104.12 on 2026-10-30, and the lowest the last close.

This report read no outside source, so it lists only the events that the project's data or reports date. The returns come from `scripts/ticker_news.py CL`, against SPY, and are unadjusted.

| Session | What the project's data show | Return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-11-02 | The first session after the quarter's high close. No dated event in our data | −7.36% | −6.88% |
| 2026-11-04 | The EIA's weekly report came out at 10:30 ET, during the session, with crude stocks down 0.9 million barrels (`WPSR-CRUDE`) | −8.29% | −9.95% |
| 2026-11-09 | No dated event in our data | −4.38% | −6.75% |
| 2026-11-23 | A roll bar: the first session on the January contract | −4.54% | −9.25% |
| 2026-11-30 | `HO.md` dates the OPEC+ decision on 2027 production to 2026-11-29, a Sunday, so this was its first session | −1.02% | −1.65% |
| 2026-12-01 | No dated event in our data | +4.87% | +4.03% |
| 2026-12-11 | No dated event in our data. `APA.md` and `SLB.md` show both stocks down on the same day | −5.75% | −6.00% |

- **Crude stocks.** US commercial crude stocks fell from 427.3 million barrels in the report of 2026-09-30 to 409.8 million in the report of 2026-11-04. Then they rose each week to 424.6 million in the report of 2026-12-09 (`WPSR-CRUDE`). That level is near the mean of the same week in the last five years, 428.2 million.
- **Speculators.** The speculators' net long fell from 141,106 contracts in the report released on 2026-09-25 to 41,910 on 2026-12-11 (`COT-CL`). `COT-CL.md` calls this near its lowest level since 2010.
- **Sentiment:** Not applicable. `gdelt` has no series for `CL`.

### Ahead

Known events from 2026-12-16 to the end of 2027Q1 (2027-03-31):

- **Contract expiries:** the rule in section 1 gives 2026-12-21 (January contract), 2027-01-20 (February), 2027-02-22 (March) and 2027-03-22 (April). These dates are worked out from the rule, not read from CME's calendar. Our series rolls on the next session. A Sunday bar in the three sessions before the 25th would move the harness's roll one bar late (#3275).
- **The EIA's weekly report:** usually Wednesday at 10:30 ET (`registry/datasets/macro-calendar.yaml`). `HO.md` gives two releases that move to Thursday at 12:00: 2027-01-21 and 2027-02-18.
- **The EIA's monthly outlook:** `HO.md` gives 2027-01-12, 2027-02-09 and 2027-03-09.
- **OPEC+:** `HO.md` reports that the group's talks with its consultants should end by the end of March 2027, before its decision of 2027-06-06.
- **The Strait of Hormuz:** this has no date. News about it moved the price by more than 10% in a day in 2026.

This report found no notice of a change to the contract or of a delisting in the project's data.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial and splits at `data_through`.

- **Hold crude when stocks are low.** Each week, after the EIA's report, compare `WPSR-CRUDE` with its mean for the same week in the last five years. Hold `CL` long while stocks are well below that mean, else bills. This differs from `crude-roll-yield-filter`, which inferred the curve from `USO` and not from the stocks themselves. Source: the theory of storage, through Gorton, Hayashi and Rouwenhorst (2013, #1486), which needs its review first. Refuted if `CL`'s mean weekly return in low-stock weeks is not above its mean in other weeks, after costs. Also refuted if the rule fails the deflated Sharpe ratio. `data_through: 2026-12-15`.
- **Scale a crude position by its recent volatility.** Absolute returns stay correlated for at least 21 days (section 4). So size a long `CL` position by the inverse of its volatility over the last month, with a cap. Source: [Time Series Momentum](../literature/time-series-momentum.md), whose rule scales each future this way. This is an idea about risk, not return. Refuted if, at the same mean exposure, the scaled position's volatility and largest loss are not lower than a fixed position's from 2000 on. `data_through: 2026-12-15`.
- **Trade ahead of the index roll in crude.** On business days 5 to 9 of each month, hold the second contract long and the front contract short. Source: [The Goldman roll](../literature/goldman-roll.md) (Mou, 2011), whose sample ends in 2010. It needs single contracts (`norgate-futures`), because our series holds only the front month. Refuted if the spread's net return on those days is not above zero after 2010. `data_through: 2026-12-15`.
- **Skip the start of the week.** Monday has the lowest mean and Friday the highest (section 4), in a table that nobody chose in advance. Hold `CL` from Tuesday's close to Friday's close, and bills from Friday's close to Tuesday's close. Source: this report's own table only, so treat it as a weak idea. Refuted if, after `data_through`, the held days' mean return is not above the other days'. Also refuted if `NG` and the gasoline future show no such pattern. This report did not read them. `data_through: 2026-12-15`.
