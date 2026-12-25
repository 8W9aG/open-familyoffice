---
ticker: EWJ
written: 2026-12-24T23:50:38Z
quarter: 2026Q4
data_through: 2026-12-23
driver: ""
summary: >-
  A US-listed fund of Japanese shares, quoted in dollars, with daily bars from 1996-03-18. It
  has earned little more than bills over the whole sample, with a loss of more than half from
  2000 to 2003, and its daily return partly reverses the next day. The strategies that hold it
  trade it as one of the country funds, and none of them beat simply holding those funds.
sources:
  - "Registry dataset yahoo-finance, series EWJ (daily bars with splits and dividends, 1996-03-18 to 2026-12-23)"
  - "Registry dataset yahoo-finance, series SPY, EFA, EEM, EWY, EWH and EWG (daily bars, for the comparisons of sections 4 and 7)"
  - "Registry dataset fred, series DEXJPUS (yen to one US dollar, to 2026-12-18) and IR3TIB01JPM156N (Japan's three-month interbank rate)"
  - "Registry dataset macro-calendar, series boj.decision, boj.ahead, fomc.statement and the market.msci_review rule (registry/datasets/macro-calendar.yaml)"
  - "Registry dataset gdelt (no EWJ series; registry/datasets/gdelt.yaml)"
  - "HMRC's list of approved offshore reporting funds, as recorded in open_familyoffice/offshore_funds/__init__.py"
  - registry/tickers/EWJ.yaml
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/withholding/__init__.py
---

## 1. What it is

`EWJ` is the iShares MSCI Japan ETF (`registry/tickers/EWJ.yaml`). It is a US exchange-traded fund, and its name says that it holds Japanese shares and follows an MSCI index of them. It trades on NYSE Arca in US dollars, and the registry marks the venue as regulated. The registry gives it the team `Japan`, so the football strategies map the Japanese national team to it. This unattended run read no page from the issuer or from MSCI. So this report gives no index rules, member count, weights, expense ratio or assets.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars in the store traded about 5.23 million shares, or about $478 million. That is several times the volume of `EWH` ([EWH](EWH.md)) or `EWG` ([EWG](EWG.md)). The registry has no quoted spread for `EWJ`, so the harness estimates its spread from the bars' ranges. The fee model is `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`). An order pays $0.005 a share, with a $1.00 minimum. At the close of $89.84 on 2026-12-23, that is about 0.6 basis points. A short pays the model's default borrow fee of 0.20% a year, because the repo has no borrow rate for this fund.

**Split.** The store shows one split, a reverse split of one new share for four old ones, on 2016-11-07. Yahoo restated the earlier prices, so the first close of $60.25 in the store is on today's share basis. It is not the price that traded in 1996.

**Dividends.** The store shows two distributions a year since 2008, in June and in December. The last six were on 2024-06-11 (0.75% of the price), 2024-12-17 (1.57%), 2025-06-16 (0.81%), 2025-12-16 (3.79%), 2026-06-15 (0.53%) and 2026-12-15 (0.41%). The one of December 2025 was the largest since December 2000. A rule that reads closes and not total returns sees a false fall of that size on each ex-date.

**Tax (`open_familyoffice/costs/tax.py`, `open_familyoffice/withholding/__init__.py`).** The model treats the fund as a share of a US company, except in the UK.

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching. `EWJ` is on HMRC's list of reporting funds with effect from 2024-09-01 (`open_familyoffice/offshore_funds/__init__.py`). A gain on a holding that started before that date is an offshore income gain, taxed as income, unless the holder elects a deemed disposal. A gain on a later holding is a capital gain, with the GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income. A book of foreign shares over NZD 50,000 at cost is under the FIF rules.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the ticker is in US dollars, so the model takes its dividends as from the US. It withholds 0% for a US holder, 15% for the UK, Australia and New Zealand, and 30% for the UAE. Any Japanese tax on the dividends that the fund receives is paid inside the fund. The model does not see it, and this report has no source for its rate.

## 2. Who runs it

