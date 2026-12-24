---
ticker: EWH
written: 2026-12-17T23:43:00Z
quarter: 2026Q4
data_through: 2026-12-16
driver: ""
summary: >-
  A US-listed fund of Hong Kong shares, quoted in dollars, with daily bars from 1996-03-18. It
  has earned less than the US market at higher volatility, and its daily return partly reverses
  the next day, more than the other country funds that the project has studied. The strategies
  that hold it trade it as one of the country funds, and none of them beat simply holding those
  funds.
sources:
  - "Registry dataset yahoo-finance, series EWH (daily bars with adjusted closes, 1996-03-18 to 2026-12-16)"
  - "Registry dataset yahoo-finance, series SPY, EEM, EFA and MCHI (daily bars, for the comparisons of sections 4 and 7)"
  - "Registry dataset macro-calendar, series fomc.statement and the market.msci_review rule (registry/datasets/macro-calendar.yaml)"
  - "Registry dataset international-results (finals of the cups only; registry/datasets/international-results.yaml)"
  - "Registry dataset gdelt (no EWH series; registry/datasets/gdelt.yaml)"
  - registry/tickers/EWH.yaml
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/withholding/__init__.py
---

## 1. What it is

`EWH` is the iShares MSCI Hong Kong ETF (`registry/tickers/EWH.yaml`). It is a US exchange-traded fund, and its name says that it holds Hong Kong shares and follows an MSCI index of them. It trades on NYSE Arca in US dollars, and the registry marks the venue as regulated. The registry gives it the team `Hong Kong`, so the football strategies map the Hong Kong national team to it. This unattended run read no page from the issuer or from MSCI. So this report gives no index rules, member count, weights, expense ratio or assets.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars in the store traded about 3.18 million shares, or about $72 million. The registry has no quoted spread for `EWH`, so the harness estimates its spread from the bars' ranges. The fee model is `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`). An order pays $0.005 a share, with a $1.00 minimum. At the close of $21.14 on 2026-12-16, that is about 2.4 basis points. The model's default borrow fee applies to a short, because the repo has no borrow rate for this fund.

**Dividends.** The store's adjusted closes show two distributions a year, in June and in December. From 2023 the ex-dates were 2023-06-07, 2023-12-20, 2024-06-11, 2024-12-17, 2025-06-16, 2025-12-16, 2026-06-15 and 2026-12-15. They were 1.6%, 2.5%, 2.1%, 2.0%, 2.1%, 3.1%, 1.6% and 0.4% of the price. A rule that reads closes, not adjusted closes, sees a false fall of that size on each ex-date. The latest pull adjusted only the bars that it read again, from 2026-12-08, for the distribution of 2026-12-15. So the store's `Adj Close` steps by 0.41% on 2026-12-08, a day with no distribution. The harness's total returns (`open_familyoffice/data/markets/actions.py`) count the dividend on its ex-date, so they are not affected.

**Tax (`open_familyoffice/costs/tax.py`, `open_familyoffice/withholding/__init__.py`).** The model treats the fund as a share of a US company.

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption. The model has no rule for offshore funds without reporting status, and this report did not check the fund's status.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income. A book of foreign shares over NZD 50,000 at cost is under the FIF rules.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the ticker is in US dollars, so the model takes its dividends as from the US. It withholds 0% for a US holder, 15% for the UK, Australia and New Zealand, and 30% for the UAE. Any tax in Hong Kong on the dividends that the fund receives is paid inside the fund. The model does not see it, and this report has no source for its rate.

## 2. Who runs it

`EWH` is a fund, so this section names its manager and its index provider. Its registered name puts it in the iShares family and names MSCI as the index provider (`registry/tickers/EWH.yaml`). This unattended run read no prospectus and no page from either. So it gives no portfolio managers, no board, and no history of the index's rules. The next renewal, in an interactive run, can fill these in from the prospectus.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` (`EWH`) | Daily bars and adjusted closes, from 1996-03-18 | No quotes, no net asset value, no holdings |
| `gdelt` | No series for `EWH` | No news count or emotion for the fund |

