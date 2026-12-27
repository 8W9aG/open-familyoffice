---
ticker: USO
written: 2026-12-27T07:15:51Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  The United States Oil Fund, a US-listed fund that holds front-month WTI crude oil futures. It
  gives a stock account the return of crude futures, with the cost or gain of each roll inside its
  price. That price has lost three quarters of its value since 2006, although crude itself is
  higher, and it almost doubled in 2026. No rule that trades it alone has worked here, and before
  2024 the harness charges it a spread that looks far too wide.
sources:
  - registry/tickers/USO.yaml
  - registry/datasets/yahoo-finance.yaml
  - registry/datasets/alpha-vantage-intraday.yaml
  - registry/datasets/gdelt.yaml
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/spreads.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/offshore_funds/__init__.py
  - open_familyoffice/storage/suspect_data.py
  - "Registry dataset yahoo-finance, series USO (5,211 daily bars, 2006-04-10 to 2026-12-24), and series CL=F and SPY"
  - "Registry dataset alpha-vantage-intraday, series USO (hourly bars of the regular session, 2006-04-10 to 2026-12-24)"
  - "Registry dataset macro-calendar, series wpsr.crude (EIA Weekly Petroleum Status Report)"
  - "Registry dataset cftc-cot, series legacy.CL (to 2026-12-18)"
  - "scripts/ticker_news.py USO, run on 2026-12-27 for the sessions in section 7"
  - "backtests/*.json for the units in section 6"
  - "CL.md, sections 1, 3 and 7, for the future, its rolls and the calendar ahead"
  - "HO.md, sections 4 and 7, for the dated news of 2020, 2022 and 2026"
  - "DCOILWTICO.md, section 7, for the stocks at Cushing"
  - docs/literature/commodity-futures-facts.md
  - docs/literature/commodity-futures-fundamentals.md
  - docs/literature/goldman-roll.md
  - docs/literature/carry.md
  - docs/literature/time-series-momentum.md
  - docs/literature/etf-arbitrage-non-fundamental-demand.md
---

## 1. What it is

`USO` is the United States Oil Fund. It holds front-month WTI crude oil futures (`registry/tickers/USO.yaml`). A share trades like a stock, so the fund gives a stock account the return of the future `CL`. The holder needs no futures account, and one share cost $136.02 on 2026-12-24, against about $81,000 for one contract of `CL`.

**The roll is inside the price.** A future expires, so the fund must sell the near contract and buy a later one. When the later contract costs more (contango), a long roll loses. When it costs less (backwardation), it gains. The price of crude in the news shows neither. Section 4 shows how large the difference is.

**What this report can't say about the fund.** This run was unattended and read no prospectus. So it does not give the fund's fee, its roll days, its benchmark contract or its holdings. The registry's "front-month" is a summary. Section 3 shows days in 2020 when the fund did not move like the front contract in our store.

**Venue, hours and liquidity.** The shares list on NYSE Arca in US dollars, and the registry marks the venue as regulated. Our bars hold the regular session, 09:30 to 16:00 ET. Crude futures trade for most of the day, so much of the fund's move comes as a gap at the open. The median day of the last 252 bars traded about 6.0 million shares, or $765 million.

**Costs.** The fee model is `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`): $0.005 a share with a $1.00 minimum. At $136.02 that is about 0.4 basis point. The spread is the problem:

