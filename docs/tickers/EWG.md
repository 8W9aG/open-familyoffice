---
ticker: EWG
written: 2026-12-12T00:16:49Z
quarter: 2026Q4
data_through: 2026-12-11
driver: ""
summary: >-
  A US-listed fund of German shares, quoted in dollars, with daily bars from 1996-03-18. It has
  moved with the US market at a beta near 1 but with more volatility, and its dollar return
  moves closely with the euro. The strategies that hold it trade it as one of the country funds,
  and none of them beat simply holding those funds.
sources:
  - "Registry dataset yahoo-finance, series EWG (daily bars with adjusted closes, 1996-03-18 to 2026-12-11)"
  - "Registry dataset yahoo-finance, series EURUSD=X (the euro in US dollars, from 2003-12-01; registry/tickers/EURUSD.yaml)"
  - "Registry dataset macro-calendar, series fomc.statement, ecb.decision, ecb.ahead and the market.msci_review rule (registry/datasets/macro-calendar.yaml)"
  - "Registry dataset international-results (finals of the cups only; registry/datasets/international-results.yaml)"
  - "Registry dataset gdelt (no EWG series; registry/datasets/gdelt.yaml)"
  - registry/tickers/EWG.yaml
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/withholding/__init__.py
---

## 1. What it is

`EWG` is the iShares MSCI Germany ETF (`registry/tickers/EWG.yaml`). It is a US exchange-traded fund, and its name says that it holds German shares and follows an MSCI index of them. It trades on NYSE Arca in US dollars, and the registry marks the venue as regulated. The registry gives it the team `Germany`, so the football strategies map the German national team to it. This unattended run read no page from the issuer or from MSCI. So this report gives no index rules, member count, weights, expense ratio or assets.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars in the store traded about 1.17 million shares, or about $48 million. The registry has no quoted spread for `EWG`, so the harness estimates its spread from the bars' ranges. The fee model is `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`). An order pays $0.005 a share, with a $1.00 minimum. At the close of $39.41 on 2026-12-11, that is about 1.3 basis points. The model's default borrow fee applies to a short, because the repo has no borrow rate for this fund.

**Dividends.** The store's adjusted closes show one distribution a year, in June. The ex-dates were 2022-06-09, 2023-06-07, 2024-06-11, 2025-06-16 and 2026-06-15. They were 3.0%, 2.7%, 2.4%, 1.7% and 2.0% of the price. A rule that reads closes, not adjusted closes, sees a false fall of that size in each June.

**Tax (`open_familyoffice/costs/tax.py`, `open_familyoffice/withholding/__init__.py`).** The model treats the fund as a share of a US company.

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption. The model has no rule for offshore funds without reporting status, and this report did not check the fund's status.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income. A book of foreign shares over NZD 50,000 at cost is under the FIF rules.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the ticker is in US dollars, so the model takes its dividends as from the US. It withholds 0% for a US holder, 15% for the UK, Australia and New Zealand, and 30% for the UAE. Any German tax on the dividends that the fund receives is paid inside the fund. The model does not see it, and this report has no source for its rate.

## 2. Who runs it

`EWG` is a fund, so this section names its manager and its index provider. Its registered name puts it in the iShares family and names MSCI as the index provider (`registry/tickers/EWG.yaml`). This unattended run read no prospectus and no page from either. So it gives no portfolio managers, no board, and no history of the index's rules. The next renewal, in an interactive run, can fill these in from the prospectus.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` (`EWG`) | Daily bars and adjusted closes, from 1996-03-18 | No quotes, no net asset value, no holdings |
| `yahoo-finance` (`EURUSD=X`) | The euro in dollars, from 2003-12-01 | A close is the price at the next day's 00:00 UTC, not at 16:00 New York time |
| `gdelt` | No series for `EWG` | No news count or emotion for the fund |

