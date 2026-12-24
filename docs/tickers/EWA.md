---
ticker: EWA
written: 2026-12-22T22:19:00Z
quarter: 2026Q4
data_through: 2026-12-21
driver: ""
summary: >-
  A US-listed fund of Australian shares, quoted in dollars, with daily bars from 1996-03-18. Over
  a month it moves with other developed markets outside the US, with emerging markets and with the
  Australian dollar, and its daily return partly reverses the next day. The strategies that hold it
  trade it as one of the country funds, and none of them beat simply holding those funds.
sources:
  - "Registry dataset yahoo-finance, series EWA (daily bars with adjusted closes, 1996-03-18 to 2026-12-21)"
  - "Registry dataset yahoo-finance, series SPY, EEM, EFA, MCHI, EWH, EWJ, AUDUSD=X, HG=F and GC=F (daily bars, for the comparisons of sections 4 and 7)"
  - "Registry dataset macro-calendar, series fomc.statement and rba.decision, and the market.msci_review rule (registry/datasets/macro-calendar.yaml)"
  - "Registry dataset international-results (finals of the cups only; registry/datasets/international-results.yaml)"
  - "Registry dataset gdelt (no EWA series; registry/datasets/gdelt.yaml)"
  - registry/tickers/EWA.yaml
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/offshore_funds/__init__.py
  - open_familyoffice/withholding/__init__.py
---

## 1. What it is

`EWA` is the iShares MSCI Australia ETF (`registry/tickers/EWA.yaml`). It is a US exchange-traded fund, and its name says that it holds Australian shares and follows an MSCI index of them. It trades on NYSE Arca in US dollars, and the registry marks the venue as regulated. The registry gives it the team `Australia`, so the football strategies map the Australian national team to it. This unattended run read no page from the issuer or from MSCI. So this report gives no index rules, member count, sector weights, expense ratio or assets.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars in the store traded about 2.73 million shares, or about $79 million. The registry has no quoted spread for `EWA`, so the harness estimates its spread from the bars' ranges. The fee model is `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`). An order pays $0.005 a share, with a $1.00 minimum. At the close of $26.48 on 2026-12-21, that is about 1.9 basis points. The model's default borrow fee applies to a short, because the repo has no borrow rate for this fund.

**Dividends.** The store's adjusted closes show two distributions a year, in June and in December. From 2023 the ex-dates were 2023-06-07, 2023-12-20, 2024-06-11, 2024-12-17, 2025-06-16, 2025-12-16, 2026-06-15 and 2026-12-15. They were 1.9%, 2.0%, 1.9%, 1.7%, 1.5%, 1.7%, 1.4% and 1.9% of the price. In 2021 there was a third, of 0.9%, on 2021-12-30. A rule that reads closes, not adjusted closes, sees a false fall of that size on each ex-date. The latest pull adjusted only the bars that it read again, from 2026-12-08, for the distribution of 2026-12-15. So the store's `Adj Close` steps by 1.83% on 2026-12-08, a day with no distribution. The harness's total returns (`open_familyoffice/data/markets/actions.py`) count the dividend on its ex-date, so they are not affected.

**Tax (`open_familyoffice/costs/tax.py`, `open_familyoffice/withholding/__init__.py`).** The model treats the fund as a share of a US company.

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption. A gain on a fund that was not an HMRC reporting fund for the whole holding is income. The model's list of such funds (`open_familyoffice/offshore_funds/__init__.py`) has no entry for `EWA`, so the model taxes its gains as capital gains. This report did not check the fund's status.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income. A book of foreign shares over NZD 50,000 at cost is under the FIF rules.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the ticker is in US dollars, so the model takes its dividends as from the US. It withholds 0% for a US holder, 15% for the UK, Australia and New Zealand, and 30% for the UAE. Any tax in Australia on the dividends that the fund receives is paid inside the fund. The model does not see it, and this report has no source for its rate.

## 2. Who runs it

