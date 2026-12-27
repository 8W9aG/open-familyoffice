---
ticker: SOXX
written: 2026-12-24T07:10:00Z
quarter: 2026Q4
data_through: 2026-12-23
driver: ""
summary: >-
  SOXX is BlackRock's iShares Semiconductor ETF, tracking 30 U.S.-listed semiconductor
  companies in the modified market-cap-weighted NYSE Semiconductor Index at a 0.33%
  expense ratio. Our store holds 6,400 daily bars from 2001-07-13 to 2026-12-23,
  showing a +12.85% annual return at 34.17% volatility, a −70.21% drawdown across
  2001–2008, a 1.38 SPY beta, and significant negative lag-1 autocorrelation.
sources:
  - https://www.ishares.com/us/products/239705/ishares-semiconductor-etf
  - https://www.blackrock.com/us/individual/products/239705/ishares-semiconductor-etf
  - https://www.nasdaq.com/market-activity/funds-and-etfs/soxx
  - https://www.sec.gov/edgar/browse/?CIK=0001100663
---

## 1. What it is

`SOXX` is the iShares Semiconductor ETF, an open-end exchange-traded fund launched on July 10, 2001 and issued by BlackRock through iShares Trust. It trades on the Nasdaq Stock Market during regular U.S. equity hours (09:30 to 16:00 New York time) in U.S. dollars. The fund tracks the NYSE Semiconductor Index (Bloomberg ticker `ICESEMIT`), a modified market-capitalization-weighted benchmark of the 30 largest U.S.-listed semiconductor companies.

The index caps the top five holdings at 8% each and all remaining constituents at 4% each at quarterly rebalances. That cap structure makes `SOXX` broader and less single-stock concentrated than `SMH` (VanEck Semiconductor ETF), which allows top weights up to 20%. Core holdings include `AVGO`, `NVDA`, `AMD`, `MU`, `QCOM`, `TXN`, `INTC`, `AMAT`, and `LRCX`.

The fund's prospectus expense ratio is 0.33% per year. Its published 30-day median bid-ask spread is 0.01% (1 bp), recorded in `registry/tickers/SOXX.yaml` for our cost model. Assets under management sit near \$38B–\$48B in late 2026, with tens of millions of shares trading daily after its November 5, 2026 3-for-1 split.

Under `open_familyoffice/costs/tax.py` and `open_familyoffice/offshore_funds`, `SOXX` is a U.S. offshore fund for UK investors. HMRC's list of December 4, 2026 gives it as a reporting fund from April 1, 2023. A gain on a holding that began on or after that day faces UK capital gains tax. A gain on an earlier holding faces income tax as an offshore income gain, unless the holder elects a deemed disposal on March 31, 2023. U.S. investors face short-term or long-term capital gains tax depending on holding period, plus dividend tax. Australian investors face capital gains tax with the 50% discount after 12 months.

## 2. Who runs it

BlackRock Fund Advisors (BFA), a subsidiary of BlackRock, Inc., advises and manages `SOXX` under iShares Trust. Because `SOXX` is a passive index ETF, its portfolio managers execute index replication and creation-redemption baskets rather than discretionary stock selection.

Public fund disclosures list Jennifer Hsui (Managing Director, lead portfolio manager on `SOXX` since 2012), Peter Sietsema, and Matt Waldron as the portfolio management team. They operate within BlackRock's institutional index equity group using BlackRock's Aladdin risk platform. ICE Data Indices, LLC administers and rebalances the underlying NYSE Semiconductor Index.

Because `SOXX` is an ETF rather than an operating corporation, corporate executive officers and Form 4 insider filings in `sec-insiders` do not apply.

## 3. The data

Our store holds one registered source for `SOXX`: `yahoo-finance` daily OHLCV bars (`registry/tickers/SOXX.yaml`). The series spans `2001-07-13` to `2026-12-23` (6,400 bars, 6,399 daily returns) with zero gaps longer than seven calendar days. The single seven-day gap is the post-9/11 U.S. market closure from `2001-09-10` to `2001-09-17`.

Yahoo Finance adjusts historical prices retroactively for dividends and stock splits, including the November 5, 2026 3-for-1 split. Our backtest engine applies a one-day backfill delay (`fetchers.BACKFILL["yahoo-finance"]`) so strategies never trade on a close before it is public.

**Survivorship:** `SOXX` tracks a live index whose benchmark changed over time (from Goldman Sachs Semiconductor to PHLX Semiconductor to ICE/NYSE Semiconductor in June 2021). Historical fund returns reflect actual investor experience, including past index methodologies and constituent turnover, rather than today's 30 names backfilled.