`EWJ` is a fund, so this section names its manager and its index provider. Its registered name puts it in the iShares family and names MSCI as the index provider (`registry/tickers/EWJ.yaml`). This unattended run read no prospectus and no page from either. So it gives no portfolio managers, no board, and no history of the index's rules. The next renewal, in an interactive run, can fill these in from the prospectus.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` (`EWJ`) | Daily bars, splits and distributions, from 1996-03-18 | No quotes, no net asset value, no holdings |
| `fred` (`DEXJPUS`) | Yen to one dollar at noon in New York, from 1971 | Four hours before the fund's close, and published later |
| `macro-calendar` (`boj.decision`) | The Bank of Japan's decisions, from 1998 | The dates only: no rate, and most times are assumed |
| `gdelt` | No series for `EWJ` | No news count or emotion for the fund |

- **History:** 7,743 bars from 1996-03-18 to 2026-12-23, with no gap over 7 days. The longest is 7 days, from 2001-09-10 to 2001-09-17, when NYSE closed from 11 to 14 September 2001 (`macro-calendar`, `market.holiday`).
- **Thin early bars:** the first bar traded 16,300 shares, on today's share basis. No bar has zero volume. 13 bars have an equal high and low, and the last of them is 1996-09-09. So stale closes are less of a problem here than in `EWG` or `EWH`.
- **Distributions:** the store's `Adj Close` steps by −0.40% on 2026-12-08, a day with no distribution. The latest pulls adjusted only the bars from that day on for the distribution of 2026-12-15. The harness's total returns (`open_familyoffice/data/markets/actions.py`) count each distribution on its ex-date, so they are not affected.
- **Timing:** each bar is the close of the US session. The shares that the fund holds trade in Japan. Our data has no record of that exchange's hours. A fund return on one date can mix Japanese prices with US news that the Japanese market did not yet price. That can explain part of the negative autocorrelation of section 4.
- **Currency:** the fund's price is in dollars and its shares are in yen, so each return holds a currency part. `DEXJPUS` and the fund's close have different times, so a daily split of the two parts is not exact. Yahoo's `JPYUSD` has false bars in 2008 and 2009 (#3156). This report uses `DEXJPUS` for that reason.
- **Survivorship:** the fund exists for the whole sample, so its own history has no survivorship bias. But the registry has no history of its holdings.

**What our copy cannot show, and better sources:**

- **Net asset value and premium** (the issuer's daily files, free, high). They would split a fund return into a Japanese part and a US-session part. They would also show whether the reversal of section 4 is in the premium.
- **A Japanese index in yen at its own close** (an exchange or index provider, key or paid, high). It would date each move to the session that made it, and split shares from currency.
- **The Bank of Japan's decisions with their rates and exact times** (Bank of Japan, free, medium): `boj.decision` gives the dates, but not what was decided.
- **The fund's holdings, as known then** (the issuer's daily files, free, medium): a test of exporters against domestic companies needs them.
- **Quotes and borrow rates** (Polygon.io or NYSE TAQ, paid, medium): daily bars only estimate the spread, and the borrow fee is a default.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py EWJ` through 2026-12-23, and the monthly and yearly comparisons from the same store. They describe the past and test nothing.

- **Return and risk:** the fund returned 2.81% a year over 30.8 years, at a volatility of 22.61%. Its Sharpe ratio over bills was 0.13 ± 0.18, so the sample can't tell it from zero.
- **Largest loss:** 58.95%, from 2000-03-31 to 2003-04-25. The recovery took 1,103 days from that low. The high in total return is 2026-10-06. On 2026-12-23 the fund was 9.2% below it.
- **Shape:** the skew is 0.34 and the kurtosis 10.67, against 3 for a normal distribution. The tail exponents are 2.80 ± 0.14 for losses and 2.71 ± 0.14 for gains. Both are below 3, so the tails are heavy.
- **Autocorrelation:** at lag 1 the daily return is −0.095, against a standard error of 0.011. So about a tenth of a day's move reverses the next day. At lag 5 it is −0.033, and at lag 21 −0.018. The lag-1 figure was −0.100 from 1996 to 2002, −0.113 from 2003 to 2012 and −0.068 from 2013. Absolute returns show 0.237, 0.224 and 0.166 at lags 1, 5 and 21, so volatility clusters.
- **Calendar:** Tuesday has the highest daily mean (+0.067% ± 0.035%) and Monday the lowest (−0.031% ± 0.039%). April has the highest monthly mean (+0.063% ± 0.054%) and August the lowest (−0.028% ± 0.049%). No mean is two standard errors from zero, and these are the extremes of 17, so they are not evidence of a pattern.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y`. The daily mean was +0.057% ± 0.021% in condition 1 and +0.031% ± 0.025% in condition 2, which hold 75% of the days. It was −0.074% ± 0.084% in condition 3 and −0.041% ± 0.048% in condition 4. The daily standard deviation rose from 1.158% in condition 1 to 1.876% in condition 3.
- **Benchmarks:** the daily correlation with `SPY` is 0.645, with a beta of 0.76 ± 0.02. With `AGG` it is 0.053, with `GLD` 0.151 and with `BTC-USD` 0.193.
- **Dependency graph:** the latest build has no usable edge. The build as of 2020-01-01 suggested one: `IR3TIB01EZM156N`, the euro area's three-month rate, at a lag of five months with a negative sign (`registry/draws/draw-1216063652.json`). The report [IR3TIB01EZM156N](IR3TIB01EZM156N.md) covers it. It is a hypothesis from data before 2020, not a result.

