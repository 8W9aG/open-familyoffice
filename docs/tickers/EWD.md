---
ticker: EWD
written: 2026-12-25T23:14:26Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  A US-listed fund of Swedish shares, quoted in dollars, with daily bars from 1996-03-18. It has
  moved with the US market but with more volatility, has twice lost more than two thirds of its
  value, and falls when the krona falls against the dollar. The strategies that hold it trade it
  as one of the country funds, and none of them beat simply holding those funds.
sources:
  - "Registry dataset yahoo-finance, series EWD (daily bars with dividends, 1996-03-18 to 2026-12-24)"
  - "Registry dataset yahoo-finance, series SPY, EFA, EWG, EDEN, ENOR, EFNL and EURUSD=X (daily bars, for the comparisons of sections 4 and 7)"
  - "Registry dataset fred, series DEXSDUS (kronor to one US dollar, to 2026-12-18) and IR3TIB01SEM156N (Sweden's three-month interbank rate, to November 2026)"
  - "Registry dataset macro-calendar, series fomc.statement, ecb.decision and the market.msci_review rule (registry/datasets/macro-calendar.yaml)"
  - "Registry dataset international-results (finals of the cups only; registry/datasets/international-results.yaml)"
  - "Registry dataset gdelt (no EWD series; registry/datasets/gdelt.yaml)"
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - registry/tickers/EWD.yaml
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/offshore_funds/__init__.py
  - open_familyoffice/withholding/__init__.py
---

## 1. What it is

`EWD` is the iShares MSCI Sweden ETF (`registry/tickers/EWD.yaml`). It is a US exchange-traded fund, and its name says that it holds Swedish shares and follows an MSCI index of them. It trades on NYSE Arca in US dollars, and the registry marks the venue as regulated. The registry gives it the team `Sweden`, so the football strategies map the Swedish national team to it. This unattended run read no page from the issuer or from MSCI. So this report gives no index rules, member count, weights, expense ratio or assets.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars in the store traded about 140,000 shares, or about $7.2 million. That is about a seventh of `EWG`'s dollar volume ([EWG](EWG.md)), so a large order costs more here. The registry has no quoted spread for `EWD`, so the harness estimates its spread from the bars' ranges. The fee model is `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`). An order pays $0.005 a share, with a $1.00 minimum. At the close of $51.72 on 2026-12-24, that is about 1.0 basis point. The model's default borrow fee applies to a short, because the repo has no borrow rate for this fund.

**Dividends.** In most recent years the store has two distributions, in June and in December. They vary much in size:

| Ex-date | Dollars a share | Share of the price |
| --- | ---: | ---: |
| 2022-06-09 | 0.993 | 2.72% |
| 2022-12-13 | 0.198 | 0.58% |
| 2023-12-20 | 0.953 | 2.39% |
| 2024-06-11 | 0.659 | 1.58% |
| 2025-06-16 | 1.010 | 2.22% |
| 2025-12-16 | 0.601 | 1.22% |
| 2026-06-15 | 1.194 | 2.31% |
| 2026-12-15 | 0.464 | 0.94% |

The store has no June distribution in 2023 and no December distribution in 2024. This report did not check whether the fund paid none or whether Yahoo left them out. A rule that reads closes without dividends sees a false fall of that size on each ex-date.

**Tax (`open_familyoffice/costs/tax.py`, `open_familyoffice/withholding/__init__.py`).** The model treats the fund as a share of a US company, except for its status as an offshore fund in the UK.

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching. `open_familyoffice/offshore_funds/__init__.py` gives `EWD` no period as a reporting fund, from HMRC's list. So a UK holder's gain is an offshore income gain. It is taxed as income at the holder's marginal rate, with no annual exempt amount.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income. A book of foreign shares over NZD 50,000 at cost is under the FIF rules.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the ticker is in US dollars, so the model takes its dividends as from the US. It withholds 0% for a US holder, 15% for the UK, Australia and New Zealand, and 30% for the UAE. Any Swedish tax on the dividends that the fund receives is paid inside the fund. The model does not see it, and this report has no source for its rate.