What our copy cannot show:

- Intraday hourly bars (`alpha-vantage-intraday` is not registered for `SOXX`, unlike `SMH` and `SPY`).
- Daily creation-redemption fund flows, ETF short-interest ratios, and historical constituent weight snapshots.
- Options implied volatility surface and skew (`alpha-vantage-options` is not registered for `SOXX`).
- News volume and sentiment (`gdelt` has no series for `SOXX`).

## 4. How it behaves

Over `2001-07-13` to `2026-12-23` (6,400 bars), `SOXX` compounded at **+12.85% per year** with **34.17% annual volatility**, earning a Sharpe ratio of **0.47 ± 0.20** over `DTB3`. That return edges out `QQQ` (+12.21%/yr over the same overlap) and beats `SPY` (+9.25%/yr), while trailing its more concentrated peer `SMH` (+13.20%/yr).

`SOXX` passed through four sharply different eras:

- **2001–2008 lost decade (−60.23% total, −11.64%/yr, 38.61% vol):** `SOXX` launched after the dot-com peak. Its **−70.21% maximum drawdown** ran from `2001-08-02` to `2008-11-20` and needed 1,910 trading days (about 7.6 years) to recover.
- **2009–2019 expansion (+858.10% total, +22.84%/yr, 25.39% vol, −30.50% max DD):** A decade of mobile, cloud, and fab consolidation delivered high returns with far lower turbulence.
- **2020–2022 pandemic and rate cycle (+39.95% total, +11.86%/yr, 40.27% vol, −45.75% max DD):** A sharp chip shortage rally ran in 2020–2021. The 2022 Federal Reserve tightening cycle then reversed those gains.
- **2023–2026 AI capital-expenditure boom (+283.67% total, +40.43%/yr, 40.98% vol, −43.44% max DD):** Hyperscaler AI spending drove explosive gains, including +43.05% YTD in 2026. A violent Q4 2026 drawdown then cut 24.37% at 73.36% annualized vol.

Its daily distribution is nearly symmetric (skew **+0.06**) with moderate fat tails (kurtosis **7.02**, Hill lower α **3.06 ± 0.17**, upper α **2.83 ± 0.16**). That kurtosis is much lighter than single-name chip stocks (`AMD`, `MU`, `WDC`), because 30-name diversification averages out firm-level shocks.

Autocorrelation reveals two strong empirical signatures (Bartlett SE **0.013**):

- **Negative lag-1 raw autocorrelation (−0.057, −4.4 SE):** Daily moves partially revert the next day, consistent with ETF arbitrage pressure.
- **Persistent volatility clustering:** Absolute-return autocorrelation is **0.233** at lag 1, **0.258** at lag 5, and **0.193** at lag 21.

Market conditions split `SOXX` cleanly by `VIXCLS` and `T10Y2Y`. Calm low-VIX regimes (Condition 1, 40.9% of days) average **+0.124% ± 0.030%/day** at 1.510% daily std. High-VIX regimes show negative means and more than double the volatility. Condition 3 (inverted curve and high VIX, 2.7% of days) averages **−0.331% ± 0.267%/day** at 3.527% std. Condition 4 (12.8% of days) averages **−0.069% ± 0.115%/day** at 3.279% std.

Benchmarks and peers show `SOXX`'s high-beta cyclical role:

- **`SPY`:** correlation **0.768**, Newey-West beta **1.38 ± 0.04**.
- **`SMH` and `QQQ`:** daily correlations **+0.972** (`SMH`, +0.984 in 2026) and **+0.866** (`QQQ`, +0.903 in 2026).
- **`AGG` and `TLT`:** `AGG` correlation **−0.022** (beta −0.13 ± 0.16), while `TLT` correlation is **−0.232** full sample (−0.015 in 2026).
- **`GLD` and `BTC-USD`:** correlations **+0.098** and **+0.237**.
- **Top constituents:** wafer-fab equipment makers `AMAT` (**+0.859** full, +0.892 in 2026) and `LRCX` (**+0.849** full, +0.909 in 2026) track `SOXX` more closely than `NVDA` (**+0.732** full, +0.669 in 2026).

The latest dependency-graph build contains no usable causal edge into `SOXX`.

## 5. What drives it

Five structural forces drive `SOXX`:

