---
ticker: HO
written: 2026-12-08T20:38:00Z
quarter: 2026Q4
data_through: 2026-12-07
driver: ""
summary: >-
  The NY Harbor ULSD future, the main US futures price for diesel and heating oil. Our
  copy has daily bars from 2000, but Yahoo joins front-month contracts with no adjustment.
  So the returns hold roll jumps that no one could trade, and a calendar pattern in this
  series is suspect. The grade also changed in 2013.
sources:
  - https://www.eia.gov/todayinenergy/detail.php?id=11211
  - https://www.eia.gov/todayinenergy/detail.php?id=68264
  - https://www.eia.gov/outlooks/steo/
  - https://www.eia.gov/outlooks/steo/report/petro_prod.php
  - https://www.eia.gov/outlooks/steo/release_schedule.php
  - https://www.eia.gov/petroleum/supply/weekly/schedule.php
  - https://www.barchart.com/futures/quotes/HOZ27/profile
  - https://finance.yahoo.com/markets/commodities/articles/benchmark-diesel-sets-record-futures-142020903.html
  - https://www.emiratesnbdresearch.com/en/articles/ceasefire-prompts-sharp-sell-off-in-oil
  - https://www.tacenergy.com/news-and-views/market-talk/fuel-markets-pull-back-amid-hormuz-standoff-and-tight-diesel-supplies
  - https://energynewsbeat.co/crude-oil/oil-crashed-your-diesel-didnt/
  - https://commoditynews.morgandowney.com/news/2026-12-08
  - https://www.rigzone.com/news/opec_buys_time_but_market_wont_wait-30-nov-2026-185196-article/
  - "Suenaga, H., & Smith, A. (2011). Volatility Dynamics and Seasonality in Energy Prices: Implications for Crack-Spread Price Risk. The Energy Journal, 32(3). Read as the draft at https://webarchive.ucr.edu/economics.ucr.edu/wp-content/uploads/2019/10/Smith-paper-for-2-24-10-seminar.pdf"
---

## 1. What it is

`HO` is the NY Harbor ULSD future on NYMEX, part of CME Group. ULSD is ultra-low sulfur diesel. The contract is still often called heating oil, and it kept its old code. It is the main US futures price for diesel and heating oil, which are both distillate fuels.

**The grade changed in 2013.** Until then the contract allowed up to 2,000 parts per million of sulfur. From the May 2013 contract it requires ULSD, with less than 15 parts per million. The US Energy Information Administration (EIA) expected slightly higher prices after the change. So the history joins two different fuels.

**Contract.** One contract is 42,000 US gallons (1,000 barrels), priced in dollars a gallon. There is a contract for every month. The tick is $0.0001 a gallon, or $4.20 a contract. A contract stops trading on the last business day of the month before its delivery month. It settles by delivery in New York Harbor. CME's own pages did not load for this report. The tick and the delivery terms come from a search extract of Barchart's profile. The last trading day comes from that extract and from Suenaga and Smith's paper.

**Size, liquidity and costs.** At the last stored close of $3.3412, one contract is worth about $140,000. That is large for a small account. A search extract of CME's rulebook also shows a smaller, cash-settled micro contract, which the registry does not have. The median day of the last 252 bars traded about 42,800 contracts. `ibkr-us-futures` (`open_familyoffice/costs/costs.py`) charges $0.85 a contract. Its notes say that exchange and clearing fees may be extra. A position held through a month end also pays for a roll: one contract sold and the next one bought.

**Tax (`open_familyoffice/costs/tax.py`).** These are the model's rules for a gain on a future:

- **US (2026):** Section 1256. The model taxes 60% of the gain at the long-term rate and 40% at the short-term rate, whatever the holding period.
- **UK (2026/27):** the capital gains rate, after the yearly exemption.
- **Australia (2026-27):** the net capital gain is income. A contract lives for months, so a trade rarely reaches the 12 months that the discount needs.
- **New Zealand (2026-27):** every gain and loss is income.
- **UAE (2026):** no personal tax on gains.

The harness does not cover tax on short positions, so a long-short result is before tax.

## 2. Who runs it

