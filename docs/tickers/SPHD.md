---
ticker: SPHD
written: 2026-12-28T06:35:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  Invesco S&P 500 High Dividend Low Volatility ETF (SPHD) holds 50 high-yielding,
  low-volatility S&P 500 stocks weighted by trailing dividend yield and pays monthly
  distributions. Across 14 years in our store, SPHD delivered a 9.49% annual total return
  with steady share-price appreciation, but suffered a 41.36% pandemic crash and sharp
  volatility clustering. Our copy covers daily total-return bars but omits historical
  constituent rosters, semi-annual reconstitution turnover, and pre-2012 history.
sources:
  - https://www.invesco.com/us/financial-products/etfs/product-detail?audienceType=Investor&ticker=SPHD
  - https://www.spglobal.com/spdji/en/indices/strategy/sp-500-low-volatility-high-dividend-index/
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
---

## 1. What it is

Invesco S&P 500 High Dividend Low Volatility ETF (`SPHD`) is a U.S.-domiciled exchange-traded fund launched on `2012-10-18`. It tracks the S&P 500 Low Volatility High Dividend Index. Twice a year, after the third Friday of January and July, S&P Dow Jones Indices ranks S&P 500 stocks by trailing 12-month dividend yield. It selects the top 75 names subject to a 10-stock cap per GICS sector. From those 75, it keeps the 50 stocks with the lowest trailing 252-day daily return volatility. Constituents are weighted by trailing dividend yield with a 25% sector weight cap and a 3% individual stock cap.

`SPHD` charges a 0.30% expense ratio and manages roughly \$3.4 billion. It pays monthly distributions (roughly 4.7% to 4.8% forward yield in late 2026, with December 2026 paying \$0.1823 per share). It trades on NYSE Arca during regular U.S. equity hours (09:30 to 16:00 Eastern Time). Liquidity is deep. Over the 252 trading days ending `2026-12-24`, median daily volume was 867,300 shares, or \$45.00 million in daily dollar volume. `registry/tickers/SPHD.yaml` records a 2 basis point (0.02%) 30-day median bid-ask spread.

Under the tax regimes in `open_familyoffice/tax.py`, `SPHD` is a U.S.-listed offshore fund for UK investors. HMRC's `2026-12-04` approved offshore reporting funds list has no entry for `SPHD` (ISIN `US46138E3624`). Invesco's Irish UCITS sibling (`IE00BWTN6Y99`) holds reporting status (`open_familyoffice/offshore_funds/__init__.py`). UK taxable disposals of `SPHD` at a gain face offshore income gain tax at marginal income rates, not Capital Gains Tax rates. For U.S. taxable accounts, distributions are primarily qualified corporate dividends, mixed with ordinary income from any REIT holdings.

## 2. Who runs it

Invesco Capital Management LLC manages `SPHD`. S&P Dow Jones Indices calculates and maintains the underlying S&P 500 Low Volatility High Dividend Index. NYSE Arca lists and trades the shares. Because `SPHD` is a passive index ETF rather than an operating company, corporate executive biographies and Form 4 insider filings do not apply.

## 3. The data

`registry/tickers/SPHD.yaml` registers `yahoo-finance` daily prices for `SPHD`. Our store holds 3,560 daily bars (3,559 returns) from `2012-10-26` through `2026-12-24`, with median spacing of 1.0 day and zero gaps over 7 days. The longest gap is 5 calendar days (`2012-10-26` to `2012-10-31`), reflecting the Hurricane Sandy NYSE closure.

**Inception date:** `SPHD` launched in October 2012, so our price history excludes the 2008 global financial crisis and the 2011 European debt sell-off.

Yahoo Finance back-adjusts `Adj Close` for monthly distributions, assuming frictionless reinvestment without separating qualified dividends from ordinary REIT payouts. Our copy also cannot show semi-annual index reconstitution lists, constituent turnover, NAV premiums or discounts, or ex-dividend tax breakdowns. Future fundamental studies of `SPHD` would need point-in-time constituent histories and sector weight time series.

