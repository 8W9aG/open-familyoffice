---
ticker: SMH
written: 2026-12-25T05:40:00Z
quarter: 2026Q4
data_through: 2026-12-23
driver: ""
summary: >-
  SMH is VanEck's flagship semiconductor ETF, tracking 25 U.S.-listed chip leaders in the
  MarketVector US Listed Semiconductor 25 Index with a 20% single-stock cap and a 0.35%
  expense ratio. Our store holds 6,678 daily bars from 2000-06-05 to 2026-12-23, showing
  a +9.38% annual return at 35.42% volatility, an −85.92% drawdown across 2000–2008, a
  1.38 SPY beta, and significant negative lag-1 autocorrelation.
sources:
  - https://www.vaneck.com/us/en/investments/semiconductor-etf-smh/overview/
  - https://www.marketvector.com/indexes/sector/marketvector-us-listed-semiconductor-25
  - https://www.nasdaq.com/market-activity/funds-and-etfs/smh
  - https://www.sec.gov/edgar/browse/?CIK=0001137360
---

## 1. What it is

`SMH` is the VanEck Semiconductor ETF, an open-end exchange-traded fund issued by VanEck ETF Trust. It trades on the Nasdaq Stock Market during regular U.S. equity hours (09:30 to 16:00 New York time) in U.S. dollars. The fund tracks the MarketVector US Listed Semiconductor 25 Index, a modified market-capitalization-weighted benchmark of the 25 largest U.S.-listed semiconductor companies.

The ticker has a two-part history. Merrill Lynch launched the original `SMH` in May 2000 as the Semiconductor HOLDRs Trust, a fixed unmanaged basket of chip stocks. On December 20, 2011, VanEck exchanged the legacy HOLDRs units into an open-end index ETF tracking the MarketVector 25-stock rules.

MarketVector reviews the index semi-annually in March and September and rebalances weights quarterly. At each rebalance, the index allows top single-stock weights up to 20%. That higher cap makes `SMH` more concentrated in mega-cap leaders than `SOXX`, which caps top holdings at 8% across 30 names.

The fund's prospectus expense ratio is 0.35% per year. Under `open_familyoffice/offshore_funds/__init__.py` and `open_familyoffice/costs/tax.py`, `SMH` holds UK HMRC reporting-fund status (ISIN `US92189F6768`) effective since December 20, 2011. UK investors therefore face capital gains tax on disposal rather than offshore income gains, giving `SMH` a material UK tax advantage over non-reporting `SOXX`. U.S. investors face short-term or long-term capital gains tax, and Australian investors face capital gains tax with the 50% discount after 12 months.

## 2. Who runs it

VanEck Associates Corporation advises and manages `SMH` under VanEck ETF Trust. Because `SMH` is a passive index ETF, its portfolio team manages full replication and creation-redemption baskets rather than discretionary stock picking.

Public fund disclosures name Hao-Hung (Peter) Liao, CFA, Head of Equity ETF Portfolio Management at VanEck, as lead portfolio manager overseeing `SMH`. MarketVector Indexes GmbH, a wholly-owned subsidiary of VanEck, maintains the underlying index, and Solactive AG calculates the benchmark.

Because `SMH` is an exchange-traded fund rather than an operating corporation, corporate executive officers and Form 4 insider filings in `sec-insiders` do not apply.

## 3. The data

Our store holds two registered sources for `SMH` (`registry/tickers/SMH.yaml`): `yahoo-finance` daily OHLCV bars and `alpha-vantage-intraday` hourly bars. The daily series spans `2000-06-05` to `2026-12-23` (6,678 bars, 6,677 daily returns) with zero gaps longer than seven calendar days. The single seven-day gap is the post-9/11 U.S. market closure from `2001-09-10` to `2001-09-17`.

Yahoo Finance retroactively adjusts historical bars for dividends and splits. Our backtest engine applies a one-day backfill delay (`fetchers.BACKFILL["yahoo-finance"]`) on daily data and closes hourly bars at bar close (`fetchers.HOURLY_BACKFILL`), preventing lookahead.

