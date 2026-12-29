---
ticker: TSSI
written: 2026-12-29T12:00:00Z
quarter: 2026Q4
data_through: 2026-12-28
driver: ""
summary: >-
  TSS, Inc. is a Georgetown, Texas data-center rack-integration, facilities, and IT
  procurement supplier that uplisted from OTCQB to the Nasdaq Capital Market in
  November 2024 and derives roughly 99% of revenue from one U.S. IT OEM customer.
  Our daily price copy spans 21.2 years back to its 2005 SPAC listing, but 90% of
  those bars come from a thinly traded OTC regime with extreme bid-ask bounce and
  201.69% annualized volatility. That structural break limits how much full-history
  daily tests say about post-uplist Nasdaq execution.
sources:
  - https://www.sec.gov/edgar/browse/?CIK=0001320760
  - https://www.sec.gov/Archives/edgar/data/1320760/000165495426002342/tssi_10k.htm
  - https://www.sec.gov/Archives/edgar/data/1320760/000114036126016374/ny20068614x1_def14a.htm
  - https://www.sec.gov/Archives/edgar/data/1320760/000165495426009565/tssi_8k.htm
  - https://www.sec.gov/Archives/edgar/data/1320760/000143774924034534/tssi20241112_8k.htm
  - https://www.sec.gov/Archives/edgar/data/1320760/000143774924019812/tssi20240610_8k.htm
  - https://www.tssiusa.com
---

## 1. What it is

TSS, Inc. (`TSSI`, CIK `1320760`) is a U.S. domestic data-center services and IT hardware integration company headquartered in Georgetown, Texas. It operates three segments: Systems Integration (AI and enterprise server rack assembly, liquid cooling, and testing), Procurement (hardware sourcing), and Facilities Management (modular data-center maintenance). The issuer began as Fortress America Acquisition Corp., a SPAC that listed in July 2005 and acquired Total Site Solutions in 2006–2007. It operated as Fortress International Group until June 2013, when stockholders renamed it TSS, Inc.

`TSSI` traded over-the-counter (OTCQB) for nearly two decades before uplisting to The Nasdaq Capital Market on November 14, 2024 (Form 8-K, 2024-11-12). Regular trading runs 09:30 to 16:00 Eastern time in U.S. dollars. On December 28, 2026, `TSSI` closed at \$5.51. Trailing 252-day median daily dollar volume is \$8.48M, and post-uplist median daily dollar volume is \$12.32M across 530 Nasdaq sessions. By contrast, its 4,814 pre-uplist OTC sessions averaged a median daily dollar volume of \$8,728.

Because `TSSI` is a small-cap U.S. equity, execution costs are meaningfully wider than mega-cap Nasdaq names, especially during earnings gaps. Our backtester applies the standard equity slippage and commission schedule from `open_familyoffice/costs/costs.py`. Under `open_familyoffice/tax.py`, `TSSI` is a U.S. domestic C-corporation common stock. It pays no regular cash dividend. For U.S. taxable accounts, gains qualify for long-term capital-gains rates after a 12-month holding period. For UK and Australian accounts, gains fall under standard capital-gains rules without offshore reporting-fund complications.

## 2. Who runs it

Leadership details come from the 2026 Proxy Statement (DEF 14A, 2026-04-23), officer Form 8-K filings, and SEC EDGAR Form 4 filings through `2026-12-28`.

- **Darryll E. Dewan (President, Chief Executive Officer, and Director).** Hired from outside in November 2022 to lead the turnaround and AI rack-integration pivot. From 2012 to November 2022, he served as Vice President of Global Sales and Field Marketing for Dell Technologies' Endpoint Data Security business. Earlier he held executive roles at Credant Technologies, VA Software Solutions, i2 Technologies, Amdahl Corp., and IBM. No restatements or enforcement actions appear in the cited filings. In 2026 Form 4 filings, Dewan sold 150,000 shares across three open-market sales at \$15.00 to \$17.00 in April and May 2026. He also surrendered shares for tax withholding in January and exercised 150,000 options at \$0.62 on December 22, 2026 (filed 2026-12-23).
- **Daniel M. ("Danny") Chism (Chief Financial Officer).** Appointed from outside effective June 7, 2024 (Form 8-K, 2024-06-10). A Texas CPA and CGMA, Chism previously served as CFO at Goodwill Industries of Central Texas, EZCORP, Inc., and Cash Solutions. No enforcement actions or restatements appear in the cited filings. In 2026 Form 4 filings, Chism exercised 41,667 options at \$1.72 on January 8, 2026, and sold 25,000 shares at \$15.00 on April 14, 2026. He also recorded routine tax-withholding dispositions in January, March, and October 2026.
- **Peter H. Woodward (Chairman of the Board).** Principal of MHW Capital Management, LLC, an activist and small-cap investment manager. He also chairs Precision Optics Corporation, serves as CEO of Innovative Power, LLC, and previously led Cartesian, Inc. and chaired Hampshire Group, Limited. In 2026 Form 4 filings, Woodward sold 300,000 shares at \$15.48 to \$16.07 on May 29 and June 2, 2026. He later bought 70,000 shares on the open market at \$4.11 to \$4.16 on December 15, 2026 (filed 2026-12-17).
- **Karl Todd Marrott (Chief Operating Officer).** Oversees Georgetown integration operations. In 2026 Form 4 filings, Marrott sold 39,649 shares at \$15.00 to \$15.11 in April 2026 alongside routine equity-grant tax withholdings.