`EWA` is a fund, so this section names its manager and its index provider. Its registered name puts it in the iShares family and names MSCI as the index provider (`registry/tickers/EWA.yaml`). This unattended run read no prospectus and no page from either. So it gives no portfolio managers, no board, and no history of the index's rules. The next renewal, in an interactive run, can fill these in from the prospectus.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` (`EWA`) | Daily bars and adjusted closes, from 1996-03-18 | No quotes, no net asset value, no holdings |
| `gdelt` | No series for `EWA` | No news count or emotion for the fund |

- **History:** 7,741 bars from 1996-03-18 to 2026-12-21, with no gap over 7 days. The longest is 7 days, from 2001-09-10 to 2001-09-17, when NYSE closed from 11 to 14 September 2001 (`macro-calendar`, `market.holiday`).
- **Thin early bars:** the first bar traded 35,200 shares. 20 bars have no volume. 188 bars have an equal high and low, and the last of them is 2003-08-15. Such closes can be stale, so treat the returns before 2004 with care. A stale close followed by a catch-up also distorts the daily autocorrelation of section 4.
- **Splits and dividends:** the distributions are in the adjusted closes, with the step of 2026-12-08 that section 1 describes.
- **Timing:** each bar is the close of the US session, and the shares that the fund holds trade in Australia. The RBA announces at 14:30 Sydney time (`macro-calendar`), which was 22:30 Eastern Time on the evening before for the two decisions of this quarter. So a fund return on one date can mix Australian prices with US news that the Australian market did not yet price. That can explain part of the negative autocorrelation of section 4.
- **Currency:** the fund's price is in US dollars and its shares are in Australian dollars. `AUDUSD` has daily bars from 2006-05-16, and `DEXUSAL` gives FRED's noon rate. `AUDUSD`'s daily close is the price at 00:00 UTC on the next day, not at the US close. So a daily split into currency and shares is rough.
- **Survivorship:** the fund exists for the whole sample, so its own history has no survivorship bias. But the registry has no history of its holdings.

**What our copy cannot show, and better sources:**

