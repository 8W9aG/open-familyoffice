---
ticker: XME
written: 2026-12-31T00:35:00Z
quarter: 2026Q4
data_through: 2026-12-30
driver: ""
summary: >-
  SPDR S&P Metals & Mining ETF (XME) tracks the modified equal-weighted S&P Metals & Mining
  Select Industry Index across roughly 30 to 40 U.S.-listed steel, gold, copper, aluminum,
  and coal producers. Over 20.5 years of daily data it compounded at 4.56% annually with
  38.23% volatility, a 0.26 Sharpe ratio, and an 85.94% super-cycle drawdown that took 9.5
  years to recover. For U.K. investors, XME is not an HMRC reporting fund, so disposal gains
  face offshore income gain taxation.
sources:
  - https://www.ssga.com/us/en/intermediary/etfs/spdr-sp-metals-mining-etf-xme
  - https://www.spglobal.com/spdji/en/indices/equity/sp-metals-mining-select-industry-index/
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
  - https://doi.org/10.1086/296288
  - https://doi.org/10.1111/j.1540-6261.1988.tb03957.x
  - https://doi.org/10.1057/imfsp.2008.19
---

## 1. What it is

`XME` is the SPDR S&P Metals & Mining ETF (ISIN `US78464A7550`, CUSIP `78464A755`). State Street Global Advisors launched the fund on 2006-06-19, with first trading on 2006-06-22. It tracks the S&P Metals & Mining Select Industry Index across roughly 30 to 40 U.S.-listed producers drawn from the S&P Total Market Index.

The index uses a modified equal-weighted scheme with quarterly rebalancing. It spans steel, gold, aluminum, copper, coal and consumable fuels, silver, and diversified metals and mining. Steel typically represents near 40% of assets and gold near 18%. Equal weighting tilts the fund toward small- and mid-cap producers rather than mega-cap miners. Notable holdings include Nucor, Newmont, Alcoa, Cleveland-Cliffs, Steel Dynamics, and Royal Gold. The fund charges a 0.35% gross and net expense ratio.

`XME` trades on NYSE Arca in U.S. dollars during regular U.S. equity hours (09:30 to 16:00 Eastern Time). Over the 252 trading days ending 2026-12-30, median daily volume reached 1,960,550 shares ($214.49 million). `registry/tickers/XME.yaml` records a 4 bps quoted spread, matching State Street's published 0.04% 30-day median bid-ask spread.

**Offshore tax status.** Under `open_familyoffice/offshore_funds/__init__.py` and `open_familyoffice/costs/tax.py`, `XME` is a U.S.-domiciled offshore fund absent from HMRC's 2026-12-04 approved offshore reporting funds list (checked by ISIN `US78464A7550` and name). U.K. disposal gains therefore face offshore income gain taxation at marginal income rates without the annual capital gains allowance. U.S., Australian, New Zealand, and UAE tax profiles follow standard U.S. ETF rules, with dividend withholding of 0% (U.S.), 15% (U.K., Australia, New Zealand), or 30% (UAE).

## 2. Who runs it

SSGA Funds Management, Inc. manages `XME` passively against the S&P Metals & Mining Select Industry Index. State Street's Global Equity Beta Solutions team oversees daily index replication and quarterly rebalance execution (SPDR Series Trust prospectus filings, checked 2026-12-31).

Because `XME` is a passive index ETF rather than an operating company, corporate insider Form 4 filings do not apply. S&P Dow Jones Indices LLC maintains the underlying index methodology and quarterly reconstitution schedule.

## 3. The data

`registry/tickers/XME.yaml` maps `XME` to `yahoo-finance` daily bars (`XME`). Our local store spans 2006-06-22 through 2026-12-30 (5,163 bars, 5,162 returns), covering the fund's complete trading life from its first session.

**Data quality and gaps:** `scripts/ticker_profile.py` finds 0 gaps longer than 7 calendar days. The longest gap lasts 5 calendar days from 2006-12-29 to 2007-01-03 around the New Year holiday and President Ford's national day of mourning. Adjusted closes reflect dividends and distributions cleanly, with no pre-inception back-fill.

**What our copy cannot show:** Our store lacks daily constituent weights, sub-industry shares across steel, copper, gold, and coal, and quarterly equal-weight rebalance turnover. It also lacks intraday NBBO quotes, ETF creation-redemption flows, and LME warehouse inventory series. `gdelt` tracks no news series for `XME`.

## 4. How it behaves

From 2006-06-22 through 2026-12-30 (5,163 bars), `scripts/ticker_profile.py` reports an annualized return of 4.56%, annualized volatility of 38.23%, and a Sharpe over `DTB3` of 0.26 ± 0.22. On 2026-12-30, `XME` closed at $87.45, sitting 33.92% below its 2026-06-02 adjusted all-time high of $132.33 (raw close $132.83). Its adjusted all-time low reached $10.46 (raw close $11.97) on 2016-01-19. Total return reached -15.23% in 2026 year-to-date and -15.35% in Q4 2026.

