---
ticker: VNQ
written: 2026-12-28T00:00:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  VNQ is the Vanguard Real Estate ETF, tracking U.S. publicly traded equity REITs and real estate
  companies since September 2004 with deep daily liquidity and UK HMRC reporting-fund status. Over
  22 years it compounded at 7.61% a year with 28.13% volatility, a 73.07% Global Financial Crisis
  drawdown, strong short-term equity beta (1.10 to SPY), and near-zero unconditional bond
  correlation. Earlier repo rules that timed VNQ on real yields, hourly bill yields, or intraday
  patterns were all rejected.
sources:
  - https://investor.vanguard.com/investment-products/etfs/profile/vnq
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
  - https://www.stern.nyu.edu/sites/default/files/assets/documents/Interest%20Rate%20Risk%20of%20REITs_0.pdf
  - https://www.reit.com/news/blog/market-commentary/reits-typically-post-positive-returns-rising-and-falling-interest-rate
  - https://doi.org/10.1016/j.jimonfin.2012.05.017
---

## 1. What it is

`VNQ` is the Vanguard Real Estate ETF, an open-end U.S. exchange-traded fund listed on NYSE Arca since 23 September 2004. The fund tracks the MSCI US Investable Market Real Estate 25/50 Index. That index covers U.S. large-, mid-, and small-cap equity real estate investment trusts (REITs) and real estate management companies. Its 25/50 weighting cap satisfies Internal Revenue Service diversification rules for regulated investment companies.

Vanguard charges a 0.13% annual expense ratio. The fund uses full replication across roughly 140 to 155 holdings. Large specialized and commercial REITs lead the portfolio, including Welltower, Prologis, Equinix, American Tower, and Simon Property Group.

`VNQ` trades during regular U.S. equity hours (09:30 to 16:00 Eastern Time) with deep liquidity. Over the 252 trading days ending `2026-12-24`, its median daily dollar volume was USD 331.73 million. In `open_familyoffice/offshore_funds/__init__.py`, `VNQ` (ISIN `US9229085538`) is an approved UK HMRC offshore reporting fund since `2011-02-01`. Under `open_familyoffice/tax.py`, UK taxable investors face capital gains tax on disposals rather than offshore income gains. U.S. taxable investors treat most REIT distributions as ordinary income rather than qualified dividends.

## 2. Who runs it

Vanguard Portfolio Management, LLC manages `VNQ` through Vanguard's Strategic Equity Index Management team using a passive full-replication mandate. MSCI Inc. constructs and maintains the underlying MSCI US Investable Market Real Estate 25/50 Index. Individual officer Form 4 filings do not apply to a passive index ETF.

## 3. The data

`registry/tickers/VNQ.yaml` registers two sources: daily bars from `yahoo-finance` (`VNQ`) and hourly bars from `alpha-vantage-intraday` (`VNQ`).

- **Daily coverage:** `yahoo-finance` spans `2004-09-29` to `2026-12-24` with 5,596 bars, 5,595 daily returns, and zero gaps above seven calendar days (longest gap 5 days across New Year 2007).
- **Adjustments and timestamps:** Adjusted closes incorporate quarterly REIT distributions, which represent a large share of `VNQ`'s total return. Unadjusted closes rose from USD 49.85 on `2004-09-29` to USD 98.04 on `2026-12-24`, still 15.5% below the `2021-12-31` nominal close peak of USD 116.01.
- **What our copy cannot show:** Our store lacks constituent-level property-sector weights (industrial, healthcare, data centers, towers, office, retail). It also lacks NAV premia or discounts, FFO multiples, a pre-2004 REIT index, and point-in-time commercial property indices.

## 4. How it behaves

From `2004-09-29` to `2026-12-24`, `VNQ` compounded at 7.61% a year with 28.13% annual volatility and a Sharpe ratio over three-month Treasury bills (`DTB3`) of 0.34 ± 0.21. Its worst drawdown was 73.07% from `2007-02-07` to `2009-03-06` during the Global Financial Crisis, taking 1,286 trading days to recover.