- **Net asset value and premium** (the issuer's daily files, free, high). They would split a fund return into an Australian part and a US-session part. They would also show whether the reversal of section 4 is in the premium.
- **An Australian index at its own close** (an exchange or index provider, key or paid, high). It would date each move to the session that made it.
- **The fund's holdings, as known then** (the issuer's daily files, free, medium): a test of the fund's banks or miners needs them.
- **An iron ore price** (an exchange or a price reporter, paid, medium): the registry has none (#2059). So copper stands in for Australia's metals.
- **Quotes and borrow rates** (Polygon.io or NYSE TAQ, paid, medium): daily bars only estimate the spread, and the borrow fee is a default.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py EWA` through 2026-12-21, unless a sentence says that they come from the store. They describe the past and test nothing.

- **Return and risk:** the fund returned 7.44% a year over 30.8 years, at a volatility of 26.04%. Its Sharpe ratio over bills was 0.32 ± 0.18.
- **Largest loss:** 66.98%, from 2007-10-31 to 2008-11-20. The recovery took 1,531 days from that low. The store's high in total return is 2026-08-25. On 2026-12-21 the fund was 11.3% below it.
- **Shape:** the skew is −0.04 and the kurtosis 15.24, against 3 for a normal distribution. The tail exponents are 2.60 ± 0.13 for losses and 2.79 ± 0.14 for gains. Both are below 3, so the tails are heavy.
- **Autocorrelation:** at lag 1 the daily return is −0.145, against a standard error of 0.011. So about a seventh of a day's move reverses the next day. That is more than `EWH`'s −0.113 ([EWH](EWH.md)) and `EWG`'s −0.059 ([EWG](EWG.md)). At lags 5 and 21 it is near zero. Absolute returns show 0.305, 0.305 and 0.199 at lags 1, 5 and 21, so volatility clusters strongly.
- **Calendar:** Tuesday has the highest daily mean (+0.122% ± 0.042%) and Monday the lowest (+0.005% ± 0.048%). April has the highest monthly mean (+0.153% ± 0.062%) and May the lowest (−0.045% ± 0.060%). These are the extremes of 17 means, so they are not evidence of a pattern.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y`. The daily mean was +0.075% ± 0.024% in condition 1 and +0.047% ± 0.029% in condition 2, which hold 75% of the days. It was −0.107% ± 0.091% in condition 3 and +0.014% ± 0.058% in condition 4. The daily standard deviation rose from 1.277% in condition 1 to 2.185% in condition 4.
- **Benchmarks:** the daily correlation with `SPY` is 0.677, with a beta of 0.92 ± 0.03. With `AGG` it is 0.057, with `GLD` 0.219 and with `BTC-USD` 0.233.
- **Dependency graph:** the latest build has no usable edge.

**Month by month.** The store gives these correlations of monthly returns with `EWA`, each over the span that both series share:

| Series | Months | Correlation |
| --- | ---: | ---: |
| `EFA` | 303 | 0.87 |
| `AUDUSD` | 246 | 0.84 |
| `EEM` | 283 | 0.83 |
| `SPY` | 368 | 0.73 |
| `EWH` | 368 | 0.66 |
| `EWJ` | 368 | 0.63 |
| `HG` (copper) | 315 | 0.53 |
| `MCHI` | 187 | 0.50 |
| `GC` (gold) | 315 | 0.27 |

The fund's price is in US dollars, so part of its correlation with `AUDUSD` is the currency itself.

**Year by year.** In total return from the store, `EWA` beat `SPY` by most in 2009 (+68.1% against +26.4%), 2003 (+55.2% against +28.2%) and 2007 (+28.2% against +5.1%). It lagged by most in 1997 (−12.1% against +33.5%), 2013 (+1.8% against +32.3%) and 1998 (+4.2% against +28.7%). It beat `SPY` in each year from 2001 to 2007. From 2013 it has lagged `SPY` in every year except 2022, when it fell 5.9% and `SPY` 18.2%. In 2026 to 2026-12-21 it gained 4.5%, against 8.5% for `SPY` and 7.2% for `EEM`.

**The largest moves.** The table has the ten worst days and the five best. "Not checked" means that this report read no source for that day.

| Date | EWA | SPY | At the time |
| --- | ---: | ---: | --- |
| 2020-03-16 | −16.11% | −10.94% | Not checked |
| 2020-03-12 | −13.40% | −9.57% | Not checked |
| 2008-09-29 | −12.39% | −7.84% | Not checked |
| 2008-10-06 | −12.17% | −5.09% | Not checked |
| 2020-03-09 | −11.83% | −7.81% | Not checked |
| 2020-03-18 | −11.83% | −5.06% | The day before the RBA's unscheduled decision of 2020-03-19 |
| 2001-09-17 | −11.40% | −5.22% | The first session after NYSE's closure of 11 to 14 September 2001 |
| 2008-10-15 | −9.95% | −9.84% | Not checked |
| 2008-10-24 | −9.38% | −5.07% | Not checked |
| 2025-04-04 | −9.03% | −5.85% | Not checked |
| 2020-03-24 | +12.25% | +9.06% | Not checked |
| 2008-11-21 | +12.86% | +5.39% | Not checked |
| 2008-10-28 | +13.39% | +11.69% | Not checked |
| 2020-03-13 | +14.15% | +8.55% | Not checked |
| 2008-10-13 | +20.75% | +14.52% | Not checked |

Seven of the fifteen days are from the autumn of 2008 and six from March 2020. On each of the fifteen days the fund moved in `SPY`'s direction and by more. From 12 to 16 March 2020 it fell 13.40%, rose 14.15% and fell 16.11% on three sessions in a row. Moves of that size against each other on adjacent days feed the lag-1 autocorrelation above.

## 5. What drives it

1. **Markets outside the US.** Monthly returns have a correlation of 0.87 with `EFA` and 0.83 with `EEM` (section 4). Over a month, the fund moves with those funds more than with `SPY`.
2. **The Australian dollar.** The monthly correlation with `AUDUSD` is 0.84. Menkhoff and co-authors find that high-interest currencies lose when currency volatility rises unexpectedly ([Carry Trades and Global Foreign Exchange Volatility](../literature/carry-fx-volatility.md)). They also find momentum across currencies ([Currency Momentum Strategies](../literature/currency-momentum.md)).
3. **Metals.** `aud-copper-trend` rests on the claim that the Australian dollar follows the metals that Australia exports. It cites Chen and Rogoff (2003, #2059), which has no review yet. The fund's monthly correlation with copper is 0.53, which shows a link in the same month and no forecast.
4. **The US market, through the session.** The fund trades in the US session, so its daily price can take in US news before the Australian shares do. Levy and Lieberman (2013, #2226) study country funds against the US market's return, `EWA` among them, and `eem-overnight-spy-overreaction` names that paper (section 6). It has no review yet.
5. **Central banks.** The RBA's decisions and the FOMC's statements are in `macro-calendar`. Lucca and Moench find that US shares rise before the FOMC's statements ([The Pre-FOMC Announcement Drift](../literature/pre-fomc-drift.md)). Brusa, Savor and Wilson (2020, #1378) study the Fed's announcements against other markets' returns. It has no review yet.
6. **Correlation in falls.** Longin and Solnik find that the correlation between equity markets rises in bear markets and not in bull markets ([Extreme Correlation of International Equity Markets](../literature/extreme-correlation.md)). Australia is not among their five markets. On all ten worst days of section 4, `SPY` fell more than 5%.
7. **Trend and cross-section.** Moskowitz, Ooi and Pedersen find time-series momentum in equity index futures ([Time Series Momentum](../literature/time-series-momentum.md)). Asness, Moskowitz and Pedersen find momentum and value across country indices ([Value and Momentum Everywhere](../literature/value-momentum-everywhere.md)). The project has three tests of these on the country funds, and none beat holding the funds (section 6).
8. **A pair with Canada.** Chan's book trades `EWA` against EWC, the Canadian fund, and reports a Sharpe ratio of 2.4 ([Algorithmic Trading](../literature/algorithmic-trading-chan.md)). The review warns that the book charges no costs and picks the filter's parameters with hindsight. EWC is not registered here.

**Literature.** Four open issues with no review yet bear on this fund. Two are #2226 (Levy and Lieberman, 2013) and #2059 (Chen and Rogoff, 2003). The third is #1378 (Brusa, Savor and Wilson, 2020). The fourth is #1576 (Cliff, Cooper and Gulen, 2008), on returns in trading and non-trading hours. This report opened no issue, because each source that it cites has a review or an issue.

## 6. What the project knows

Five strategies have `EWA` in their tickers, each as one of the 39 country funds. No portfolio holds them. The table gives the net results recorded in `backtests/`.

| Strategy | Span of the record | Net return a year | Net Sharpe | Largest loss | Comparison | Verdict |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `country-etf-five-year-value` | 2001 to 2026 | 7.2% | 0.38 | 62% | buy and hold of the funds 8.2%, Sharpe 0.43 | **candidate** |
| `country-etf-momentum-12-1` | 1997 to 2026 | 5.8% | 0.28 | 62% | buy and hold of the funds 6.8%, Sharpe 0.33 | **rejected** |
| `time-series-momentum-countries` | 1997 to 2026 | 5.1% | 0.30 | 31% | buy and hold of the funds 6.9%, Sharpe 0.34 | **rejected** |
| `soccer-loss-short` | 1996 to 2026 | −3.1% | −0.89 | 67% | cash 2.4% a year | **rejected** |
| `soccer-loss-both-short` | 1996 to 2026 | −6.0% | −1.28 | 87% | cash 2.4% a year | **rejected** |

- **`country-etf-five-year-value`:** each quarter it holds the third of the funds whose price is lowest against its level of five years ago. Its deflated Sharpe ratio was 0.971, over the level of 0.95, so the record says candidate. But it earned less than buy and hold of the same funds, and it failed StepM and the 50% drawdown cap. Its write-up calls the thesis refuted.
- **`country-etf-momentum-12-1`:** it holds the third of the funds with the highest return from 12 months to 1 month before, in equal weights. Its Sharpe ratio was below buy and hold of the same funds. Its deflated Sharpe ratio was 0.939, under 0.95, and it failed StepM and the drawdown cap.
- **`time-series-momentum-countries`:** it holds each fund whose 252-day return is positive, else bills, in the family `time-series-momentum`. It cut the largest loss to 31%, but its return and Sharpe ratio were below buy and hold. Its deflated Sharpe ratio was 0.135 over 35 trials.
- **The soccer strategies (`family: soccer-loss-both-short`):** each shorts country funds for one session after a cup match. The paper [Does the Soccer Loss Effect Survive Out of Sample?](../../papers/soccer-loss-effect/README.md) did not find the source's effect from 2005.
- **`eem-overnight-spy-overreaction`** does not hold `EWA`. It trades `EEM` after `SPY`'s moves, and was **rejected**, with a deflated Sharpe ratio of 0.465. Costs took 89% of its Sharpe ratio before costs. Its `wanted` block asks for hourly bars of the single-country funds of Levy and Lieberman (2013), `EWA` among them, in place of `EEM`.
- **`aud-copper-trend`** does not hold `EWA`. It holds `AUDUSD` while copper rises, and was **rejected**, though its Sharpe ratio was above `AUDUSD`'s own. It is the closest test to idea 3 of section 8.

The paper [betting-against-beta](../../papers/betting-against-beta/README.md) also has `EWA` among its 16 country funds.

The lesson for `EWA`: no rule that chose among the country funds beat holding them all, and one-session trades fail once costs are paid. No rule has yet tested `EWA`'s own daily reversal.

**Earlier draws.** No earlier draw named `EWA`. `draw-1222221614`, this one, is the first research draw on it.

## 7. This quarter

### The quarter's news

This unattended run read no external page, so it gives no event about the fund itself, such as a change of index rules. The registered datasets give the following, from 2026-10-01 to 2026-12-21.

- **The fund against the market.** From the close of 2026-09-30 to 2026-12-21, `EWA` fell 4.70% in total return, `SPY` 3.78%, `EFA` 4.47% and `EEM` 12.62%. In October `EWA` rose 4.34% and `SPY` fell 0.91%. In November `EWA` fell 5.45% and `SPY` 3.02%. To 2026-12-21, December was down 3.40% for `EWA` and up 0.12% for `SPY`. The quarter's high in total return was on 2026-11-04.
- **The Australian dollar.** `AUDUSD` fell 6.50% over the same span, with 5.88% of it in November. So in Australian dollars the fund rose by about 2% over the quarter.
- **The largest days.** The best were 2026-11-04 (+2.68%, with `SPY` +1.65%), 2026-11-27 (+1.86%, `SPY` +1.62%) and 2026-11-23 (+1.83%, `SPY` +4.71%). The worst were 2026-12-10 (−3.13%, `SPY` −2.93%), 2026-12-14 (−2.23%, `SPY` −1.11%) and 2026-11-19 (−2.05%, `SPY` −1.96%). This report read no source for these days.
- **The RBA.** `macro-calendar` gives two scheduled decisions in the quarter, on 2026-11-03 and 2026-12-08, each at 03:30 UTC. That is after the US close of the day before, so the sessions of 2026-11-03 and 2026-12-08 took them. `scripts/ticker_news.py` gives `EWA` −1.19% on 2026-11-03 (−1.49% less `SPY`) and −0.73% on 2026-12-08 (−1.18% less `SPY`). The store has no record of what the RBA decided.
- **The FOMC.** Two scheduled statements, on 2026-10-28 and 2026-12-09, each at 14:00 Eastern Time, during the session. `EWA` returned +0.37% on 2026-10-28 (+0.03% less `SPY`) and +0.04% on 2026-12-09 (−0.02% less `SPY`).
- **MSCI's review.** By the rule in `macro-calendar`, MSCI's semi-annual review was as of the close of 2026-11-30. `EWA` returned +0.18% that day, or −0.45% less `SPY`. This report read no list of the review's changes.
- **The distribution.** The December distribution went ex on 2026-12-15, about 1.9% of the price (section 1).
- **Football:** `international-results` holds only the finals of the cups, so it can't show the team's other matches.
- **Sentiment:** not applicable. `gdelt` has no series for `EWA` (`scripts/ticker_news.py`), so the report has no mentions or emotions for the quarter.

### Ahead

Known or likely events from 2026-12-22 to the end of 2027Q1 (2027-03-31):

- **2027-01-27 and 2027-03-17: the FOMC's statements,** from `macro-calendar`.
- **The RBA's decisions of 2027:** on 2026-12-22 the store had no date for the next one (`rba.ahead` gives 999). By its rule, a scheduled decision is known from 1 January of its year.
- **2027-02-26: MSCI's quarterly review,** as of the close of the last business day of February, by the rule in `macro-calendar`.
- **The distribution:** the store's ex-dates are in June and December, so this window likely has none.

**Fund risk.** The store shows no gap. This run read no announcement from the issuer or from MSCI. So it does not know of a planned change to the fund or to its index.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`.

- **Fade the fund's move against `SPY` for one day.** The lag-1 autocorrelation is −0.145, thirteen standard errors below zero, and larger than `EWH`'s and `EWG`'s (section 4). Rule: each day, take the fund's return less its beta to `SPY` times `SPY`'s return, with the beta from the past 252 days only. Hold the fund for the next session against the sign of that residual. Use the registered Asia-Pacific country funds (`EWA`, `EWH`, `EWJ`, `EWY`), not `EWA` alone, and start in 2004, after the stale bars of section 3. Source: Levy and Lieberman (2013, #2226), which needs its review first. Refuted if the net Sharpe ratio is not above zero after the spread and commissions, or if it fails the deflated Sharpe ratio. Section 6 shows how hard the cost test is for a one-session trade. It is a revision of `eem-overnight-spy-overreaction`, so it counts in that family. `data_through: 2026-12-21`.
- **Hold `EWA` only when the Australian dollar trends up.** Hold `EWA` in the months when `AUDUSD`'s 12-month change is positive, and bills otherwise, read at the month's start. The fund's monthly correlation with `AUDUSD` is 0.84 (section 4). Source: [Time Series Momentum](../literature/time-series-momentum.md) and [Currency Momentum Strategies](../literature/currency-momentum.md). Refuted if the net Sharpe ratio is not above `EWA`'s own over the same span, or if it fails the deflated Sharpe ratio. It shares the trend signal of `time-series-momentum-countries`, so it counts as a trial in the family `time-series-momentum`. `data_through: 2026-12-21`.
- **Hold `EWA` while copper trends up.** Hold `EWA` while copper's 63-day return is positive, and bills otherwise. It moves the signal of `aud-copper-trend` from the currency to the shares. Source: Chen and Rogoff (2003, #2059), which needs its review first. Refuted if the net Sharpe ratio is not above `EWA`'s own over the same span. Also refuted if copper's trend adds nothing to `EWA`'s own 63-day trend. It is a revision of `aud-copper-trend`, so it counts in that unit's family, `aud-calm-filter`. `data_through: 2026-12-21`.
- **Hold `EWA` before the RBA's decisions.** Buy `EWA` at the close two sessions before the session that takes each scheduled RBA decision. Sell it at the last US close before the announcement, and hold bills otherwise. Take the dates from `rba.decision`, as known then, from 2008. Source: [The Pre-FOMC Announcement Drift](../literature/pre-fomc-drift.md), moved to the RBA. The two decisions of this quarter are a description, not a test. Refuted if the mean excess return over bills is not above zero after costs. Also refuted if it fails StepM against the same window before the FOMC's statements. `rba.decision` holds about 200 decisions, which give little power for a small drift. `data_through: 2026-12-21`.
- **Trade `EWA` against the Canadian fund.** Register EWC, estimate the hedge ratio from the past 252 days only, and hold the spread against its deviation from its mean. Source: [Algorithmic Trading](../literature/algorithmic-trading-chan.md), whose own result has no costs and a hindsight choice of parameters. Refuted if the net Sharpe ratio is not above zero after costs, over the span after the book's publication in 2013. Also refuted if it fails the deflated Sharpe ratio. `data_through: 2026-12-21`.