**Hindsight.** Dewan's decade at Dell preceded `TSSI`'s AI rack-integration expansion, and insiders sold shares at \$15 to \$17 before the late-2026 drawdown to \$4–\$5.50. Those records describe past history and never prove a repeatable trading edge.

## 3. The data

`registry/tickers/TSSI.yaml` registers four datasets: daily OHLCV prices from `yahoo-finance/TSSI`, filing event dates from `sec-edgar/1320760`, XBRL financial facts from `sec-xbrl/1320760`, and Form 4 insider transactions from `sec-insiders/1320760`.

- **Coverage and gaps.** The Yahoo Finance series runs from `2005-09-29` to `2026-12-28` (`5,344` daily bars, `5,343` returns). Median spacing is `1.0` trading day with zero gaps longer than seven calendar days (longest gap: `5` days from `2006-12-29` to `2007-01-03`).
- **OTC regime break and slippage.** **Survivorship:** `TSSI` is a rare OTCQB graduate that survived a 99.54% drawdown and uplisted to Nasdaq. Nearly 90% of our price bars (`4,814` of `5,344`) occurred on OTC venues with a median daily dollar volume of \$8,728. Daily close-to-close backtests across those OTC years understate real bid-ask spreads and execution impact.
- **What our copy cannot show.** Our store lacks historical quoted bid-ask spreads, intraday order-book depth, quarterly OEM rack-integration backlog counts, and exact Dell purchase-order schedules. Adding historical NBBO spreads and quarterly segment-margin disclosures would improve execution and fundamental modeling.

## 4. How it behaves

The numbers block from `scripts/ticker_profile.py TSSI` exposes an extreme variance-drag profile shaped by two decades of micro-cap OTC trading followed by a parabolic AI-infrastructure cycle.

- **Return, volatility, and variance drag.** Over `21.2` years (`2005-09-29` to `2026-12-28`), `TSSI` produced a geometric annual return of `0.41%` alongside `201.69%` annualized volatility and an arithmetic Sharpe ratio over `DTB3` of `0.62 ± 0.22`. The gap between a positive arithmetic Sharpe and a near-zero compound return comes directly from variance drag ($\frac{1}{2}\sigma^2$) at 200% volatility.
- **Drawdowns and price arc.** `TSSI` opened our history at \$5.05 (`2005-09-29`), suffered a `99.54%` collapse from `2007-09-05` to a \$0.03 low on `2016-03-08`, and took `3,120` trading days to recover. Driven by AI server rack integration, it then surged to an all-time closing high of \$31.10 on `2025-06-26` before falling `82.3%` to \$5.51 by `2026-12-28`.
- **Tails and autocorrelation.** Daily returns show extreme positive skewness (`15.95`) and kurtosis (`475.77`). Both Hill tail exponents sit below `2.0` (`1.78 ± 0.11` lower, `1.66 ± 0.10` upper), indicating infinite-variance tail behavior. Lag-1 raw autocorrelation is `-0.179` (against a Bartlett IID SE of `0.014`), a textbook signature of OTC bid-ask bounce and short-term reversal. Absolute autocorrelation stays elevated (`0.192` at lag 1, `0.072` at lag 5, `0.046` at lag 21), showing volatility clustering.
- **Calendar and macro regimes.** Mean daily returns are lowest on Mondays (`-0.208% ± 0.284%`) and highest on Thursdays (`+0.886% ± 0.453%`). Across `VIXCLS` and `T10Y2Y` regimes, Condition 1 (low VIX, positive slope, `42.1%` of days) averages `+0.940% ± 0.380%/d` with `18.028%` daily standard deviation. Condition 4 (high VIX, inverted curve, `8.0%` of days) averages `-0.477% ± 0.335%/d`.
- **Benchmarks and graph.** Daily correlations with major benchmarks sit near zero: `0.060` with `SPY` ($\beta = 0.63 \pm 0.10$) and `0.009` with `AGG` ($\beta = 0.33 \pm 0.42$). Correlations with `GLD` (`0.015`, $\beta = 0.16 \pm 0.13$) and `BTC-USD` (`0.015`, $\beta = 0.06 \pm 0.05$) are equally small. The dependency graph has no usable edge for `TSSI` in the latest build.

