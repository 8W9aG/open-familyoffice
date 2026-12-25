---
ticker: IBB
written: 2026-12-25T00:10:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  IBB is the iShares Biotechnology ETF, a modified market-capitalization-weighted fund of
  US-listed biotechnology equities that launched in February 2001. Its history combines
  multi-year boom cycles with severe multi-year drawdowns and strong volatility clustering,
  while its UK non-reporting offshore fund status penalizes frequent taxable turnover.
sources:
  - https://www.ishares.com/us/products/239699/ishares-biotechnology-etf
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - https://www.legislation.gov.uk/uksi/2009/3001/contents
  - https://doi.org/10.1093/biostatistics/kxx069
  - https://doi.org/10.1038/nbt.4023
  - https://doi.org/10.1146/annurev-financial-031721-081537
---

## 1. What it is

`IBB` is the iShares Biotechnology ETF, a US-domiciled equity fund that BlackRock Fund Advisors manages. It launched on 2001-02-05 and trades on NASDAQ in USD under ISIN US4642875565. The fund carries a 0.44% annual expense ratio.

The fund tracks the NYSE Biotechnology Index (formerly the ICE Biotechnology Index, after switching from the Nasdaq Biotechnology Index in June 2021). The index applies modified market-capitalization weighting to US-listed biotechnology companies. Its top five holdings face an 8% cap at quarterly rebalances, and remaining holdings face a 4% cap. Core holdings include profitable commercial leaders such as `AMGN`, `GILD`, `REGN`, and `VRTX` alongside earlier-stage developers.

Regular equity trading runs 09:30 to 16:00 Eastern Time on NASDAQ, with high daily liquidity above one million shares. For UK taxable accounts, `IBB` is not on HMRC's list of approved offshore reporting funds (`open_familyoffice/offshore_funds/__init__.py`). Under SI 2009/3001, realised gains in a UK taxable account face offshore income tax rather than capital gains tax. That tax wedge favours low-turnover rotation or buy-and-hold compounding over frequent timing.

## 2. Who runs it

BlackRock Fund Advisors manages `IBB` as a passive index fund under the iShares Trust. Intercontinental Exchange (ICE Data Indices) maintains the NYSE Biotechnology Index methodology and quarterly rebalances. Because `IBB` is an index ETF rather than an operating company, Form 4 insider trading records do not apply.

## 3. The data

The registry (`registry/tickers/IBB.yaml`) pulls daily OHLCV bars from `yahoo-finance` and hourly bars from `alpha-vantage-intraday`. The daily series spans 2001-02-12 to 2026-12-24 with 6,506 bars and 6,505 daily returns. Median spacing is 1.0 day, and no gap exceeds 7 days (the longest gap is the 7-day market closure from 2001-09-10 to 2001-09-17).

**Survivorship:** As a live index ETF, `IBB` reflects actual historical fund NAV and realised constituent turnover, including failed clinical-stage biotech firms that exited the index. However, our daily price series does not include point-in-time constituent weights, ETF creation-redemption flows, short interest, or implied volatility surfaces.

Better sources to consider include point-in-time constituent holdings, options implied volatility surfaces (as registered for `XBI`), and historical clinical-trial milestone calendars.

## 4. How it behaves

Over its 25.9-year history through 2026-12-24, `IBB` compounded at 7.65% per year with 25.90% annual volatility. Its Sharpe ratio over `DTB3` is 0.34 ± 0.20. Its largest drawdown reached 62.85% from 2001-06-05 to 2002-07-10, and the fund needed 3,213 trading days (over twelve years) to reclaim its 2001 peak.

Major regimes separate clearly across the chart:

- **2001–2002 genomics bust (2001-02-12 to 2002-07-10):** `IBB` fell 60.95% at 45.17% annualized volatility.
- **2002–2011 consolidation (2002-07-10 to 2011-08-08):** The fund rose 111.70% (+8.62%/yr) but remained below its 2001 high.
- **2011–2015 biotech super-cycle (2011-08-08 to 2015-07-20):** `IBB` gained 372.91% (+48.39%/yr) at 23.05% volatility.
- **2015–2016 drug-pricing drawdown (2015-07-20 to 2016-06-27):** `IBB` dropped 39.24% at 34.15% volatility.
- **2020–2021 pandemic surge and 2021–2023 rate-hike bear market:** `IBB` rallied 81.36% from 2020-03-23 to 2021-08-09, then fell 35.81% through 2023-10-27 as long-term yields rose.
- **2023–2026 recovery (2023-10-27 to 2026-12-24):** `IBB` gained 99.07% (+24.49%/yr), including +31.77% YTD in 2026.

Daily returns show near-zero skewness (−0.08) and moderate excess kurtosis (5.68 versus 3 for normal returns). Hill tail exponents are nearly symmetric at 3.11 ± 0.17 (lower) and 3.14 ± 0.17 (upper). Raw daily autocorrelation is indistinguishable from noise (−0.016 at lag 1, −0.013 at lag 5, and +0.022 at lag 21). The Bartlett standard error is 0.012. Absolute-return autocorrelation is strong at 0.193 (lag 1), 0.203 (lag 5), and 0.162 (lag 21), confirming persistent volatility clustering.

Across VIX and yield-curve conditions (`VIXCLS`, `T10Y2Y`), `IBB` gained +0.104%/day (SE 0.028%, std 1.414%) in Condition 1 (40.3% of days). It gained +0.053%/day (SE 0.027%, std 1.414%) in Condition 2 (43.2% of days). In stressed Conditions 3 and 4 (16.6% of days combined), mean returns turned negative (−0.184%/day and −0.117%/day) with daily standard deviations of 2.789% and 2.337%.

Against core benchmarks, `IBB` has a 0.694 daily correlation and 0.94 ± 0.02 beta to `SPY`. Its correlations to `AGG` (0.036) and `GLD` (0.054) are near zero, and its correlation to `BTC-USD` is 0.199. The latest dependency graph build records no usable edge for `IBB`.

## 5. What drives it

Three economic forces dominate `IBB` returns: clinical trial attrition, capital-supply cycles, and regulatory pricing policy.

- **Clinical attrition and outlier dispersion:** [clinical-trial-success-rates.md](../literature/clinical-trial-success-rates.md) (Wong, Siah & Lo, 2019) estimates a 13.8% Phase 1 to approval probability across 406,038 trials. That rate falls to 3.4% in oncology. [biopharmaceutical-investment-returns.md](../literature/biopharmaceutical-investment-returns.md) (Thakor et al., 2017) shows that biotech returns rely on extreme winners while carrying higher volatility and beta than pharma.
- **External financing frictions and interest rates:** [financing-biomedical-innovation.md](../literature/financing-biomedical-innovation.md) (Lo & Thakor, 2022) links long-duration R&D pipelines to external equity markets. Biotech multiples compress sharply when credit spreads widen or real yields rise.
- **R&D mispricing and policy risk:** [rd-stock-valuation.md](../literature/rd-stock-valuation.md) (Chan, Lakonishok & Sougiannis, 2001) and [misvaluing-innovation.md](../literature/misvaluing-innovation.md) (Cohen, Diether & Malloy, 2013) document how immediate R&D expensing obscures pipeline value. [financial-health-economics.md](../literature/financial-health-economics.md) (Koijen, Philipson & Uhlig, 2016) documents a 4% to 6% annual medical innovation premium compensating investors for government pricing and reimbursement risk.

## 6. What the project knows

