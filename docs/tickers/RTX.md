---
ticker: RTX
written: 2026-12-28T05:10:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  RTX Corporation is a U.S. aerospace and defense prime pairing Collins Aerospace and Pratt
  & Whitney commercial aviation businesses with Raytheon defense systems. Its 64.7-year
  Yahoo Finance history includes 58 years of legacy United Technologies conglomerate data
  prior to the April 2020 Raytheon merger and Carrier and Otis spin-offs. In 2026, RTX
  decoupled sharply from SPY while maintaining strong co-movement with defense peers.
sources:
  - https://www.rtx.com/who-we-are/our-leadership
  - https://www.rtx.com/news/news-center
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://doi.org/10.1257/jep.8.4.65
  - https://doi.org/10.1111/j.1540-6261.2010.01585.x
  - https://doi.org/10.1093/rfs/hhaa087
---

## 1. What it is

`RTX` is the NYSE-listed common stock of RTX Corporation (formerly Raytheon Technologies Corporation). United Technologies Corporation (`UTX`) and Raytheon Company (`RTN`) merged on 2020-04-03 to create the company. That transaction coincided with the spin-offs of Carrier Global and Otis Worldwide.

RTX operates three core business segments. Collins Aerospace builds avionics, aerostructures, and interiors. Pratt & Whitney builds commercial and military jet engines, and Raytheon builds missiles, radars, and air-defense systems. This structure blends commercial aviation aftermarket cash flows with multi-year government defense procurement.

`RTX` trades on the New York Stock Exchange in U.S. dollars during standard U.S. equity hours (09:30 to 16:00 Eastern Time). Liquidity is deep. Over the 252 trading days ending 2026-12-24, median daily dollar volume reached $927.67M. The registered SEC Market Structure spread in `registry/tickers/RTX.yaml` is 1.96 bps.

Under `open_familyoffice/tax.py`, `RTX` is a U.S. domestic common stock. Capital gains and dividends follow standard equity tax rules across the U.S., U.K., EU, Australia, Singapore, and Canada profiles. Because `RTX` is an operating company rather than a fund, no offshore reporting-fund issue applies.

## 2. Who runs it

- **Chairman, President, and Chief Executive Officer: Christopher T. Calio.** Calio became CEO in May 2024, succeeding Greg Hayes, and added the Chair role in April 2025 (RTX leadership biography, checked 2026-12-28). RTX promoted him internally after he joined United Technologies in 2005 as assistant counsel. He served as General Counsel of UTC Aerospace Systems and Chief of Staff to the UTC CEO. He later led Pratt & Whitney Commercial Engines (2017–2019), Pratt & Whitney (2020–2022), and RTX operations as President and COO (2022–2024). During his tenure in Commercial Engines, Pratt & Whitney launched the Airbus A320neo GTF engine family, which suffered the 2023 powdered-metal recall. Our sources record no personal enforcement action or restatement.
- **Executive Vice President and Chief Financial Officer: Neil G. Mitchill Jr.** RTX appointed Mitchill as CFO in April 2021 (RTX leadership biography, checked 2026-12-28). The company promoted him internally after roles in FP&A and Investor Relations (2020–2021) and as Acting UTC CFO (2019–2020). Earlier he served as Pratt & Whitney CFO (2016–2019) and UTC Controller (2015–2016). Before joining UTC in 2014, he spent 17 years at PricewaterhouseCoopers LLP, rising to Partner serving industrial and aerospace clients including UTC. He also serves on the board of 3M. Our sources record no restatement or enforcement action.
- **Insider transactions (`sec-insiders`, CIK `101829`).** Our local `sec-insiders` series aggregates Form 4 counts and dollar values by filing date without individual officer names. Up to 2026-12-24, insider activity leaned heavily toward sales. In 2024, insiders bought 0 shares and sold 354,879 shares ($38.72M across 17 filing days). In 2025, insiders bought 200 shares ($0.02M) and sold 297,732 shares ($40.33M across 19 days). In 2026 through 2026-12-24, insiders bought 0 shares and sold 201,499 shares ($41.38M across 10 days).

**Hindsight.** Executive biographies written in 2026 know how the 2020 merger and 2023 GTF recall unfolded. Management tenure is descriptive context, never a standalone trading edge.

## 3. The data

`registry/tickers/RTX.yaml` links `RTX` to ten series across seven datasets: `yahoo-finance`, `sec-edgar`, `sec-xbrl`, `index-history`, `sec-insiders`, `alpha-vantage-earnings`, and `sec-13f` filers and sizes. The 13F series track both legacy United Technologies CUSIP `913017109` and post-merger RTX CUSIP `75513E101`.