## 2. Who runs it

`EWD` is a fund, so this section names its manager and its index provider. Its registered name puts it in the iShares family and names MSCI as the index provider (`registry/tickers/EWD.yaml`). This unattended run read no prospectus and no page from either. So it gives no portfolio managers, no board, and no history of the index's rules. The next renewal, in an interactive run, can fill these in from the prospectus.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` (`EWD`) | Daily bars and dividends, from 1996-03-18 | No quotes, no net asset value, no holdings |
| `fred` (`DEXSDUS`) | Kronor to one US dollar, daily from 1971 | A noon rate in New York, released with a lag: the last value is for 2026-12-18 |
| `fred` (`IR3TIB01SEM156N`) | Sweden's three-month interbank rate, monthly from 1982 | A monthly mean from the OECD, not a policy decision |
| `gdelt` | No series for `EWD` | No news count or emotion for the fund |

- **History:** 7,744 bars from 1996-03-18 to 2026-12-24, with no gap over 7 days. The longest is 7 days, from 2001-09-10 to 2001-09-17, when NYSE closed from 11 to 14 September 2001 (`macro-calendar`, `market.holiday`).
- **Thin early bars:** this is the main fault. 123 bars have no volume, and the last of them is 2003-05-23. 480 bars have an equal high and low, 270 of them in 1996 and 1997, and the last is 2003-08-15. `EWG` has 107 such bars. Their closes can be stale. So the returns of the years to 2003 understate how closely the fund moved with other markets.
- **Splits and dividends:** the store shows no split. Section 1 gives the dividends and the two that may be missing.
- **Timing:** each bar is the close of the US session. The shares that the fund holds trade in Sweden. Our data has no record of that exchange's hours, so this report does not say how much of the US session they share. A fund return on one date can mix Swedish prices with US news that the Swedish market did not yet price.
- **Currency:** the fund's price is in dollars and its shares are in kronor. `DEXSDUS` is a noon rate and the fund's bar is a 16:00 close, so a daily split of the two parts is not exact. This report splits months only.
- **Survivorship:** the fund exists for the whole sample, so its own history has no survivorship bias. But the registry has no history of its holdings.

**What our copy cannot show, and better sources:**

- **Net asset value and premium** (the issuer's daily files, free, high). They would split a fund return into a Swedish part and a US-session part, and they would show which early closes were stale.
- **A Swedish index in kronor at its own close** (an exchange or index provider, key or paid, high): it would date each move to the session that made it.
- **The dates and decisions of Sweden's central bank** (the central bank, free, medium): `macro-calendar` holds the FOMC's and the ECB's dates, but not Sweden's.
- **The fund's holdings, as known then** (the issuer's daily files, free, medium): a test of the fund's sectors or its largest companies needs them.
- **Quotes and borrow rates** (Polygon.io or NYSE TAQ, paid, medium). Daily bars only estimate the spread, and at this volume the spread matters more than for the larger country funds.

## 4. How it behaves

The profile's numbers come from `scripts/ticker_profile.py EWD` through 2026-12-24. The comparisons by year, month and currency come from the same store. They describe the past and test nothing.

