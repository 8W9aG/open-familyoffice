---
ticker: EWY
written: 2026-12-25T03:31:31Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  A US-listed fund of South Korean shares, quoted in dollars, with daily bars from 2000-05-12. It
  has large moves of its own, and in 2025 and 2026 it moved closely with the memory-chip maker
  Micron. A distribution of 11.5% of its price in December 2026 looks like a fall to any rule
  that reads only closes, and one of the project's strategies is such a rule.
sources:
  - "Registry dataset yahoo-finance, series EWY (daily bars with dividends, 2000-05-12 to 2026-12-24)"
  - "Registry dataset yahoo-finance, series SPY, EFA, EEM, EWJ, EWH, EWG, MU and SMH (daily bars, for the comparisons of sections 4 and 7)"
  - "Registry dataset macro-calendar, series fomc.statement, market.holiday and the market.msci_review rule (registry/datasets/macro-calendar.yaml)"
  - "Registry dataset sec-edgar, series 723125 (Micron's 8-K filings, as docs/tickers/MU.md reports them)"
  - "Registry dataset gdelt (no EWY series; registry/datasets/gdelt.yaml)"
  - "HMRC's list of approved offshore reporting funds of 2026-12-04, as recorded in open_familyoffice/offshore_funds/__init__.py"
  - registry/tickers/EWY.yaml
  - registry/graphs/suggested-edges.json
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/withholding/__init__.py
---

## 1. What it is

`EWY` is the iShares MSCI South Korea ETF (`registry/tickers/EWY.yaml`). It is a US exchange-traded fund, and its name says that it holds South Korean shares and follows an MSCI index of them. It trades on NYSE Arca in US dollars, and the registry marks the venue as regulated. The registry gives it the team `South Korea`, so the football strategies map that national team to it. This unattended run read no page from the issuer or from MSCI. So this report gives no index rules, member count, weights, expense ratio or assets.

**Venue, hours and costs.** The regular session is 09:30 to 16:00 Eastern Time. The median day of the last 252 bars in the store traded about 16.4 million shares, or about $2.51 billion. That is about five times the dollar volume of `EWJ` ([EWJ](EWJ.md)). The registry has no quoted spread for `EWY`, so the harness estimates its spread from the bars' ranges. The fee model is `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`). An order pays $0.005 a share, with a $1.00 minimum. At the close of $126.69 on 2026-12-24, that is about 0.4 basis points. A short pays the model's default borrow fee of 0.20% a year, because the repo has no borrow rate for this fund.

**Splits.** The store shows none.

**Dividends.** The store shows 30 distributions. Since 2012 there has been one a year, in December. The last six were on 2021-12-13 (2.08% of the price), 2022-12-13 (1.20%), 2023-12-20 (2.54%), 2024-12-17 (2.34%), 2025-12-16 (2.20%) and 2026-12-15 (11.53%). The last one was $16.08 a share. As a part of the price, it is four times as large as any before it. Section 3 shows why it looks real, and section 6 shows what it does to a rule that reads closes.

**Tax (`open_familyoffice/costs/tax.py`, `open_familyoffice/withholding/__init__.py`).** The model treats the fund as a share of a US company, except in the UK.

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than a year pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching. `EWY` is not on HMRC's list of reporting funds (`open_familyoffice/offshore_funds/__init__.py`). So every gain on it is an offshore income gain, taxed as income, and the GBP 3,000 capital gains exemption does not apply to it. `EWJ` is on the list from 2024-09-01, so the two funds differ here.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income. A book of foreign shares over NZD 50,000 at cost is under the FIF rules.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the ticker is in US dollars, so the model takes its dividends as from the US. It withholds 0% for a US holder, 15% for the UK, Australia and New Zealand, and 30% for the UAE. On the distribution of December 2026, 15% is about 1.7% of the price, and 30% is about 3.5%. Any Korean tax on the dividends that the fund receives is paid inside the fund. The model does not see it, and this report has no source for its rate.

## 2. Who runs it

`EWY` is a fund, so this section names its manager and its index provider. Its registered name puts it in the iShares family and names MSCI as the index provider (`registry/tickers/EWY.yaml`). This unattended run read no prospectus and no page from either. So it gives no portfolio managers, no board, and no history of the index's rules. The next renewal, in an interactive run, can fill these in from the prospectus.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` (`EWY`) | Daily bars and distributions, from 2000-05-12 | No quotes, no net asset value, no holdings |
| `macro-calendar` | FOMC statements and MSCI's review dates | No Korean event, such as the Bank of Korea's decisions |
| `gdelt` | No series for `EWY` | No news count or emotion for the fund |