The largest historical drawdown reached 85.94% from 2008-06-30 to 2016-01-19 during the post-2008 commodity bust and Chinese industrial slowdown. Full recovery took 3,467 calendar days (roughly 9.5 years). That multi-year cycle dominates passive buy-and-hold performance.

Daily returns show mild negative skew (-0.20) and heavy tails (kurtosis 8.19 vs normal 3). Hill tail exponents are asymmetric at 2.68 ± 0.17 (lower) and 3.28 ± 0.20 (upper), showing heavier crash risk than upside spikes. Raw return autocorrelation stays near zero at lag 1 (-0.008), lag 5 (-0.022), and lag 21 (-0.001) against a Bartlett IID standard error of 0.014. Absolute-return autocorrelation is strong at lag 1 (0.215), lag 5 (0.271), and lag 21 (0.215), demonstrating persistent volatility clustering.

Calendar means peak on Tuesdays (+0.105% ± 0.072%) and Fridays (+0.075% ± 0.067%), while Thursdays averaged -0.045% ± 0.075%. Across months, April (+0.173% ± 0.107%), November (+0.155% ± 0.142%), and February (+0.148% ± 0.115%) led, while September (-0.171% ± 0.114%) lagged. Across `VIXCLS` and `T10Y2Y` regimes, calm-VIX conditions produced all positive average returns. Condition 1 (43.5% of days, n = 2,247) averaged +0.081% ± 0.042%/d (std 1.976%). Condition 2 (46.3%, n = 2,392) averaged +0.052% ± 0.049%/d (std 2.372%). High-VIX regimes lost money with nearly double the volatility. Condition 3 (1.8%, n = 93) averaged -0.480% ± 0.367%/d (std 3.544%), and Condition 4 (8.3%, n = 430) averaged -0.044% ± 0.189%/d (std 3.916%).

Over the full overlap (n = 5,162), `XME` correlates at 0.706 with `SPY` (Newey-West beta 1.39 ± 0.04). Correlation with `AGG` sits near zero (-0.004, beta -0.03 ± 0.21). Correlation with `GLD` is 0.340 (beta 0.71 ± 0.05), reflecting precious-metal miner holdings alongside industrial metals. Correlation with `BTC-USD` (n = 2,879) is 0.237 (beta 0.13 ± 0.02). The latest dependency-graph build records no usable edge for `XME`.

## 5. What drives it

`XME` bundles operational mining leverage, industrial inventory cycles, multi-decade commodity super cycles, and quarterly equal-weight rebalancing.

- **Real-option mining leverage.** [Evaluating Natural Resource Investments](../literature/evaluating-natural-resource-investments.md) (Brennan and Schwartz, 1985) models mines as real options with opening, mothballing, and abandonment thresholds. Fixed operating costs and switching hysteresis create convex equity sensitivity to spot metal prices. [Gold Mining Stock Price Exposure](../literature/gold-mining-stock-price-exposure.md) (Tufano, 1998) estimates an average gold-price beta of 2.21 across 48 North American gold miners.
- **Inventory and business cycles.** [Business Cycles and the Behavior of Metals Prices](../literature/business-cycles-metals-prices.md) (Fama and French, 1988) tests the theory of storage across five LME base metals. Tight inventories near business-cycle peaks drive backwardation and elevated spot volatility. [Commodity Futures Facts](../literature/commodity-futures-facts.md) (Gorton and Rouwenhorst, 2006) documents commodity inflation hedging and equity-bond diversification.
- **Multi-decade super cycles.** [Super Cycles in Real Metals Prices?](../literature/super-cycles-real-metals-prices.md) (Cuddington and Jerrett, 2008) identifies 20-to-70-year real metal waves tied to industrialization episodes. Those long waves explain why passive mining exposure suffers decade-long drawdowns between booms.
- **Equal-weight rebalancing.** [Equal or Value Weighting?](../literature/equal-or-value-weighting.md) (Plyakha, Uppal, and Vilkov, 2021) separates equal-weight returns into size-value tilts and contrarian rebalancing alpha.

## 6. What the project knows

`XME` is a newly onboarded ticker in this repository, so no prior strategy or portfolio traded it before this deep dive. Related commodity and precious-metal research covers bullion ([GLD.md](GLD.md), [AAAU.md](AAAU.md)) and gold mining ([AU.md](AU.md)).

## 7. This quarter

### The quarter's news

`gdelt` tracks no news series for `XME`, so news-volume and emotion metrics are not applicable. Price action in Q4 2026 (-15.35% total return) reflected cyclical swings around Q3 earnings, the U.S. midterms, and the December FOMC rate hike (`scripts/ticker_news.py XME`).