- **Tail risk:** Daily returns show zero skew (0.00) alongside severe excess kurtosis (20.92 against 3 for a normal distribution). Hill tail exponents sit near the finite-variance boundary at 2.04 ± 0.12 for the lower tail and 1.90 ± 0.11 for the upper tail.
- **Autocorrelation and clustering:** Against a Bartlett IID standard error of 0.013, lag-1 raw autocorrelation is strongly negative at -0.157, and lag-21 raw autocorrelation is -0.066. Absolute-return autocorrelations are 0.459 at lag 1, 0.460 at lag 5, and 0.390 at lag 21, showing heavy volatility clustering.
- **Calendar means:** Daily mean returns peak on Friday (+0.120% ± 0.047%) and Tuesday (+0.114% ± 0.054%), and dip slightly on Monday (-0.018% ± 0.061%). Across months, July (+0.161% ± 0.062%) and April (+0.155% ± 0.089%) lead while September (-0.055% ± 0.075%) lags.
- **Market conditions:** Across the `VIXCLS` and `T10Y2Y` regimes, `VNQ` earned +0.102% ± 0.022% a day in Condition 1 (41.7% of days, daily std 1.069%). It earned +0.030% ± 0.032% in Condition 2 (49.0% of days, std 1.698%). Returns turned negative in Condition 3 (-0.334% ± 0.295%, 1.7% of days, std 2.847%) and Condition 4 (-0.090% ± 0.184%, 7.7% of days, std 3.818%).
- **Benchmarks and graph:** `VNQ` correlates closely with `SPY` (0.738, beta 1.10 ± 0.05). It shows near-zero unconditional correlation with `AGG` (0.025, beta 0.13 ± 0.19), `GLD` (0.062, beta 0.10 ± 0.04), and `BTC-USD` (0.162, beta 0.05 ± 0.01). The latest dependency graph records no usable edge for `VNQ`.

## 5. What drives it

Three empirical mechanisms govern `VNQ`'s returns:

- **Short-run equity beta versus long-run property fundamentals:** [Hoesli and Oikarinen (2012)](../literature/reits-real-estate-or-stocks.md) estimate international vector error-correction models. They show publicly traded REITs track stock markets in the short run but cointegrate with direct real estate over longer horizons.
- **Factor exposure and contemporaneous rate risk:** [Banati, van Hofwegen, Wander, and Tremblay (2015)](../literature/reit-interest-rate-risk.md) test monthly equity REIT factor regressions. Fama–French equity factors (`Market`, `SMB`, `HML`) explain 57.6% of variance versus 0.06% for a standalone bond factor. Controlling for equity factors reveals a positive contemporaneous 10-year Treasury bond beta (+0.32 for All Equity REITs), with no predictive timing signal.
- **Macroeconomic growth versus yield direction:** [Pierzak (2025)](../literature/reits-rising-falling-rates.md) examines quarterly FTSE Nareit All Equity REITs returns from 1992 to 2024. REITs posted positive four-quarter returns in 78.0% of rising-yield periods and 78.1% of falling-yield periods. Severe losses concentrated in falling-yield recessions (-20.0% average in Quadrant III) rather than healthy rising-rate expansions (+19.7% average in Quadrant I).

## 6. What the project knows

Ten recorded strategies and several portfolio experiments use or read `VNQ`, and every standalone rule so far was **rejected**:

- `vnq-real-yield` (`draw-1203093640`, `#1634`): held `VNQ` when the 10-year TIPS yield fell over 20 days. Rejected with -3.80%/yr, Sharpe -0.21, and -70.2% max drawdown.
- `vnq-bill-yield-hourly`: timed `VNQ` on hourly bill yields. Rejected with -1.54%/yr, Sharpe -0.08, and -63.4% max drawdown.
- `reits-lead-sp500-weekly` (`draw-1204235025`, `#2055`): held `IVV` when 21-day `VNQ` return beat `IVV`. Rejected with +3.60%/yr, Sharpe +0.22, and -37.3% max drawdown.
- `spyd-vnq-reit-income-duel`: rotated between `SPYD` and `VNQ`. Rejected with +3.43%/yr, Sharpe +0.19, and -38.0% max drawdown.
- `equity-etf-closing-half-hour-periodicity`, `etf-rod-intraday-momentum`, `etf-rod-intraday-momentum-timed`, `equity-etf-overnight`, `equity-etf-overnight-daytime-selloff`, and `equity-etf-overnight-turn-of-month`: intraday and overnight multi-ETF rules including `VNQ`, all rejected.