**Survivorship:** Pre-December 20, 2011 prices reflect the static Merrill Lynch Semiconductor HOLDRs basket rather than the current MarketVector 25-stock rules. Post-2011 prices reflect the live open-end VanEck ETF, including constituent turnover and index rebalances.

What our copy cannot show:

- Daily primary-market creation and redemption flows or shares-outstanding changes.
- Historical intraday quoted bid-ask spreads (flagged as `wanted` in `smh-vol-target-hourly`).
- Historical constituent weight snapshots and single-stock cap resets.
- Options implied volatility surface and skew (`alpha-vantage-options` is not registered for `SMH`).
- News volume and sentiment (`gdelt` has no series for `SMH`).

## 4. How it behaves

Over `2000-06-05` to `2026-12-23` (6,678 bars), `SMH` compounded at **+9.38% per year** with **35.42% annual volatility**, earning a Sharpe ratio of **0.38 ± 0.19** over `DTB3`. That full-sample figure is heavily pulled down by launching near the June 2000 dot-com peak. Over the shared `SOXX` overlap (`2001-07-13` to `2026-12-23`), `SMH` compounded at **+13.17%/yr** versus `SOXX`'s **+12.84%/yr**, and over its full span it beat `QQQ` (+8.43%/yr) and `SPY` (+8.13%/yr).

`SMH` traversed five distinct historical regimes:

- **2000–2008 dot-com bust and GFC (−82.16% total, −18.21%/yr, 43.71% vol):** `SMH` fell **−85.92%** from `2000-06-21` to `2008-11-20`. It needed **3,246 trading days** (nearly 13 years) to recover.
- **2009–2011 late HOLDRs rebound (+63.38% total, +18.02%/yr, 30.45% vol, −26.07% max DD):** Chip equities recovered into the December 20, 2011 VanEck ETF conversion.
- **2011–2019 VanEck ETF expansion (+434.33% total, +23.21%/yr, 21.40% vol, −27.02% max DD):** Mobile, cloud, and fab consolidation delivered steady compounding at half the earlier volatility.
- **2020–2022 pandemic and rate cycle (+43.62% total, +12.86%/yr, 39.55% vol, −45.30% max DD):** Supply shortages drove a sharp 2020–2021 rally. Federal Reserve tightening in 2022 then erased much of it.
- **2023–2026 AI capex boom (+354.70% total, +46.45%/yr, 38.32% vol, −40.19% max DD):** AI spending pushed `SMH` to \$668.91 on `2026-06-22`. A sharp Q4 2026 pullback (−26.89% at 69.16% vol) left 2026 YTD at +21.00% (\$451.68).

Its daily distribution is mildly right-skewed (skew **+0.26**) with moderate fat tails (kurtosis **7.63**, Hill lower α **3.02 ± 0.17**, upper α **2.64 ± 0.14**).

Autocorrelation shows two sharp microstructure signatures (Bartlett IID SE **0.012**):

- **Negative lag-1 raw autocorrelation (−0.053, −4.4 SE):** Daily moves partially revert the next session, while lag-5 (−0.002) and lag-21 (−0.003) sit near zero.
- **Strong volatility clustering:** Absolute-return autocorrelation is **0.249** at lag 1, **0.280** at lag 5, and **0.213** at lag 21.

Calendar effects show Wednesday (+0.154% ± 0.063%) as the strongest weekday and Friday (−0.077% ± 0.058%) as the weakest. May (+0.183% ± 0.083%) and November (+0.158% ± 0.108%) lead the months, while September (−0.150% ± 0.089%) is the weakest.

Market conditions split `SMH` sharply by `VIXCLS` and `T10Y2Y`. Calm regimes produce all the positive drift. Condition 1 (41.4% of days) averages +0.092% ± 0.033% at 1.723% std, and Condition 2 (42.1%) averages +0.094% ± 0.039% at 2.093% std. High-VIX regimes turn negative at nearly double the volatility. Condition 3 (inverted curve and high VIX, 4.3%) averages **−0.267% ± 0.231%/day** at 3.895% std. Condition 4 (12.3%) averages **−0.047% ± 0.112%/day** at 3.213% std.