## 5. What drives it

Five structural forces govern `TSSI`'s fundamentals and price behavior, backed by our literature reviews.

- **Extreme single-customer concentration.** TSS's SEC filings (Form 10-K, 2026-03-18) disclose that roughly 99% of revenue and nearly all accounts receivable come from one U.S. IT OEM customer, widely identified as Dell Technologies (`DELL`). [Patatoukas (2012)](../literature/customer-base-concentration.md) shows that tight customer concentration lowers SG&A overhead and lifts asset turnover during expansions. [Dhaliwal, Judd, Serfling, and Shaikh (2016)](../literature/customer-concentration-cost-of-equity.md) show the mirror risk. Corporate customer concentration raises a supplier's cost of equity and debt because any buyer shift creates an immediate revenue cliff.
- **Dedicated capacity and supply-chain contagion.** TSS signed a seven-year lease for 380,000 square feet of additional Georgetown warehouse space in October 2026. It also invested heavily in liquid-cooled AI rack integration lines. [Hertzel, Li, Officer, and Rodgers (2008)](../literature/supply-chain-distress-linkages.md) demonstrate that suppliers with relationship-specific assets suffer severe negative abnormal returns when major customers experience distress or order slowdowns.
- **Customer-to-supplier return predictability.** [Cohen and Frazzini (2008)](../literature/economic-links-predictable-returns.md) show that lagged returns of major customers predict linked supplier returns when investors process economic links slowly. This link directly connects `DELL`, `NVDA`, and `SMH` trends to `TSSI`.
- **OTC microstructure and uplisting.** [Brüggemann, Kaul, Leuz, and Werner (2018)](../literature/otc-regulatory-regimes-market-quality.md) document across more than 10,000 U.S. OTC stocks that OTC tiers suffer thin liquidity, wide spreads, and high crash risk, and that very few firms graduate to Nasdaq. Their evidence explains both `TSSI`'s `-0.179` lag-1 autocorrelation and its 1,412x liquidity jump after uplisting.
- **AI data-center capex and procurement mix.** Systems Integration carries far higher gross margins (`35.4%` in Q3 2026) than pass-through Procurement, so quarterly mix shifts swing EBITDA sharply even when headline revenue fluctuates.

## 6. What the project knows

Ten strategies in `registry/strategies/tssi-*.yaml` test `TSSI` across customer lead-lag, supplier-customer switching, volatility-managed trend, weekly reversal, and AI infrastructure rotation. Three multi-asset rotation rules pass both DSR and StepM (`candidate`), while all seven standalone `TSSI` and defensive-barbell rules fail (`rejected`). No earlier research draw targeted `TSSI`.

| Strategy | Horizon | Window | Net CAGR | Vol | Sharpe | Max DD | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| `tssi-ai-rack-infra-stack` | Monthly | 1999–2026 | +16.26% | 19.88% | +0.761 | -43.98% | candidate |
| `tssi-power-grid-infra-rotation` | Monthly | 1998–2026 | +12.46% | 18.71% | +0.622 | -59.33% | candidate |
| `tssi-dell-supplier-switch` | Monthly | 2006–2026 | +8.40% | 18.46% | +0.470 | -48.37% | candidate |
| `tssi-dell-customer-leadlag` | Monthly | 2016–2026 | +8.86% | 17.11% | +0.460 | -22.56% | rejected |
| `tssi-gld-microcap-gold-barbell` | Monthly | 2005–2026 | +3.61% | 14.21% | +0.206 | -50.22% | rejected |
| `tssi-vol-managed-trend` | Monthly | 2006–2026 | +3.09% | 15.12% | +0.184 | -44.08% | rejected |
| `tssi-vix-curve-regime-gate` | Weekly | 2006–2026 | +2.72% | 16.94% | +0.160 | -34.87% | rejected |
| `tssi-nvda-capex-gate` | Monthly | 2006–2026 | +2.04% | 18.34% | +0.118 | -44.96% | rejected |
| `tssi-tlt-treasury-barbell` | Monthly | 2003–2026 | +1.36% | 12.57% | +0.030 | -41.15% | rejected |
| `tssi-weekly-reversal-bounce` | Weekly | 2006–2026 | -1.63% | 8.30% | -0.395 | -38.47% | rejected |

## 7. This quarter