- **History:** 7,738 bars from 1996-03-18 to 2026-12-16, with no gap over 7 days. The longest is 7 days, from 2001-09-10 to 2001-09-17, when NYSE closed from 11 to 14 September 2001 (`macro-calendar`, `market.holiday`).
- **Thin early bars:** the first bar traded 24,800 shares. Six bars have no volume. 52 bars have an equal high and low, and the last of them is 1997-08-25. Such closes can be stale, so treat the returns of the first years with care.
- **Splits and dividends:** the store shows no split. The distributions are in the adjusted closes, with the step of 2026-12-08 that section 1 describes.
- **Timing:** each bar is the close of the US session. The shares that the fund holds trade in Hong Kong. Our data has no record of that exchange's hours, so this report does not say whether the two sessions overlap. A fund return on one date can mix Hong Kong prices with US news that the Hong Kong market did not yet price. That can explain part of the negative autocorrelation of section 4.
- **Currency:** the fund's price is in dollars and its shares are in Hong Kong dollars. The registry has no series for the Hong Kong dollar, so this report does not split the currency part from the share part.
- **Survivorship:** the fund exists for the whole sample, so its own history has no survivorship bias. But the registry has no history of its holdings.

**What our copy cannot show, and better sources:**

- **Net asset value and premium** (the issuer's daily files, free, high). They would split a fund return into a Hong Kong part and a US-session part. They would also show whether the reversal of section 4 is in the premium.
- **A Hong Kong index at its own close** (an exchange or index provider, key or paid, high). It would date each move to the session that made it.
- **The Hong Kong dollar against the US dollar** (Yahoo Finance or FRED, free, low): to check how much of a dollar return is currency.
- **The fund's holdings, as known then** (the issuer's daily files, free, medium): a test of the fund's sectors or its largest companies needs them.
- **Quotes and borrow rates** (Polygon.io or NYSE TAQ, paid, medium): daily bars only estimate the spread, and the borrow fee is a default.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py EWH` through 2026-12-16. They describe the past and test nothing.

- **Return and risk:** the fund returned 4.76% a year over 30.7 years, at a volatility of 27.12%. Its Sharpe ratio over bills was 0.22 ± 0.18.
- **Largest loss:** 66.51%, from 1997-08-07 to 1998-08-31. The recovery took 2,774 days from that low. The store's high in total return is 2026-05-13. On 2026-12-16 the fund was 12.1% below it.
- **Shape:** the skew is 0.51 and the kurtosis 13.88, against 3 for a normal distribution. The tail exponents are 2.74 ± 0.14 for losses and 2.52 ± 0.13 for gains. Both are below 3, so the tails are heavy, and the gains' tail is the heavier.
- **Autocorrelation:** at lag 1 the daily return is −0.113, against a standard error of 0.011. So about a tenth of a day's move reverses the next day. That is nearly twice `EWG`'s −0.059 ([EWG](EWG.md)). At lag 5 it is −0.052, and at lag 21 −0.030. Absolute returns show 0.329, 0.308 and 0.215 at lags 1, 5 and 21, so volatility clusters strongly.
- **Calendar:** Friday has the highest daily mean (+0.123% ± 0.042%) and Monday the lowest (−0.081% ± 0.046%). April and November have the highest monthly means (+0.127% each) and August the lowest (−0.074% ± 0.060%). These are the extremes of 17 means, so they are not evidence of a pattern.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y`. The daily mean was +0.066% ± 0.024% in condition 1 and +0.033% ± 0.030% in condition 2, which hold 75% of the days. It was −0.036% ± 0.104% in condition 3 and −0.010% ± 0.061% in condition 4. The daily standard deviation rose from 1.270% in condition 1 to 2.319% in condition 3.
- **Benchmarks:** the correlation with `SPY` is 0.636, with a beta of 0.90 ± 0.03. With `AGG` it is −0.038, with `GLD` 0.120 and with `BTC-USD` 0.146. Monthly returns from the store move more with Asia than with the US. The monthly correlation is 0.83 with `MCHI` (189 months from 2011) and 0.79 with `EEM` (285 months from 2003). With `SPY` it is 0.60 (370 months).
- **Dependency graph:** the latest build has no usable edge.