## 4. How it behaves

From `scripts/ticker_profile.py SPHD`, `SPHD` delivered a 9.49% annual total return with 16.15% annualized volatility from `2012-10-26` through `2026-12-24`. Its Sharpe ratio over three-month Treasury bills (`DTB3`) is 0.53 ± 0.27.

The largest drawdown was 41.36% over two months (`2020-01-17` to `2020-03-23`), requiring 352 trading days to recover. Daily returns show moderate negative skew (-0.67) and heavy kurtosis (23.40 versus 3 for a normal distribution). Hill tail exponents are 2.49 ± 0.19 on the lower tail and 2.67 ± 0.20 on the upper tail.

Unlike raw high-yield peer `DIV`, `SPHD` grew its unadjusted share price steadily. `SPHD` opened at \$25.05 on `2012-10-26`, touched its all-time low of \$23.56 on `2012-11-15`, and bottomed at \$25.66 on `2020-03-23`. It reached an all-time high of \$53.55 on `2026-07-28` and closed at \$51.63 on `2026-12-24`. Total return in 2026 reached +12.92% year to date and +8.39% in Q4 2026 (2026 range \$47.90 on `2026-01-07` to \$53.55 on `2026-07-28`).

Raw return autocorrelation is strongly negative at lag 1 (-0.086 versus Bartlett SE 0.017). It turns positive at lag 5 (+0.053) and near zero at lag 21 (+0.017). Absolute return autocorrelation is very high: 0.438 at lag 1, 0.361 at lag 5, and 0.196 at lag 21, indicating persistent volatility clustering.

Calendar means show a Friday lift (+0.107% ± 0.037%) and flat Wednesdays (-0.004% ± 0.037%). Across months, November (+0.147% ± 0.054%) and July (+0.100% ± 0.043%) led, while September (-0.071% ± 0.052%) lagged.

Conditioning on `VIXCLS` and `T10Y2Y` shows a sharp two-speed volatility regime:

- Condition 1 (43.9% of days, 1,562 bars): mean +0.074% ± 0.019%, period std 0.765%.
- Condition 2 (53.4% of days, 1,901 bars): mean +0.051% ± 0.021%, period std 0.922%.
- Condition 3 (1.0% of days, 34 bars): mean -0.986% ± 0.483%, period std 2.819%.
- Condition 4 (1.7% of days, 62 bars): mean -0.519% ± 0.473%, period std 3.722%.

`SPHD` correlates strongly with broad U.S. equities (`SPY` correlation 0.754, Newey-West beta 0.72 ± 0.04) and modestly with aggregate bonds (`AGG` correlation 0.140, beta 0.46 ± 0.14). Correlations with gold (`GLD` 0.069, beta 0.07 ± 0.03) and Bitcoin (`BTC-USD` 0.142, beta 0.04 ± 0.01) are low. The latest dependency-graph build records no usable predictive edge into `SPHD`.

## 5. What drives it

Four academic mechanisms explain `SPHD`'s empirical behavior:

- **Factor overlap with value and profitability.** [Understanding Defensive Equity](../literature/understanding-defensive-equity.md) shows that low-volatility alphas vanish once you control for size, value, and profitability. Filtering inside the S&P 500 removes distressed micro-caps, explaining why `SPHD` outperformed `DIV` while still tracking value and defensive large caps.
- **Micro stock selection versus macro sector tilts.** [The Low-Risk Anomaly: A Decomposition into Micro and Macro Effects](../literature/low-risk-micro-macro.md) shows both within-sector stock picking and defensive sector tilts drive low-risk performance. `SPHD`'s 10-stock and 25% sector caps preserve a heavy defensive tilt toward financials, consumer staples, and utilities while limiting single-sector blowups.
- **Correlation versus idiosyncratic volatility.** [Betting Against Correlation](../literature/betting-against-correlation.md) splits beta into market correlation and volatility. Sorting on trailing 252-day total volatility trims idiosyncratic dividend traps, yet leaves `SPHD` exposed to systemic 0.72 equity beta during crises.
- **Concentration and income-demand cycles.** [Why Twenty Stocks Are Not Enough](../literature/diversification-twenty-stocks-not-enough.md) warns that 50-stock low-volatility portfolios still retain meaningful single-name risk. [Reaching for Dividends](../literature/reaching-for-dividends.md) explains why monthly dividend ETFs attract rate-sensitive income flows.