### The quarter's news

Material Q4 2026 events from `2026-10-01` through `2026-12-28` come from SEC EDGAR filings and TSS press releases, paired with session returns from `scripts/ticker_news.py TSSI`:

| Session | Event and source | Release timing | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-06 | 7-year lease for 380,000 sq ft Georgetown warehouse (TSS press release, 2026-10-06) | Pre-market / intraday | +3.38% | +2.83% |
| 2026-11-06 | Q3 2026 earnings: \$50.1M rev (+20% YoY), Systems Integration \$16.1M (+75%), raised FY26 Adj EBITDA guide to \$21M–\$23M (Form 8-K, 2026-11-05) | After close 2026-11-05 (21:18 UTC) | +12.61% | +12.29% |
| 2026-11-17 | Investor conference participation release (TSS press release, 2026-11-17) | Pre-market | -1.05% | -0.04% |
| 2026-12-18 | Chairman Peter Woodward Form 4: open-market purchase of 70,000 shares at \$4.11–\$4.16 (SEC Form 4, 2026-12-17) | After close 2026-12-17 (21:19 UTC) | +16.70% | +15.23% |
| 2026-12-24 | CEO Darryll Dewan Form 4: exercise of 150,000 options at \$0.62 (SEC Form 4, 2026-12-23) | After close 2026-12-23 (22:09 UTC) | +2.59% | +1.80% |

**GDELT sentiment.** `scripts/ticker_news.py TSSI` reports that `gdelt` has no mention of `TSSI` across the quarter (`0` matched articles). Thin media coverage is normal for a recently uplisted small-cap hardware integrator, so GDELT tone provides no usable signal here.

### Ahead

- **Q4 and FY2026 earnings release (expected March 2027).** TSS historically files full-year Form 10-K and Q4 Form 8-K results in mid-to-late March (March 11–18 in 2026). Markets will test whether TSS met its raised \$21M–\$23M FY2026 Adjusted EBITDA guidance and whether Systems Integration margins hold above 35%.
- **Georgetown facility ramp and lease obligations.** The 380,000 sq ft seven-year lease adds fixed occupancy overhead in 2027, raising operating leverage if anchor OEM rack orders slow.
- **Customer concentration disclosure.** The FY2026 Form 10-K will show whether TSS diversified beyond its ~99% single-OEM dependency or deepened its Dell reliance.

## 8. Ideas

- **Anchor-customer momentum lead-lag:** Test holding `TSSI` only when `DELL` posts positive trailing 63-day return (`tssi-dell-customer-leadlag`). Source: [Cohen and Frazzini (2008)](../literature/economic-links-predictable-returns.md) and [Patatoukas (2012)](../literature/customer-base-concentration.md). Refutation test: fails DSR or trails buy-and-hold `TSSI` out of sample. `data_through: 2026-12-28`.
- **Volatility-managed trend to eliminate variance drag:** Test holding `TSSI` above its 200-day trend scaled to a 20% volatility target (`tssi-vol-managed-trend`). Source: Moreira and Muir (2017) and Section 4 variance-drag profile. Refutation test: fails DSR or fails to reduce `TSSI`'s 99.54% drawdown and 201.69% volatility. `data_through: 2026-12-28`.
- **Trend-filtered weekly reversal:** Test buying weekly dips (`return(price, 5) < 0`) inside a positive 200-day trend (`tssi-weekly-reversal-bounce`). Source: [Brüggemann et al. (2018)](../literature/otc-regulatory-regimes-market-quality.md) and Section 4's `-0.179` lag-1 autocorrelation. Refutation test: fails DSR or turns negative after realistic transaction costs. `data_through: 2026-12-28`.
- **Supplier-versus-OEM dual-momentum switch:** Test rotating monthly between `TSSI` and `DELL` (`tssi-dell-supplier-switch`) or across a five-name AI rack stack (`tssi-ai-rack-infra-stack`). Source: [Dhaliwal et al. (2016)](../literature/customer-concentration-cost-of-equity.md) and Antonacci (2014). Refutation test: fails DSR or underperforms `1/N` buy-and-hold. `data_through: 2026-12-28`.
- **Safe-haven barbells and macro regime gates:** Test pairing `TSSI` with `GLD` (`tssi-gld-microcap-gold-barbell`) or `TLT` (`tssi-tlt-treasury-barbell`), or gating on `VIXCLS < 20` and `T10Y2Y > 0` (`tssi-vix-curve-regime-gate`). Source: [Hertzel et al. (2008)](../literature/supply-chain-distress-linkages.md) and Section 4 macro conditions. Refutation test: fails DSR or fails to cut tail drawdown out of sample. `data_through: 2026-12-28`.