- **Return and risk:** the fund returned 8.48% a year over 30.8 years, at a volatility of 29.52%. Its Sharpe ratio over bills was 0.34 ± 0.18. `EWG`'s was 0.26 and `EWH`'s 0.22, in their reports.
- **Largest loss:** 74.18%, from 2000-03-03 to 2002-10-09. The recovery took 1,288 days from that low, to 2006-04-19. The second fall was almost as deep: 68.1%, from 2007-07-12 to 2009-03-05, recovered on 2011-04-21. Later falls were 37.2% (2020-02-12 to 2020-03-23) and 42.3% (2021-08-13 to 2022-09-26, recovered on 2025-02-18). The store's high in total return is 2026-08-25. On 2026-12-24 the fund was 3.9% below it.
- **Shape:** the skew is −0.06 and the kurtosis 8.92, against 3 for a normal distribution. The tail exponents are 2.64 ± 0.13 for losses and 2.58 ± 0.13 for gains. Both are below 3, so the tails are heavy.
- **Autocorrelation:** at lag 1 the daily return is −0.076, against a standard error of 0.011 for independent returns. So a day's move partly reverses the next day. The reversal is not only from the stale early bars: it was −0.035 in 1996 to 2005, −0.105 in 2006 to 2015 and −0.081 in 2016 to 2026. At lag 5 it is −0.008, and at lag 21 −0.036. Absolute returns show 0.270, 0.272 and 0.224 at lags 1, 5 and 21, so volatility clusters.
- **Calendar:** Tuesday has the highest daily mean (+0.091% ± 0.047%) and Monday the lowest (+0.013% ± 0.053%). April has the highest monthly mean (+0.178% ± 0.073%) and August the lowest (−0.058% ± 0.068%). These are the extremes of 17 means, so they are not evidence of a pattern.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y`. The daily mean was +0.087% ± 0.027% in condition 1 and +0.049% ± 0.031% in condition 2, which hold 75% of the days. It was −0.026% ± 0.113% in condition 3 and −0.000% ± 0.068% in condition 4. The daily standard deviation rose from 1.443% in condition 1 to 2.549% in condition 4.
- **Benchmarks:** the correlation with `SPY` is 0.692, with a beta of 1.06 ± 0.03. With `AGG` it is 0.004, with `GLD` 0.170 and with `BTC-USD` 0.213. The beta to `SPY` was not steady: 0.75 in 1996 to 2005, 1.39 in 2006 to 2015 and 1.00 in 2016 to 2026. The stale bars pull the first figure down.
- **Other funds, by month:** the correlation is 0.89 with `EFA` (303 months), 0.86 with `EWG` (368) and 0.77 with `SPY` (368). With the other Nordic funds, over 178 months from 2012, it is 0.83 with `EFNL`, 0.79 with `EDEN` and 0.74 with `ENOR`.
- **The krona:** the fund's monthly return has a correlation of 0.58 with the krona's monthly change against the dollar (368 months, `DEXSDUS`). Dividing the currency out leaves a return in kronor with a volatility of 19.9% a year, against 24.1% in dollars. The krona's own is 10.6%. The krona's change has a correlation of 0.39 with `SPY`. So the currency adds to a dollar holder's risk: it tends to fall when shares fall.
- **Dependency graph:** the latest build has no usable edge.

**Year by year.** In total return from the store, `EWD` beat `SPY` by most in 1999 (+63.1% against +20.4%), 2003 (+67.4% against +28.2%) and 2009 (+55.3% against +26.4%). It lagged by most in 2024 (−3.9% against +24.9%), 1997 (+10.4% against +33.5%), 2014 (−8.4% against +13.5%) and 2011 (−16.7% against +1.9%). In 2007 it lost 1.3% while `EWG` gained 33.7%. In 2026 to 2026-12-24 it gained 8.6%, against 9.8% for `SPY` and 7.1% for `EFA`.

**The largest moves.** The table has the ten worst days and the five best. "Not checked" means that this report read no source for that day.

| Date | EWD | SPY | At the time |
| --- | ---: | ---: | --- |
| 2008-10-15 | −13.65% | −9.84% | Not checked |
| 2020-03-16 | −12.08% | −10.94% | Not checked |
| 2008-09-29 | −12.07% | −7.84% | Not checked |
| 2008-12-01 | −11.85% | −8.86% | Not checked |
| 2020-03-12 | −11.66% | −9.57% | Not checked |
| 2016-06-24 | −10.96% | −3.59% | Not checked |
| 2009-02-17 | −10.17% | −4.28% | Not checked |
| 2011-08-04 | −9.74% | −4.68% | Not checked |
| 2008-11-19 | −9.59% | −6.41% | Not checked |
| 2001-03-12 | −9.36% | −4.28% | Not checked |
| 2008-10-13 | +12.26% | +14.52% | Not checked |
| 2008-10-28 | +12.65% | +11.69% | Not checked |
| 2001-09-24 | +12.83% | +3.52% | Not checked. One week after NYSE opened again on 2001-09-17 |
| 2008-11-13 | +12.87% | +6.23% | Not checked |
| 2008-11-24 | +13.28% | +6.93% | Not checked |

Eight of the fifteen days are from September to December 2008. On each of the ten worst days the fund fell more than `SPY`. The largest gap among them is 2016-06-24, when `EWG` also fell 9.79%.

## 5. What drives it

1. **The global equity market.** The beta to `SPY` is 1.06 and the monthly correlation with `EFA` is 0.89. The volatility is higher than the market's, so the fund carries the market's risk and more.
2. **The krona.** Section 4 shows that the currency is a large part of each month's move. The krona ranged from 5.83 to the dollar on 2008-04-22 to 11.35 on 2022-10-12. Menkhoff, Sarno, Schmeling and Schrimpf find momentum in currencies, mostly in minor ones with high costs ([Currency Momentum Strategies](../literature/currency-momentum.md)). The project has no spot rate of the krona that it can trade: `fx-g10-value-momentum` lists one under `wanted`.
3. **Swedish interest rates.** The three-month interbank rate fell to −0.79% in November 2016 and was 2.15% in November 2026 (`IR3TIB01SEM156N`). The registry has no dates for the decisions of Sweden's central bank, so this report can't tie the fund's days to them. Lucca and Moench find that US shares rise before the FOMC's statements ([The Pre-FOMC Announcement Drift](../literature/pre-fomc-drift.md)).
4. **Correlation in falls.** Longin and Solnik find that the correlation between equity markets rises in bear markets and not in bull markets ([Extreme Correlation of International Equity Markets](../literature/extreme-correlation.md)). The worst days of section 4 agree in outline: the fund fell with `SPY` on all ten. So `EWD` gives a US holder less diversification in a crash than its correlation of 0.692 suggests.
5. **Trend, value and cross-section.** Moskowitz, Ooi and Pedersen find time-series momentum in equity index futures ([Time Series Momentum](../literature/time-series-momentum.md)). Asness, Moskowitz and Pedersen find momentum and value across country indices ([Value and Momentum Everywhere](../literature/value-momentum-everywhere.md)). Koijen, Moskowitz, Pedersen and Vrugt find carry in equity indices ([Carry](../literature/carry.md)). The project tested the first three on the country funds, and none beat holding them (section 6).
6. **Football.** Edmans, García and Norli find that a loss by a national team lowers its country's index the next day ([Sports Sentiment and Stock Returns](../literature/sports-sentiment.md)). The project's test from 2005 did not find the effect (section 6).

**Literature.** Two open issues with no review yet bear on this fund. #2226 is Levy and Lieberman (2013), on the overreaction of country funds to US returns. #1927 is Antonacci, on dual momentum in US and non-US shares. This report opened no issue, because an unattended run can't check a new source.

## 6. What the project knows

Five strategies have `EWD` in their tickers, each as one of the 39 country funds. No portfolio names it. The table gives the net results recorded in `backtests/`, after costs and before UK tax.

| Strategy | Span of the record | Net return a year | Net Sharpe | Largest loss | Comparison | Verdict |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `country-etf-five-year-value` | 2001 to 2026 | 7.1% | 0.38 | 62% | buy and hold of the funds 8.2%, Sharpe 0.43 | **candidate** |
| `country-etf-momentum-12-1` | 1997 to 2026 | 5.6% | 0.27 | 62% | buy and hold of the funds 6.8%, Sharpe 0.33 | **rejected** |
| `time-series-momentum-countries` | 1997 to 2026 | 5.0% | 0.30 | 31% | buy and hold of the funds 6.9%, Sharpe 0.34 | **rejected** |
| `soccer-loss-short` | 1996 to 2026 | −3.8% | −1.01 | 74% | cash 2.4% a year | **rejected** |
| `soccer-loss-both-short` | 1996 to 2026 | −7.0% | −1.36 | 90% | cash 2.4% a year | **rejected** |

- **`country-etf-five-year-value`:** it holds the third of the funds that are cheapest against their price of five years ago, for a quarter. Its deflated Sharpe ratio was 0.970, over 0.95, so it is a candidate. But it failed StepM, the 50% drawdown cap and the test of excess over buy and hold after costs and tax.
- **`country-etf-momentum-12-1`:** it holds the third of the funds with the highest return from 12 months to 1 month before, in equal weights. Its deflated Sharpe ratio was 0.933, under 0.95. It also failed StepM and the drawdown cap.
- **`time-series-momentum-countries`:** it holds each fund whose 252-day return is positive, else bills, in the family `time-series-momentum`. It cut the largest loss to 31%, but its return and Sharpe ratio were below buy and hold. Its deflated Sharpe ratio was 0.103 over 39 trials.
- **The soccer strategies (`family: soccer-loss-both-short`):** each shorts country funds for one session after a cup match. Costs took 421% and 844% of the two rules' Sharpe ratios before costs. The paper [Does the Soccer Loss Effect Survive Out of Sample?](../../papers/soccer-loss-effect/README.md) did not find the source's effect from 2005. Its events hold 21 Swedish matches with a winner. The fund's mean abnormal return was +0.50% after the 12 losses and −0.08% after the 9 wins. That is the opposite sign to the source's effect, on far too few matches to mean anything.

The lesson for `EWD`: the country-fund rules that trade each month or quarter fail to beat holding the funds, and those that trade for one session fail on costs. No rule has yet tested `EWD`'s own daily reversal, or its currency part.

**Earlier draws.** `draw-1220131932` (equities, quarterly, explore) led to `country-etf-five-year-value`, which holds `EWD`. The draw's suggestions named `EWD` once, in a graph edge from the build of 2020-01-01: `TXN` leads it by three days. The strategy did not use the edge, because it trades each quarter. The latest build has no usable edge for `EWD` (section 4). `draw-1225230152`, this one, is the first research draw on it.

## 7. This quarter

### The quarter's news

This unattended run read no external page, so it gives no event about the fund itself, such as a change of index rules. The registered datasets give the following, from 2026-10-01 to 2026-12-24.

- **The fund against the market.** From the close of 2026-09-30 to 2026-12-24, `EWD` rose 4.46% in total return. `SPY` fell 2.63%, `EFA` 2.54% and `EWG` 0.17%. In October `EWD` rose 4.34% and `SPY` fell 0.91%. In November `EWD` fell 1.96% and `SPY` 3.02%. To 2026-12-24, December was up 2.11% for `EWD` and 1.32% for `SPY`. The other Nordic funds did not agree: `EDEN` rose 5.46%, `ENOR` 0.88%, and `EFNL` fell 8.53%.
- **The krona.** `DEXSDUS` rose from 9.997 kronor to the dollar on 2026-09-30 to 10.524 on 2026-12-18, so the krona lost 5.0% against the dollar. The fund rose in dollars while its currency fell, so in kronor the gain was larger.
- **The largest days.** The best were 2026-11-09 (+3.38%, with `SPY` +2.37%), 2026-11-23 (+3.03%, `SPY` +4.71%) and 2026-11-04 (+2.74%, `SPY` +1.65%). The worst were 2026-12-10 (−3.50%, `SPY` −2.93%), 2026-11-20 (−2.98%, `SPY` −3.64%) and 2026-11-05 (−2.87%, `SPY` −4.41%). This report read no source for these days.
- **The ECB.** Sweden's shares are priced in kronor, not euros, but the ECB's dates are the nearest that `macro-calendar` holds. It gives two scheduled decisions in the quarter, on 2026-10-29 and 2026-12-17. Each was at 13:15 UTC, before the US open, so the same day's session took it. `scripts/ticker_news.py` gives `EWD` +1.23% on 2026-10-29 (+1.61% less `SPY`) and +0.58% on 2026-12-17 (−2.72% less `SPY`). The store has no record of what the ECB decided.
- **The FOMC.** Two scheduled statements, on 2026-10-28 and 2026-12-09, each at 14:00 Eastern Time, during the session. `EWD` returned +0.33% on 2026-10-28 (−0.01% less `SPY`) and −0.10% on 2026-12-09 (−0.15% less `SPY`).
- **MSCI's review.** By the rule in `macro-calendar`, MSCI's semi-annual review was as of the close of 2026-11-30. `EWD` returned −0.14% that day, or −0.77% less `SPY`. This report read no list of the review's changes.
- **The distribution.** The December distribution went ex on 2026-12-15, at 0.94% of the price (section 1). The fund's total return that day was −1.13%, or +0.14% less `SPY`.
- **Football:** `international-results` holds only the finals of the cups, and it has no match in the quarter. Sweden's last match in the paper's events was a loss at the World Cup on 2026-06-30.
- **Sentiment:** not applicable. `gdelt` has no series for `EWD` (`scripts/ticker_news.py`), so the report has no mentions or emotions for the quarter.

### Ahead

Known or likely events from 2026-12-25 to the end of 2027Q1 (2027-03-31):

- **2027-01-27 and 2027-03-17: the FOMC's statements,** from `macro-calendar`.
- **2027-02-26: MSCI's quarterly review,** as of the close of the last business day of February, by the rule in `macro-calendar`.
- **The ECB's and the Swedish central bank's decisions:** the store does not yet hold the ECB's dates for 2027, and it has no series for Sweden's central bank.
- **The distribution:** the store's recent ex-dates are in June and December, so this window likely has none.

**Fund risk.** The store shows no split and no gap. This run read no announcement from the issuer or from MSCI. So it does not know of a planned change to the fund or to its index.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`.

