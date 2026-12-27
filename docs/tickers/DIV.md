---
ticker: DIV
written: 2026-12-27T12:05:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  Global X SuperDividend U.S. ETF (DIV) holds 50 equally weighted high-yield, low-beta U.S.
  equities, REITs, and MLPs and pays monthly distributions. Across 13 years in our store, DIV
  delivered low calm-regime volatility but suffered extreme crash tails, heavy negative skew,
  and persistent unadjusted price erosion. Our copy covers daily total-return bars but omits
  constituent holdings, return-of-capital tax splits, and pre-2013 market history.
sources:
  - https://www.globalxetfs.com/funds/div/
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
---

## 1. What it is

Global X SuperDividend U.S. ETF (`DIV`) is a U.S.-domiciled exchange-traded fund launched on `2013-03-11`. It tracks the Indxx SuperDividend U.S. Low Volatility Index, an equally weighted basket of 50 high-yielding U.S. securities including common stocks, REITs, and Master Limited Partnerships (MLPs). Eligible constituents need a 1% to 20% trailing 12-month yield, two consecutive dividend years, and beta of 0.85 or less. The index caps sectors at 25% (12 names) and MLPs at 20% (10 names), and reconstitutes annually.

`DIV` charges a 0.45% expense ratio and manages roughly \$750 million to \$760 million. It pays monthly distributions (roughly 6.6% to 7.0% yield in late 2026). It trades on NYSE Arca during regular U.S. equity hours (09:30 to 16:00 Eastern Time). Liquidity is moderate. Over the 252 trading days ending `2026-12-24`, median daily volume was 209,600 shares, or \$3.99 million in daily dollar volume. `registry/tickers/DIV.yaml` records a 5 basis point (0.05%) 30-day median bid-ask spread.

Under the tax regimes in `open_familyoffice/tax.py`, `DIV` is a U.S.-listed offshore fund for UK investors. HMRC's `2026-12-04` approved offshore reporting funds list includes `DIV` (ISIN `US37950E2919`, HMRC reference `G0080-0009`) with reporting-fund status effective `2013-11-01` (`open_familyoffice/offshore_funds/__init__.py`). UK investors holding `DIV` after `2013-11-01` therefore face Capital Gains Tax rather than offshore income tax on disposals, alongside annual Excess Reportable Income reporting. For U.S. taxable accounts, monthly distributions can mix qualified dividends, ordinary REIT income, and return of capital (ROC).

## 2. Who runs it

Global X Management Company LLC (a subsidiary of Mirae Asset Financial Group) manages `DIV`. Indxx LLC calculates and maintains the underlying Indxx SuperDividend U.S. Low Volatility Index. NYSE Arca lists and trades the shares. Because `DIV` is a passive index ETF rather than an operating company, corporate executive biographies and Form 4 insider filings do not apply.

## 3. The data

`registry/tickers/DIV.yaml` registers `yahoo-finance` daily prices for `DIV`. Our store holds 3,470 daily bars (3,469 returns) from `2013-03-12` through `2026-12-24`, with median spacing of 1.0 day and zero gaps over 7 days. The longest gap is 4 calendar days (`2013-03-28` to `2013-04-01`) over Easter weekend.

**Inception date:** `DIV` launched in March 2013, so our price history excludes the 2008 global financial crisis and the 2011 European debt sell-off.

Yahoo Finance back-adjusts `Adj Close` for monthly distributions, treating cash payouts as reinvested without separating qualified dividends from non-qualified REIT income or return of capital. Our copy also cannot show daily constituent weights, annual Indxx reconstitution turnover, NAV premiums or discounts, or per-unit Excess Reportable Income figures. Future fundamental tests on `DIV` would need historical constituent rosters and tax-characterization tables.

## 4. How it behaves

From `scripts/ticker_profile.py DIV`, `DIV` delivered a 4.57% annual total return with 16.44% annualized volatility from `2013-03-12` through `2026-12-24`. Its Sharpe ratio over three-month Treasury bills (`DTB3`) is 0.24 ± 0.27.

The largest drawdown was 52.75% over just two months (`2020-01-16` to `2020-03-23`), requiring 651 trading days to recover. Daily returns show severe negative skew (-2.86) and extreme kurtosis (55.68 versus 3 for a normal distribution). Hill tail exponents are 2.36 ± 0.18 on the lower tail and 2.52 ± 0.19 on the upper tail.

Unadjusted share price tells a stark capital-erosion story. `DIV` peaked at \$29.80 on `2014-08-29`, hit its all-time low of \$11.17 on `2020-03-23`, and closed at \$18.79 on `2026-12-24` (still 37% below its 2014 price peak). Total return in 2026 reached +15.28% year to date and +1.55% in Q4 2026 (2026 range \$17.23 on `2026-01-02` to \$20.21 on `2026-07-28`).

Raw return autocorrelation is small: -0.038 at lag 1, 0.018 at lag 5, and 0.002 at lag 21 (Bartlett SE 0.017). Absolute return autocorrelation is very high: 0.405 at lag 1, 0.438 at lag 5, and 0.196 at lag 21, showing intense volatility clustering.

Calendar means are modest. Fridays averaged +0.091% (±0.035%) while Wednesdays averaged -0.026% (±0.044%). Across months, July averaged +0.112% (±0.040%) and November +0.106% (±0.048%). March averaged -0.086% (±0.126%) and September -0.080% (±0.047%).

Conditioning on `VIXCLS` and `T10Y2Y` reveals an extreme two-speed volatility profile:

- Condition 1 (42.4% of days, 1,472 bars): mean +0.052% ± 0.018%, period std 0.705%.
- Condition 2 (54.8% of days, 1,901 bars): mean +0.049% ± 0.020%, period std 0.867%.
- Condition 3 (1.0% of days, 34 bars): mean -1.154% ± 0.471%, period std 2.749%.
- Condition 4 (1.8% of days, 62 bars): mean -0.796% ± 0.569%, period std 4.480%.

`DIV` correlates strongly with broad equities (`SPY` correlation 0.694, Newey-West beta 0.67 ± 0.05) and moderately with aggregate bonds (`AGG` correlation 0.227, beta 0.75 ± 0.24). Correlations with gold (`GLD` 0.082, beta 0.08 ± 0.02) and Bitcoin (`BTC-USD` 0.164, beta 0.05 ± 0.02) are low. The latest dependency-graph build records no usable predictive edge into `DIV`.

## 5. What drives it

Four academic mechanisms explain `DIV`'s empirical behavior:

- **The low-volatility premise and its limits.** [The Volatility Effect](../literature/the-volatility-effect.md) and [Benchmarks as Limits to Arbitrage](../literature/benchmarks-limits-to-arbitrage-low-vol.md) show why low-beta stocks earn higher calm-market risk-adjusted returns. Yet trailing beta ≤ 0.85 screens still admit leveraged REITs and MLPs whose correlations jump during liquidity freezes.
- **High-yield value-trap risk.** Selecting the 50 highest-yielding names (up to 20% yield) without profitability filters admits distressed payers. That exposes `DIV` to post-cut drift ([Price Reactions to Dividend Initiations and Omissions](../literature/dividend-initiations-omissions.md) and [The Dividend Disconnect](../literature/dividend-disconnect.md)).
- **Concentration and idiosyncratic tail risk.** [Why Twenty Stocks Are Not Enough](../literature/diversification-twenty-stocks-not-enough.md) shows that long-only low-volatility portfolios need at least 100 stocks to tame idiosyncratic risk. Holding 50 equal-weighted names leaves `DIV` exposed to heavy left tails.
- **Interest-rate and income-demand cycles.** High-yield equities compete with Treasury yields ([Pricing Interest Rate Risk in Stocks](../literature/pricing-interest-rate-risk-stocks.md) and [Reaching for Dividends](../literature/reaching-for-dividends.md)), explaining `DIV`'s 0.75 beta to `AGG`.

## 6. What the project knows

`DIV` is newly onboarded to the registry. No existing strategy, portfolio, or explore draw in `registry/` used `DIV` prior to `data_through: 2026-12-24`.

## 7. This quarter

### The quarter's news

As a passive 50-stock high-yield ETF, `DIV` moved mainly with U.S. rate expectations and late-October and December 2026 FOMC meetings. Monthly distributions stayed near \$0.11 per share. From `scripts/ticker_news.py DIV`, `DIV` returned +1.57% (+1.95% less `SPY`) on `2026-10-29`, -1.35% (+1.58% less `SPY`) on `2026-12-10`, and +1.00% (-0.48% less `SPY`) on `2026-12-18`.

Sentiment from `gdelt`: Not applicable (`gdelt` carries no mention series for `DIV`).

### Ahead

- **Annual index reconstitution (Q1 2027).** Indxx reconstitutes the 50-stock equal-weight roster annually, rotating out dividend cutters and high-beta breaches.
- **2027 Federal Reserve rate path.** Because `DIV` carries a 0.75 beta to `AGG` alongside REIT and utility exposure, shifts in 10-year Treasury yields remain a primary valuation driver.
- **Tax-year reporting.** Global X publishes annual U.S. Form 1099-DIV return-of-capital breakdowns and UK Excess Reportable Income notices after fiscal year-end.

## 8. Ideas

- **VIX calm-regime gate on `DIV`.** Hold `DIV` only when `VIXCLS` stays below 25 and 126-day trend is positive to avoid the 2.8% stress days where daily vol jumps 6x. *Source:* Baker, Bradley, and Wurgler (2011) and section 4 profile. *Refutation test:* Fails if net Sharpe trails buy-and-hold `DIV` or DSR < 0.95. `data_through: 2026-12-24`.
- **Volatility-managed `DIV` trend.** Scale `DIV` by trailing 63-day volatility when 200-day trend is positive, exploiting its 0.405 lag-1 absolute return autocorrelation. *Source:* Moreira and Muir (2017) and section 4 profile. *Refutation test:* Fails if net Sharpe falls below buy-and-hold or DSR < 0.95. `data_through: 2026-12-24`.
- **Quality-versus-raw-yield duel (`DIV` vs `SCHD` or `VIG`).** Rotate monthly between raw high-yield `DIV` and quality-screened `SCHD` or dividend-growth `VIG`. *Source:* Michaely, Thaler, and Womack (1995) and Blitz and van Vliet (2007). *Refutation test:* Fails if rotation trails 1/N on net Sharpe or fails DSR. `data_through: 2026-12-24`.
- **Gold and Treasury defensive barbells (`DIV` vs `GLD` and `DIV` vs `TLT`).** Pair `DIV` (0.082 `GLD` correlation) with gold or long Treasuries under dual momentum. *Source:* Section 4 correlation table. *Refutation test:* Fails if net Sharpe trails 1/N or fails DSR. `data_through: 2026-12-24`.
- **Short-term pullback test on `DIV`.** Test whether buying weekly −3% pullbacks inside a 200-day uptrend exploits `DIV`'s negative lag-1 autocorrelation (-0.038) or gets caught in left-tail crashes (-2.86 skew). *Source:* Section 4 profile. *Refutation test:* Fails if net Sharpe trails buy-and-hold or DSR < 0.95. `data_through: 2026-12-24`.