## 7. This quarter

### The quarter's news

`VNQ` gained +9.38% in Q4 2026 through `2026-12-24` and +13.94% year to date (+10.79% price return). Two Federal Open Market Committee meetings shaped the quarter's rate backdrop:

- **2026-10-28 (FOMC pause, announced during the session):** The Federal Reserve held the federal funds target range steady at 3.75% to 4.00%. On `2026-10-28`, `VNQ` fell -0.65% (-0.99% less `SPY`).
- **2026-12-09 (FOMC 25 bps hike, during session):** Citing sticky core inflation and firm growth, the Federal Reserve raised its target range to 4.00%–4.25%. On `2026-12-09`, `VNQ` rose +0.36% (+0.31% less `SPY`). That resilience illustrates how REITs can hold up when hikes accompany solid economic activity.

**GDELT sentiment:** Not applicable (`gdelt` has no series or mentions for `VNQ`).

### Ahead

- **Index reconstitution:** MSCI reviews the MSCI US Investable Market Real Estate 25/50 Index quarterly (February, May, August, November) to enforce its 25/50 issuer weight caps.
- **Macro and monetary calendar:** Q1 2027 FOMC meetings and U.S. CPI and payroll releases will test whether real yields climb further or stabilize after December's rate hike.
- **Quarterly distribution:** `VNQ` pays quarterly distributions in late March, June, September, and December.

## 8. Ideas

- **Volatility-managed `VNQ` trend (`data_through: 2026-12-24`):** Motivated by `VNQ`'s extreme volatility clustering (absolute lag-1 autocorrelation 0.459, stress-regime daily std 3.818%) and [Moreira and Muir (2017)](../literature/volatility-managed-portfolios.md). Scale `VNQ` exposure inversely to 20-day realized volatility while holding a long-term trend filter. Refuted if net Sharpe fails to beat buy-and-hold `VNQ` or fails DSR/StepM.
- **Credit-spread growth filter on `VNQ` (`data_through: 2026-12-24`):** Motivated by [Pierzak (2025)](../literature/reits-rising-falling-rates.md) showing Quadrant III recessions drive REIT crashes. Hold `VNQ` when `HYG`/`IEF` credit momentum is positive and `VNQ` trends up, else bills. Refuted if net Sharpe or max drawdown fails to improve on `VNQ` after costs.
- **`VNQ` + `GLD` real-asset barbell (`data_through: 2026-12-24`):** Motivated by `VNQ`'s 0.062 correlation to `GLD` and [Hoesli and Oikarinen (2012)](../literature/reits-real-estate-or-stocks.md). Combine `VNQ` and `GLD` via inverse-volatility weighting or trend-filtered allocation. Refuted if net Sharpe fails to beat a 50/50 `1/N` benchmark.
- **Short-term mean reversion on `VNQ` (`data_through: 2026-12-24`):** Motivated by `VNQ`'s -0.157 lag-1 daily autocorrelation. Buy `VNQ` after sharp multi-day pullbacks within an uptrend. Refuted if transaction costs and crisis-period catching-a-falling-knife losses erase gross gains.
- **REIT versus broad equity or dividend relative-strength duel (`data_through: 2026-12-24`):** Motivated by [Banati et al. (2015)](../literature/reit-interest-rate-risk.md) and [Hoesli and Oikarinen (2012)](../literature/reits-real-estate-or-stocks.md). Rotate between `VNQ` and `SPY`, `VIG`, or `SCHD` on medium-term relative momentum with an absolute trend gate. Refuted if net Sharpe falls below the `1/N` buy-and-hold pair.