- **History:** 6,695 bars from 2000-05-12 to 2026-12-24, with no gap over 7 days. The longest is 7 days, from 2001-09-10 to 2001-09-17, when NYSE closed from 11 to 14 September 2001 (`macro-calendar`, `market.holiday`).
- **Thin early bars:** the first bar traded 5,300 shares. Three bars have zero volume, on 2000-08-30, 2001-03-16 and 2001-10-22. 27 bars have an equal high and low, and the last of them is 2001-10-22. So closes before the end of 2001 can be stale.
- **The distribution of December 2026:** the close fell from $139.47 on 2026-12-14 to $119.32 on 2026-12-15, or −14.4%. With the $16.08 added back, the return is −2.92%, near the −1.57% of `EEM` that day. So the price fell by about the amount that Yahoo gives, and the distribution is not a false row. The store does not say what it was made of, such as dividends or realised gains.
- **A false step in `Adj Close`:** the store's `Adj Close` steps by −11.5% on 2026-12-08, a day with no distribution, and by +13.0% on the ex-date. The latest pulls adjusted only the bars from 2026-12-08 on. The harness's total returns (`open_familyoffice/data/markets/actions.py`) count each distribution on its ex-date, so they are not affected. A study that reads `Adj Close` from the store is wrong by that step.
- **Timing:** each bar is the close of the US session. The shares that the fund holds trade in South Korea. Our data has no record of that exchange's hours. A fund return on one date can mix Korean prices with US news that the Korean market did not yet price.
- **Currency:** the fund's price is in dollars and its shares are in won, so each return holds a currency part. The registry has no won series, so this report can't split the two parts.
- **Survivorship:** the fund exists for the whole sample, so its own history has no survivorship bias. But the registry has no history of its holdings.

**What our copy cannot show, and better sources:**