**Monthly correlations,** in total return to November 2026:

| With | Months | Correlation |
| --- | ---: | ---: |
| `EFA` | 303 | 0.81 |
| `EEM` | 283 | 0.69 |
| `SPY` | 368 | 0.63 |
| `EWY` | 318 | 0.63 |
| `EWG` | 368 | 0.58 |
| `EWH` | 368 | 0.55 |

**The yen.** The monthly correlation of the fund with the yen's value in dollars (`DEXJPUS`, inverted) is 0.27 over 368 months. It has not been stable: 0.58 from April 1996 to 2004, −0.13 from 2005 to 2014, and 0.20 from 2015. A dollar holder always carries the yen, so a correlation near zero means that Japanese shares in yen tended to fall when the yen rose. `EWG`'s correlation with the euro is much higher, at 0.62 ([EWG](EWG.md)).

**Year by year.** In total return, `EWJ` beat `SPY` by most in 1999 (+60.9% against +20.4%), 2005 (+24.3% against +4.8%) and 2002 (−9.9% against −21.6%). It lagged by most in 1997 (−24.4% against +33.5%), 2021 (+1.2% against +28.7%), 1998 (+4.0% against +28.7%) and 2009 (+3.1% against +26.4%). In 2025 it gained 25.9%, against 17.7% for `SPY` and 31.6% for `EFA`. In 2026 to 2026-12-23 it gained 12.3%, against 8.9% for `SPY` and 6.2% for `EFA`.

**The largest moves.** The table has the ten worst days and the five best. "Not checked" means that this report read no source for that day.

| Date | EWJ | SPY | At the time |
| --- | ---: | ---: | --- |
| 2008-10-15 | −10.41% | −9.84% | Not checked |
| 2020-03-12 | −9.80% | −9.57% | Not checked |
| 2008-11-06 | −8.65% | −5.54% | Not checked |
| 2008-09-29 | −7.75% | −7.84% | Not checked |
| 2011-03-14 | −7.03% | −0.60% | Not checked |
| 2001-03-14 | −6.72% | −1.97% | Not checked |
| 2008-03-14 | −6.64% | −1.55% | Not checked |
| 2020-03-16 | −6.59% | −10.94% | Not checked |
| 1998-04-27 | −6.59% | −1.89% | Not checked |
| 2008-11-19 | −6.41% | −6.41% | Not checked |
| 1998-09-01 | +10.32% | +4.23% | Not checked |
| 1998-06-17 | +10.64% | +2.09% | Not checked |
| 2008-10-28 | +12.18% | +11.69% | Not checked |
| 1998-10-07 | +13.08% | −1.49% | Not checked |
| 2008-10-13 | +15.82% | +14.52% | Not checked |

Six of the fifteen days are from September to November 2008, and four are from 1998. On six days the fund moved at least 6% while `SPY` moved about 2% or less. They are 1998-04-27, 1998-06-17, 1998-10-07, 2001-03-14, 2008-03-14 and 2011-03-14. So the fund has large moves of its own as well as the world market's.

## 5. What drives it

