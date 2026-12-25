---
ticker: SCHD
written: 2026-12-24T22:00:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  Schwab U.S. Dividend Equity ETF (SCHD) tracks 100 quality-screened US dividend payers at
  a 0.06% expense ratio with 0.80 SPY beta and a 33.37% maximum drawdown. Our store covers
  daily total-return prices from 2011-10-20 to 2026-12-24 but lacks constituent weights and
  daily ETF creation flows. Under UK rules, SCHD is a non-reporting offshore fund whose
  realised gains face income tax, favoring low-turnover multi-asset switches over active
  single-ticker timing.
sources:
  - https://www.schwabassetmanagement.com/products/schd
  - https://www.spglobal.com/spdji/en/indices/strategy/dow-jones-us-dividend-100-index/
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - https://www.sec.gov/edgar/browse/?CIK=0001454889
---

## 1. What it is

`SCHD` is the Schwab U.S. Dividend Equity ETF, a US-domiciled fund managed by Charles Schwab Investment Management on NYSE Arca. It began trading on October 20, 2011, carries ISIN `US8085247976`, and charges a 0.06% annual expense ratio. Net assets exceeded \$124 billion in late December 2026. The fund tracks the Dow Jones U.S. Dividend 100 Index, published by S&P Dow Jones Indices.

Index construction applies four quality and payout screens to US equities outside real estate investment trusts. Eligible stocks must have paid dividends for at least 10 consecutive years and clear size, liquidity, and indicated yield floors. S&P Dow Jones Indices ranks remaining candidates on an equally weighted composite of four metrics. Those metrics are free cash flow to total debt, return on equity, indicated annual dividend yield, and five-year dividend growth rate. The top 100 stocks enter under modified market-capitalization weights with single-stock and sector caps. The index reconstitutes annually in March and rebalances quarterly.

`SCHD` trades during regular NYSE Arca hours (09:30 to 16:00 Eastern) with deep institutional liquidity. In `open_familyoffice/tax.py`, US investors pay capital gains tax on disposals and dividend tax on quarterly distributions. **Offshore fund status:** `SCHD` is not on HMRC's approved reporting-fund list (`open_familyoffice/offshore_funds/__init__.py`). For a UK taxable investor, every realised gain on `SCHD` is an offshore income gain taxed at marginal income rates with no capital-gains exempt amount.

## 2. Who runs it

Charles Schwab Investment Management, Inc. (doing business as Schwab Asset Management) serves as investment adviser to the Schwab Strategic Trust, the registrant for `SCHD`. S&P Dow Jones Indices calculates and maintains the Dow Jones U.S. Dividend 100 Index.

Per Schwab Strategic Trust SEC prospectus filings, three portfolio managers run `SCHD` day to day:

- **Ferian Juwono, CFA** (Managing Director and Senior Portfolio Manager) has co-managed `SCHD` since its October 2011 inception.
- **Christopher Bliss, CFA** (Managing Director and Head of Equity Index Strategies) joined the `SCHD` portfolio management team in 2017.
- **Jeremy Brown, CFA** (Senior Portfolio Manager) joined the `SCHD` portfolio management team in 2018.

Because `SCHD` is a passive index ETF, portfolio management executes full replication and index reconstitution rather than discretionary stock selection. Our copy of `sec-insiders` holds no Form 4 filings for ETF portfolio managers. **Hindsight:** Manager tenure describes operational continuity and is not a tradable edge.

## 3. The data

`registry/tickers/SCHD.yaml` registers `yahoo-finance` daily bars (`SCHD`) and declares `alpha-vantage-intraday` hourly bars (`SCHD`). Our local store holds 3,817 daily bars from `2011-10-20` through `2026-12-24` with zero gaps above 7 calendar days. The longest calendar gap is 5 days (`2012-10-26` to `2012-10-31`) during Hurricane Sandy.

Yahoo Finance `Adj Close` adjusts for `SCHD`'s quarterly cash distributions and its 3-for-1 share split, so backtests reflect reinvested payouts before tax. **Survivorship:** `SCHD`'s price history reflects live realised index performance with no look-ahead bias. However, the 15-year span begins after the 2000–2002 and 2008–2009 bear markets.

Our store cannot show daily constituent weights, March reconstitution additions and deletions, ETF creation and redemption share flows, or SEC 30-day yield history. Better sources to consider (`wanted` fields) include point-in-time Dow Jones U.S. Dividend 100 constituent files, daily ETF shares-outstanding flows, and intraday NYSE Arca quote spreads.

## 4. How it behaves

From `2011-10-20` to `2026-12-24` (3,816 daily returns), `SCHD` compounded at 13.44% a year with 15.34% annualized volatility and a Sharpe ratio over `DTB3` of 0.79 ± 0.26. Its largest loss was 33.37% from `2020-01-23` to `2020-03-23` during the COVID-19 liquidity shock, and it recovered that drawdown in 163 trading days.