## 6. What the project knows

`SPHD` is newly onboarded to the registry. No existing strategy, portfolio, or explore draw in `registry/` used `SPHD` prior to `data_through: 2026-12-24`.

## 7. This quarter

### The quarter's news

As a passive 50-stock S&P 500 dividend ETF, `SPHD` moved mainly with U.S. Treasury yields, defensive sector rotation, and late-October and December 2026 FOMC meetings. Monthly distributions stayed between \$0.1823 and \$0.2014 per share in Q4 2026. From `scripts/ticker_news.py SPHD`, `SPHD` returned +1.57% (+1.96% less `SPY`) on `2026-10-29`, -1.78% (+1.15% less `SPY`) on `2026-12-10`, and +0.78% (-0.69% less `SPY`) on `2026-12-18`.

Sentiment from `gdelt`: Not applicable (`gdelt` carries no mention series for `SPHD`).

### Ahead

- **Semi-annual index reconstitution (January 2027).** S&P Dow Jones Indices rebalances the S&P 500 Low Volatility High Dividend Index after the third Friday of January 2027, refreshing the 75-yield / 50-low-vol roster.
- **2027 Federal Reserve rate path.** Because `SPHD` carries a 0.46 beta to `AGG` alongside utilities, staples, and financials exposure, shifts in 10-year Treasury yields remain a key valuation driver.
- **UK offshore tax status.** Without HMRC reporting-fund status, UK taxable investors holding `SPHD` outside ISAs or SIPPs face offshore income gain treatment on disposal.

## 8. Ideas

- **Volatility-managed `SPHD` trend.** Scale `SPHD` by trailing 63-day volatility when 200-day trend is positive, exploiting its 0.438 lag-1 absolute return autocorrelation. *Source:* Moreira and Muir (2017) and section 4 profile. *Refutation test:* Fails if net Sharpe trails buy-and-hold `SPHD` or DSR < 0.95. `data_through: 2026-12-24`.
- **Short-term pullback trend on `SPHD`.** Buy weekly −3% pullbacks inside a 200-day uptrend to test `SPHD`'s strong negative lag-1 autocorrelation (-0.086). *Source:* Section 4 profile. *Refutation test:* Fails if net Sharpe trails buy-and-hold or DSR < 0.95. `data_through: 2026-12-24`.
- **VIX calm-regime gate on `SPHD`.** Hold `SPHD` only when `VIXCLS` stays below 25 and 126-day trend is positive to avoid the 2.7% stress days where daily vol jumps 4x to 5x. *Source:* Baker, Bradley, and Taliaferro (2014) and section 4 profile. *Refutation test:* Fails if net Sharpe trails buy-and-hold or DSR < 0.95. `data_through: 2026-12-24`.
- **Defensive gold and Treasury barbells (`SPHD` vs `GLD` and `SPHD` vs `TLT`).** Pair `SPHD` (0.069 `GLD` correlation) with gold or long Treasuries under dual momentum. *Source:* Asness et al. (2020) and section 4 correlation table. *Refutation test:* Fails if net Sharpe trails 1/N or DSR < 0.95. `data_through: 2026-12-24`.
- **Dividend-style duels (`SPHD` vs `SCHD`, `VIG`, `SPYD`, and `SPY`).** Rotate monthly between yield-plus-low-vol `SPHD` and quality (`SCHD`), dividend-growth (`VIG`), equal-weight high-yield (`SPYD`), or broad market (`SPY`). *Source:* Novy-Marx (2014) and section 5. *Refutation test:* Fails if rotation trails 1/N on net Sharpe or DSR < 0.95. `data_through: 2026-12-24`.