**Structural break:** The `yahoo-finance` price series runs continuously from 1962-04-02 to 2026-12-24 (16,292 daily bars). The first 58 years reflect United Aircraft and United Technologies Corporation, an industrial conglomerate that included Carrier HVAC and Otis elevators. Only the post-2020-04-03 segment reflects the merged aerospace-defense company. Backtests spanning pre-2020 bars test a materially different business mix.

**Data quality and gaps:** `scripts/ticker_profile.py` reports 0 gaps longer than 7 calendar days. The longest gap of 7 days covers the 2001-09-10 to 2001-09-17 market closure. Store quality checks flag 11 historical revisions and multiple >4σ moves across 1963–2020, mostly around real market crashes.

**GDELT alias gap:** `registry/datasets/gdelt.yaml` does not map the name `raytheon` to `RTX`. As noted in [RTN.md](RTN.md) and `#3855`, `raytheon` still routes to the delisted `RTN` series, leaving `RTX` news counts artificially thin.

**What our copy cannot show:** Our store lacks segment book-to-bill ratios, fixed-price versus cost-plus contract shares, GTF shop-visit turnaround times, and commercial flight-hour utilization. Future datasets carrying DoD obligation awards or flight-hour telemetry would directly test those fundamental channels.

## 4. How it behaves

From 1962-04-02 through 2026-12-24 (16,292 bars), `scripts/ticker_profile.py` records an annualized return of 12.74%, volatility of 27.71%, and a Sharpe over `DTB3` of 0.41 ± 0.12. On 2026-12-24, `RTX` closed at $211.38, sitting 5.90% below its 2026-08-18 adjusted all-time high of $224.64 (raw close $225.49). Total return reached +16.95% in 2026 year-to-date and +14.29% in Q4 2026.

The largest historical drawdown reached 76.17% from 1967-06-27 to 1970-07-07, recovering in 2,185 calendar days (by 1976-06-30) during the Vietnam-era aerospace contraction. Subsequent major drawdowns reflect aviation and macro shocks. `RTX` fell 52.67% in the 2007-10-01 to 2009-03-09 financial crisis and 52.10% from 2001-05-18 to 2001-09-20 after 9/11 (including its worst day, -26.13% on 2001-09-17). It also dropped 51.98% from 2020-02-07 to 2020-03-23 during COVID-19 and 32.84% from 2023-04-18 to 2023-10-05 during the GTF powdered-metal recall.

Daily returns are nearly symmetric with skew of -0.06 and kurtosis of 11.50 (normal = 3). Hill tail exponents sit evenly at 2.93 ± 0.10 (lower) and 2.97 ± 0.10 (upper). Lag-1 raw autocorrelation is +0.029 against a Bartlett IID standard error of 0.008, while lags 5 and 21 are both -0.017. Absolute-return autocorrelation is strong (0.191 at lag 1, 0.160 at lag 5, 0.106 at lag 21), indicating persistent volatility clustering.

Calendar means show a weak Monday (+0.007% ± 0.034%) versus stronger Tuesday through Friday sessions (+0.070% to +0.084%). By month, November (+0.156% ± 0.051%) and April (+0.147% ± 0.048%) led, while September (-0.035% ± 0.051%) and June (-0.008% ± 0.044%) lagged. Across `VIXCLS` and `T10Y2Y` regimes, Condition 1 (low VIX, steep curve, 32.1% of days) averaged +0.111% ± 0.026% per day (std 1.376%). Condition 3 (high VIX, flat or inverted curve, 12.9% of days) averaged -0.005% ± 0.060% per day (std 2.048%).

Over the full overlap, `RTX` correlates at 0.618 with `SPY` (Newey-West beta 0.90 ± 0.02, n = 8,534) and -0.039 with `AGG` (beta -0.19 ± 0.15). Correlations with `GLD` (0.031) and `BTC-USD` (0.106) are near zero. Post-merger correlations shifted sharply. From 2020-04-06 to 2026-12-24, `SPY` correlation fell to 0.450, while peer correlations stayed high (`GD` 0.642, `LMT` 0.538, `BA` 0.521, `GE` 0.508). In 2026 year-to-date (n = 246), `SPY` correlation dropped to 0.192, while `LMT` rose to 0.697, `GD` stood at 0.591, `GE` at 0.548, and `BA` fell to 0.374. The latest dependency-graph build records no usable edge for `RTX`.

## 5. What drives it