1. **Semiconductor capital-expenditure and inventory cycles.** Chip revenue alternates between supply shortages and inventory gluts. Learning-curve spillovers across foundries and equipment suppliers synchronize the sector ([semiconductor-learning-spillovers](../literature/semiconductor-learning-spillovers.md), [technological-links-returns](../literature/technological-links-returns.md)).
2. **Industry momentum and intra-industry diffusion.** Moskowitz and Grinblatt show that industry momentum drives a large share of equity momentum ([industry-momentum](../literature/industry-momentum.md)). Hou documents lead-lag diffusion from large bellwethers to smaller peers ([industry-information-diffusion](../literature/industry-information-diffusion.md)).
3. **ETF arbitrage and volatility propagation.** Ben-David, Franzoni, and Moussawi (2018) show that ETF arbitrage transmits non-fundamental liquidity shocks into underlying stocks, elevating volatility and creating negative short-horizon autocorrelation ([etf-volatility-arbitrage](../literature/etf-volatility-arbitrage.md)).
4. **Return synchronicity and hedging demand.** Israeli, Lee, and Sridharan (2017) show that ETF ownership raises constituent comovement ([etf-dark-side-information](../literature/etf-dark-side-information.md)). Huang, O'Hara, and Zhong (2021) show that informed funds short industry ETFs to hedge sector risk around earnings ([industry-etfs-informed-trading](../literature/industry-etfs-informed-trading.md)).
5. **Specialized-ETF attention cycles.** Ben-David, Franzoni, Kim, and Moussawi (2023) show that sector ETFs attract extrapolative inflows near valuation peaks ([etf-competition-for-attention](../literature/etf-competition-for-attention.md)). That pattern matches `SOXX`'s 2001 launch drawdown and 2026 Q4 pullback.

## 6. What the project knows

Before this deep dive, `SOXX` was not registered in `registry/tickers/` and no strategy or portfolio traded it. The project tested its peer `SMH` extensively:

- `smh-vol-target-hourly` is a **candidate** (Sharpe +0.45 vs. `SMH` +0.40, cutting max drawdown from 85% to 30%).
- `amd-smh-industry-momentum` and `stx-smh-industry-momentum` use `SMH` relative momentum against `SPY` as a sector signal for single-name chip and storage stocks.
- `etf-rod-intraday-momentum` and `etf-rod-intraday-momentum-timed` failed on `SMH`, `VNQ`, and `SPYD`.

No earlier draw targeted `SOXX`.

## 7. This quarter

### The quarter's news

**Hindsight.** The events below describe what the market learned between `2026-10-01` and `2026-12-23`. Returns come from `scripts/ticker_news.py SOXX`. Because `gdelt` has no series for `SOXX`, news sentiment is not applicable.

Q4 2026 was `SOXX`'s most violent quarter since 2020. The fund fell **−24.37%** over 60 sessions at **73.36% annualized volatility**. It slid from its June 22, 2026 peak of \$217.86 to \$143.13 on December 23, 2026.

| Session | Event and market timing | SOXX return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-10-30 | Late-October AI capex valuation sell-off across megacap semis (intraday) | −8.24% | −6.47% |
| 2026-11-05 | `SOXX` 3-for-1 split effective at open alongside broad AI-spending pullback (pre-open and intraday) | −12.15% | −7.74% |
| 2026-11-20 | `NVDA` plunges amid CEO governance turmoil and delayed-filing fears (intraday) | −10.55% | −6.91% |
| 2026-11-23 | `NVDA` rebounds on CEO Jensen Huang reinstatement news (pre-open and intraday) | +13.63% | +8.92% |
| 2026-12-17 | `MU` reports record Q1 FY27 earnings, \$8.5B Apple deal, and \$19B buyback (post-close Dec 16, taken Dec 17) | +8.73% | +5.42% |
| 2026-12-22 | U.S. House passes Export Controls Modernization Act 331–0 late Dec 21 (taken Dec 22) | −4.68% | −4.30% |

### Ahead

From `2026-12-24` through `2027Q1`, key scheduled catalysts for `SOXX` include:

- **Quarterly index rebalance:** ICE Data Indices rebalances the NYSE Semiconductor Index quarterly, resetting single-stock caps (8% for top five, 4% for others) in March 2027.
- **Export-control implementation:** Presidential action and Commerce Department rulemaking following the December 21, 2026 passage of the Export Controls Modernization Act of 2026.
- **Q4 2026 / Q1 2027 earnings season:** Results from `TSM`, `INTC`, `TXN`, `ASML`, `AMD`, `LRCX`, `AMAT`, `AVGO`, and `NVDA` across January–March 2027.