1. **The markets of the developed world.** The monthly correlation is 0.81 with `EFA`, the fund of developed markets outside North America, and 0.63 with `SPY` (section 4). `EFA` may hold Japanese shares itself, and this report read no list of its holdings. So part of the 0.81 can be the same shares counted twice.
2. **The US market, through the session.** The daily beta to `SPY` is 0.76. The fund trades in the US session, so its price can take in US news before the Japanese shares do. Levy and Lieberman (2013, #2226) study this in country funds, and the project read their working paper for `eem-overnight-spy-overreaction`. For Asia and Australia, the S&P 500's effect on the funds' prices averages 89% in their data. On the indices' returns the next day it averages 49%. They say that the next US open corrects it. Their sample ends in December 2010. The paper has no review page yet.
3. **The yen.** Section 4 shows that the yen's part of the dollar return changes with the period. Menkhoff, Sarno, Schmeling and Schrimpf find momentum in currencies, mostly in minor ones ([Currency Momentum Strategies](../literature/currency-momentum.md)). Koijen, Moskowitz, Pedersen and Vrugt study carry, which for currencies is the interest-rate differential ([Carry](../literature/carry.md)). Japan's three-month interbank rate was 1.85% in November 2026 (`IR3TIB01JPM156N`). Ranaldo and Söderlind (2010, #1082) study safe-haven currencies, and it has no review yet.
4. **The Bank of Japan.** Its decisions are in `macro-calendar` (`boj.decision`), with 361 scheduled ones from January 1998. The dataset stamps them before the US open of the same date. Lucca and Moench find that US shares rise before the FOMC's statements ([The Pre-FOMC Announcement Drift](../literature/pre-fomc-drift.md)). The project's literature has no test of the same drift before the Bank of Japan's decisions.
5. **Correlation in falls.** Longin and Solnik study five equity markets, Japan among them. They find that the correlation between markets rises in bear markets and not in bull markets ([Extreme Correlation of International Equity Markets](../literature/extreme-correlation.md)). Five of the ten worst days of section 4 agree, with `SPY` down more than 6%. The other five do not.
6. **Trend and value across countries.** Asness, Moskowitz and Pedersen find momentum and value across country indices ([Value and Momentum Everywhere](../literature/value-momentum-everywhere.md)). Among Japanese stocks, their value strategy did well and their momentum strategy did not. Moskowitz, Ooi and Pedersen find time-series momentum in equity index futures ([Time Series Momentum](../literature/time-series-momentum.md)). None of the project's three tests of these on the country funds beat buy and hold (section 6).
7. **Oil.** Jones and Kaul study oil shocks and share returns in four countries, Japan among them. In Japan, oil shocks moved shares by more than their effect on cash flows explains ([Oil and the Stock Markets](../literature/oil-and-stock-markets.md)).
8. **Football.** Edmans, García and Norli find that a loss by a national team lowers its country's index the next day ([Sports Sentiment and Stock Returns](../literature/sports-sentiment.md)). The project's test from 2005 did not find the effect (section 6).

**Literature.** Four open issues with no review yet bear on this fund. Two are #2226 (Levy and Lieberman, 2013) and #1082 (Ranaldo and Söderlind, 2010). The others are #1378 (Brusa, Savor and Wilson, 2020) and #1927 (Antonacci, on dual momentum). This report opened no issue, because an unattended run can't check a new source.

## 6. What the project knows

Five strategies have `EWJ` in their tickers, each as one of the 39 country funds. No portfolio holds them. The table gives the results recorded in `backtests/`, net of costs and before UK tax.

| Strategy | Span of the record | Return a year | Sharpe | Largest loss | Comparison | Verdict |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `country-etf-five-year-value` | 2001 to 2026 | 7.1% | 0.38 | 62% | buy and hold of the funds 8.2%, Sharpe 0.43 | **candidate** |
| `country-etf-momentum-12-1` | 1997 to 2026 | 5.6% | 0.27 | 62% | buy and hold of the funds 6.8%, Sharpe 0.33 | **rejected** |
| `time-series-momentum-countries` | 1997 to 2026 | 5.0% | 0.30 | 31% | buy and hold of the funds 6.9%, Sharpe 0.34 | **rejected** |
| `soccer-loss-short` | 1996 to 2026 | −4.1% | −1.01 | 76% | cash 2.4% a year | **rejected** |
| `soccer-loss-both-short` | 1996 to 2026 | −7.2% | −1.38 | 91% | cash 2.4% a year | **rejected** |

- **`country-etf-five-year-value`:** each quarter it holds the 13 funds whose price is lowest against its level of five years ago. Its deflated Sharpe ratio was 0.971, over the level of 0.95, so the record says candidate. But it earned less than buy and hold of the same funds, and it failed StepM and the 50% drawdown cap. Its write-up calls the thesis refuted.
- **`country-etf-momentum-12-1`:** it holds the third of the funds with the highest return from 12 months to 1 month before. Its Sharpe ratio was below buy and hold of the same funds. Its deflated Sharpe ratio was 0.932, under 0.95, and it failed StepM and the drawdown cap.
- **`time-series-momentum-countries`:** it holds each fund whose 252-day return is positive, else bills, in the family `time-series-momentum`. It cut the largest loss to 31%, but its return and Sharpe ratio were below buy and hold. Its deflated Sharpe ratio was 0.129 over 36 trials.
- **The soccer strategies (`family: soccer-loss-both-short`):** each shorts country funds for one session after a cup match. The paper [Does the Soccer Loss Effect Survive Out of Sample?](../../papers/soccer-loss-effect/README.md) did not find the source's effect from 2005.
- **`eem-overnight-spy-overreaction`** does not hold `EWJ`. It trades `EEM` overnight after `SPY`'s moves, and was **rejected**, with a deflated Sharpe ratio of 0.142. Its write-up asks for hourly bars of Levy and Lieberman's own funds, `EWJ` among them.

The paper [betting-against-beta](../../papers/betting-against-beta/README.md) also has `EWJ` among its country funds.

The lesson for `EWJ`: no rule that chose among the country funds beat buying and holding them all. No rule has yet tested `EWJ`'s own daily reversal, its yen part or the Bank of Japan's decisions.

**Earlier draws.** One explore draw named `EWJ` in a suggestion: `draw-1216063652` listed the euro-rate edge of section 4. It led to a strategy on S&P 100 stocks, which does not hold `EWJ`. `draw-1224234713`, this one, is the first research draw on it.

## 7. This quarter

### The quarter's news

This unattended run read no external page, so it gives no event about the fund itself, such as a change of index rules. The registered datasets give the following, from 2026-10-01 to 2026-12-23.

- **The fund against the market.** From the close of 2026-09-30 to 2026-12-23, `EWJ` fell 7.44% in total return, `SPY` 3.39% and `EFA` 3.38%. `EEM` fell 13.53% and `EWY` 20.94%. `EWJ` fell 4.67% in October and 3.21% in November. To 2026-12-23, December was up 0.31% for `EWJ` and 0.53% for `SPY`. The quarter's high in total return was on 2026-10-06 and its low on 2026-11-20.
- **The yen.** The dollar cost 157.25 yen on 2026-09-30 and 161.67 on 2026-12-18, the last value in the store (`DEXJPUS`). So the yen lost about 2.7% against the dollar, a part of the fund's fall.
- **The largest days.** The best were 2026-11-23 (+4.16%, with `SPY` +4.71%), 2026-11-09 (+3.65%, `SPY` +2.37%) and 2026-12-17 (+3.45%, `SPY` +3.30%). The worst were 2026-11-05 (−5.97%, `SPY` −4.41%), 2026-11-20 (−4.11%, `SPY` −3.64%) and 2026-12-10 (−3.34%, `SPY` −2.93%). All six moved with `SPY`. This report read no source for these days.
- **The Bank of Japan.** Two scheduled decisions, on 2026-10-30 and 2026-12-18. `macro-calendar` puts each at an assumed 16:00 Japan time, before the US open, so the US session of the same date took it. `scripts/ticker_news.py` gives `EWJ` −2.14% on 2026-10-30 (−0.37% less `SPY`) and +0.29% on 2026-12-18 (−1.18% less `SPY`). The store has no record of what the Bank decided.
- **The FOMC.** Two scheduled statements, on 2026-10-28 and 2026-12-09, each at 14:00 Eastern Time, during the session. `EWJ` returned −0.27% on 2026-10-28 (−0.62% less `SPY`) and +0.52% on 2026-12-09 (+0.47% less `SPY`).
- **MSCI's review.** By the rule in `macro-calendar`, MSCI's semi-annual review was as of the close of 2026-11-30. `EWJ` returned +0.97% that day, or +0.33% more than `SPY`. This report read no list of the review's changes.
- **The distribution.** The December distribution went ex on 2026-12-15, about 0.41% of the price. The fund's total return that day was −1.17%, or +0.10% less `SPY`.
- **Sentiment:** not applicable. `gdelt` has no series for `EWJ` (`scripts/ticker_news.py`), so the report has no mentions or emotions for the quarter.

### Ahead

Known or likely events from 2026-12-24 to the end of 2027Q1 (2027-03-31):

- **The Bank of Japan's decisions:** the store holds no date for 2027 yet. `boj.ahead` gives 999 on its last bar, which means that no next decision is known. The dataset makes a year's dates known on 1 January of that year.
- **2027-01-27 and 2027-03-17: the FOMC's statements,** from `macro-calendar`.
- **2027-02-26: MSCI's quarterly review,** as of the close of the last business day of February, by the rule in `macro-calendar`.
- **The distribution:** the store's recent ex-dates are in June and December, so this window likely has none.

**Fund risk.** The store shows one reverse split, in 2016, and no gap. This run read no announcement from the issuer or from MSCI. So it does not know of a planned change to the fund or to its index.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`.

- **Hedge the yen out of `EWJ`.** Hold `EWJ` and short `JPYUSD` for the same dollar value, reset each month. Do so in the months when the US three-month rate is above Japan's. The rates are `IR3TIB01USM156N` and `IR3TIB01JPM156N`, as known then. Hold `EWJ` alone in other months. The hedge earns the rate gap and takes out the currency's part of the risk. Source: [Carry](../literature/carry.md), and the unstable yen correlation of section 4. Refuted if the net Sharpe ratio is not above `EWJ`'s own, or if the largest loss is not smaller. The store must first drop the false bars of #3156. `data_through: 2026-12-23`.
- **Hold `EWJ` before the Bank of Japan's decisions.** Buy `EWJ` at the close two sessions before the US session that takes each scheduled decision. Sell it at the close before that session, and hold bills otherwise. Take the dates from `boj.ahead`, as known then, from 1998. Source: [The Pre-FOMC Announcement Drift](../literature/pre-fomc-drift.md), moved to the Bank of Japan. The two decisions of this quarter are a description, not a test. Refuted if the mean excess return over bills is not above zero after costs, or if it fails StepM against the same window in `SPY`. About 360 decisions give little power for a small drift. `data_through: 2026-12-23`.
- **Fade the fund's move against `SPY` for one day.** The lag-1 autocorrelation is −0.095, more than eight standard errors below zero, though it is weaker from 2013 (section 4). Rule: each day, take the fund's return less its beta to `SPY` times `SPY`'s return, with the beta from the past 252 days only. Hold the fund for the next session against the sign of that residual. The reports [EWH](EWH.md) and [EWA](EWA.md) give the same idea, so test it once, on the Asia-Pacific funds together. `EWJ` trades the most dollars of the funds compared in section 1, so it is the fairest test of the costs. Source: Levy and Lieberman (2013, #2226), which needs its review first. Refuted if the net Sharpe ratio is not above zero after the spread and commissions, or if it fails the deflated Sharpe ratio. It is a revision of `eem-overnight-spy-overreaction`, so it counts in that family. `data_through: 2026-12-23`.
- **Hold `EWJ` in calm conditions only.** Hold `EWJ` in conditions 1 and 2 of section 4, and bills in conditions 3 and 4, read from `VIXCLS` and `T10Y2Y` as known the day before. The means were negative in conditions 3 and 4, which hold 25% of the days, but each is within one standard error of zero. Source: the numbers block of this report, a description in sample, and [Extreme Correlation of International Equity Markets](../literature/extreme-correlation.md). Refuted if the net Sharpe ratio is not above `EWJ`'s own (0.13), or if the largest loss is not smaller. `data_through: 2026-12-23`.