`RTX` sits at the intersection of two distinct economic cycles: sovereign defense budgets and commercial aviation aftermarket demand.

- **Defense procurement contracts and renegotiation.** [Economic Incentives and the Defense Procurement Process](../literature/defense-procurement-incentives.md) (Rogerson, 1994) explains how fixed-price development contracts shift overrun risk onto contractor equity. Meanwhile, sole-source production and aftermarket spares generate durable rents. [Political Influence and the Renegotiation of Government Contracts](../literature/government-contract-renegotiation.md) (Brogaard, Denes, and Duchin, 2021) studies federal procurement. Connected contractors bid lower upfront and renegotiate terms roughly three times more often.
- **Fiscal cycles and geopolitical shocks.** [Government Spending, Political Cycles, and the Cross Section of Stock Returns](../literature/government-spending-political-cycles.md) (Belo, Gala, and Li, 2013) links government-exposed firms to cash-flow shifts across political cycles. [Identifying Government Spending Shocks](../literature/identifying-government-spending-shocks.md) (Ramey, 2011) shows defense news leads outlays. [Measuring Geopolitical Risk](../literature/measuring-geopolitical-risk.md) (Caldara and Iacoviello, 2022) links geopolitical spikes to defense demand and commercial travel disruption simultaneously, creating an internal hedge inside `RTX`.
- **Supply-chain linkages and corporate focus.** [Market Segmentation and Cross-Predictability of Returns](../literature/upstream-downstream-cross-predictability.md) (Menzly and Ozbas, 2010) and [Economic Links and Predictable Returns](../literature/economic-links-predictable-returns.md) show return spillovers across customer-supplier networks. However, high institutional coverage attenuates those lags in mega-caps like `RTX`. [Corporate Focus and Spinoffs](../literature/corporate-focus-spinoffs.md) frames the 2020 separation of Carrier and Otis as a conglomerate-discount removal.
- **Product-recall and manufacturing risk.** [The Impact of Product Recalls on the Wealth of Sellers](../literature/product-recall-wealth-impact.md) shows that severe manufacturing defects inflict equity losses well beyond direct service costs. That mechanism matches `RTX`'s 32.84% drawdown during the 2023 Pratt & Whitney GTF powdered-metal crisis.

## 6. What the project knows

Two registered defense-rotation strategies directly trade `RTX`:

- `lmt-rtx-missiles-vs-engines-duel`: Monthly dual-momentum duel between `LMT` and `RTX` scaled to 20% target volatility. Recorded verdict in `backtests/lmt-rtx-missiles-vs-engines-duel.json`: `candidate` (Sharpe +0.038).
- `lmt-defense-stack-rotation`: Monthly top-2 dual-momentum rotation across `LMT`, `GD`, `RTX`, and `BA` scaled to 20% target volatility. Recorded verdict in `backtests/lmt-defense-stack-rotation.json`: `candidate` (Sharpe +0.036).

`RTX` is also a constituent of S&P 100 cross-sectional universes such as `financial-comps-sp100` and `accruals-sp100`. Peer reports already in the repo cover [LMT.md](LMT.md), [GD.md](GD.md), and the legacy [RTN.md](RTN.md). No prior research draw targeted `RTX` directly.

## 7. This quarter

### The quarter's news

Material events from 2026-10-01 through 2026-12-24, with session returns and excess returns over `SPY` from `scripts/ticker_news.py`:

- **2026-10-20 (before the open, session 2026-10-20):** RTX reported Q3 2026 results (`sec-edgar` 8-K, 2026-10-20, and RTX press release, 2026-10-20). Sales rose 11% reported (12% organic) to $25.0B, and free cash flow reached $2.1B. Adjusted EPS rose 33% to $2.26, including $0.25 from IEEPA cost recovery. Backlog hit a record $340B ($176B commercial, $164B defense). Management raised full-year 2026 guidance to $97.0B–$97.5B in sales, $7.65–$7.75 adjusted EPS, and $9.0B–$9.2B free cash flow. Session return: +0.64% (+0.30% vs. `SPY`).
- **2026-10-29 (during the session, session 2026-10-29):** RTX declared a quarterly cash dividend of $0.73 per share (RTX press release, 2026-10-29). The dividend paid on 2026-12-10 to holders of record on 2026-11-20. Session return: +1.82% (+2.20% vs. `SPY`).
- **2026-11-10 (during the session, session 2026-11-10):** Management presented at the Baird 2026 Global Industrial Conference (RTX news center, 2026-11-10). Executives detailed supply-chain execution on the $340B backlog. Session return: +2.02% (+2.39% vs. `SPY`).
- **2026-12-17 (during the session, session 2026-12-17):** Raytheon won a $1.9B contract for truck-mounted Patriot interceptor configurations for Germany (RTX news center, 2026-12-17). Session return: -0.01% (-3.31% vs. `SPY`).
- **2026-12-18 (during the session, session 2026-12-18):** Raytheon awarded GM Defense a contract for Tomahawk missile components (RTX news center, 2026-12-18). Session return: +2.60% (+1.13% vs. `SPY`).