- **The won against the dollar** (the Federal Reserve's H.10 rates on FRED, free, high). It would split shares from currency.
- **Samsung Electronics and SK Hynix in won** (Yahoo Finance, free, high). `mu-korea-dram-lead-lag` already asks for them under `wanted`.
- **The fund's holdings, as known then** (the issuer's daily files, free, high). They would show how much of the fund is memory chips, and when that changed.
- **Net asset value and premium** (the issuer's daily files, free, medium). They would split a fund return into a Korean part and a US-session part.
- **The notice of each distribution** (the issuer, free, medium): the amount, its parts and the day it was announced.
- **Quotes and borrow rates** (Polygon.io or NYSE TAQ, paid, medium): daily bars only estimate the spread, and the borrow fee is a default.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py EWY` through 2026-12-24, and the other comparisons from the same store. They describe the past and test nothing.

- **Return and risk:** the fund returned 9.11% a year over 26.6 years, at a volatility of 33.97%. Its Sharpe ratio over bills was 0.37 ± 0.19, about two standard errors from zero.
- **Largest loss:** 74.15%, from 2007-10-31 to 2008-11-20. The recovery took 3,097 days from that low. The high in total return is 2026-06-18. The fund was 43.8% below it on 2026-11-20, and 34.4% below it on 2026-12-24.
- **Shape:** the skew is 0.25 and the kurtosis 13.48, against 3 for a normal distribution. The tail exponents are 2.61 ± 0.14 for losses and 2.56 ± 0.14 for gains. Both are below 3, so the tails are heavy.
- **Autocorrelation:** at lag 1 the daily return is −0.089, against a standard error of 0.012. At lag 5 it is −0.044, and at lag 21 −0.022. The lag-1 figure is not stable. It was −0.047 from 2000 to 2006, −0.096 from 2007 to 2012, +0.006 from 2013 to 2019 and −0.151 from 2020. Absolute returns show 0.239, 0.319 and 0.228 at lags 1, 5 and 21, so volatility clusters strongly.
- **Volatility now:** the daily returns of 2026 have an annual volatility of 63.7%, against 27.3% in 2025 and 22.8% in 2024.
- **Calendar:** Wednesday has the highest daily mean (+0.191% ± 0.057%) and Friday the lowest (−0.007% ± 0.056%). Wednesday's mean is 3.3 standard errors from zero. It was +0.188% ± 0.127% from 2000 to 2008, +0.177% ± 0.076% from 2009 to 2017 and +0.208% ± 0.089% from 2018. It is the largest of 17 means that this report read, and no source predicted it. April has the highest monthly mean (+0.196% ± 0.085%) and September the lowest (−0.061% ± 0.091%).
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y`. The daily mean was +0.062% ± 0.029% in condition 1 and +0.084% ± 0.043% in condition 2, which hold 83.5% of the days. It was −0.118% ± 0.171% in condition 3 and +0.012% ± 0.102% in condition 4. The daily standard deviation rose from 1.551% in condition 1 to 2.929% in condition 4.
- **Benchmarks:** the daily correlation with `SPY` is 0.664, with a beta of 1.18 ± 0.03. With `AGG` it is 0.006, with `GLD` 0.185 and with `BTC-USD` 0.176.
- **Dependency graph:** the latest build has no usable edge. The build as of 2020-01-01 suggested two, both monthly and with a negative sign. One is `IR3TIB01EZM156N`, the euro area's three-month rate, at a lag of five months (`registry/draws/draw-1218022444.json`). The other is `IR3TIB01DKM156N`, Denmark's rate, at a lag of three months (`registry/draws/draw-1217220522.json`). They are hypotheses from data before 2020, not results.

**Monthly correlations,** in total return from June 2000 to November 2026, or from the other fund's first full month:

| With | Months | All | 2000 to 2009 | 2010 to 2019 | From 2020 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `EEM` | 283 | 0.85 | 0.87 | 0.90 | 0.84 |
| `EFA` | 303 | 0.73 | 0.77 | 0.78 | 0.67 |
| `EWG` | 318 | 0.69 | 0.74 | 0.76 | 0.59 |
| `SPY` | 318 | 0.69 | 0.77 | 0.67 | 0.62 |
| `SMH` | 317 | 0.67 | 0.67 | 0.56 | 0.77 |
| `EWJ` | 318 | 0.63 | 0.62 | 0.54 | 0.74 |
| `EWH` | 318 | 0.59 | 0.67 | 0.77 | 0.35 |
| `MU` | 318 | 0.58 | 0.55 | 0.33 | 0.78 |

**From a country fund to a chip fund.** The table shows the change. From 2010 to 2019 the fund moved more with `EWH` (0.77) than with `MU` (0.33). From 2020 the order is the other way, at 0.35 and 0.78. The daily correlation with `MU` was 0.447 from 2010 to 2019, 0.565 from 2020 to 2024 and 0.759 in 2025 and 2026. Over the same three spans the daily correlation with `SPY` went from 0.731 to 0.718 and then 0.592.

**Year by year.** In total return, `EWY` beat `SPY` by most in 2025 (+95.4% against +17.7%), 2001 (+45.7% against −11.8%) and 2005 (+53.9% against +4.8%). In full years, it lagged by most in 2024 (−20.5% against +24.9%), 2021 (−7.6% against +28.7%) and 2013 (+3.5% against +32.3%). In 2026 to 2026-12-24 it gained 47.9%, against 9.8% for `SPY` and 6.4% for `EEM`.

**The largest moves.** The table has the twelve worst days and the eight best. "Not checked" means that this report read no source for that day.

| Date | EWY | SPY | At the time |
| --- | ---: | ---: | --- |
| 2001-09-17 | −16.48% | −5.22% | The first session after NYSE's closure of 11 to 14 September |
| 2020-03-16 | −15.81% | −10.94% | Not checked |
| 2026-06-05 | −14.11% | −2.58% | Not checked |
| 2008-10-15 | −13.82% | −9.84% | Not checked |
| 2026-11-05 | −13.46% | −4.41% | `MU` fell 17.46%. Cause not checked |
| 2026-06-23 | −12.25% | −1.45% | Not checked |
| 2008-11-06 | −11.51% | −5.54% | Not checked |
| 2008-10-24 | −11.30% | −5.07% | Not checked |
| 2000-09-18 | −11.11% | −0.92% | Not checked |
| 2008-09-29 | −10.96% | −7.84% | Not checked |
| 2009-02-17 | −10.52% | −4.28% | Not checked |
| 2020-03-12 | −10.34% | −9.57% | Not checked |
| 2026-06-11 | +11.48% | +1.70% | Not checked |
| 2008-11-07 | +11.66% | +3.30% | Not checked |
| 2026-07-30 | +11.79% | +1.68% | Not checked |
| 2020-03-24 | +12.45% | +9.06% | Not checked |
| 2008-11-21 | +18.79% | +5.39% | Not checked |
| 2008-10-28 | +20.82% | +11.69% | Not checked |
| 2008-10-30 | +22.07% | +3.46% | Not checked |
| 2008-10-13 | +22.42% | +14.52% | Not checked |

Nine of the twenty days are from September to November 2008, and five are from 2026. The days of 2008 and 2020 came with large moves in `SPY`. Four of the five days of 2026 did not: `SPY` moved less than 3%.

## 5. What drives it

1. **Emerging markets.** The monthly correlation with `EEM` is 0.85 (section 4). `EEM` may hold the same Korean shares, and this report read no list of its holdings. So part of the 0.85 can be the same shares counted twice.
2. **Memory chips.** [MU](MU.md) describes the DRAM industry as three firms: Micron, Samsung Electronics and SK Hynix. The write-up of `mu-korea-dram-lead-lag` says that the two Korean firms dominate `EWY`. No dataset here gives their weights. The rise of the correlation with `MU` to 0.78 from 2020 agrees with it. Irwin and Klenow study learning in chip making ([review](../literature/semiconductor-learning-spillovers.md)), which [MU](MU.md) links to the industry's cycle of high margins and then too much supply.
3. **Links between firms across borders.** Cohen and Frazzini find that news about a customer reaches its supplier's share price late ([Economic Links and Predictable Returns](../literature/economic-links-predictable-returns.md)). Its review notes that memory-chip rivals share a market, and are not customer and supplier. So the paper does not directly support a lag between `EWY` and `MU`.
4. **The US market, through the session.** The daily beta to `SPY` is 1.18. The fund trades in the US session, so its price can take in US news before the Korean shares do. Levy and Lieberman (2013, #2226) study this in country funds, `EWY` among them. The project read their working paper for `eem-overnight-spy-overreaction`, but it has no review page yet.
5. **Trading in funds.** Da and Shive find that heavy trading in funds makes the shares they hold move together, and that part of the move reverses ([review](../literature/etf-asset-return-correlations.md)). The review read the abstract and summaries, not the full paper.
6. **Volatility.** Moreira and Muir find that last month's volatility predicts this month's well, and barely predicts the return ([Volatility-Managed Portfolios](../literature/volatility-managed-portfolios.md)). A [reply](../literature/volatility-managed-portfolios-reply.md) is also reviewed. `EWY`'s volatility clusters strongly (section 4).
7. **Trend and value across countries.** Asness, Moskowitz and Pedersen find momentum and value across country indices ([Value and Momentum Everywhere](../literature/value-momentum-everywhere.md)). Moskowitz, Ooi and Pedersen find time-series momentum in equity index futures ([Time Series Momentum](../literature/time-series-momentum.md)). None of the project's three tests of these on the country funds beat buy and hold (section 6).
8. **Football.** Edmans, García and Norli find that a loss by a national team lowers its country's index the next day ([Sports Sentiment and Stock Returns](../literature/sports-sentiment.md)). The project's test from 2005 did not find the effect (section 6).

**Literature.** #2226 (Levy and Lieberman, 2013) is open and bears on this fund most directly. This report opened no literature issue, because an unattended run can't check a new source.

## 6. What the project knows

Six strategies have `EWY` in their tickers, and one more reads it as a signal. No portfolio holds it directly. The table gives the results recorded in `backtests/`, net of costs and before UK tax.

| Strategy | Span of the record | Return a year | Sharpe | Largest loss | Comparison | Verdict |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `mu-korea-dram-lead-lag` (signal only) | 2000 to 2026 | 10.2% | 0.40 | 82% | `MU` held 8.9%, Sharpe 0.40 | **candidate** |
| `smh-korea-netherlands-supply-rotation` | 1997 to 2026 | 7.7% | 0.40 | 50% | the three funds held 9.1%, Sharpe 0.40 | **candidate** |
| `country-etf-five-year-value` | 2001 to 2026 | 7.1% | 0.38 | 62% | the funds held 8.2%, Sharpe 0.43 | **candidate** |
| `country-etf-momentum-12-1` | 1997 to 2026 | 5.6% | 0.27 | 62% | the funds held 6.8%, Sharpe 0.33 | **rejected** |
| `time-series-momentum-countries` | 1997 to 2026 | 5.0% | 0.30 | 31% | the funds held 6.9%, Sharpe 0.34 | **rejected** |
| `soccer-loss-short` | 1996 to 2026 | −4.1% | −1.01 | 76% | cash 2.4% a year | **rejected** |
| `soccer-loss-both-short` | 1996 to 2026 | −7.2% | −1.38 | 91% | cash 2.4% a year | **rejected** |

A candidate here passed the deflated Sharpe ratio. None of the three candidates passed StepM, the test of excess after costs and tax, or the 50% drawdown cap.

- **`mu-korea-dram-lead-lag`:** each week it holds `MU` when `EWY`'s 21-day return is positive and above `SPY`'s, else bills. Its deflated Sharpe ratio was 0.979. Its Sharpe ratio was 0.396, against 0.398 for `MU` held, so the signal did not raise the return for each unit of risk. Its write-up gives an earlier run's 0.404, and says that the thesis held.
- **`smh-korea-netherlands-supply-rotation`:** each month it holds the best of `SMH`, `EWY` and `EWN` by 126-day return, scaled to a volatility of 20%. Its deflated Sharpe ratio was 0.986. Its Sharpe ratio was 0.401, against 0.400 for the three funds held.
- **`country-etf-five-year-value`, `country-etf-momentum-12-1` and `time-series-momentum-countries`:** `EWY` is one of 39 country funds in each. None beat holding all of the funds.
- **The soccer strategies (`family: soccer-loss-both-short`):** each shorts country funds for one session after a cup match. The paper [Does the Soccer Loss Effect Survive Out of Sample?](../../papers/soccer-loss-effect/README.md) did not find the source's effect from 2005.
- **`eem-overnight-spy-overreaction`** does not hold `EWY`. It trades `EEM` overnight after `SPY`'s moves, and was **rejected**. Its write-up asks for hourly bars of Levy and Lieberman's own funds, `EWY` among them.

The paper [betting-against-beta](../../papers/betting-against-beta/README.md) also has `EWY` among its country funds.

**The distribution breaks a signal (#4219).** `mu-korea-dram-lead-lag` reads `EWY`'s closes, which leave out dividends. On 2026-12-18 the 21-day change of the closes was −8.30%, and the 21-day total return was +4.06%. `SPY`'s closes changed by −0.38%. So the rule's condition fails in the closes and holds in the total return. That is so at each close from 2026-12-16 to 2026-12-24. The ex-date leaves the 21-day window in the middle of January 2027. The strategy is prelive, so it trades nothing. Earlier distributions were at most 2.9% of the price, so the effect on the record is likely smaller, but nobody has measured it.

**Earlier draws.** Two explore draws named `EWY` in a suggestion, with the rate edges of section 4. `draw-1218022444` led to a strategy on `SMH`, and `draw-1217220522` to one on S&P 100 stocks. Neither used the edge. The rules `efa-euro-rate-easing` and `hyg-euro-rate-easing` tested the euro-rate edge on other funds, and both were **rejected**. `draw-1225032709`, this one, is the first research draw on `EWY`.

## 7. This quarter

### The quarter's news

This unattended run read no external page, so it gives no Korean news and no announcement from the fund. The registered datasets give the following, for the 60 sessions from 2026-10-01 to 2026-12-24.

- **The fund against the market.** From the close of 2026-09-30 to 2026-12-24, `EWY` fell 21.35% in total return, and `SPY` fell 2.63%. `EEM` fell 13.27% and `EWJ` 7.41%. The chip funds and shares fell more: `SMH` 26.13% and `MU` 28.62%. `EWY` fell 16.35% in October and 5.32% in November. To 2026-12-24, December was down 0.68%, against a gain of 1.32% for `SPY`. The quarter's high in total return was on 2026-10-02 and its low on 2026-11-20.
- **The largest days.** The best were 2026-11-23 (+10.11%, with `MU` +19.04%), 2026-11-30 (+6.54%, `MU` +6.73%) and 2026-11-11 (+6.20%, `MU` +11.89%). The worst were 2026-11-05 (−13.46%, `MU` −17.46%), 2026-11-20 (−8.42%, `MU` −13.89%) and 2026-10-30 (−5.52%, `MU` −5.30%). `MU` moved the same way on all six. This report read no source for the cause of these days.
- **Micron's results.** Micron reported on 2026-12-17, after the close (`sec-edgar`, [MU](MU.md)), so the session of 2026-12-18 took the news. `MU` fell 6.22% that day. `EWY` fell 2.64%, while `SPY` rose 1.47%.
- **The distribution.** $16.08 a share went ex on 2026-12-15, about 11.53% of the price. The fund's total return that day was −2.92%, and `SPY`'s was −1.27%. The store does not show when the amount was announced.
- **The FOMC.** Two scheduled statements, on 2026-10-28 and 2026-12-09, each at 14:00 Eastern Time, during the session (`macro-calendar`). `EWY` returned +5.37% on 2026-10-28 (+5.02% less `SPY`) and +2.96% on 2026-12-09 (+2.90% less `SPY`). `SPY` barely moved on either day, so the statements do not explain the size of the fund's moves.
- **MSCI's review.** By the rule in `macro-calendar`, MSCI's semi-annual review was as of the close of 2026-11-30. `EWY` returned +6.54% that day, or +5.91% less `SPY`. `MU` rose 6.73%, so the move was not the fund's alone. This report read no list of the review's changes.
- **Sentiment:** not applicable. `gdelt` has no series for `EWY` (`scripts/ticker_news.py`), so the report has no mentions or emotions for the quarter.

### Ahead

Known or likely events from 2026-12-25 to the end of 2027Q1 (2027-03-31):

- **2027-01-27 and 2027-03-17: the FOMC's statements,** from `macro-calendar`.
- **2027-02-26: MSCI's quarterly review,** as of the close of the last business day of February, by the rule in `macro-calendar`.
- **Late March 2027: Micron's results** for its second fiscal quarter ([MU](MU.md)).
- **The distribution:** since 2012 every ex-date in the store is in December, so this window likely has none.

The registry has no calendar of the Bank of Korea's decisions, of Korean holidays or of the results of Samsung Electronics and SK Hynix.

**Fund risk.** The store shows no split and no gap. This run read no announcement from the issuer or from MSCI. So it does not know of a planned change to the fund or to its index.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`.

- **Read `EWY`'s total return in the Micron rule.** Run `mu-korea-dram-lead-lag` with the 21-day total return of `EWY` and `SPY` in place of their closes, once #4219 lets a rule read it. It is a new trial in that family. Source: section 6. Refuted if its net Sharpe ratio is not above that of `MU` held, which the present rule also fails to beat. `data_through: 2026-12-24`.
- **Hold `EWY` at a constant volatility.** Each week, scale the position to a volatility of 20% from the past 63 days, with no leverage, and hold bills with the rest. Source: [Volatility-Managed Portfolios](../literature/volatility-managed-portfolios.md), and the clustering of section 4. Refuted if the net Sharpe ratio is not above `EWY`'s own (0.37), or if the largest loss is not under 50%. The volatility of 2026 came with a large gain, which this rule would have cut. `data_through: 2026-12-24`.
- **Follow Micron's results into `EWY`.** After each Form 8-K Item 2.02 from Micron, take the session that has the news. When `MU`'s return less `SPY`'s is positive, buy `EWY` at that session's close and hold it for five sessions. Hold bills otherwise. Source: [Economic Links and Predictable Returns](../literature/economic-links-predictable-returns.md), whose review warns that rivals are not customers. Refuted if the mean return over five sessions, less beta times `SPY`'s, is not above zero after costs. Four events a year give little power, and the project's own [spillover paper](../../papers/event-spillovers-sp100/README.md) found no significant drift from customers to suppliers. `data_through: 2026-12-24`.
- **Fade the fund's move against `SPY` for one day.** Each day, take the fund's return less its beta to `SPY` times `SPY`'s return, with the beta from the past 252 days only. Hold the fund for the next session against the sign of that residual. The reports [EWJ](EWJ.md), [EWH](EWH.md) and [EWA](EWA.md) give the same idea, so test it once, on the Asia-Pacific funds together. Source: Levy and Lieberman (2013, #2226), which needs its review first. Refuted if the net Sharpe ratio is not above zero after the spread and commissions, or if it fails the deflated Sharpe ratio. `EWY`'s lag-1 figure was +0.006 from 2013 to 2019, so the effect was absent for seven years. It is a revision of `eem-overnight-spy-overreaction`, so it counts in that family. `data_through: 2026-12-24`.
- **Hold `EWY` on Wednesdays only.** Buy at Tuesday's close and sell at Wednesday's. Source: only the numbers block of this report, with no mechanism and no paper. The day was chosen as the largest of 17 means, so a test on the same history proves nothing. Refuted if the mean return after `data_through`, less costs, is not above zero. One session a week gives little data, so a forward test needs years. `data_through: 2026-12-24`.
