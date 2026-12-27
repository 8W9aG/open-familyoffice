---
ticker: SPYD
written: 2026-12-27T00:00:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  State Street's SPDR Portfolio S&P 500 High Dividend ETF equally weights the 80 highest-yielding
  S&P 500 stocks at a 0.07% expense ratio with no quality filter. From 2015-10-22 to 2026-12-24 it
  returned 9.06% a year at 19.32% volatility (Sharpe 0.43), lagging SPY with a deeper 46.38%
  drawdown in 2020 while carrying heavy Real Estate, Consumer Staples, Financials, and Utilities
  exposure.
sources:
  - https://www.ssga.com/us/en/intermediary/etfs/spdr-portfolio-sp-500-high-dividend-etf-spyd
  - https://www.spglobal.com/spdji/en/indices/strategy/sp-500-high-dividend-index/
  - https://www.spglobal.com/spdji/en/documents/methodologies/methodology-sp-500-high-dividend-index.pdf
  - https://www.gov.uk/government/publications/offshore-funds-list-of-reporting-funds
  - "Registry dataset yahoo-finance, series SPYD (daily bars with adjusted closes, 2015-10-22 to 2026-12-24)"
  - "Registry dataset alpha-vantage-intraday, series SPYD (hourly bars of the regular session, from 2015-10-22)"
  - "Registry dataset macro-calendar, series fomc.statement (the FOMC's statements, from open_familyoffice/data/macro/fomc.py)"
  - "Registry dataset gdelt (no SPYD series; registry/datasets/gdelt.yaml)"
  - registry/tickers/SPYD.yaml
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/costs/dividend_tax.py
  - open_familyoffice/withholding/__init__.py
  - open_familyoffice/offshore_funds/__init__.py
---

## 1. What it is

`SPYD` is the SPDR Portfolio S&P 500 High Dividend ETF (ISIN `US78468R7888`, CUSIP `78468R788`), listed on NYSE Arca on 2015-10-21 (`registry/tickers/SPYD.yaml`). State Street Global Advisors (SSGA) manages the fund at a gross expense ratio of 0.07%. It held roughly \$7.4 billion to \$7.5 billion in assets under management in late 2026.

**Index construction.** `SPYD` tracks the S&P 500 High Dividend Index, published by S&P Dow Jones Indices. The index ranks S&P 500 constituents by indicated annual dividend yield and selects 80 stocks with a turnover buffer. Stocks ranked in the top 64 enter automatically, and current members ranked up to 96 stay until the index reaches 80 names. Every selected stock receives an equal 1.25% weight at each semi-annual rebalance after the close on the last business day of January and July. The index uses reference data from the end of December and June. Unlike `SCHD`, the index applies no profitability, payout-ratio, or dividend-growth quality filter.

**Sector profile and holdings.** Pure yield ranking without quality screens concentrates `SPYD` in capital-intensive income sectors. In late 2026, Real Estate accounts for roughly 25% of the fund, followed by Consumer Staples near 13.5% and Financials near 12% to 13%. Utilities sit near 10% and Consumer Discretionary near 9%. Technology represents a small share compared to `SPY`. Equal weighting caps single-stock concentration near 1.2% to 2.2% between rebalances.

**Venue, hours and costs.** `SPYD` trades in US dollars on NYSE Arca from 09:30 to 16:00 Eastern Time. Over the last 252 bars through 2026-12-24, median daily volume was 1.17 million shares, or \$55.70 million. `registry/tickers/SPYD.yaml` records a quoted spread of 2 basis points from 2024-01-01, checked on 2026-12-01. Earlier bars use the harness's range-based spread estimate. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), orders pay \$0.005 per share with a \$1.00 minimum. At the 2026-12-24 close of \$47.87, that equals about 1.0 basis point.

**Dividends.** The store's adjusted closes show quarterly distributions in March, June, September, and December, totalling about 4.3% to 4.6% a year. In 2026 the ex-dates were 2026-03-23 (1.02%), 2026-06-22 (1.16%), 2026-09-21 (1.10%), and 2026-12-21 (1.40%). Unadjusted closes drop by roughly 1% on each ex-date.

**Tax (`open_familyoffice/costs/tax.py`, `open_familyoffice/costs/dividend_tax.py`, `open_familyoffice/offshore_funds/__init__.py`).** High cash yields make dividend taxation central to net returns.