**Year by year.** In total return from the store, `EWH` beat `SPY` by most in 1999 (+56.6% against +20.4%), 2007 (+39.4% against +5.1%) and 2009 (+55.1% against +26.4%). It lagged by most in 1997 (−26.0% against +33.5%), 1998 (−9.1% against +28.7%), 2021 (−3.5% against +28.7%) and 2023 (−13.8% against +26.2%). From 2019 to 2024 it lagged `SPY` in every year except 2022, when it fell 6.8% and `SPY` 18.2%. In 2025 it gained 34.5%, about as much as `EEM` (+34.0%). In 2026 to 2026-12-16 it gained 1.5%, against 2.9% for `SPY` and 4.1% for `EEM`.

**The largest moves.** The table has the ten worst days and the five best. "Not checked" means that this report read no source for that day.

| Date | EWH | SPY | At the time |
| --- | ---: | ---: | --- |
| 1997-10-29 | −12.38% | −0.27% | Not checked |
| 2008-10-15 | −12.30% | −9.84% | Not checked |
| 2008-09-29 | −10.78% | −7.84% | Not checked |
| 1998-01-09 | −10.53% | −3.46% | Not checked |
| 2020-03-16 | −9.36% | −10.94% | Not checked |
| 2008-10-27 | −9.27% | −3.55% | Not checked |
| 2001-09-17 | −9.09% | −5.22% | The first session after NYSE's closure of 11 to 14 September 2001 |
| 2008-11-14 | −9.04% | −4.99% | Not checked |
| 1997-10-27 | −8.70% | −7.25% | Not checked |
| 1998-08-31 | −8.25% | −7.13% | Not checked |
| 2008-11-21 | +11.52% | +5.39% | Not checked |
| 2008-10-13 | +16.11% | +14.52% | Not checked |
| 2008-10-28 | +16.99% | +11.69% | Not checked |
| 1998-09-08 | +17.48% | +5.37% | Not checked |
| 1997-10-28 | +20.24% | +5.77% | Not checked |

Seven of the fifteen days are from October 1997 to September 1998, the span of the largest loss. Six are from the autumn of 2008. In late October 1997 the fund fell 8.70%, rose 20.24% and fell 12.38% on three sessions in a row. On the same sessions `SPY` fell 7.25%, rose 5.77% and fell 0.27%. Moves of that size against each other on adjacent days feed the lag-1 autocorrelation above. On 2020-03-16 the fund fell less than `SPY`, the only day of the ten where it did.

## 5. What drives it