Benchmarks and supply-chain peers reflect `SMH`'s high-beta cyclical role:

- **Core benchmarks:** `SPY` correlation **0.744** (Newey-West beta **1.38 ± 0.04**), `AGG` **−0.017** (beta −0.10 ± 0.15), `GLD` **+0.091**, and `BTC-USD` **+0.239**.
- **Sector and index peers:** `SOXX` **+0.972** (+0.989 in 2026), `QQQ` **+0.856** (+0.924 in 2026), `TLT` **−0.222** (−0.010 in 2026), and `HYG` **+0.481** (+0.475 in 2026).
- **Constituents and geographic proxies:** `AMAT` **+0.869** (+0.885 in 2026), `LRCX` **+0.838** (+0.900), `ASML` **+0.788** (+0.845), and `NVDA` **+0.710** (+0.755). Regional peers show `AVGO` **+0.737**, `EWY` **+0.588** (+0.819 in 2026), and `EWN` **+0.609** (+0.795 in 2026).

The latest dependency-graph build contains no usable causal edge into `SMH`.

## 5. What drives it

Five structural forces govern `SMH`:

1. **ETF arbitrage and non-fundamental demand shocks.** Brown, Davies, and Ringgenberg (2021) show that ETF creation and redemption flows reveal non-fundamental demand shocks that predict subsequent return reversals ([etf-arbitrage-non-fundamental-demand](../literature/etf-arbitrage-non-fundamental-demand.md)). Ben-David, Franzoni, and Moussawi (2018) link ETF arbitrage to higher constituent volatility and negative lag-1 autocorrelation ([etf-volatility-arbitrage](../literature/etf-volatility-arbitrage.md)).
2. **Return comovement and systematic news diffusion.** Da and Shive (2018) document excess constituent return correlation under heavy ETF turnover ([etf-asset-return-correlations](../literature/etf-asset-return-correlations.md)). Glosten, Nallareddy, and Zou (2021) show that ETF trading speeds up systematic earnings pricing ([etf-activity-informational-efficiency](../literature/etf-activity-informational-efficiency.md)). Israeli, Lee, and Sridharan (2017) highlight higher return synchronicity ([etf-dark-side-information](../literature/etf-dark-side-information.md)).
3. **Institutional hedging and sector momentum.** Huang, O'Hara, and Zhong (2021) show that informed funds short industry ETFs to hedge sector risk around constituent news ([industry-etfs-informed-trading](../literature/industry-etfs-informed-trading.md)). Moskowitz and Grinblatt (1999) document persistent industry momentum ([industry-momentum](../literature/industry-momentum.md)).
4. **Specialized-ETF attention cycles.** Ben-David, Franzoni, Kim, and Moussawi (2023) show that thematic ETFs draw extrapolative retail inflows near peaks ([etf-competition-for-attention](../literature/etf-competition-for-attention.md)). That pattern matches `SMH`'s 2000 launch peak and 2026 Q4 reversal.
5. **Semiconductor capex, learning curves, and geopolitical chokepoints.** Fab learning spillovers ([semiconductor-learning-spillovers](../literature/semiconductor-learning-spillovers.md)), supply-chain bullwhip amplification ([supply-chain-bullwhip-effect](../literature/supply-chain-bullwhip-effect.md)), and export-control shocks ([measuring-geopolitical-risk](../literature/measuring-geopolitical-risk.md)) drive multi-year boom-bust cycles.

## 6. What the project knows

Nine existing strategies and two portfolios already reference `SMH` in `registry/` and `backtests/`:

- **Direct `SMH` candidates:** `smh-vol-target-hourly` is a **candidate** (net Sharpe **+0.441** vs. `SMH` buy-and-hold **+0.396**), confirming that hourly volatility targeting improves risk-adjusted returns. `soxx-smh-concentration-rotation` is a **candidate** (net Sharpe **+0.496** vs. 1/N **+0.514**).
- **`SMH` as a sector-momentum signal:** `amd-smh-industry-momentum` (Sharpe +0.525), `stx-smh-industry-momentum` (+0.556), and `wdc-smh-industry-momentum` (+0.412) are all **candidates** using `SMH` relative momentum against `SPY`.
- **Rejected intraday rules:** `smh-night-spyd-day-rotation` (Sharpe −9.614), `equity-etf-closing-half-hour-periodicity` (−15.587), `etf-rod-intraday-momentum` (−17.377), and `etf-rod-intraday-momentum-timed` (−17.217) all failed because high intraday turnover destroyed net returns after costs.
- **Portfolios and draws:** `equities-hourly-clock-hrp` and `equities-hourly-three-rules-equal` allocate to `smh-vol-target-hourly`. Twenty earlier draws in `registry/draws/` tested `SMH` intraday and hourly rules, establishing that high-frequency clock rules fail while volatility management survives.

## 7. This quarter

### The quarter's news

**Hindsight.** The events below describe what the market learned between `2026-10-01` and `2026-12-23`. Returns come from `scripts/ticker_news.py SMH`. Because `gdelt` has no series for `SMH`, news sentiment is not applicable.

Q4 2026 was `SMH`'s most turbulent quarter since 2020. The fund fell **−26.89%** across 58 sessions at **69.16% annualized volatility**. It slid from its June 22, 2026 peak of \$668.91 to \$451.68 on December 23, 2026.

| Session | Event and market timing | SMH return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-10-30 | Late-October AI capex valuation sell-off across megacap chipmakers (intraday) | −6.98% | −5.20% |
| 2026-11-05 | Broad semiconductor and AI-infrastructure pullback across `NVDA`, `AVGO`, and peers (intraday) | −11.21% | −6.80% |
| 2026-11-20 | `NVDA` plunges amid CEO governance turmoil and delayed-filing fears (intraday) | −10.60% | −6.96% |
| 2026-11-23 | `NVDA` surges on CEO Jensen Huang reinstatement news (pre-open and intraday) | +15.03% | +10.32% |
| 2026-11-24 | Sharp follow-through reversal after the prior session's 15% single-day spike (intraday) | −7.26% | −6.78% |
| 2026-12-17 | `MU` reports record Q1 FY27 results, \$8.5B Apple deal, and \$19B buyback (post-close Dec 16, taken Dec 17) | +8.33% | +5.02% |

### Ahead

From `2026-12-24` through `2027Q1`, key scheduled catalysts for `SMH` include:

- **Semi-annual index review and rebalance:** MarketVector conducts its semi-annual constituent review and quarterly weight cap reset (20% single-stock cap) in March 2027.
- **Q4 2026 / Q1 2027 earnings season:** Results from core constituents including `ASML`, `INTC`, `TXN`, `AMD`, `LRCX`, `AMAT`, `AVGO`, and `NVDA` across January–March 2027.
- **Export-control rulemaking:** Commerce Department implementation following late-December 2026 U.S. semiconductor export-control legislation.

## 8. Ideas