## 8. Ideas

- **VIX-gated volatility-managed trend (`soxx-vix-trend-vol-target`):** Hold `SOXX` at a 20% volatility target when its 200-day return is positive and `VIXCLS < 30`. Source: [etf-volatility-arbitrage](../literature/etf-volatility-arbitrage.md) and [volatility-managed-portfolios](../literature/volatility-managed-portfolios.md). Refutation: net Sharpe fails to clear DSR >= 0.95 or trails `SOXX` buy-and-hold out of sample. `data_through: 2026-12-23`.
- **Trend-gated short-term ETF reversal (`soxx-lag1-etf-reversion`):** Buy `SOXX` at a 20% volatility target when its 5-day return is negative inside a 200-day uptrend. Source: [etf-volatility-arbitrage](../literature/etf-volatility-arbitrage.md) and [weekly-reversal-lehmann](../literature/weekly-reversal-lehmann.md). Refutation: net Sharpe after spreads and UK tax fails DSR >= 0.95. `data_through: 2026-12-23`.
- **Semiconductor vs. Nasdaq-100 relative momentum (`soxx-qqq-relative-momentum`):** Hold `SOXX` at a 20% volatility target only when its 126-day return is positive and exceeds `QQQ`'s 126-day return. Source: [industry-momentum](../literature/industry-momentum.md) and [etf-competition-for-attention](../literature/etf-competition-for-attention.md). Refutation: fails DSR >= 0.95 or loses to `SOXX` buy-and-hold. `data_through: 2026-12-23`.
- **Capped vs. concentrated ETF rotation (`soxx-smh-concentration-rotation`):** Monthly top-1 momentum rotation between `SOXX` (8% cap) and `SMH` (20% cap) gated by a 200-day trend. Source: [etf-competition-for-attention](../literature/etf-competition-for-attention.md). Refutation: net Sharpe trails equal-weight `{SOXX, SMH}` or fails DSR >= 0.95. `data_through: 2026-12-23`.
- **Yield-curve cycle filter (`soxx-yield-curve-cycle`):** Hold `SOXX` at a 20% volatility target when `T10Y2Y > 0` and 126-day `SOXX` return is positive. Source: Section 4 market conditions. Refutation: fails DSR >= 0.95 or underperforms `SOXX` buy-and-hold. `data_through: 2026-12-23`.
- **Falling 10-year yield regime (`soxx-rate-relief-regime`):** Hold `SOXX` at a 20% volatility target when `DGS10` sits below its 63-day mean and 126-day `SOXX` return is positive. Source: [bond-like-stocks](../literature/bond-like-stocks.md). Refutation: fails DSR >= 0.95 or misses rising-rate booms. `data_through: 2026-12-23`.
- **Weak-dollar multinational filter (`soxx-dollar-headwind-regime`):** Hold `SOXX` at a 20% volatility target when 63-day `DTWEXBGS` return is negative and 126-day `SOXX` return is positive. Source: [multinational-fx-exposure](../literature/multinational-fx-exposure.md). Refutation: fails DSR >= 0.95 or trails unconditional trend. `data_through: 2026-12-23`.
- **Wafer-fab equipment capex lead (`soxx-wfe-equipment-lead`):** Hold `SOXX` at a 20% volatility target when both `AMAT` and `LRCX` have positive 63-day returns. Source: [semiconductor-learning-spillovers](../literature/semiconductor-learning-spillovers.md) and [etf-dark-side-information](../literature/etf-dark-side-information.md). Refutation: fails DSR >= 0.95 or trails `SOXX` buy-and-hold. `data_through: 2026-12-23`.
- **Bellwether breadth confirmation (`soxx-nvda-breadth-confirmation`):** Hold `SOXX` at a 20% volatility target when both `SOXX` and `NVDA` have positive 63-day returns. Source: [industry-etfs-informed-trading](../literature/industry-etfs-informed-trading.md) and [industry-information-diffusion](../literature/industry-information-diffusion.md). Refutation: fails DSR >= 0.95 or trails `SOXX` buy-and-hold. `data_through: 2026-12-23`.
- **Silicon vs. long-Treasury dual momentum (`soxx-equity-bond-risk-parity`):** Monthly top-1 126-day momentum rotation between `SOXX` and `TLT`, gated by positive trailing return. Source: [time-series-momentum](../literature/time-series-momentum.md). Refutation: fails DSR >= 0.95 or trails equal-weight `{SOXX, TLT}`. `data_through: 2026-12-23`.