- **US (2026):** FIFO lots with wash-sale rules and long-term capital gains after one year. The model treats every dividend as qualified, though `SPYD`'s large REIT weight generates ordinary non-qualified distributions in practice.
- **UK (2026/27):** `SPYD` is a US-domiciled ETF that is not on HMRC's approved offshore reporting-fund list (`open_familyoffice/offshore_funds/__init__.py`). Gains on disposal therefore pay UK income tax rates rather than capital gains tax. Dividends pay UK dividend rates with a credit for 15% US withholding (`open_familyoffice/withholding/__init__.py`).
- **Australia (2026-27):** FIFO lots with a 50% discount after 12 months. Dividends pay marginal income tax with a credit for 15% US withholding.
- **New Zealand (2026-27):** Trading gains and dividends pay income tax with a 15% withholding credit. Foreign equity holdings above NZD 50,000 at cost fall under FIF rules (`open_familyoffice/costs/nz_fif.py`).
- **UAE (2026):** No domestic personal tax, but 30% US dividend withholding is unrecoverable and reduces net return by roughly 1.3% a year.

## 2. Who runs it

`SPYD` is an index-tracking exchange-traded fund structured under the SPDR Series Trust. Its investment adviser is SSGA Funds Management, Inc., a subsidiary of State Street Global Advisors, which handles passive portfolio replication, securities lending, and cash management. S&P Dow Jones Indices LLC owns, maintains, and rebalances the underlying S&P 500 High Dividend Index according to its published methodology. Because `SPYD` is a passive index ETF rather than an operating company, individual executive biographies and SEC Form 4 insider trades do not apply.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars and adjusted closes, from 2015-10-22 | No quotes, no holdings history, and no separate dividend declaration dates |
| `alpha-vantage-intraday` | Hourly bars of the regular session, from 2015-10-22 | First bar starts at 09:30 with no official opening auction print |
| `gdelt` | No series for `SPYD` | No news volume or tone counts for the fund |