- **VIX-gated volatility-managed trend (`smh-vix-vol-managed-trend`):** Hold `SMH` at a 20% volatility target when its 200-day return is positive and `VIXCLS < 30`. Source: [etf-arbitrage-non-fundamental-demand](../literature/etf-arbitrage-non-fundamental-demand.md) and [volatility-managed-portfolios](../literature/volatility-managed-portfolios.md). Refutation: net Sharpe fails DSR >= 0.95 or trails `SMH` buy-and-hold out of sample. `data_through: 2026-12-23`.
- **Semiconductor vs. Nasdaq-100 rotation (`smh-qqq-tech-rotation`):** Monthly top-1 126-day momentum rotation between `SMH` and `QQQ`, gated by a 200-day uptrend and 20% volatility target. Source: [etf-asset-return-correlations](../literature/etf-asset-return-correlations.md) and [industry-momentum](../literature/industry-momentum.md). Refutation: fails DSR >= 0.95 or trails equal-weight `{SMH, QQQ}`. `data_through: 2026-12-23`.
- **Semiconductor vs. S&P 500 regime switch (`smh-spy-regime-switch`):** Monthly top-1 126-day momentum rotation between `SMH` and `SPY`, gated by a 200-day uptrend and 20% volatility target. Source: [industry-momentum](../literature/industry-momentum.md) and [etf-competition-for-attention](../literature/etf-competition-for-attention.md). Refutation: fails DSR >= 0.95 or trails equal-weight `{SMH, SPY}`. `data_through: 2026-12-23`.
- **Silicon vs. long-Treasury barbell (`smh-tlt-barbell-rotation`):** Monthly top-1 126-day momentum rotation between `SMH` and `TLT`, gated by positive 126-day return and 20% volatility target. Source: [time-series-momentum](../literature/time-series-momentum.md). Refutation: fails DSR >= 0.95 or trails equal-weight `{SMH, TLT}`. `data_through: 2026-12-23`.
- **Global chip supply-chain ETF rotation (`smh-korea-netherlands-supply-rotation`):** Monthly top-1 126-day momentum rotation across `SMH`, `EWY`, and `EWN`, gated by a 200-day uptrend and 20% volatility target. Source: [etf-asset-return-correlations](../literature/etf-asset-return-correlations.md) and [measuring-geopolitical-risk](../literature/measuring-geopolitical-risk.md). Refutation: fails DSR >= 0.95 or trails equal-weight `{SMH, EWY, EWN}`. `data_through: 2026-12-23`.
- **Wafer-fab equipment capex lead (`smh-equipment-capex-lead`):** Hold `SMH` at a 20% volatility target when both `AMAT` and `LRCX` have positive 63-day returns. Source: [etf-activity-informational-efficiency](../literature/etf-activity-informational-efficiency.md) and [semiconductor-learning-spillovers](../literature/semiconductor-learning-spillovers.md). Refutation: fails DSR >= 0.95 or trails `SMH` buy-and-hold. `data_through: 2026-12-23`.
- **Mega-cap breadth confirmation (`smh-megacap-breadth-filter`):** Hold `SMH` at a 20% volatility target when both `NVDA` and `ASML` have positive 63-day returns. Source: [etf-activity-informational-efficiency](../literature/etf-activity-informational-efficiency.md) and [industry-etfs-informed-trading](../literature/industry-etfs-informed-trading.md). Refutation: fails DSR >= 0.95 or trails `SMH` buy-and-hold. `data_through: 2026-12-23`.
- **High-yield credit-spread capex regime (`smh-credit-spread-cycle`):** Hold `SMH` at a 20% volatility target when 63-day change in `BAMLH0A0HYM2` is negative and `SMH`'s 126-day return is positive. Source: Gilchrist and Zakrajsek (2012) and `crypto-credit-calm`. Refutation: fails DSR >= 0.95 or trails unconditional trend. `data_through: 2026-12-23`.
- **Yield-curve capex filter (`smh-yield-curve-capex-filter`):** Hold `SMH` at a 20% volatility target when `T10Y2Y > 0` and `SMH`'s 126-day return is positive. Source: Section 4 market conditions. Refutation: fails DSR >= 0.95 or trails `SMH` buy-and-hold. `data_through: 2026-12-23`.
- **Trend-gated short-term ETF reversal (`smh-lag1-arbitrage-reversion`):** Daily rule holding `SMH` at a 20% volatility target when its 5-day return is below −3% inside a 200-day uptrend. Source: [etf-volatility-arbitrage](../literature/etf-volatility-arbitrage.md) and [etf-arbitrage-non-fundamental-demand](../literature/etf-arbitrage-non-fundamental-demand.md). Refutation: net Sharpe after spreads and UK tax fails DSR >= 0.95. `data_through: 2026-12-23`.