1. **Asia and China.** Monthly returns have a correlation of 0.83 with `MCHI`, the iShares fund of Chinese shares, and 0.79 with `EEM` (section 4). Over a month, the fund moves with Asian markets more than with the US.
2. **The US market, through the session.** The daily beta to `SPY` is 0.90 and the correlation 0.636. The fund trades in the US session, so its daily price can take in US news before the Hong Kong shares do. Levy and Lieberman (2013, #2226) study country funds of Asia, `EWH` among them, against the US market's return, and the project's `eem-overnight-spy-overreaction` names that paper (section 6). It has no review yet.
3. **US rates.** The FOMC's statements are in `macro-calendar` (`fomc.statement`). Lucca and Moench find that US shares rise before the FOMC's statements ([The Pre-FOMC Announcement Drift](../literature/pre-fomc-drift.md)). Brusa, Savor and Wilson (2020, #1378) study the Fed's announcements against other markets' returns. It has no review yet. This report has no source for Hong Kong's currency regime, so it does not say how US rates reach its rates.
4. **Correlation in falls.** Longin and Solnik find that the correlation between equity markets rises in bear markets and not in bull markets ([Extreme Correlation of International Equity Markets](../literature/extreme-correlation.md)). Hong Kong is not among their five markets. The worst days of section 4 agree only in part: on 1997-10-29 and 1998-01-09 the fund fell more than 10% while `SPY` hardly moved.
5. **Trend and cross-section.** Moskowitz, Ooi and Pedersen find time-series momentum in equity index futures ([Time Series Momentum](../literature/time-series-momentum.md)). Asness, Moskowitz and Pedersen find momentum and value across country indices ([Value and Momentum Everywhere](../literature/value-momentum-everywhere.md)). The harness rejected the project's two tests of these on the country funds (section 6).
6. **Short-term reversal.** Lehmann finds that weekly returns of US shares reverse ([Fads, Martingales, and Market Efficiency](../literature/weekly-reversal-lehmann.md)). The fund's lag-5 autocorrelation of −0.052 is in the same direction, but a fund is not one of his shares, and this report tests nothing.
7. **Football.** Edmans, García and Norli find that a loss by a national team lowers its country's index the next day ([Sports Sentiment and Stock Returns](../literature/sports-sentiment.md)). The project's test from 2005 did not find the effect (section 6).

**Literature.** Three open issues with no review yet bear on this fund: #2226 (Levy and Lieberman, 2013) and #1378 (Brusa, Savor and Wilson, 2020). The third is #1576 (Cliff, Cooper and Gulen, 2008), on returns in trading and non-trading hours. This report opened no issue, because an unattended run can't check a new source.

## 6. What the project knows

Four strategies have `EWH` in their tickers, each as one of the 39 country funds. No portfolio holds them. The table gives the net results recorded in `backtests/`.

| Strategy | Span of the record | Net return a year | Net Sharpe | Largest loss | Comparison | Verdict |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `country-etf-momentum-12-1` | 1997 to 2026 | 5.9% | 0.29 | 62% | buy and hold of the funds 6.9%, Sharpe 0.34 | **rejected** |
| `time-series-momentum-countries` | 1997 to 2026 | 5.0% | 0.30 | 31% | buy and hold of the funds 6.8%, Sharpe 0.33 | **rejected** |
| `soccer-loss-short` | 1996 to 2026 | −3.1% | −0.89 | 67% | cash 2.4% a year | **rejected** |
| `soccer-loss-both-short` | 1996 to 2026 | −6.0% | −1.28 | 87% | cash 2.4% a year | **rejected** |

- **`country-etf-momentum-12-1`:** it holds the third of the funds with the highest return from 12 months to 1 month before, in equal weights. Its Sharpe ratio was below buy and hold of the same funds. Its deflated Sharpe ratio was 0.942, under 0.95, and it failed StepM and the 50% drawdown cap.
- **`time-series-momentum-countries`:** it holds each fund whose 252-day return is positive, else bills, in the family `time-series-momentum`. It cut the largest loss to 31%, but its return and Sharpe ratio were below buy and hold. Its deflated Sharpe ratio was 0.138 over 31 trials.
- **The soccer strategies (`family: soccer-loss-both-short`):** each shorts country funds for one session after a cup match. The paper [Does the Soccer Loss Effect Survive Out of Sample?](../../papers/soccer-loss-effect/README.md) did not find the source's effect from 2005. Costs took more than the whole of each rule's return before costs.
- **`eem-overnight-spy-overreaction`** does not hold `EWH`. It trades `EEM` after `SPY`'s moves, and was **rejected**, with a deflated Sharpe ratio of 0.465. Its `wanted` block asks for hourly bars of the single-country funds of Levy and Lieberman (2013), `EWH` among them, in place of `EEM`.

The lesson for `EWH`: the country-fund rules that trade once a month fail on the signal, and those that trade for one session fail on costs. No rule has yet tested `EWH`'s own daily reversal.

**Earlier draws.** No earlier draw named `EWH`. `draw-1217233518`, this one, is the first research draw on it.

## 7. This quarter

### The quarter's news

This unattended run read no external page, so it gives no event about the fund itself, such as a change of index rules. The registered datasets give the following, from 2026-10-01 to 2026-12-16.

- **The fund against the market.** From the close of 2026-09-30 to 2026-12-16, `EWH` fell 3.99% in total return, `SPY` 8.72%, `EFA` 7.33%, `MCHI` 10.91% and `EEM` 15.19%. So the fund fell least of the five. In October `EWH` rose 1.85% while `MCHI` fell 5.98% and `EEM` 8.61%. In November `EWH` fell 0.71% and `SPY` 3.02%. To 2026-12-16, December was down 5.06% for `EWH` and 5.02% for `SPY`. The quarter's high in total return was on 2026-11-04.
- **The largest days.** The best were 2026-11-04 (+4.32%, with `SPY` +1.65%), 2026-10-30 (+2.27%, `SPY` −1.77%) and 2026-10-13 (+1.78%, `SPY` −0.01%). The worst were 2026-12-10 (−3.21%, `SPY` −2.93%), 2026-10-02 (−2.66%, `SPY` +0.74%) and 2026-11-20 (−2.00%, `SPY` −3.64%). This report read no source for these days.
- **The FOMC.** Two scheduled statements, on 2026-10-28 and 2026-12-09, each at 14:00 Eastern Time, during the session. `scripts/ticker_news.py` gives `EWH` −1.31% on 2026-10-28 (−1.66% less `SPY`) and +0.31% on 2026-12-09 (+0.25% less `SPY`). The store has no record of what the FOMC decided.
- **MSCI's review.** By the rule in `macro-calendar`, MSCI's semi-annual review was as of the close of 2026-11-30. `EWH` returned −0.27% that day, or −0.90% less `SPY`. This report read no list of the review's changes.
- **The distribution.** The December distribution went ex on 2026-12-15, about 0.4% of the price (section 1). The fund's total return that day was −1.90%.
- **Football:** `international-results` holds only the finals of the cups, and it has no match in the quarter.
- **Sentiment:** not applicable. `gdelt` has no series for `EWH` (`scripts/ticker_news.py`), so the report has no mentions or emotions for the quarter.

### Ahead

Known or likely events from 2026-12-17 to the end of 2027Q1 (2027-03-31):

- **2027-01-27 and 2027-03-17: the FOMC's statements,** from `macro-calendar`.
- **2027-02-26: MSCI's quarterly review,** as of the close of the last business day of February, by the rule in `macro-calendar`.
- **The distribution:** the store's ex-dates are in June and December, so this window likely has none.

**Fund risk.** The store shows no split and no gap. This run read no announcement from the issuer or from MSCI. So it does not know of a planned change to the fund or to its index.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`.

- **Fade the fund's move against `SPY` for one day.** The lag-1 autocorrelation is −0.113, ten standard errors below zero, and nearly twice `EWG`'s (section 4). Rule: each day, take the fund's return less its beta to `SPY` times `SPY`'s return, with the beta from the past 252 days only. Hold the fund for the next session against the sign of that residual, sized as a share of a small book. Use the registered Asian country funds (`EWH`, `EWJ`, `EWY`, `MCHI` and others in `country-etf-momentum-12-1`'s list), not `EWH` alone. Source: Levy and Lieberman (2013, #2226), which needs its review first. Refuted if the net Sharpe ratio is not above zero after the spread and commissions, or if it fails the deflated Sharpe ratio. Section 6 shows how hard the cost test is for a one-session trade. It is a revision of `eem-overnight-spy-overreaction`, so it counts in that family. `data_through: 2026-12-16`.
- **Hold `EWH` on the FOMC's statement days.** Buy `EWH` at the close the session before each scheduled FOMC statement, sell it at the close of the statement's session, and hold bills otherwise. Take the dates from `fomc.statement`, as known then, from 1996. Source: [The Pre-FOMC Announcement Drift](../literature/pre-fomc-drift.md) and Brusa, Savor and Wilson (2020, #1378), which needs its review first. The two statements of this quarter are a description, not a test. Refuted if the mean excess return over bills is not above zero after costs, or if it fails StepM against the same window in `SPY`. About 250 scheduled statements give little power for a small drift. `data_through: 2026-12-16`.
- **Hold `EWH` in calm conditions only.** Hold `EWH` in conditions 1 and 2 of section 4, and bills in conditions 3 and 4, read from `VIXCLS` and `T10Y2Y` as known the day before. The means were negative in conditions 3 and 4, which hold 25% of the days, but their standard errors are larger than the means. Source: the numbers block of this report, a description in sample, and [Extreme Correlation of International Equity Markets](../literature/extreme-correlation.md). Refuted if the net Sharpe ratio is not above `EWH`'s own (0.22), or if the largest loss is not smaller. `data_through: 2026-12-16`.
- **Hold `EWH` when Asia trends up.** Hold `EWH` in the months when `MCHI`'s or `EEM`'s 12-month return is positive, and bills otherwise, read at the month's start. The fund's monthly correlation is 0.83 with `MCHI` and 0.79 with `EEM` (section 4). Source: [Time Series Momentum](../literature/time-series-momentum.md). Refuted if the net Sharpe ratio is not above `EWH`'s own (0.22), or if it fails the deflated Sharpe ratio. It shares the trend signal of `time-series-momentum-countries`, so it counts as a trial in the family `time-series-momentum`. `data_through: 2026-12-16`.
