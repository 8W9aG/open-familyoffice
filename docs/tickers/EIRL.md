---
ticker: EIRL
written: 2026-12-28T05:15:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  A US-listed fund of Irish shares, quoted in US dollars, with daily bars from 2010-05-11.
  It trades thinly at a median of about USD 287,000 a day, carries euro currency risk, and
  moves closely with developed non-US shares. The strategies that hold it trade it inside
  broad country-fund universes, and none beat holding those funds.
sources:
  - https://www.ishares.com/us/products/239662/ishares-msci-ireland-capped-etf
  - https://www.msci.com/www/index-factsheet/msci-all-ireland-capped-index/16901358
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - "Registry dataset yahoo-finance, series EIRL, SPY, EFA and EURUSD=X (daily bars with dividends, to 2026-12-24)"
  - "Registry dataset macro-calendar, series fomc.statement, ecb.decision and market.msci_review (registry/datasets/macro-calendar.yaml)"
  - "Registry dataset international-results (finals of the cups only; registry/datasets/international-results.yaml)"
  - "Registry dataset gdelt (no EIRL series; registry/datasets/gdelt.yaml)"
  - registry/tickers/EIRL.yaml
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/offshore_funds/__init__.py
  - open_familyoffice/withholding/__init__.py
---

## 1. What it is

`EIRL` is the iShares MSCI Ireland ETF (`registry/tickers/EIRL.yaml`). BlackRock launched the fund on 2010-05-05, and its expense ratio is 0.50% a year. It tracks the MSCI All Ireland Capped Index. That index covers companies classified in Ireland under MSCI rules, plus firms headquartered or listed in Ireland with primary operations there. The index targets at least 25 securities and 20 issuers. At quarterly reviews, MSCI caps any single issuer at 25% and caps all issuers above 5% at 50% combined. Major holdings include Irish banks and multinationals such as AIB Group, Bank of Ireland Group, Kerry Group, Ryanair Holdings, Kingspan Group, ICON, Glanbia and DCC. The registry assigns the team `Republic of Ireland`, so the football strategies map Ireland's national team to `EIRL`.

**Venue, hours and costs.** `EIRL` trades on NYSE Arca in US dollars, and the registry marks the venue as regulated. The regular session runs from 09:30 to 16:00 Eastern Time. Liquidity is thin. Over the last 252 trading days in the store, median daily volume was 3,750 shares, or about USD 287,000 at daily closes. That is roughly one-twenty-fifth of `EWD`'s dollar volume ([EWD](EWD.md)), so market impact and bid-ask spreads dominate short-horizon trades. The registry has no quoted spread for `EIRL`, so the harness estimates spreads from daily high-low ranges. Commissions follow `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`) at USD 0.005 a share with a USD 1.00 minimum, or about 0.6 basis points at the 2026-12-24 close of USD 77.89. Short positions pay the model's default borrow rate because the store has no fund-specific borrow series.

**Dividends.** The store records 33 semi-annual distributions, paid in June and December. Recent payouts are consistent in timing and range around 1% to 2% of price per payout:

| Ex-date | USD a share | Share of close |
| --- | ---: | ---: |
| 2023-06-07 | 0.459 | 0.83% |
| 2023-12-20 | 0.150 | 0.25% |
| 2024-06-11 | 0.828 | 1.24% |
| 2024-12-17 | 0.678 | 1.16% |
| 2025-06-16 | 1.247 | 1.88% |
| 2025-12-16 | 0.743 | 1.01% |
| 2026-06-15 | 1.144 | 1.48% |
| 2026-12-15 | 1.091 | 1.46% |

A rule that reads unadjusted closes sees a false drop of roughly 1% to 2% on each ex-date.

**Tax (`open_familyoffice/costs/tax.py`, `open_familyoffice/withholding/__init__.py`).** The harness taxes `EIRL` as a US-listed fund, with offshore-fund treatment in the UK:

- **US (2026):** first in, first out, with the 30-day wash-sale rule. Holdings over one year pay the long-term capital gains rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 pool matching. `open_familyoffice/offshore_funds/__init__.py` records no HMRC reporting-fund period for `EIRL` on HMRC's list of 2026-12-04. Gains are therefore offshore income gains, taxed at the holder's marginal income rate with no annual exempt amount.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are taxable income, and foreign share books over NZD 50,000 at cost fall under the FIF rules.
- **UAE (2026):** no personal tax on capital gains.
- **Dividends:** `EIRL` is US-listed and quoted in US dollars. The model withholds 0% for US residents, 15% for UK, Australian and New Zealand residents, and 30% for UAE residents. Any Irish dividend withholding paid inside the fund reduces distributions before they reach the store.