**GDELT news coverage:** `scripts/ticker_news.py` covers `gdelt` through 2026-12-10. In 2026Q4, `RTX` logged only 20 mentions across 16 days (share 0.1 per 10,000 `_all` articles), down from 37 in 2026Q3 and 56 in 2026Q2. The busiest days were 2026-10-20 (3 mentions, matching Q3 earnings), 2026-10-16 (2), and 2026-10-21 (2). Emotion rates per 1,000 words were anger 2.82, anticipation 0.34, disgust 0.26, fear 1.71, joy 0.17, sadness 4.01, and surprise 0.43. Coverage is thin because `gdelt` routes `raytheon` mentions to `RTN` (`#3855`), so these sentiment numbers are noisy.

### Ahead

- **Q4 and full-year 2026 earnings:** Expected in late January 2027, following RTX's late-January historical cadence (`sec-edgar` 8-K dates 2025-01-28 and 2026-01-27). Focus will fall on 2027 free-cash-flow guidance and Pratt & Whitney GTF powdered-metal inspection completion rates.
- **U.S. FY2027 defense appropriations:** Congressional budget execution and foreign military sales deliveries for Patriot, Tomahawk, and AMRAAM will govern Raytheon book-to-bill through Q1 2027.
- **Next quarterly dividend:** Historically declared in late January or early February for a March payment.

## 8. Ideas

- **Volatility-managed long trend on `RTX`:** Volatility clustering is strong (abs lag-1 0.191) and deep aviation shocks (-52% in 2001 and 2020) punish unhedged exposure. Test a 200-day trend gate scaled to a 15% annualized volatility target against buy-and-hold `RTX`. Source: `scripts/ticker_profile.py` and [Volatility-managed portfolios](../literature/volatility-managed-portfolios.md). Refuted if net Sharpe fails to beat buy-and-hold `RTX` or fails DSR after `data_through: 2026-12-24`.
- **Calm-VIX and yield-curve regime filter:** `RTX` averaged +0.111%/day in Condition 1 (low VIX, steep curve) versus -0.005%/day in Condition 3 (high VIX, flat curve). Test holding `RTX` only when `VIXCLS` is below 25 or `T10Y2Y` is positive with a trend filter. Source: `scripts/ticker_profile.py`. Refuted if regime gating lowers net Sharpe or fails to cut max drawdown after `data_through: 2026-12-24`.
- **Aerospace-defense peer rotation (`RTX`, `LMT`, `GD`, `GE`, `BA`):** Post-merger `RTX` correlates tightly with `GD`, `LMT`, and `GE` while decoupling from `SPY` (0.192 in 2026). Test cross-sectional momentum rotation across these five names against equal-weight `1/N`. Source: [Market Segmentation and Cross-Predictability of Returns](../literature/upstream-downstream-cross-predictability.md) and section 4 peer correlations. Refuted if net Sharpe trails `1/N` or fails DSR after `data_through: 2026-12-24`.
- **Crisis barbell (`RTX` paired with `GLD` or `TLT`):** `RTX` has near-zero daily correlation with `GLD` (0.031) and `AGG` (-0.039) while geopolitical shocks lift gold and defense budgets. Test a dual-momentum rotation between `RTX` and `GLD` (or `TLT`) against static `1/N`. Source: [Measuring Geopolitical Risk](../literature/measuring-geopolitical-risk.md) and `scripts/ticker_profile.py`. Refuted if rotation fails to beat `1/N` net of costs after `data_through: 2026-12-24`.
- **Hybrid defense-aerospace versus broad market duel (`RTX` vs `SPY` or `QQQ`):** Test whether relative-strength switching between `RTX` and `SPY` or `QQQ` captures defense-cycle decoupling when `RTX` correlation with `SPY` collapses. Source: [Government Spending, Political Cycles, and the Cross Section of Stock Returns](../literature/government-spending-political-cycles.md). Refuted if switching fails to beat `1/N` or fails DSR after `data_through: 2026-12-24`.