- **History:** 7,735 bars from 1996-03-18 to 2026-12-11, with no gap over 7 days. The longest is 7 days, from 2001-09-10 to 2001-09-17, when NYSE closed from 11 to 14 September 2001 (`macro-calendar`, `market.holiday`).
- **Thin early bars:** the first bar traded 500 shares. Nine bars have no volume. 107 bars have an equal high and low, and all of them are before 2001. Such closes can be stale, so treat the returns of the first years with care.
- **Splits and dividends:** the store shows no split. The June dividends are in the adjusted closes (section 1).
- **Timing:** each bar is the close of the US session. The German shares that the fund holds trade on German exchanges. Our data has no record of those exchanges' hours, so this report does not say how much of the US session they share. A fund return on one date can mix German prices with US news that the German market did not yet price.
- **Currency:** the fund's price is in dollars and its shares are in euros, so each return holds a currency part. The `EURUSD=X` close is at 00:00 UTC, hours after the fund's close, so a daily split of the two parts is not exact.
- **Survivorship:** the fund exists for the whole sample, so its own history has no survivorship bias. But the registry has no history of its holdings.

**What our copy cannot show, and better sources:**

- **Net asset value and premium** (the issuer's daily files, free, high): they would split a fund return into a German part and a US-session part.
- **The fund's holdings, as known then** (the issuer's daily files, free, medium): a test of the fund's sectors or its largest companies needs them.
- **A German index in euros at its own close** (an exchange or index provider, key or paid, medium). It would split the dollar return into shares and currency. Both parts would then have one time.
- **Quotes and borrow rates** (Polygon.io or NYSE TAQ, paid, medium): daily bars only estimate the spread, and the borrow fee is a default.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py EWG` through 2026-12-11. They describe the past and test nothing.

- **Return and risk:** the fund returned 6.00% a year over 30.7 years, at a volatility of 25.17%. Its Sharpe ratio over bills was 0.26 ± 0.18.
- **Largest loss:** 67.59%, from 2000-02-23 to 2003-03-12. The recovery took 1,149 days from that low. The store's high in total return is 2026-08-28. On 2026-12-11 the fund was 11.6% below it.
- **Shape:** the skew is 0.05 and the kurtosis 12.14, against 3 for a normal distribution. The tail exponents are 2.64 ± 0.13 for losses and 2.79 ± 0.14 for gains. Both are below 3, so the tails are heavy.
- **Autocorrelation:** at lag 1 the daily return is −0.059, against a standard error of 0.011. So a day's move partly reverses the next day. At lag 5 it is −0.009, and at lag 21 −0.032. Absolute returns show 0.236, 0.258 and 0.192 at lags 1, 5 and 21, so volatility clusters.
- **Calendar:** Tuesday has the highest daily mean (+0.102% ± 0.041%) and Friday the lowest (+0.008% ± 0.037%). April has the highest monthly mean (+0.144% ± 0.057%) and August the lowest (−0.096% ± 0.056%). These are the extremes of 17 means, so they are not evidence of a pattern.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y`. The daily mean was +0.079% ± 0.024% in condition 1 and +0.056% ± 0.027% in condition 2, which hold 75% of the days. It was −0.098% ± 0.083% in condition 3 and −0.049% ± 0.059% in condition 4. The daily standard deviation rose from 1.272% in condition 1 to 2.197% in condition 4.
- **Benchmarks:** the correlation with `SPY` is 0.756, with a beta of 0.99 ± 0.02. With `AGG` it is 0.028, with `GLD` 0.177 and with `BTC-USD` 0.225.
- **The euro:** from 2004, the fund's monthly return has a correlation of 0.62 with the monthly change of `EURUSD` (275 months, from the store). So much of the fund's move in dollars is the euro's move.
- **Dependency graph:** the latest build has no usable edge.

**Year by year.** In total return from the store, `EWG` beat `SPY` by most in 2003 (+66.7% against +28.2%), 2007 (+33.7% against +5.1%) and 2006 (+35.0% against +15.8%). It lagged by most in 2014 (−12.0% against +13.5%), 2021 (+5.8% against +28.7%), 2011 (−17.7% against +1.9%) and 2018 (−21.4% against −4.6%). `EFA` is the fund of developed markets outside North America. Against it, `EWG` beat by most in 2003 and 2007. It lagged by most in 2026 to 2026-12-11 (−5.4% against +4.2%). In 2026 to that date the euro fell 8.3% against the dollar, so the fund's return in euros was positive.