Prior to this registration, the project had no strategies or draws targeting `IBB` directly. Related biotech and pharma work covers `XBI` (`xbi-high-volume-reversal`, `xbi-options-iv-spread`), `KOD` (`retinal-biotech-relative-momentum`), and `JNJ` (`jnj-biotech-dispersion-regime`, [JNJ.md](JNJ.md)). Because `IBB` concentrates in profitable large-cap biotech while `XBI` equal-weights smaller clinical-stage firms, pairing `IBB` with `XBI`, commercial pharma (`JNJ`, `LLY`), and macro hedges fills a direct gap in the library.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-24 (61 sessions), `IBB` rose +5.53% at 29.31% annualized volatility with a −9.76% intra-quarter maximum drawdown. The fund reached fresh 52-week highs above 220 in late November and December. Three catalysts drove Q4 2026 flows: Federal Reserve easing expectations, large-pharma M&A around patent cliffs, and late-stage oncology and rare-disease readouts.

Not applicable for `gdelt` sentiment: `scripts/ticker_news.py IBB` confirms that `gdelt` has no series for `IBB`.

### Ahead

In Q1 2027, `IBB` faces its March 2027 quarterly NYSE Biotechnology Index rebalance (enforcing the 8% and 4% caps). Scheduled FOMC rate decisions and January 2027 J.P. Morgan Healthcare Conference pipeline updates also sit ahead.

## 8. Ideas

- **Cap-weighted versus equal-weighted biotech switch (`IBB` vs `XBI`):** Switch between `IBB` and `XBI` on trailing relative momentum. This tests commercial-quality defense during funding squeezes and small-cap upside during easing cycles. Source: [biopharmaceutical-investment-returns.md](../literature/biopharmaceutical-investment-returns.md) and [financing-biomedical-innovation.md](../literature/financing-biomedical-innovation.md). Refutation test: full-sample and post-2016 out-of-sample Sharpe and drawdown versus static 1/N `IBB`/`XBI`. `data_through: 2026-12-24`.
- **Biotech versus gold hard-asset barbell (`IBB` vs `GLD`):** Rotate between `IBB` and `GLD` on long-horizon trend, exploiting their 0.054 daily correlation and `GLD`'s UK reporting-fund status. Source: section 4 correlation profile. Refutation test: DSR, StepM, and max drawdown versus 1/N `IBB`/`GLD`. `data_through: 2026-12-24`.
- **Biotech versus commercial pharma rotation (`IBB` vs `JNJ` / `LLY`):** Switch between `IBB` and defensive large-cap pharma on relative strength to test whether commercial cash flows cushion biotech drawdowns. Source: [biopharmaceutical-investment-returns.md](../literature/biopharmaceutical-investment-returns.md) and [financial-health-economics.md](../literature/financial-health-economics.md). Refutation test: Sharpe and max drawdown versus 1/N benchmark. `data_through: 2026-12-24`.
- **Credit-spread and financial-conditions filter (`IBB` with `BAMLH0A0HYM2` or `VIXCLS`):** Hold `IBB` only when high-yield credit spreads or VIX volatility regimes remain benign, exiting to cash during funding stress. Source: [financing-biomedical-innovation.md](../literature/financing-biomedical-innovation.md) and section 4 market conditions. Refutation test: Sharpe, drawdown, and UK after-tax return versus buy-and-hold `IBB`. `data_through: 2026-12-24`.
- **Biotech versus broad equity or tech rotation (`IBB` vs `SPY` / `QQQ`):** Switch between `IBB` and `SPY` or `QQQ` on 200-day relative momentum. This tests whether sector rotation avoids multi-year biotech dead zones like 2002–2011 and 2021–2023. Source: section 4 era analysis. Refutation test: Sharpe, DSR, and out-of-sample stability versus 1/N benchmark. `data_through: 2026-12-24`.
- **Long-duration rate-regime filter (`IBB` with `DGS10` / `TLT`):** Hold `IBB` when long-term Treasury yields are falling or rotate between `IBB` and `TLT` to test duration sensitivity in biotech multiples. Source: [financing-biomedical-innovation.md](../literature/financing-biomedical-innovation.md). Refutation test: Sharpe and post-2021 out-of-sample return versus buy-and-hold `IBB`. `data_through: 2026-12-24`.