Daily returns show mild negative skewness (−0.30) and heavy tails (kurtosis 17.26). Lower Hill tail exponent is 2.62 ± 0.19 and upper is 2.90 ± 0.21. Lag-1 daily autocorrelation is strongly negative at −0.098 (−6.1 Bartlett SE of 0.016). Lag 5 turns slightly positive (+0.042) and lag 21 is flat (+0.018). Absolute-return autocorrelation is high across lags 1, 5, and 21 (0.369, 0.313, and 0.121), confirming strong volatility clustering.

Across the calendar, Fridays posted the highest daily mean (+0.105% ± 0.035%) and Wednesdays the lowest (+0.025% ± 0.034%). By month, November (+0.161% ± 0.053%) and July (+0.133% ± 0.040%) led, while September was the only negative month (−0.042% ± 0.046%). Across `VIXCLS` and `T10Y2Y` market conditions, `SCHD` earned +0.080% and +0.064% per day in calm conditions 1 and 2 (96.6% of days). Daily standard deviation stayed between 0.73% and 0.89% in those calm regimes. In stress condition 3 (0.9% of days), `SCHD` fell −0.907% per day. In condition 4 (2.5% of days), it fell −0.234% per day as daily volatility tripled near 2.9%.

Over its full history, `SCHD` had a 0.870 correlation and 0.80 ± 0.02 beta to `SPY`, near-zero correlation to `AGG` (0.046) and `GLD` (0.064), and 0.187 correlation to `BTC-USD`. In 2026, `SCHD` decoupled sharply from mega-cap technology. YTD through `2026-12-24` it gained 31.10% at 12.61% volatility. Its 2026 daily correlation dropped to +0.339 with `SPY`, +0.112 with `QQQ`, and +0.008 with `SMH`, while flipping positive with `TLT` (+0.201 vs. −0.235 full history). Over the shared 2015–2026 overlap with `SPYD`, `SCHD` compounded at 12.80% a year versus 9.02% for `SPYD` despite a +0.906 daily correlation. The dependency graph records no usable edge in the latest build.

## 5. What drives it

Three economic mechanisms drive `SCHD`'s returns relative to the broad market.

- **Quality and profitability tilt.** Screening on return on equity and free cash flow to total debt tilts `SCHD` toward profitable, lower-leverage firms, aligning with [gross-profitability-premium.md](../literature/gross-profitability-premium.md), [quality-minus-junk.md](../literature/quality-minus-junk.md), and [betting-against-beta.md](../literature/betting-against-beta.md).
- **Time-varying dividend catering and rate demand.** [catering-theory-dividends.md](../literature/catering-theory-dividends.md) shows investor demand for dividend payers shifts across growth and defensive cycles. [dividend-disconnect.md](../literature/dividend-disconnect.md) documents that investors separate dividends from capital gains and bid up dividend stocks when interest rates fall or equity markets weaken. [payout-yield-asset-pricing.md](../literature/payout-yield-asset-pricing.md) links corporate payout yields to cross-sectional expected returns.
- **ETF microstructure and dividend-month flows.** [dividend-month-premium.md](../literature/dividend-month-premium.md) documents pre-ex-dividend price pressure and post-event reversals in dividend payers. [etf-arbitrage-non-fundamental-demand.md](../literature/etf-arbitrage-non-fundamental-demand.md) and [etf-volatility-arbitrage.md](../literature/etf-volatility-arbitrage.md) explain how ETF arbitrage transmits non-fundamental flows into negative lag-1 autocorrelation and elevated volatility clustering.

## 6. What the project knows

Ten strategies in `registry/strategies/` trade `SCHD`, evaluated net of IBKR costs and UK offshore income tax through `2026-12-24`:

- `schd-gld-income-hard-asset-barbell` (`candidate`, DSR 1.000, StepM pass): +11.27%/yr, Sharpe +0.736, DD −25.84% over 5,340 days (11 trades).
- `schd-qqq-dividend-catering-switch` (`candidate`, DSR 0.984, StepM pass): +6.52%/yr, Sharpe +0.411 vs. `1/N` +0.317, DD −25.40% vs. −82.96% over 6,785 days (19 trades).
- `schd-spy-quality-defensive-switch` (`candidate`, DSR 0.996): +7.28%/yr, Sharpe +0.459, DD −33.64% vs. `1/N` −55.40% over 8,322 days (24 trades).
- `schd-yield-curve-defensive-filter` (`candidate`, DSR 0.967): +6.32%/yr, Sharpe +0.485, DD −22.18% vs. buy-and-hold −33.37% over 3,612 days (24 trades).
- `schd-vix-vol-managed-trend` (`rejected`, DSR 0.939): +5.64%/yr, Sharpe +0.409, DD −24.73% over 3,612 days (31 trades).
- `schd-tlt-rate-disconnect-rotation` (`rejected`, DSR 0.891): +4.13%/yr, Sharpe +0.254, DD −27.65% over 5,930 days (23 trades).
- `schd-spyd-quality-vs-raw-yield-switch` (`rejected`, DSR 0.885): +4.88%/yr, Sharpe +0.318, DD −25.40% over 3,597 days (15 trades).
- `schd-iwm-large-quality-small-cap-switch` (`rejected`, DSR 0.809): +3.21%/yr, Sharpe +0.173, DD −35.08% over 6,471 days (23 trades).
- `schd-falling-rates-yield-demand` (`rejected`, DSR 0.782): +3.07%/yr, Sharpe +0.206, DD −21.12% over 3,612 days (55 trades).
- `schd-lag1-dip-reversion` (`rejected`, DSR 0.471): +1.64%/yr, Sharpe −0.019, DD −7.48% over 3,615 days (86 trades).