**The largest moves.** The table has the ten worst days and the five best. "Not checked" means that this report read no source for that day.

| Date | EWG | SPY | At the time |
| --- | ---: | ---: | --- |
| 2020-03-12 | −12.69% | −9.57% | Not checked |
| 2020-03-16 | −11.73% | −10.94% | Not checked |
| 2008-10-15 | −11.29% | −9.84% | Not checked |
| 2011-08-08 | −10.20% | −6.51% | Not checked |
| 2016-06-24 | −9.79% | −3.59% | Not checked |
| 2008-09-29 | −9.43% | −7.84% | Not checked |
| 2020-03-09 | −8.65% | −7.81% | Not checked |
| 2008-12-01 | −8.14% | −8.86% | Not checked |
| 2011-08-04 | −8.05% | −4.68% | Not checked |
| 2001-09-17 | −7.99% | −5.22% | The first session after NYSE's closure of 11 to 14 September 2001 |
| 2025-04-09 | +9.03% | +10.50% | Not checked |
| 2008-11-13 | +10.35% | +6.23% | Not checked |
| 2020-03-24 | +10.76% | +9.06% | Not checked |
| 2008-10-13 | +14.52% | +14.52% | Not checked |
| 2008-10-28 | +19.79% | +11.69% | Not checked |

Ten of the fifteen days are in the autumn of 2008 or March 2020, when `SPY` also moved by large amounts. On most of the worst days the fund fell more than `SPY`. On 2016-06-24 it fell 9.79% when `SPY` fell 3.59%, the largest gap between the two among these days. This report did not check its cause.

## 5. What drives it

1. **The global equity market.** The beta to `SPY` is 0.99 and the correlation 0.756. The volatility is higher than the market's, so the fund carries the market's risk and more.
2. **The euro.** The fund's shares trade in euros and the fund trades in dollars. The monthly correlation of 0.62 with `EURUSD` (section 4) shows that the currency is a large part of each move. Menkhoff, Sarno, Schmeling and Schrimpf find momentum in currencies, mostly in minor ones ([Currency Momentum Strategies](../literature/currency-momentum.md)). The euro is not a minor currency, so their result says little about it.
3. **Rates in the euro area.** The ECB's decisions are in `macro-calendar` (`ecb.decision`), from March 1999. Lucca and Moench find that US shares rise before the FOMC's statements ([The Pre-FOMC Announcement Drift](../literature/pre-fomc-drift.md)). This report did not find a test of the same drift before the ECB's decisions in the project's literature.
4. **Correlation in falls.** Longin and Solnik study five equity markets, Germany among them. They find that the correlation between markets rises in bear markets and not in bull markets ([Extreme Correlation of International Equity Markets](../literature/extreme-correlation.md)). The worst days of section 4 agree in outline: the fund fell with `SPY` on nearly all of them. So `EWG` gives a US holder less diversification in a crash than its correlation of 0.756 suggests.
5. **Trend and cross-section.** Moskowitz, Ooi and Pedersen find time-series momentum in equity index futures ([Time Series Momentum](../literature/time-series-momentum.md)). Asness, Moskowitz and Pedersen find momentum and value across country indices ([Value and Momentum Everywhere](../literature/value-momentum-everywhere.md)). The harness rejected the project's two tests of these on the country funds (section 6).
6. **Football.** Edmans, García and Norli find that a loss by a national team lowers its country's index the next day ([Sports Sentiment and Stock Returns](../literature/sports-sentiment.md)). The project's test from 2005 did not find the effect (section 6).

**Literature.** Two open issues with no review yet bear on this fund. #2226 is Levy and Lieberman (2013), on the overreaction of country funds to US returns, which the `EIDO` report opened. #1927 is Antonacci, on dual momentum in US and non-US shares. This report opened no issue, because an unattended run can't check a new source.