- **2026-10-27 (+4.68%, +4.12% less `SPY`):** Metals and mining equities rallied strongly alongside Q3 industrial earnings and firm base-metal pricing.
- **2026-11-05 (-5.60%, -1.19% less `SPY`):** Post-election broad equity weakness hit high-beta steel and mining names disproportionately.
- **2026-11-09 (+5.49%, +3.12% less `SPY`):** Cyclical producers rebounded sharply as industrial metals recovered from the post-election selloff.
- **2026-11-20 (-5.95%, -2.31% less `SPY`):** Mining stocks sold off on firmer real yields and global growth concerns.
- **2026-11-23 (+5.93%, +1.22% less `SPY`):** `XME` retraced the prior session's loss as broad risk appetite stabilized.
- **2026-12-10 (-6.02%, -3.08% less `SPY`):** Following the FOMC's 25-bps rate hike on 2026-12-09 (Federal Reserve statement, 2026-12-09), high-beta metals producers underperformed `SPY` sharply.

### Ahead

In Q1 2027, the S&P Metals & Mining Select Industry Index runs its quarterly equal-weight rebalance after the close on the third Friday of March 2027. Major steel, copper, aluminum, and gold constituents report FY2026 results and 2027 capital-expenditure guidance between late January and February 2027. Investors also monitor U.S.-China trade and critical-mineral policy developments ahead of mid-2027 review dates.

## 8. Ideas

- **All-weather `XME` / `GLD` / `VGIT` risk-parity triad.** Test inverse-volatility trend-filtered allocation across `XME`, `GLD`, and `VGIT` for high Sharpe and near-zero equity beta. Grounded in [Fama and French (1988)](../literature/business-cycles-metals-prices.md) and [Cuddington and Jerrett (2008)](../literature/super-cycles-real-metals-prices.md). Refutation: net Sharpe below 1/N or StepM failure. (`data_through: 2026-12-30`)
- **Hard-asset `XME` / `GLD` / `BTC-USD` inverse-vol trend triad.** Test inverse-volatility trend allocation across industrial-metal miners (`XME`), bullion (`GLD`), and bitcoin (`BTC-USD`, 0.237 corr), motivated by [Brennan and Schwartz (1985)](../literature/evaluating-natural-resource-investments.md). Refutation: net Sharpe below 1/N or StepM failure. (`data_through: 2026-12-30`)
- **Metals-defense-gold `XME` / `NOC` / `GLD` real-asset triad.** Test inverse-volatility trend allocation pairing cyclical miners (`XME`) with defense prime `NOC` and bullion (`GLD`) for multi-regime diversification, motivated by [Cuddington and Jerrett (2008)](../literature/super-cycles-real-metals-prices.md). Refutation: net Sharpe below 1/N or StepM failure. (`data_through: 2026-12-30`)
- **Defensive-cyclical `XME` / `VHT` / `GLD` barbell triad.** Test inverse-volatility trend weighting across `XME`, healthcare (`VHT`), and `GLD` to offset mining recessions with acyclical healthcare cash flows, motivated by [Fama and French (1988)](../literature/business-cycles-metals-prices.md). Refutation: net Sharpe below 1/N or StepM failure. (`data_through: 2026-12-30`)
- **Real-asset `XME` / `GLD` / `VGSH` crisis-barbell triad.** Test inverse-volatility trend pairing of `XME`, `GLD`, and short-term Treasuries (`VGSH`) for ultra-low beta and tight drawdown control, motivated by [Brennan and Schwartz (1985)](../literature/evaluating-natural-resource-investments.md). Refutation: net Sharpe below 1/N or StepM failure. (`data_through: 2026-12-30`)
- **Miners-versus-bullion `XME` / `GLD` volatility-managed barbell.** Test inverse-volatility trend allocation between leveraged miners (`XME`) and physical gold (`GLD`), motivated by [Brennan and Schwartz (1985)](../literature/evaluating-natural-resource-investments.md) and [Tufano (1998)](../literature/gold-mining-stock-price-exposure.md). Refutation: net Sharpe below 1/N or StepM failure. (`data_through: 2026-12-30`)
- **Single-name `XME` calm-VIX volatility-managed trend.** Test holding `XME` only when its trend is positive and `VIXCLS < 25` with 12% volatility targeting. Grounded in volatility clustering (lag-5 abs autocorr 0.271) and Condition 3/4 losses. Refutation: net Sharpe below buy-and-hold or DSR failure. (`data_through: 2026-12-30`)
- **Miners-bonds `XME` / `VGIT` risk parity without gold.** Test an ablation pairing `XME` and `VGIT` via inverse-volatility weighting without trend filtering or gold, motivated by `XME`'s -0.004 correlation with `AGG`. Refutation: DSR failure or StepM failure. (`data_through: 2026-12-30`)
- **Miners-vs-bullion `XME` / `GLD` dual-momentum rotation.** Test monthly dual-momentum rotation between `XME` and `GLD` with cash fallback to capture super-cycle handoffs ([Cuddington and Jerrett, 2008](../literature/super-cycles-real-metals-prices.md)). Refutation: net Sharpe below 1/N or StepM failure. (`data_through: 2026-12-30`)
- **Market-neutral `XME` vs `SPY` idiosyncratic spread falsification.** Test an equal-dollar long-short spread between `XME` and `SPY` to measure whether `XME`'s 1.39 market beta leaves positive idiosyncratic alpha or fails cleanly. Refutation: DSR failure or negative excess Sharpe. (`data_through: 2026-12-30`)