## 2. Who runs it

`EIRL` is an exchange-traded fund, so this section names its fund manager and index provider. BlackRock Fund Advisors (BFA) manages the fund under the iShares trust. According to iShares and SEC fund filings, the portfolio managers responsible for day-to-day index management are Jennifer Hsui, Greg Savage and Paul Whitehead. MSCI Inc. constructs and maintains the MSCI All Ireland Capped Index under its quarterly and semi-annual index review schedule.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` (`EIRL`) | Daily OHLCV bars and dividends from 2010-05-11 | No bid-ask quotes, no NAV, no historical holdings |
| `yahoo-finance` (`EURUSD=X`) | Daily EUR/USD spot rate | No high/low after 2010-08-04, closes at 00:00 UTC |
| `macro-calendar` | Scheduled FOMC, ECB and MSCI review dates | Does not include Irish domestic fiscal releases |
| `gdelt` | No series for `EIRL` | No news count or emotion data for the fund |

- **History:** 4,183 daily bars from 2010-05-11 to 2026-12-24, with 4,182 returns and zero gaps over 7 days. The longest gap is 5 days, from 2012-10-26 to 2012-10-31, when Hurricane Sandy closed NYSE (`macro-calendar`, `market.holiday`).
- **Thin trading and flat bars:** 64 bars have zero volume, ending on 2012-11-23. Another 152 bars have an equal high and low, and the most recent flat bar was 2026-10-20. Even in 2026, low volume produces stale intraday prints.
- **Splits and dividends:** the store records zero stock splits and 33 semi-annual dividends.
- **Timing mismatch:** `EIRL` closes at 16:00 Eastern Time on NYSE Arca, after European cash markets in Dublin and London close. Daily returns therefore blend Irish equity moves with late-day US equity and currency moves.
- **Currency:** the underlying Irish shares trade mainly in euros, while `EIRL` trades in US dollars. Because `EURUSD=X` closes at 00:00 UTC rather than 16:00 Eastern Time, daily currency decomposition is inexact. Section 4 decomposes returns at the monthly frequency only.
- **Survivorship:** `EIRL` operated continuously since 2010, so the fund's own price series has no survivorship bias. However, the store holds no point-in-time record of constituent additions, removals or corporate redomiciliations.

**What our copy cannot show, and better sources:**

- **Daily NAV and premium/discount** (BlackRock iShares daily files, free, high impact): separates Irish closing prices from US-session ETF price moves and flags stale closes.
- **ISEQ All Share or MSCI Ireland local-currency index** (Euronext Dublin or MSCI, paid, high impact): isolates local-market returns without US-session noise or euro translation.
- **Point-in-time fund holdings** (iShares daily holdings CSV, free, medium impact): tracks sector shifts, bank weights and concentration near the 25/50 caps.
- **Quoted spreads and borrow rates** (Polygon.io or NYSE TAQ, paid, medium impact): OHLC range proxies are noisy at USD 287,000 median daily dollar volume.

## 4. How it behaves

All profile figures below come from `scripts/ticker_profile.py EIRL` through 2026-12-24. Additional currency, calendar-year and extreme-day comparisons come from the same store. They describe the past and do not test a hypothesis.

- **Return and risk:** `EIRL` returned 9.54% a year over 16.6 years at 21.96% annual volatility. Its Sharpe ratio over three-month Treasury bills (`DTB3`) was 0.45 ± 0.25.
- **Largest losses:** the maximum drawdown was 46.47%, from 2018-01-24 to 2020-03-18, with recovery in 258 trading days (by 2020-12-01). Other major drawdowns were 40.14% from 2021-09-07 to 2022-09-29 (recovered 2023-12-19) and 27.34% from 2011-05-02 to 2011-09-23 (recovered 2012-03-16). The fund also fell 19.47% from 2015-12-29 to 2016-06-27 around the UK Brexit referendum (recovered 2017-04-24). The total-return high was 2026-09-04, and on 2026-12-24 the fund stood 8.27% below it.
- **Shape:** daily returns have skew −0.56 and kurtosis 11.37 against 3 for a normal distribution. Hill tail exponents are 2.57 ± 0.18 on the lower tail and 2.70 ± 0.19 on the upper tail, indicating heavy tails on both sides.
- **Autocorrelation:** daily return autocorrelation is −0.015 at lag 1, −0.002 at lag 5 and +0.014 at lag 21. All three sit within one Bartlett IID standard error of 0.015. Absolute returns show strong volatility clustering at 0.186 (lag 1), 0.180 (lag 5) and 0.113 (lag 21).
- **Calendar:** Wednesday had the highest daily mean (+0.117% ± 0.048%) and Monday the lowest (−0.046% ± 0.051%). April had the highest monthly daily mean (+0.141% ± 0.080%) and September the lowest (−0.068% ± 0.067%). As extremes across 17 calendar groups, these are descriptive only.
- **Market conditions:** grouped by `VIXCLS` and `T10Y2Y`, conditions 1 and 2 hold 94.0% of days. Their daily means were +0.086% ± 0.026% and +0.054% ± 0.029%, with standard deviations of 1.167% and 1.263%. Turbulent conditions 3 (0.8% of days) and 4 (5.2% of days) averaged −0.992% ± 0.490% and −0.239% ± 0.201% with standard deviations of 2.860% and 2.960%.
- **Benchmarks:** daily correlation with `SPY` is 0.677 with a Newey-West beta of 0.87 ± 0.02. Correlations with `AGG` (0.078), `GLD` (0.126) and `BTC-USD` (0.212) are much lower.
- **Monthly peers and the euro:** over 199 months, `EIRL`'s monthly correlation is 0.843 with `EFA`, 0.752 with `SPY` and 0.472 with `EURUSD=X`. Dividing out monthly `EURUSD=X` returns lowers annualized monthly volatility from 19.7% in US dollars to 17.5% in euros. `EURUSD=X` itself has 7.8% volatility and a 0.351 monthly correlation with `SPY`. The euro thus amplifies dollar-investor risk during global equity sell-offs.
- **Dependency graph:** the latest build has no usable edge for `EIRL`.

**Year by year.** In total return, `EIRL` beat `SPY` most in 2015 (+22.8% vs +1.2%), 2012 (+34.2% vs +16.0%), 2013 (+45.6% vs +32.3%) and 2025 (+28.8% vs +17.7%). It lagged `SPY` most in 2024 (−1.6% against +24.9%), 2016 (−8.5% against +12.0%, the Brexit year), 2018 (−21.9% against −4.6%) and 2014 (−1.8% against +13.5%). In 2026 through 2026-12-24, `EIRL` gained +9.10% in total return, compared with +9.75% for `SPY` and +5.48% for `EFA` (through 2026-12-22).

**The largest moves.** The table lists the ten worst and five best daily total returns in the store:

| Date | EIRL | SPY | Context |
| --- | ---: | ---: | --- |
| 2020-03-16 | −13.44% | −10.94% | COVID-19 global equity sell-off |
| 2016-06-24 | −11.40% | −3.59% | Day after the UK Brexit referendum |
| 2020-03-18 | −11.37% | −5.06% | COVID-19 liquidity shock |
| 2020-03-12 | −9.72% | −9.57% | COVID-19 sell-off |
| 2011-08-08 | −8.07% | −6.51% | US debt downgrade and eurozone stress |
| 2020-03-09 | −7.57% | −7.81% | COVID-19 and oil price shock |
| 2010-05-20 | −6.98% | −3.78% | Eurozone sovereign debt crisis |
| 2016-06-27 | −6.95% | −1.79% | Second trading session after the Brexit vote |
| 2020-06-11 | −6.34% | −5.76% | Global equity pullback |
| 2020-03-11 | −6.28% | −4.87% | WHO pandemic declaration |
| 2020-03-24 | +7.21% | +9.06% | Post-crash rebound |
| 2020-03-25 | +7.22% | +1.50% | Post-crash rebound |
| 2011-10-06 | +7.51% | +1.81% | Eurozone bank relief rally |
| 2025-04-09 | +7.79% | +10.50% | Global tariff-pause equity rally |
| 2010-06-14 | +8.19% | −0.16% | Thin early trading after launch |

Six of the ten worst days occurred in 2020. Two more fell on the two sessions immediately after the June 2016 Brexit vote, showing Ireland's sensitivity to UK and European shocks.

## 5. What drives it

1. **Global and European equities.** `EIRL`'s monthly correlation with `EFA` is 0.843 and its daily beta to `SPY` is 0.87. Longin and Solnik show that international equity correlations rise in bear markets ([Extreme Correlation of International Equity Markets](../literature/extreme-correlation.md)). All ten worst days in section 4 coincided with negative `SPY` sessions.
2. **The euro exchange rate.** `EIRL` holds unhedged euro equity risk in US dollars, so `EURUSD=X` drives a meaningful share of dollar returns (monthly correlation 0.472). Menkhoff, Sarno, Schmeling and Schrimpf study trend effects in currencies ([Currency Momentum Strategies](../literature/currency-momentum.md)).
3. **ECB policy and Irish banks.** Major holdings include AIB Group and Bank of Ireland Group, linking the fund to Eurozone interest rates, credit conditions and ECB Governing Council decisions. Lucca and Moench document pre-announcement drift around Federal Reserve statements ([The Pre-FOMC Announcement Drift](../literature/pre-fomc-drift.md)), though ECB dates have separate timing.
4. **UK and EU trade exposure.** Ireland's close trade and banking ties with the UK make `EIRL` sensitive to UK-EU shocks. That exposure showed up in the −11.40% and −6.95% drops on 2016-06-24 and 2016-06-27 after the Brexit vote.
5. **Cross-sectional and trend factors.** Moskowitz, Ooi and Pedersen examine time-series momentum in equity indices ([Time Series Momentum](../literature/time-series-momentum.md)). Asness, Moskowitz and Pedersen study value and momentum across countries ([Value and Momentum Everywhere](../literature/value-momentum-everywhere.md)). Koijen, Moskowitz, Pedersen and Vrugt study carry ([Carry](../literature/carry.md)).
6. **Sports sentiment.** Edmans, García and Norli report next-day drops in national equity indices after international tournament losses ([Sports Sentiment and Stock Returns](../literature/sports-sentiment.md)). Our out-of-sample test found no such effect (section 6).

**Literature.** Two open literature issues already cover relevant country-ETF work. Issue #2226 covers Levy and Lieberman (2013) on country-ETF overreaction to US returns, and #1927 covers Antonacci on dual momentum across US and international equities. This report opens no new literature issue.

## 6. What the project knows

Five registered strategies include `EIRL` as one of 39 country ETFs. No registered portfolio names `EIRL`. Net results recorded in `backtests/` (after costs, before UK tax):

| Strategy | Span | Net return a year | Net Sharpe | Max drawdown | Benchmark | Verdict |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `country-etf-five-year-value` | 2001 to 2026 | 7.1% | 0.38 | 62.1% | buy and hold 8.2%, Sharpe 0.43 | **candidate** |
| `country-etf-momentum-12-1` | 1997 to 2026 | 5.6% | 0.27 | 62.4% | buy and hold 6.8%, Sharpe 0.33 | **rejected** |
| `time-series-momentum-countries` | 1997 to 2026 | 5.0% | 0.30 | 30.9% | buy and hold 6.9%, Sharpe 0.34 | **rejected** |
| `soccer-loss-short` | 1996 to 2026 | −3.8% | −1.01 | 73.6% | cash 2.4% a year | **rejected** |
| `soccer-loss-both-short` | 1996 to 2026 | −7.0% | −1.36 | 90.3% | cash 2.4% a year | **rejected** |

- **`country-etf-five-year-value`:** holds the cheapest third of country funds by five-year return each quarter. It reached a deflated Sharpe ratio of 0.970 (candidate) but trailed buy-and-hold and breached the 50% drawdown cap.
- **`country-etf-momentum-12-1`:** holds the top third by 12-to-1 month return. It trailed buy-and-hold and failed the deflated Sharpe ratio (0.933) and drawdown limits.
- **`time-series-momentum-countries`:** holds each country fund with a positive 252-day return and bills otherwise. It cut maximum drawdown to 30.9% but lagged buy-and-hold and failed DSR (0.090).
- **Soccer strategies (`soccer-loss-short`, `soccer-loss-both-short`):** short country funds for one session after international losses. Costs overwhelmed the signal. In [Does the Soccer Loss Effect Survive Out of Sample?](../../papers/soccer-loss-effect/README.md), `EIRL` posted the largest negative abnormal return across all matches. It fell −624 basis points on 2016-06-27 after Ireland lost to France. That session was also the second trading day after the Brexit vote.

**Earlier draws.** Two explore draws (`draw-1218051925` and `draw-1220131932`) listed a 2020-01-01 dependency-graph suggestion (`EWO -> EIRL` at lag 2, positive sign). Neither resulting strategy used it, and the latest graph build contains no usable edge for `EIRL`. `draw-1228050129` is the first research draw on `EIRL`.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-24, `EIRL` returned −3.60% in total return (−4.99% in price, offset by its December dividend). Over the same span, `SPY` returned −2.63% and `EFA` returned −4.01% (through 2026-12-22). Monthly total returns for `EIRL` were −1.50% in October (`SPY` −0.91%), −1.55% in November (`SPY` −3.02%) and −0.60% in December through 2026-12-24 (`SPY` +1.32%).

- **The euro:** `EURUSD=X` fell 5.11% from 1.1250 on 2026-09-30 to 1.0675 on 2026-12-22. Because the euro fell more than `EIRL` in dollars, the fund's underlying return in euro terms was slightly positive over the quarter.
- **Largest sessions:** the best Q4 days were 2026-11-04 (+4.05%, `SPY` +1.65%), 2026-11-09 (+2.27%, `SPY` +2.37%) and 2026-11-23 (+2.12%, `SPY` +4.71%). The worst were 2026-10-01 (−2.95%, `SPY` +0.18%), 2026-12-10 (−2.82%, `SPY` −2.93%) and 2026-11-20 (−2.36%, `SPY` −3.64%).
- **Scheduled macro and index events:** session returns from `scripts/ticker_news.py EIRL`:

| Date | Event (timing) | Session | EIRL return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-28 | FOMC statement (14:00 ET, during session) | 2026-10-28 | +1.54% | +1.19% |
| 2026-10-29 | ECB policy decision (13:15 UTC, before US open) | 2026-10-29 | +0.30% | +0.69% |
| 2026-11-30 | MSCI semi-annual review (at close) | 2026-11-30 | −0.74% | −1.37% |
| 2026-12-09 | FOMC statement (14:00 ET, during session) | 2026-12-09 | −0.04% | −0.09% |
| 2026-12-15 | Semi-annual dividend ex-date (USD 1.091) | 2026-12-15 | −0.94% | +0.33% |
| 2026-12-17 | ECB policy decision (13:15 UTC, before US open) | 2026-12-17 | +1.08% | −2.22% |

- **Football:** `international-results` holds cup finals only and records no Republic of Ireland match in 2026Q4.
- **Sentiment:** not applicable. `gdelt` has no series for `EIRL` (`scripts/ticker_news.py`).

### Ahead

Known scheduled events from 2026-12-25 through the end of 2027Q1 (2027-03-31):

- **2027-01-27 and 2027-03-17:** scheduled FOMC statements (`macro-calendar`, `fomc.statement`).
- **2027-02-26:** MSCI quarterly index review, effective at the close of the last business day of February (`macro-calendar`, `market.msci_review`).
- **ECB policy meetings:** 2027 Governing Council dates are not yet in our `macro-calendar` store.
- **Distributions:** `EIRL` pays semi-annually in June and December, so 2027Q1 likely has no distribution.

**Liquidity risk:** at a median of 3,750 shares a day, `EIRL` remains thinly traded compared with major European country ETFs. That thin liquidity raises execution costs and still produces occasional flat daily bars.

## 8. Ideas

**Hindsight.** Every idea below follows a read of `EIRL`'s full history through `data_through`. None is evidence of an edge. Each counts as a trial and splits out-of-sample at `data_through`.

- **Euro-trend filter on Eurozone country ETFs.** Hold `EIRL` (or a basket of Eurozone country ETFs) at monthly rebalances only when `EURUSD=X`'s trailing 12-month return is positive, and bills otherwise. Source: [Currency Momentum Strategies](../literature/currency-momentum.md) and [Time Series Momentum](../literature/time-series-momentum.md), plus `EIRL`'s 0.472 monthly correlation with `EURUSD=X`. Refuted if net Sharpe ratio fails to beat buy-and-hold after costs and UK tax or fails DSR in the `time-series-momentum` family. `data_through: 2026-12-24`.
- **Volatility-regime filter on `EIRL`.** Hold `EIRL` only when `VIXCLS` and `T10Y2Y` place the prior day in calm conditions 1 or 2, and bills in turbulent conditions 3 or 4. Source: [Extreme Correlation of International Equity Markets](../literature/extreme-correlation.md) and section 4's in-sample condition table. Refuted if net Sharpe ratio does not beat `EIRL` buy-and-hold (0.45) after costs and UK tax, or if maximum drawdown is not below 46.5%. `data_through: 2026-12-24`.
- **Quarterly liquidity-screened country-ETF value revision.** Revise `country-etf-five-year-value` by excluding thin funds below a minimum trailing dollar-volume threshold (dropping `EIRL` at USD 287,000/day). This tests whether turnover costs in illiquid funds caused the shortfall against buy-and-hold. Source: [Value and Momentum Everywhere](../literature/value-momentum-everywhere.md) and `backtests/country-etf-five-year-value.json`. Refuted if net Sharpe ratio after costs and UK tax does not beat `country-etf-five-year-value` (0.38) and buy-and-hold (0.43) under DSR across the family. `data_through: 2026-12-24`.