## 6. What the project knows

Four strategies have `EWG` in their tickers, each as one of the 39 country funds. No portfolio holds them. The table gives the net results recorded in `backtests/`.

| Strategy | Span of the record | Net return a year | Net Sharpe | Largest loss | Comparison | Verdict |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `country-etf-momentum-12-1` | 1997 to 2026 | 5.9% | 0.27 | 62% | buy and hold of the funds 6.9%, Sharpe 0.32 | **rejected** |
| `time-series-momentum-countries` | 1997 to 2026 | 5.1% | 0.30 | 31% | buy and hold of the funds 6.9%, Sharpe 0.32 | **rejected** |
| `soccer-loss-short` | 1996 to 2026 | −3.2% | −0.95 | 68% | cash 2.4% a year | **rejected** |
| `soccer-loss-both-short` | 1996 to 2026 | −6.1% | −1.50 | 87% | cash 2.4% a year | **rejected** |

- **`country-etf-momentum-12-1`:** it holds the third of the funds with the highest return from 12 months to 1 month before, in equal weights. Its Sharpe ratio was below buy and hold of the same funds, its deflated Sharpe ratio was 0.93, under 0.95, and it failed StepM. Costs took 13% of its Sharpe ratio before costs, so the rule failed on the signal, not on costs.
- **`time-series-momentum-countries`:** it holds each fund whose 252-day return is positive, else bills, in the family `time-series-momentum`. It cut the largest loss to 31%, but its return and Sharpe ratio were below buy and hold, and its deflated Sharpe ratio was 0.30.
- **The soccer strategies (`family: soccer-loss-both-short`):** each shorts country funds for one session after a cup match. The paper [Does the Soccer Loss Effect Survive Out of Sample?](../../papers/soccer-loss-effect/README.md) found +1.7 basis points on the losers' funds over 198 date portfolios from 2005. The source's effect was −21.2 basis points. Costs took 430% and 893% of the two rules' Sharpe ratios before costs.

The lesson for `EWG`: the country-fund rules that trade once a month fail on the signal, and those that trade for one session fail on costs.

**Earlier draws.** One explore draw suggested `EWG`: `draw-1210191731` (equities, hourly). It led to `smh-night-spyd-day-rotation`, which does not hold `EWG`. `draw-1212001219`, this one, is the first research draw on `EWG`.

## 7. This quarter

### The quarter's news

This unattended run read no external page, so it gives no event about the fund itself, such as a change of index rules. The registered datasets give the following, from 2026-10-01 to 2026-12-11.

- **The fund against the market.** From the close of 2026-09-30 to 2026-12-11, `EWG` fell 4.60% in total return, `SPY` 7.52% and `EFA` 5.19%. In October `EWG` rose 1.38% and `SPY` fell 0.91%. In November `EWG` fell 3.96% and `SPY` 3.02%. To 2026-12-11, December was down 2.01% for `EWG` and 3.77% for `SPY`. The quarter's high in total return was on 2026-11-04.
- **The euro.** `EURUSD` fell 4.92% from 2026-09-30 to 2026-12-11, about the same as the fund. So in euros the fund was nearly flat over the quarter.
- **The largest days.** The best were 2026-11-04 (+3.42%, with `SPY` +1.65%), 2026-11-09 (+3.39%, `SPY` +2.37%) and 2026-11-23 (+2.35%, `SPY` +4.71%). The worst were 2026-12-10 (−3.53%, `SPY` −2.93%), 2026-11-06 (−2.74%, `SPY` +0.31%) and 2026-11-20 (−2.54%, `SPY` −3.64%). This report read no source for these days.
- **The ECB.** `macro-calendar` gives one scheduled decision in the quarter, on 2026-10-29 at 13:15 UTC, before the US open, so the session of 2026-10-29 took it. `scripts/ticker_news.py` gives `EWG` +1.46% that day, or +1.84% less `SPY`. That was the fund's largest gain over `SPY` on a scheduled event day in the quarter. The store has no record of what the ECB decided.
- **The FOMC.** Two scheduled statements, on 2026-10-28 and 2026-12-09, each at 14:00 Eastern Time, during the session. `EWG` returned +0.67% on 2026-10-28 (+0.33% less `SPY`) and +0.37% on 2026-12-09 (+0.31% less `SPY`).
- **MSCI's review.** By the rule in `macro-calendar`, MSCI's semi-annual review was as of the close of 2026-11-30. `EWG` returned −0.74% that day, or −1.37% less `SPY`. This report read no list of the review's changes.
- **Football:** `international-results` holds only the finals of the cups, and it has no match in the quarter.
- **Sentiment:** not applicable. `gdelt` has no series for `EWG` (`scripts/ticker_news.py`), so the report has no mentions or emotions for the quarter.