- **From 2024-01-01, a stand-in of 9.13 basis points is registered** (#4485, 2026-12-27). No page that we could read states the fund's own spread, so this is the 95th percentile of S&P 500 stocks' quoted spreads. It is probably too high. #4506 asks for a measured one.
- **Before 2024, the harness uses an estimate** from the daily high, low and close (`open_familyoffice/costs/spreads.py`). Over the fund's life its median is 68 basis points. For 2024 to 2026 it was 76, and 154 for November 2026.
- **That is mostly volatility.** The module's own notes say that the estimate can't find a spread that is small next to the bar's volatility. A fund that trades $765 million a day should cost far less.

**Tax (`open_familyoffice/costs/tax.py`).** The store holds no distribution from the fund, so all of its return is a gain.

- **US (2026):** the model taxes the fund like a share. It uses income rates on gains held a year or less, and the long-term rate after that. The project's notes say that a commodity pool such as `USO` is a partnership for US tax (`open_familyoffice/offshore_funds/__init__.py`). The model has no rule for that, so its US figure may be wrong.
- **UK (2026/27):** the fund is not on HMRC's list of reporting funds. So the model treats it as an offshore fund, and taxes a gain as income at the holder's marginal rate. The yearly exemption does not apply. A loss is still a capital loss.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income. A book of foreign shares over NZD 50,000 at cost is under the FIF rules (`open_familyoffice/costs/nz_fif.py`).
- **UAE (2026):** no personal tax on gains.

## 2. Who runs it

`USO` is a fund, so the skill asks for its manager. No file in this repo names the fund's sponsor, manager or trustee, and this unattended run read no outside page. So this report leaves them out. The next renewal should take them from the fund's annual report. The futures that it holds trade on NYMEX, part of CME Group (`registry/tickers/CL.yaml`).

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | 5,211 daily bars from 2006-04-10 | No net asset value, holdings or shares outstanding |
| `alpha-vantage-intraday` | Hourly bars of the regular session, from 2006-04-10 | No bars before 09:30 or after 16:00 ET |
| `gdelt` | No series for `USO` | No news count or sentiment for the fund |

- **Gaps:** no gap is longer than 7 days. The longest is 5, from 2006-12-29 to 2007-01-03. Each daily bar has a day of hourly bars.
- **The reverse split:** on 2020-04-29 eight old shares became one new share. The store holds the split, and earlier prices are scaled to match. So the first close of $544.16 was about $68 at the time. The highest close, $939.84 on 2008-07-14, was about $117.
- **Distributions:** none in the store, so the close and the adjusted close agree.
- **Survivorship:** the fund still trades, so its own history has no survivorship bias. A study of oil funds as a group would need the ones that closed.
- **Timing:** the daily close is at 16:00 ET. The bar of `CL` closes later, so a comparison of the two on one day has some error.
- **The fund and the front contract parted in April 2020.** The table shows it. The returns of `CL` are adjusted for rolls:

| Session | `USO` | `CL` |
| --- | ---: | ---: |
| 2020-04-20 | −10.93% | closed at −$37.63, so it has no return |
| 2020-04-21 | −25.07% | −45.21%, from 2020-04-17 |
| 2020-04-22 | −10.68% | +5.03% |
| 2020-04-23 | +5.18% | +19.74% |
| 2020-04-27 | −14.79% | −24.56% |
| 2020-04-29 | +5.63% | +22.04% |
| 2020-04-30 | +6.22% | +25.10% |

- **What that suggests.** For the rest of 2020 the fund moved about 0.68% for each 1% in `CL`, against 0.87% before March 2020 and 0.86% since 2023. That fits a fund that held contracts further out for a time. It is an inference from the returns, because the store has no holdings.
- **A check on `CL`:** the harness uses `USO` as a peer when it checks odd bars of the future (`open_familyoffice/storage/suspect_data.py`).

**What our copy can't show, and better sources:**

- **A quoted spread** (the issuer's page, free, high): see section 1 and #4506.
- **The fund's daily holdings and shares outstanding** (the issuer's site, free, high): they would show which contracts it holds and when it rolls. They would also show the flow of money in and out.
- **Single contracts** (`norgate-futures`, paid, high): they would split the fund's return into the move of crude and the roll.
- **The net asset value** (the issuer's site, free, medium): it would show when the shares trade above or below the value of the futures.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py USO` through 2026-12-24. The yearly returns and the comparisons with `CL` come from the same store. They describe the past and test nothing.

- **Return and risk:** the fund lost 6.48% a year, at a volatility of 37.26%. Its Sharpe ratio over bills was −0.04 ± 0.22.
- **Largest loss:** 98.19%, from 2008-07-14 to 2020-04-28. It has not recovered. From that low the price has risen almost eightfold, and it is still 86% below its high.
- **Shape:** the skew is −0.54 and the kurtosis 11.92, against 3 for a normal distribution. The tail exponents are 2.86 ± 0.18 for losses and 2.78 ± 0.17 for gains, so both tails are heavy.
- **Autocorrelation:** returns show almost none at lags 1, 5 and 21 (0.002, 0.005 and 0.027, standard error 0.014). Absolute returns do (0.272, 0.254 and 0.169), so a wild spell tends to last.
- **Day of the week:** Monday has the lowest mean (−0.174% ± 0.082%) and Thursday the highest (+0.115% ± 0.069%). `CL` and `HO` show the same low Monday, but the three move together, so that is one observation and not three.
- **Month of the year:** no month is two standard errors from zero. November is the lowest (−0.191% ± 0.118%) and June the highest (+0.117% ± 0.099%).
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y`. The mean was +0.010% ± 0.040% in condition 1 and −0.117% ± 0.165% in condition 4. Condition 3 holds only 93 days, with a daily standard deviation of 5.122%. No mean is reliably different from zero.
- **Benchmarks:** the correlation is 0.320 with `SPY`, with a beta of 0.62 ± 0.05. It is 0.156 with `GLD`, −0.081 with `AGG` and 0.045 with `BTC-USD`.
- **Dependency graph:** the latest build has no usable edge.

**What the roll did.** The table compares the fund with two versions of `CL`. The price is the front contract as quoted, which nobody can earn. The adjusted series takes out the jump at each roll, so it is near the return of a trader who rolled (`CL.md`, section 3).

| Period | `USO` | `CL`, adjusted for rolls | `CL`, price |
| --- | ---: | ---: | ---: |
| 2009 | +18.7% | +47.8% | +77.9% |
| 2015 | −46.0% | −40.7% | −30.5% |
| 2016 | +6.5% | +4.0% | +45.0% |
| 2020 | −67.8% | −38.9% | −20.5% |
| 2022 | +29.0% | +20.9% | +6.7% |
| 2026, to 2026-12-23 | +98.8% | +68.9% | +41.6% |
| 2006-04-10 to 2026-12-23 | −74.7% | −59.8% | +18.3% |
| 2020-04-30 to 2026-12-23 | +619% | +573% | +331% |

- **In a glut, the fund lost far more than crude.** In 2009 and 2016 crude rose a lot, and a holder of the fund got little of it.
- **In a shortage, it gained more.** In 2022 and 2026 the fund beat the price of crude by a wide margin.
- **So the fund is a bet on the price and on the shape of the curve.** Over its whole life the price of crude rose and the fund lost three quarters of its value.

**The link with shares changes.** The correlation of daily returns with `SPY` was 0.46 from 2006 to 2013 and 0.33 from 2014 to 2019. It was 0.18 in 2021 and 2022, and −0.01 since 2023. The one figure of 0.320 hides that.

**Some of the largest moves.** This run read no outside source. So it names a cause only where `HO.md` gives one, and `HO.md` read no source for the events of 2020 and 2022.

| Session | Return | Note |
| --- | ---: | --- |
| 2020-03-09 | −25.32% | The price war between Saudi Arabia and Russia (`HO.md`) |
| 2020-04-21 | −25.07% | The session after the front contract closed below zero |
| 2020-03-18 | −17.51% | |
| 2020-04-27 | −14.79% | |
| 2020-03-16 | −13.07% | |
| 2022-03-09 | −11.66% | A reversal after the rise that followed Russia's invasion of Ukraine (`HO.md`) |
| 2026-04-08 | −9.78% | A two-week ceasefire between the US and Iran (`HO.md`) |
| 2020-04-02 | +16.67% | |
| 2020-04-03 | +15.46% | |
| 2020-03-19 | +14.01% | |
| 2026-03-06 | +12.94% | |
| 2019-09-16 | +12.15% | |

**Regimes**, drawn after the fact from the finished chart:

- **2006 to mid-2008, the climb:** the fund peaked on 2008-07-14, then lost 56.3% in 2008 as a whole.
- **2009 to mid-2014, flat for the holder:** crude recovered, and the fund did not.
- **2014 to 2016, the slump:** it lost 42.4% in 2014 and 46.0% in 2015.
- **2020, the collapse:** it lost 67.8%, with 33 days of moves over 5%.
- **2021 to 2024, a partial recovery:** it rose 64.7% in 2021 and 29.0% in 2022.
- **2026, the wildest year since 2020:** it closed at $67.79 on 2026-01-07 and at $169.53 on 2026-10-23. It had 26 days of moves over 5%, and a volatility of 52%.

## 5. What drives it

- **The price of crude.** The fund's daily correlation with `CL` was between 0.89 and 0.96 in each period that this report checked. So what moves `CL` moves the fund. [CL](CL.md), section 5, covers the supply shocks, OPEC+ and positions.
- **Stocks and the curve.** Gorton, Hayashi and Rouwenhorst find that low stocks go with higher later returns on commodity futures ([review](../literature/commodity-futures-fundamentals.md)). When stocks are low, the curve tends to backwardation, and the fund gains at each roll. `WPSR-CRUDE` and `WPSR-CUSHING` give the EIA's weekly stocks.
- **Carry.** Koijen, Moskowitz, Pedersen and Vrugt define carry as the return if prices stay unchanged. They find that it predicts returns in commodities too ([review](../literature/carry.md)). For this fund, the carry is the roll.
- **The long-run premium.** Gorton and Rouwenhorst found a premium on a broad basket of futures from 1959 to 2004 ([review](../literature/commodity-futures-facts.md)). That premium belongs to a basket. One fund on one commodity lost money over its 20 years.
- **The cost of a known roll.** Mou finds that index investors lost to traders ahead of their roll from 2000 to 2010 ([review](../literature/goldman-roll.md)). A large fund with known roll days could pay the same cost. Bessembinder, Carrion, Tuttle and Venkataraman (2016) study predictable trades, and #4484 asks for its review. This run did not read it.
- **Flows into the fund.** Creations and redemptions of a fund can carry demand that is not news ([review](../literature/etf-arbitrage-non-fundamental-demand.md)). The store has no flow data for `USO`.
- **Trend.** Moskowitz, Ooi and Pedersen find trends across futures ([review](../literature/time-series-momentum.md)). The project's time-series momentum family holds `USO` as one leg of such rules (section 6).

**Other open reviews that bear on it:**

- Issues #1517 and #1377: what the EIA's stock reports tell oil prices.
- Issue #4344: product spreads and oil prices.
- Issue #4319: commodity futures ten years later.
- Issue #2394: index money and daily reversals.

## 6. What the project knows

Many strategies hold `USO`, and all but one are **rejected**. The numbers come from `backtests/` on 2026-12-27, before the rerun at the registered spread (#4485). It moved each Sharpe ratio by less than 0.1, and no verdict. Returns are net of costs and before UK tax.

**`USO` alone.** Each rule holds bills when it is out. The benchmark is `USO` bought and held, or bills for the two rules that hold for less than a day.

| Strategy | Rule | Return a year | Sharpe | Benchmark's Sharpe | Largest loss | Null p | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `uso-euro-inflation-easing` | Each month, hold while euro-area inflation is not speeding up | +3.2% | +0.19 | −0.05 | −81.6% | 0.12 | **rejected** |
| `crude-stocks-momentum-uso-weekly` | Each week, hold while US crude stocks are below a year ago and the fund's 252-day return is positive | −3.0% | −0.14 | −0.00 | −75.9% | 0.71 | **rejected** |
| `crude-roll-yield-filter` | Each week, hold while its 63-day return beats that of `CL` | −8.1% | −0.30 | −0.04 | −97.1% | 0.97 | **rejected** |
| `crude-stocks-yoy-uso-weekly` | Each week, hold while US crude stocks are below a year ago | −7.7% | −0.30 | −0.04 | −92.2% | 0.91 | **rejected** |
| `crude-draw-uso-weekly` | Each week, hold after a fall in US crude stocks | −10.1% | −0.42 | −0.04 | −91.2% | 0.98 | **rejected** |
| `crude-stocks-change-uso-session` | On a report day, 11:30 ET to the close, against the change in crude stocks | −18.0% | −1.91 | bills | −98.4% | 1.00 | **rejected** |
| `crude-overnight-uso` | Each night, from the close to 10:30 ET | −98.8% | −11.56 | bills | −100.0% | 1.00 | **rejected** |

The null p-value compares a rule with random spells in the market of the same total length. A small one says that the rule chose its days better than chance. None is below 0.05.

**With gold and silver, hourly.** `commodity-etf-turbulent-fall-exit-hourly` is the one **candidate**. It sells each of `GLD`, `SLV` and `USO` only while that fund is both turbulent and falling. Its Sharpe ratio was +0.43 against +0.30 for the three held, with a largest loss of 56% against 59%. `commodity-gold-rotation-spy-volatility-hourly` (+0.33) and `commodity-etf-vol-target-hourly` (+0.25) were rejected. So were the rules on the intraday trend, the same hour of the day, and the fading of shocks: `commodity-etf-intraday-momentum`, `commodity-etf-intraday-momentum-timed`, `commodity-etf-same-hour-periodicity`, `commodity-etf-hourly-shock-reversal`, `commodity-etf-intraday-shock-reversal`, `commodity-etf-shock-reversal-flat-night` and `commodity-etf-shock-reversal-midday`. Each of those seven lost money. `commodity-etf-intraday-momentum-rod` belongs to the same family, but it trades only gold and silver.

**In a basket of five or six commodity funds.** All were rejected:

- **By a macro signal:** `commodities-unless-unemployment-jumps` (+0.21), `commodity-etfs-dollar-falling-quarter` (+0.10), `commodities-industrial-production` (+0.03), `commodities-m2-liquidity-trend` (+0.02), `commodity-currencies-lead-commodities` (+0.01) and `commodities-while-unemployment-falls` (−0.17).
- **By a rank or by risk:** `commodity-etf-risk-parity-quarterly` (+0.30), `commodity-etf-vol-managed` (+0.23), `commodity-etf-low-volatility` (+0.03), `commodity-etf-skewness` (−0.21), `commodity-etf-relative-volatility` (−0.26), `commodity-etf-max-weekly` (−0.35) and `commodity-etf-mom-tom` (−1.32).
- **By trend:** `time-series-momentum-commodities-sma-capped` (+0.26), `time-series-momentum-long-commodities` (+0.24) and `time-series-momentum-commodities-long-short` (+0.16).

**In a trend rule across asset classes.** The time-series momentum family uses `USO` as its oil leg. All of these were rejected, though some had a higher Sharpe ratio than their benchmark. `time-series-momentum-long-slots-excess` has the highest, +0.75. The others are `time-series-momentum-etf`, `time-series-momentum-slow-weights`, `time-series-momentum-long-only`, `time-series-momentum-long-trend`, `time-series-momentum-long-capped`, `time-series-momentum-long-capped-trend`, `time-series-momentum-long-capped-risk`, `time-series-momentum-long-capped-risk-exit`, `time-series-momentum-long-capped-risk-fast`, `time-series-momentum-long-capped-risk-jump`, `time-series-momentum-long-capped-risk-sixth` and `time-series-momentum-long-slots-excess-jump`.

**Portfolios.** `commodities-monthly-four-signals-minvar` is a **candidate** (Sharpe +0.48 against +0.09). One of its members, `commodities-unless-unemployment-jumps`, holds `USO`. Three other portfolios have a member that names it, and all were rejected: `commodities-daily-tsmom-vix-equal`, `commodities-hourly-minvar` and `fx-monthly-five-rules-invvol`.

What the records say together:

- **The level or change of US crude stocks did not say when to hold the fund.** Four rules tried it, at a year, a week and a few hours. Their null p-values run from 0.71 to 1.00. The EIA's reports in the store go back to 1998, so each rule covers almost all of the fund's life.
- **The curve did not either, at the window tried.** `crude-roll-yield-filter` stayed in through falls, because the curve changed only after the price had dropped.
- **Costs count, and they are probably too high here.** `crude-overnight-uso` trades twice a day, so the spread decides its result. With the stand-in of 9.13 basis points from 2024 (#4485), no verdict changed: this rule's Sharpe ratio went from −11.56 to −11.46. Most of the cost falls before 2024, where the estimate stays (#4506).

**Earlier draws.** This is the first research draw on `USO`. Many explore draws in commodities and futures suggested it. Among those that built a rule on the fund alone are `draw-1203000053`, `draw-1203011023`, `draw-1203084300`, `draw-1209013018`, `draw-1209091107`, `draw-1212071814` and `draw-1218201413`. All of them were rejected. An open one, `draw-1225213454` (#4343), holds crude after heating oil outruns it, and it has no result on main yet.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-24 the fund fell from $145.66 to $136.02, or 6.6%. It first rose to $169.53 on 2026-10-23, its highest close of the year. Then it fell to $127.39 on 2026-12-15. To 2026-12-23 the fund was down 5.6%, and the quoted price of `CL` 10.1%. So the rolls still helped a holder.

This run read no outside source. It names an event only where the project's data or reports date one. The returns come from `scripts/ticker_news.py USO`, against `SPY`.

| Session | What the project's data show | Return | Less `SPY` |
| --- | --- | ---: | ---: |
| 2026-10-15 | The EIA's weekly report at 12:00 ET, during the session: US crude stocks down 8.6 million barrels | +2.44% | +2.16% |
| 2026-10-23 | The year's highest close. No dated event | +4.32% | +4.84% |
| 2026-11-02 | No dated event | −7.08% | −6.61% |
| 2026-11-04 | The EIA's weekly report at 10:30 ET, during the session: US crude stocks down 0.9 million barrels | −8.07% | −9.72% |
| 2026-11-09 | No dated event | −3.87% | −6.24% |
| 2026-11-23 | No dated event for oil. `SPY` rose 4.71% | −4.49% | −9.20% |
| 2026-11-30 | The first session after OPEC+ put off its decision on 2027 production, on Sunday 2026-11-29 (`HO.md`) | −0.22% | −0.85% |
| 2026-12-01 | No dated event | +4.42% | +3.59% |
| 2026-12-11 | No dated event | −5.47% | −5.73% |
| 2026-12-16 | The EIA's weekly report at 10:30 ET, during the session: US crude stocks down 2.1 million barrels | +3.89% | +2.78% |
| 2026-12-22 | No dated event | +3.37% | +3.75% |
| 2026-12-23 | The EIA's weekly report at 10:30 ET, during the session: US crude stocks up 0.8 million barrels | −3.59% | −4.38% |

- **A report on the same day is not a cause.** The worst day of the quarter, 2026-11-04, came with a small fall in crude stocks, which should help the price if it does anything.
- **Stocks of crude.** They fell from 427.3 million barrels in the report of 2026-09-30 to 409.8 million on 2026-11-04. They were back at 423.3 million on 2026-12-23 (`WPSR-CRUDE`). Stocks at Cushing were at 25.5 million barrels on that day, against 24.3 million on 2026-09-30 (`DCOILWTICO.md`).
- **Speculators sold.** Their net long in `CL` fell to 28,824 contracts in the report of 2026-12-18, the lowest since September 2010 (`COT-CL`).
- **Sentiment:** not applicable. `gdelt` has no series for `USO`.

### Ahead

From 2026-12-24 to the end of 2027Q1 (2027-03-31):

- **The futures' expiries:** 2027-01-20 (February contract), 2027-02-22 (March) and 2027-03-22 (April). `CL.md` works them out from the registry's rule. The fund must leave each contract before it expires. This report has no source for its own roll days.
- **The EIA's weekly report:** usually Wednesday at 10:30 ET. `HO.md` gives two releases that move to Thursday at 12:00 ET: 2027-01-21 and 2027-02-18.
- **The EIA's monthly outlook:** 2027-01-12, 2027-02-09 and 2027-03-09 (`HO.md`).
- **OPEC+:** talks with its consultants should end by the end of March 2027, before the decision of 2027-06-06 (`HO.md`).
- **The Strait of Hormuz:** this has no date. News about it moved oil by more than 10% in a day in 2026.
- **The fund:** the project's data hold no notice of a split, a closure or a change of rules. This run could not check for one.

## 8. Ideas

These are ideas to test, not edges. Each comes after a read of the whole history, so it counts as a trial. Simple rules on crude stocks, the curve and the hour have already failed (section 6).

- **Rerun the rules on `USO` at a measured spread before 2024 too.** This is a fix, not a new rule. #4485 did it from 2024 with a stand-in, and no verdict changed. #4506 asks for a measured spread and an earlier start. Source: section 1. Refuted, as a concern, if no verdict changes. `data_through: 2026-12-24`.
- **Use the fund as the crude leg of a trend rule, in place of `CL`.** `time-series-momentum` holds `CL`, whose series has a hole at the negative close of 2020 and a roll adjustment that also removes a night's move. Run it from 2006 with `USO` in that one slot, and nothing else changed. It joins that family. Source: `CL.md`, section 3, and [Time Series Momentum](../literature/time-series-momentum.md). Refuted if the net Sharpe ratio is not above that of the rule with `CL` over the same dates. `data_through: 2026-12-24`.
- **Follow the curve, but leave when the price falls.** Each week, hold `USO` while its 63-day return beats the change in the quoted price of `CL` and its own 252-day return is positive, else bills. `crude-roll-yield-filter` failed because it stayed in through falls, and the second condition addresses that. It joins that rule's family. Source: [Carry](../literature/carry.md), and the write-up of `crude-roll-yield-filter`. Refuted if, after `data_through`, its Sharpe ratio is not above that of the fund. Also refuted if the 252-day condition alone does as well, because then the curve adds nothing. `data_through: 2026-12-24`.
- **Trade ahead of the fund's own roll.** Hold the second contract long and the front contract short in the days before the fund rolls, and close the trade while it rolls. It needs the fund's roll days and single contracts (`norgate-futures`). Source: [The Goldman roll](../literature/goldman-roll.md), and the paper in #4484 once reviewed. Refuted if the spread's return on those days, net of four legs of costs, is not above zero after that paper's sample ends. `data_through: 2026-12-24`.
- **Flows into the fund as a signal against it.** Each week, hold bills after a week when the shares outstanding rose by more than a set amount, else `USO`. It needs the issuer's daily count of shares (section 3). Source: the review on [fund flows](../literature/etf-arbitrage-non-fundamental-demand.md), which studies demand that is not news. Refuted if `USO`'s mean return after such weeks is not below its mean after other weeks. `data_through: 2026-12-24`.