Not yet researched, see #2434. The next renewal of this report fills in this section.

## 3. The data

The one registered source is `yahoo-finance`, symbol `HO=F`: 6,596 daily bars from 2000-09-01 to 2026-12-07. No gap is longer than 7 days, and the longest is 5.

- **The roll is the main fault.** Yahoo puts one front-month contract after another, with no adjustment, and does not state the roll day (#464). When two contracts have different prices, the switch looks like a return. No one could earn or lose it.
- **The fault is visible in the tails.** Five of the ten worst days are the first session of a month: 2015-03-02, 2003-03-03, 2026-02-02, 2022-11-01 and 2022-05-02. A contract expires at the end of the month, so these are the days when a switch is most likely. On four of them `CL` moved by 2.2% or less, while `HO` fell by 12% to 18%. The standard deviation of a first session is 3.65%, against 2.29% for other days. This is strong evidence of roll jumps, but the store has no single contracts to prove it.
- **The last two bars are not full sessions.** The store has a bar for Sunday 2026-12-06 with 279 contracts. Its bar for 2026-12-07 has 162 contracts and a close of $3.3412. A market page on 8 December implies a previous price of $3.366. So treat the last close as an early quote, not as a settlement.
- **Thin bars:** 15 bars have no volume, and 20 have fewer than 500 contracts.
- **Splits, dividends and survivorship:** a future has no split or dividend. The contract is alive, so its own history has no survivorship bias.

**What our copy cannot show, and better sources:**

- **Single contracts and a stated roll** (`norgate-futures`, Norgate Data, paid, about $270 a year, high): they would remove the roll jumps and give the futures curve.
- **Quotes** (`databento-cme`, Databento, paid, about $199 a month, medium): they would measure the spread on a trade and on a roll. Its history starts in June 2010.
- **Positions of traders in this contract** (CFTC Commitments of Traders, free, medium): `cftc-cot` covers 13 futures, and `HO` is not one of them. It is the cheapest gap to close.
- **Gasoline futures** (`RB=F`, Yahoo, free, medium): the registry has crude but not gasoline. The usual refining margin needs all three.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py HO` through 2026-12-07. They describe the past and test nothing. They all include the roll jumps of section 3, so they are not the returns of a trader who held the contract.

- **Return and risk:** the series rose 4.80% a year, at a volatility of 37.61%. Its Sharpe ratio over bills was 0.26 ± 0.20.
- **Largest loss:** 85.13%, from 2008-07-03 to 2020-04-27. It recovered 680 days after the low.
- **Shape:** the skew is −0.35 and the kurtosis 8.60, against 3 for a normal distribution. The tail exponents are 2.91 ± 0.16 for losses and 2.97 ± 0.16 for gains. Both tails are heavy.
- **Autocorrelation:** returns show none at lags 1, 5 and 21 (−0.012, −0.013 and −0.007, standard error 0.012). Absolute returns do (0.219, 0.204 and 0.128), so volatility clusters.
- **Day of the week:** Monday has the lowest mean (−0.217% ± 0.074%). Wednesday (+0.161% ± 0.067%) and Thursday (+0.166% ± 0.062%) have the highest. These are 2.4 to 2.9 standard errors from zero, in a table of 17 means that nobody chose in advance. Monday's mean is still −0.20% without the first sessions of a month, so the roll does not explain it alone.
- **Month of the year:** no month is two standard errors from zero. June has the highest ratio (+0.159% ± 0.091%), and November the lowest mean (−0.150% ± 0.102%). The start of the heating season was not a good time to hold this series.
- **Market conditions:** the mean was +0.068% ± 0.039% in condition 1 and −0.110% ± 0.202% in condition 3. The daily standard deviation was 2.015% in condition 1 and 3.403% in condition 3.
- **Benchmarks:** the correlation with SPY is 0.173, with a beta of 0.34 ± 0.04. With GLD it is 0.143, with AGG −0.032 and with BTC-USD 0.035.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The events below happened at the same time as the moves. The report did not test that they caused them. The events of 2020 and 2022 are general knowledge, and no source was read for them.

| Date | HO | CL | Event at the time |
| --- | ---: | ---: | --- |
| 2022-03-09 | −21.93% | −12.13% | A reversal after the rise that followed Russia's invasion of Ukraine |
| 2020-04-21 | −18.12% | n/a | The day after the front crude contract closed below zero |
| 2015-03-02 | −17.90% | −0.34% | First session of the month: probably a roll |
| 2003-03-03 | −17.51% | −1.97% | First session of the month: probably a roll |
| 2020-03-09 | −16.05% | −24.59% | The price war between Saudi Arabia and Russia |
| 2026-04-08 | −14.94% | −16.41% | A two-week ceasefire between the US and Iran, with a conditional reopening of the Strait of Hormuz |
| 2026-02-02 | −13.74% | −4.71% | First session of the month: a roll may be part of it |
| 2022-03-08 | +13.15% | +3.60% | The rise on the day before the worst day above |

**2026.** The year's lowest close was $2.0567 on 2026-01-07. The highest was $5.2620 on 2026-09-15, which is also the highest in the whole series. FreightWaves reports the same figure as the record settlement. The last close is 37% below it. Six of the 28 largest daily moves that this report listed (14 up and 14 down) came in March and April 2026 alone.

## 5. What drives it

1. **Crude oil.** Crude is the raw material, so its price sets most of the level. The large moves of March 2020 and April 2026 came in both.
2. **The refining margin, or crack spread.** This is the price of the fuel less the price of crude. It moves on its own when refineries or fuel trade are short. TAC Energy reports that the margin over WTI passed $104 a barrel on 2026-08-19, a record. A market page showed about $60 on 2026-12-08.
3. **Stocks.** Low stocks leave little to absorb a shock. The EIA said on 2026-10-07 that it expected US distillate stocks about 11% below their five-year average in the fourth quarter. A news site, citing EIA data, gives 99.3 million barrels for the week to 2026-10-30. It calls that the first reading below 100 million since May 2003.
4. **Exports and world supply.** US distillate exports rose 20% in the first seven months of 2026, and much of the increase went to Europe. The EIA names low world refinery runs, mostly in the second quarter, as a cause of the low US stocks. It also reports continuing production outages in the Middle East.
5. **Refinery runs.** US refineries ran at 96% of capacity in November 2026, a record for that month. The EIA expects high distillate margins to keep runs high through March.
6. **Weather.** Demand for heating oil peaks in winter, mostly in the Northeast. Only about 3% of US homes heat mainly with it, so diesel demand matters too.

**Literature.** Reviews that the project has:

- [Facts and Fantasies about Commodity Futures](../literature/commodity-futures-facts.md) (Gorton and Rouwenhorst, 2006): the long-run premium of a broad commodity index.
- [Carry](../literature/carry.md) (Koijen, Moskowitz, Pedersen and Vrugt): returns must come from traded contracts. A seasonal curve can also distort the carry of a commodity.
- [The Goldman roll](../literature/goldman-roll.md) (Mou, 2011): trades ahead of the index roll.
- [Value and Momentum Everywhere](../literature/value-momentum-everywhere.md) (Asness, Moskowitz and Pedersen, 2013): the source of one strategy below.

Two papers have no review yet:

- **#2274:** Suenaga and Smith (2011) model crude, gasoline and heating oil contracts together. This report read the abstract, introduction and data section of a draft, whose data run from 1984-12-01 to 2006-12-31. The short-horizon variance of the crack spread is twice as large late in the season of peak demand as in the season of low demand. The authors also warn that a spliced front-month series distorts the price dynamics. Ours is such a series.
- **#1486:** Gorton, Hayashi and Rouwenhorst (2013) study the fundamentals of commodity futures returns. The issue was already open, and this report did not read the paper.

## 6. What the project knows

Three strategies use `HO`, as one of 16 commodity futures. All compare with cash, which earned 1.8% a year. No portfolio uses it. The numbers are from the records of 2026-12-08 in `backtests/`.

| Strategy | Rule | Net return a year | Net Sharpe | Largest loss | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `commodity-futures-same-season-broad` | Each month, long the four contracts with the best past returns in the next three calendar months, short the four worst | +0.9% | −0.00 | −39.6% | **rejected** |
| `commodity-futures-same-season-inverse-vol` | The same signal across all 16 contracts, at equal risk | −0.7% | −0.28 | −26.3% | **rejected** |
| `commodity-futures-value-momentum` | Each quarter, weights by the combined rank of five-year value and 12-1 momentum | +2.0% | +0.07 | −39.3% | **rejected** |

All three failed the deflated Sharpe ratio (0.178, 0.014 and 0.628, against 0.95) and StepM. All three also carry the harness's warning that unadjusted rolls put untradable jumps in the returns. The source's sample ends in July 2011. The seasonal strategies' Sharpe ratios were positive up to then (+0.71 and +0.21) and negative after it (−0.09 and −0.17).

Two lessons matter for `HO`:

- **A calendar pattern in a spliced series is suspect.** The futures curve of a seasonal fuel has a seasonal shape, so its roll jumps can repeat each year.
- **A weekly stock report did not help in crude.** `crude-eia-report-drift-hourly` traded `CL` after the EIA's weekly report and was **rejected**, with a Sharpe ratio of −2.04. It did not test `HO` or the distillate number.

**Earlier draws.** `draw-1207205142` and `draw-1208172640` listed `HO` among their suggested tickers. The first led to `commodity-futures-value-momentum`. `draw-1208203240`, this one, is the first research draw for `HO`.

## 7. This quarter

Known events from 2026-12-08 to the end of 2027Q1 (2027-03-31):

- **Contract expiries:** the rule in section 1 gives 2026-12-31 (January contract), 2027-01-29 (February), 2027-02-26 (March) and 2027-03-31 (April). These dates are worked out from the rule, not read from CME's calendar. Expect a possible roll jump in our series near each one.
- **The EIA's weekly petroleum report:** Wednesdays at 10:30 Eastern Time. Two releases move to Thursday at 12:00: 2027-01-21 and 2027-02-18. The page lists no change for Christmas or New Year.
- **The EIA's monthly outlook:** 2027-01-12, 2027-02-09 and 2027-03-09. The December edition came out on 2026-12-08. It forecasts Brent at $85 a barrel in 2027, after $96 in 2026, and retail diesel at $4.66 a gallon, after $5.21.
- **OPEC+:** on 2026-11-29 the group put off its decision on 2027 production to 2027-06-06, or earlier if the market permits. Talks with its consultants should end by the end of March 2027.
- **The Strait of Hormuz:** this has no date. News about it moved the price by more than 10% in a day in 2026.
- **Winter:** stocks are low as the heating season starts, so a cold spell in the Northeast could move the front contract more than usual.

This report found no notice of a change to the contract or of a delisting.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`. Each one also needs an answer to the roll jumps first, because a spread between two spliced series keeps the jumps of both.

- **Fade a wide refining margin.** Each month, compare the price of `HO` in dollars a barrel, less `CL`, with its own mean over the past year. Short `HO` and buy `CL` when the margin is far above the mean, and do the reverse when it is far below. Source: Suenaga and Smith (2011, #2274), whose long-horizon shocks to the margin are much smaller than the short-horizon ones. That suggests that part of a shock fades, but the futures curve may already price it. Test it on single contracts with a stated roll. Refuted if the net Sharpe ratio is not above zero after 2006, or if it fails the deflated Sharpe ratio. `data_through: 2026-12-07`.
- **Hold heating oil against crude when distillate stocks are low.** Each week, compare `WPSR-DISTILLATE` with its mean for the same week in the past five years. Hold `HO` long and `CL` short while stocks are well below it. Source: the EIA's link between low stocks and high margins (section 5), and the paper in #1486, which needs its review first. Refuted if the spread's mean return in low-stock weeks is not above its mean in other weeks after costs. `data_through: 2026-12-07`.
- **Cut the size of a heating oil position late in winter.** Hold the same position as a rule with a fixed size, but scale it down in the months when the paper's variance is highest. Source: Suenaga and Smith (2011, #2274). This is an idea about risk, not return. Refuted if the scaled rule's largest loss and volatility, at the same mean exposure, are not lower than the fixed rule's after 2006. `data_through: 2026-12-07`.