### Ahead

Known or likely events from 2026-12-12 to the end of 2027Q1 (2027-03-31):

- **2026-12-17: the ECB's decision.** On 2026-12-03 `ecb.ahead` gave 10 weekdays to the next scheduled decision, which is 2026-12-17. The store holds the ECB's 2027 dates only from 2027-01-01.
- **2027-01-27 and 2027-03-17: the FOMC's statements,** from `macro-calendar`.
- **2027-02-26: MSCI's quarterly review,** as of the close of the last business day of February, by the rule in `macro-calendar`.
- **The dividend:** the store's ex-dates are all in June, so this window likely has none.

**Fund risk.** The store shows no split and no gap. This run read no announcement from the issuer or from MSCI. So it does not know of a planned change to the fund or to its index.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`.

- **Fade the fund's move against `SPY` for one day.** The lag-1 autocorrelation is −0.059, five standard errors below zero (section 4). Rule: each day, take the fund's return less its beta to `SPY` times `SPY`'s return, with the beta from the past 252 days only. Hold the fund for the next session against the sign of that residual, sized as a share of a small book. Use the registered European country funds, not `EWG` alone. Source: Levy and Lieberman (2013, #2226), which needs its review first. Refuted if the net Sharpe ratio is not above zero after the spread and commissions, or if it fails the deflated Sharpe ratio. Section 6 shows how hard the cost test is for a one-session trade. `data_through: 2026-12-11`.
- **Hold `EWG` before the ECB's decisions.** Buy `EWG` at the close two sessions before each scheduled ECB decision. Sell it at the close of the decision's session, and hold bills otherwise. Take the dates from `ecb.decision`, as known then, from 1999. Source: [The Pre-FOMC Announcement Drift](../literature/pre-fomc-drift.md), moved to the ECB. The one decision of this quarter is a description, not a test. Refuted if the mean excess return over bills is not above zero after costs. Also refuted if it fails StepM against the same window before the FOMC's statements. `ecb.decision` holds about 300 scheduled decisions, which give little power for a small drift. `data_through: 2026-12-11`.
- **Hold `EWG` only when the euro trends up.** Hold `EWG` in the months when `EURUSD`'s 12-month change is positive, and bills otherwise, read at the month's start. The fund's monthly correlation with the euro is 0.62 (section 4). Source: [Time Series Momentum](../literature/time-series-momentum.md) and [Currency Momentum Strategies](../literature/currency-momentum.md). Refuted if the net Sharpe ratio is not above `EWG`'s own (0.26), or if it fails the deflated Sharpe ratio. It shares the trend signal of `time-series-momentum-countries`, so it counts as a trial in the family `time-series-momentum`. `data_through: 2026-12-11`.
- **Hold `EWG` in calm conditions only.** Hold `EWG` in conditions 1 and 2 of section 4, and bills in conditions 3 and 4, read from `VIXCLS` and `T10Y2Y` as known the day before. The means were negative in conditions 3 and 4, which hold 25% of the days. Source: the numbers block of this report, a description in sample, and [Extreme Correlation of International Equity Markets](../literature/extreme-correlation.md). Refuted if the net Sharpe ratio is not above `EWG`'s own (0.26), or if the largest loss is not smaller. `data_through: 2026-12-11`.