- **Fade the European country funds' move against `SPY` for one day.** The lag-1 autocorrelation of `EWD` is −0.076, about seven standard errors below zero, and it is negative in each decade (section 4). Rule: each day, take each fund's return less its beta to `SPY` times `SPY`'s return, with the beta from the past 252 days only. Hold the fund for the next session against the sign of that residual. Use the registered European funds, not `EWD` alone, and start after 2003 to leave out the stale bars. Source: Levy and Lieberman (2013, #2226), which needs its review first. Refuted if the net Sharpe ratio is not above zero after the spread and commissions, or if it fails the deflated Sharpe ratio. `EWD` trades about $7 million a day, so its spread is the hard part. The `EWG` and `EWH` reports give the same idea, so all three are one family. `data_through: 2026-12-24`.
- **Hold `EWD` only when the krona trends up.** Hold `EWD` in the months when the krona's 12-month change against the dollar (`DEXSDUS`, as released) is positive, and bills otherwise. The fund's monthly correlation with the krona is 0.58 (section 4). Source: [Currency Momentum Strategies](../literature/currency-momentum.md) and [Time Series Momentum](../literature/time-series-momentum.md). Refuted if the net Sharpe ratio is not above `EWD`'s own (0.34), or if it fails the deflated Sharpe ratio. This quarter the fund rose while the krona fell, so the link does not hold in each quarter. It shares the trend signal of `time-series-momentum-countries`, so it counts as a trial in the family `time-series-momentum`. `data_through: 2026-12-24`.
- **Trade the spread between the Nordic funds.** The monthly correlation of `EWD` with `EFNL`, `EDEN` and `ENOR` is 0.74 to 0.83, and this quarter the four returned from −8.53% to +5.46%. Rule: each month, hold the two of the four with the lowest return over the month before, against 1/N of the four. Source: [Fads, Martingales, and Market Efficiency](../literature/weekly-reversal-lehmann.md), moved from shares over a week to country funds over a month. Refuted if the net Sharpe ratio is not above that of 1/N of the four, or if it fails StepM. The common history starts only in 2012, so the power is low. `data_through: 2026-12-24`.
- **Hold `EWD` in calm conditions only.** Hold `EWD` in conditions 1 and 2 of section 4, and bills in conditions 3 and 4, read from `VIXCLS` and `T10Y2Y` as known the day before. The means were near zero in conditions 3 and 4, which hold 25% of the days, but their standard errors are larger than the means. Source: the numbers block of this report, a description in sample, and [Extreme Correlation of International Equity Markets](../literature/extreme-correlation.md). Refuted if the net Sharpe ratio is not above `EWD`'s own (0.34), or if the largest loss is not smaller. `data_through: 2026-12-24`.