- **History:** 2,810 daily bars from 2015-10-22 to 2026-12-24 (2,809 returns), with zero gaps over 7 days. The longest gap is 4 days, from 2015-12-24 to 2015-12-28.
- **Early liquidity:** Early bars in October 2015 traded only a few thousand shares a day, so initial closing prices can be stale.
- **Adjusted close series:** Adjusted closes reinvest distributions back into price. On 2026-12-14 Yahoo Finance shows a temporary −1.38% adjusted-to-close ratio shift that reverses on the 2026-12-21 ex-date (+1.40%). Unadjusted closes omit roughly 4.5% of annual total return.
- **Survivorship:** `SPYD` itself has no survivorship bias over its full life, but our store holds no point-in-time constituent list. Rules cannot trade individual January or July index additions and deletions.
- **Timing and spreads:** Daily bars reflect the 16:00 Eastern close. Hourly bars become public one hour after bar start. The 2 bps quoted spread applies from 2024-01-01. Earlier periods use range-based spread estimates (#1871).

**What our copy cannot show, and better sources:**

- **Point-in-time constituent holdings and weights** (SSGA daily holdings files, free, high): needed to study semi-annual rebalance turnover, REIT weight drift, and dividend-cut exits.
- **Distribution declaration, ex-date, and tax-character breakdown** (SSGA distribution history, free, medium): needed to separate qualified equity dividends from ordinary REIT payouts.
- **Official opening auction and NBBO quotes** (Polygon.io or NYSE TAQ, paid, medium): needed for any intraday or overnight-versus-day test.
- **Daily creations, redemptions, and shares outstanding** (SSGA daily fund files, free, medium): needed to test whether rate cuts drive measurable ETF inflows.

## 4. How it behaves

These figures come from `scripts/ticker_profile.py SPYD` through 2026-12-24. They describe historical behaviour and test no hypothesis.

- **Return and risk:** `SPYD` returned 9.06% a year at 19.32% annual volatility, for a Sharpe ratio over three-month bills (`DTB3`) of 0.43 ± 0.30. Over the same span it lagged `SPY` materially at roughly comparable volatility.
- **Largest loss:** 46.38%, from 2020-01-16 to 2020-03-23, recovering in 338 trading days. Its high REIT, Financials, and cyclical-value share caused steeper daily drops than `SPY` during the Covid crash.
- **Distribution:** Daily returns show negative skew (−0.61) and extreme kurtosis (23.35 versus 3 for normal), driven by March and April 2020. Hill tail exponents are 2.49 ± 0.21 on the left tail and 2.56 ± 0.22 on the right tail.
- **Autocorrelation:** Lag-1 raw return autocorrelation is −0.067 (Bartlett SE 0.019), showing mild next-day reversal, while lag-5 is +0.060 and lag-21 is +0.020. Absolute returns cluster strongly at 0.440 (lag 1), 0.363 (lag 5), and 0.214 (lag 21).
- **Calendar:** Friday shows the highest daily mean (+0.110% ± 0.048%) and Wednesday the lowest (−0.004% ± 0.050%). November leads months (+0.212% ± 0.082%) and September trails (−0.079% ± 0.064%). Selecting extremes across 17 buckets is descriptive only.
- **Market conditions (`VIXCLS`, `T10Y2Y`):** Calm regimes 1 and 2 account for 97.2% of days, averaging +0.083% ± 0.036% (829 days) and +0.060% ± 0.023% (1,901 days). Turbulent regimes 3 (34 days) and 4 (45 days) averaged −1.150% ± 0.533% and −0.556% ± 0.694% with daily standard deviation up to 4.656%.
- **Benchmarks and peers:** Against `SPY`, correlation is 0.758 with Newey-West beta 0.83 ± 0.05. Correlation is 0.136 with `AGG` (beta 0.50 ± 0.17), 0.060 with `GLD`, and 0.168 with `BTC-USD`. Across registered equity ETFs in our store, `SPYD` correlates more closely with `SCHD` (+0.906), `VNQ` (+0.823), and `IWM` (+0.796) than with `SPY` (+0.759). It correlates much less with `QQQ` (+0.536), `VGT` (+0.532), and `SMH` (+0.441). Correlation with `TLT` is −0.146 and with `HYG` is +0.695.
- **Dependency graph:** The latest build contains no usable edge for `SPYD`.

**Year-by-year dispersion against `SPY`.** `SPYD` beat `SPY` widest in 2022 (−1.17% vs. −18.18%), 2016 (+24.59% vs. +12.00%), and 2026 through 2026-12-24 (+14.35% vs. +9.40%). It lagged widest in 2020 (−11.64% vs. +18.33%), 2023 (+3.91% vs. +26.18%), and 2025 (+4.65% vs. +17.72%). Because `SPYD` owns little mega-cap technology and heavy Real Estate and value exposure, annual spreads against `SPY` regularly exceed 10 percentage points.

**Largest moves.** Eight of the ten worst days occurred in March and April 2020 during the pandemic lockdown shock. The worst drops were −13.93% on 2020-03-16 and −12.16% on 2020-03-12. Its largest single-day outperformance versus `SPY` occurred on 2020-11-09 (+10.18% vs. `SPY` +1.26%), when Pfizer's Covid vaccine trial readout triggered a sharp value and REIT rotation.

## 5. What drives it

1. **Reaching for income and interest rates.** When policy rates fall, income-focused investors leave safe bonds and bid up high-dividend equities ([Monetary Policy and Reaching for Income](../literature/monetary-policy-reaching-for-income.md), Daniel, Garlappi and Xiao 2021). Behavioral separation of cash payouts from price returns amplifies this flow ([The Dividend Disconnect](../literature/dividend-disconnect.md), Hartzmark and Solomon 2019). Investor demand for payers also shifts with valuation premiums ([A Catering Theory of Dividends](../literature/catering-theory-dividends.md)). Conversely, rising long-term yields pressure `SPYD`'s 25% REIT and 10% Utilities weight through higher financing costs and bond substitution.
2. **Equal-weight size and value tilts.** Equal weighting 80 stocks shifts exposure toward smaller S&P 500 names and deeper value multiples. It also imposes a contrarian rebalance every January and July ([Equal or Value Weighting?](../literature/equal-or-value-weighting.md), Plyakha, Uppal and Vilkov 2021). Broad factor evidence links value premia to these tilts ([Value and Momentum Everywhere](../literature/value-momentum-everywhere.md)). That structure explains why `SPYD` correlates more tightly with `IWM` (+0.796) and `VNQ` (+0.823) than with `SPY` (+0.758).
3. **Dividend-trap and omission-drift risk.** The S&P 500 High Dividend Index applies no profitability or payout-coverage filter. Distressed firms whose prices fall ahead of a dividend cut mechanically rise in trailing yield and enter the index. Michaely, Thaler and Womack (1995) document sharp negative announcement returns and 12-month downward drift after dividend omissions ([Price Reactions to Dividend Initiations and Omissions](../literature/dividend-initiations-omissions.md)). Quality and payout factors separate durable payers from yield traps ([Quality Minus Junk](../literature/quality-minus-junk.md), [Payout Yield and Asset Pricing](../literature/payout-yield-asset-pricing.md)).
4. **Low beta without crash protection.** `SPYD`'s full-sample `SPY` beta of 0.83 aligns with low-beta factor narratives ([Betting Against Beta](../literature/betting-against-beta.md)). Critics question whether that premium survives factor controls ([Betting Against Betting Against Beta](../literature/betting-against-betting-against-beta.md)). `SPYD`'s 46.38% Covid drawdown proves that REIT and cyclical-value concentration breaks defensive beta in liquidity crises.
5. **Volatility clustering and intraday microstructure.** Strong absolute-return autocorrelation motivates variance-scaled risk controls ([Volatility-Managed Portfolios](../literature/volatility-managed-portfolios.md)). Existing registry tests already evaluated intraday continuation ([Market Intraday Momentum](../literature/market-intraday-momentum.md)) and overnight-versus-day splits ([A Tug of War](../literature/overnight-intraday-tug-of-war.md)) on `SPYD`, and both failed net of costs.

**Literature.** Additional related reviews in `docs/literature/`: [The Dividend Month Premium](../literature/dividend-month-premium.md) and [Optimal Versus Naive Diversification](../literature/optimal-versus-naive-diversification.md).

## 6. What the project knows

Four registered strategies include `SPYD` in their tickers prior to the dedicated `spyd-*` suite. Three trade intraday and one switches monthly against `SCHD`. All four are **rejected** in `backtests/`.

| Strategy | Span of record | Net return / yr | Net Sharpe | Comparison | Verdict |
| --- | --- | ---: | ---: | --- | --- |
| `schd-spyd-quality-vs-raw-yield-switch` | 2012 to 2026 | +4.89% | +0.319 | 1/N +10.75%/yr, Sharpe +0.647 | **rejected** |
| `smh-night-spyd-day-rotation` | 2015 to 2026 | −97.3% | −9.60 | buy and hold +22.9%/yr, Sharpe +0.82 | **rejected** |
| `etf-rod-intraday-momentum` | 2000 to 2026 | −99.0% | −22.89 | bills +1.9%/yr | **rejected** |
| `etf-rod-intraday-momentum-timed` | 2000 to 2026 | −98.9% | −22.64 | bills +1.9%/yr | **rejected** |

- **`schd-spyd-quality-vs-raw-yield-switch`:** Monthly momentum switching between `SCHD` and `SPYD` at 15% target volatility cut max drawdown (−25.40% vs. −40.21%). It failed DSR (0.886) and trailed static 1/N badly because `SCHD` and `SPYD` correlate at +0.906.
- **Intraday rules (`smh-night-spyd-day-rotation`, `etf-rod-intraday-momentum`, `etf-rod-intraday-momentum-timed`):** High daily turnover overwhelmed tiny gross signals (under 1 basis point per fill) against `SPYD`'s spread and per-share commissions.
- **Portfolios:** `equities-hourly-clock-hrp` and `equities-hourly-three-rules-equal` hold `etf-rod-intraday-momentum-timed` and are both **rejected** (`backtests/portfolios/`).

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-24, `SPYD` gained +5.51% in total return while `SPY` fell −2.94%, outperforming the broad market by 8.45 percentage points as mega-cap growth pulled back. For 2026 year-to-date through 2026-12-24, `SPYD` gained +14.35% against +9.40% for `SPY`. Total return peaked at an all-time high of \$50.51 on 2026-11-04 and closed on 2026-12-24 at \$47.87 (−5.23% below that high).

- **FOMC meetings.** `macro-calendar` records two scheduled FOMC statements during the quarter, on 2026-10-28 and 2026-12-09, both released at 14:00 Eastern Time during the regular session. `scripts/ticker_news.py SPYD` reports −0.58% on 2026-10-28 (−0.92% less `SPY`) and −0.33% on 2026-12-09 (−0.38% less `SPY`).
- **December distribution.** `SPYD` went ex-dividend on 2026-12-21 with a 1.40% distribution (close \$46.69). `scripts/ticker_news.py SPYD` reports a −0.12% total return on 2026-12-21 (−0.68% less `SPY`).
- **Largest daily moves.** The best sessions were 2026-10-22 (+3.04% vs. `SPY` −1.18%), 2026-11-04 (+2.89% vs. `SPY` +1.65%), and 2026-10-20 (+1.80% vs. `SPY` +0.34%). The worst sessions were 2026-12-10 (−2.30% vs. `SPY` −2.93%), 2026-12-14 (−1.90% vs. `SPY` −1.11%), and 2026-11-19 (−1.70% vs. `SPY` −1.96%).
- **Sentiment:** Not applicable. `gdelt` has no series for `SPYD` (`scripts/ticker_news.py SPYD`).

### Ahead

Scheduled events from 2026-12-25 through 2027Q1 (2027-03-31):

- **2027-01-27 and 2027-03-17:** Scheduled FOMC policy statements (`macro-calendar`), with the March meeting including a Summary of Economic Projections.
- **2027-01-29 (last business day of January):** Semi-annual S&P 500 High Dividend Index rebalance using 2026-12-31 yield data. It resets all 80 constituents to equal weights.
- **Late March 2027:** Expected Q1 quarterly ex-dividend distribution (following the 2026-03-23 calendar pattern).

## 8. Ideas

None of these is evidence of an edge. Each idea follows a read of the full history, so any test counts as a trial and splits at `data_through`.

- **Rotate between `SPYD` and `VGT` by 10-year Treasury yield trend (`DGS10`).** Hold `SPYD` when `DGS10` falls below its 126-day moving average or when `SPYD` leads `VGT` on 126-day momentum, and `VGT` otherwise. Source: [Monetary Policy and Reaching for Income](../literature/monetary-policy-reaching-for-income.md) and the low +0.532 correlation between `SPYD` and `VGT`. Refuted if net Sharpe fails to beat 1/N or fails DSR. `data_through: 2026-12-24`.
- **Rotate between `SPYD` and `SPY` after policy-rate cuts (`DTB3`).** Hold `SPYD` when the three-month Treasury bill rate sits at or below its 252-day median, and `SPY` when short rates are rising. Source: [Monetary Policy and Reaching for Income](../literature/monetary-policy-reaching-for-income.md). Refuted if net Sharpe does not beat 1/N or fails DSR. `data_through: 2026-12-24`.
- **Switch between `SPYD` and `VNQ` on relative momentum.** Both carry heavy real-estate exposure (+0.823 correlation), so testing a monthly momentum duel isolates whether `SPYD`'s non-REIT dividend basket adds risk-adjusted value over pure REITs. Source: [Equal or Value Weighting?](../literature/equal-or-value-weighting.md). Refuted if net Sharpe lags 1/N or fails DSR. `data_through: 2026-12-24`.
- **Gate `SPYD` with volatility and credit-spread regimes (`VIXCLS`, `BAMLH0A0HYM2`).** Scale or exit `SPYD` into three-month bills when volatility or high-yield credit spreads breach historical thresholds. This tests whether avoiding dividend-cut crash regimes cuts the 46.38% max drawdown without destroying return. Source: [Volatility-Managed Portfolios](../literature/volatility-managed-portfolios.md) and [Price Reactions to Dividend Initiations and Omissions](../literature/dividend-initiations-omissions.md). Refuted if net Sharpe fails to beat buy-and-hold `SPYD` (0.43) or fails DSR. `data_through: 2026-12-24`.
- **Pair `SPYD` with `GLD` or `TLT` in a defensive income barbell.** Allocate between `SPYD` and `GLD` (or `TLT`) by relative momentum or volatility targeting, exploiting their near-zero (+0.060) and negative (−0.146) correlations. Source: [Value and Momentum Everywhere](../literature/value-momentum-everywhere.md). Refuted if net Sharpe fails to beat 1/N or fails DSR. `data_through: 2026-12-24`.