No earlier draws in `registry/draws/` targeted `SCHD` before its onboarding in this study.

## 7. This quarter

### The quarter's news

`SCHD` gained 7.89% in Q4 2026 through `2026-12-24` at 16.14% annualized volatility, outperforming technology-heavy benchmarks during the autumn value rotation. Earlier in 2026, the March 20 reconstitution cut Energy weight by roughly 8% while adding Health Care (+4%) and Technology (+3%). Key additions included `UNH`, `ABT`, `PG`, `QCOM`, `ACN`, and `BX`, while deletions included `CSCO`, `ABBV`, `VLO`, `HAL`, and `CF`.

In Q4 2026, Schwab declared a quarterly distribution of \$0.2798 per share, going ex-dividend on `2026-12-09` and paying on `2026-12-14`. Full-year 2026 payouts reached \$1.0557 per share, up 0.77% over 2025. That payout extended `SCHD`'s annual dividend growth streak to 15 years at its slowest yearly pace since inception.

`scripts/ticker_news.py SCHD` records the quarter's largest sessions and the ex-dividend session relative to `SPY`:

| Session | Return | Less SPY | Context |
| --- | ---: | ---: | --- |
| 2026-10-22 | +2.14% | +3.32% | Defensive value rotation during broad index selloff |
| 2026-11-04 | +1.86% | +0.20% | Broad equity rally |
| 2026-11-05 | −2.18% | +2.23% | Sharp market selloff. `SCHD` lost half as much as `SPY` |
| 2026-12-09 | −0.31% | −0.36% | Q4 2026 ex-dividend session (\$0.2798/share) |
| 2026-12-10 | −2.36% | +0.57% | Broad risk-off session with modest relative cushion |
| 2026-12-15 | −1.75% | −0.48% | Mid-December rate and equity pullback |
| 2026-12-17 | +1.57% | −1.73% | Growth-led rebound where defensive `SCHD` lagged `SPY` |

GDELT sentiment: Not applicable (`gdelt` has no series for `SCHD`).

### Ahead

- **March 2027 annual reconstitution:** S&P Dow Jones Indices reconstitutes the Dow Jones U.S. Dividend 100 Index after the third Friday of March 2027 (`2027-03-19`), resetting constituent weights, sector caps, and dividend-yield rankings.
- **Q1 2027 distribution:** `SCHD` typically goes ex-dividend in late March 2027, following the annual reconstitution.
- **UK tax-year boundary:** UK taxable investors holding `SCHD` face the April 5, 2027 tax-year end. Any realised gain stays taxed as offshore income unless Schwab obtains HMRC reporting-fund status.

## 8. Ideas

- **Quarterly reconstitution drift test:** Test `SCHD` abnormal returns 10 trading days before and after each March reconstitution against `SPY`, motivated by [etf-arbitrage-non-fundamental-demand.md](../literature/etf-arbitrage-non-fundamental-demand.md). Refutation: zero or negative mean excess return net of costs across 2012–2026 March windows. (`data_through: 2026-12-24`)
- **Reporting-fund UK tax comparison:** Test whether pairing `SCHD` with reporting funds like `GLD` or swapping to a reporting-fund ETF lifts post-tax Sharpe under `open_familyoffice/offshore_funds/__init__.py`. Refutation: post-tax Sharpe difference within 0.05 of non-reporting alternatives. (`data_through: 2026-12-24`)
- **Three-way defensive barbell (`SCHD`, `GLD`, `QQQ`):** Test a monthly momentum allocator across `SCHD`, `GLD`, and `QQQ`, combining the two StepM-passing pairs from [catering-theory-dividends.md](../literature/catering-theory-dividends.md) and [value-momentum-everywhere.md](../literature/value-momentum-everywhere.md). Refutation: lower net Sharpe or higher max drawdown than `schd-gld-income-hard-asset-barbell`. (`data_through: 2026-12-24`)
- **Creation-flow reversal test:** Once daily ETF shares-outstanding data enters the store, test whether extreme weekly `SCHD` inflows predict lower subsequent 20-day returns, motivated by [etf-arbitrage-non-fundamental-demand.md](../literature/etf-arbitrage-non-fundamental-demand.md). Refutation: non-negative slope of future 20-day excess returns on trailing 5-day flow z-scores. (`data_through: 2026-12-24`)
