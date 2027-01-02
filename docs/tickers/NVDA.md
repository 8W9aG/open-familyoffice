---
ticker: NVDA
written: 2026-12-28T11:20:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  Nvidia Corporation (NVDA) is a fabless semiconductor and AI computing platform
  leader listed on NASDAQ with a 27.9-year daily tape. Its history shows 34.32%
  annual return, 59.43% annual volatility, an 89.72% maximum drawdown in 2002,
  and rare positive daily skewness (+0.66) with a heavier upper than lower tail.
  Existing strategies that pair NVDA with cloud, foundry, power, or mega-cap
  peers show mixed results, while Q4 2026 exposed acute key-person and export-control
  volatility.
sources:
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001045810
  - https://nvidianews.nvidia.com/news/nvidia-announces-financial-results-for-third-quarter-fiscal-2027
  - https://investor.nvidia.com/financial-info/sec-filings/default.aspx
  - https://www.congress.gov/
---

# NVDA

## 1. What it is

Nvidia Corporation (`NVDA`, CIK `1045810`) is a U.S. fabless semiconductor and accelerated computing company headquartered in Santa Clara, California. It designs GPUs, high-speed interconnects, networking switches, and the CUDA software platform for AI, gaming, visualization, and automotive workloads. In Q3 FY2027 (ended October 25, 2026), revenue reached $115.8 billion (up 103% year over year). Data Center revenue hit $107.6 billion, with GAAP gross margin at 74.8%.

`NVDA` trades on `NASDAQ` in `USD` during regular U.S. market hours (09:30 to 16:00 Eastern Time). Liquidity is among the deepest in global equities. Over the 252 trading days through 2026-12-24, median daily volume was 149,743,350 shares ($29.57 billion). `registry/tickers/NVDA.yaml` records a 6.92 bps half-spread from SEC market-structure data (checked 2026-12-08).

Under `open_familyoffice/tax.py`, `NVDA` is a U.S. domestic corporation. U.S. taxable investors owe short-term or long-term capital gains tax on sales and qualified-dividend rates on cash dividends. UK investors owe UK capital gains tax on disposals and 15% U.S. treaty withholding on dividends (30% without a W-8BEN). No offshore reporting-fund rule applies because `NVDA` is an operating company.

## 2. Who runs it

Leadership details come from Nvidia's 2026 DEF 14A proxy statement (filed May 12, 2026) and Form 8-K Item 5.02 filings in November 2026.

- **Jen-Hsun (Jensen) Huang — President, Chief Executive Officer, and Director.** Co-founded Nvidia in April 1993 and leads the company since inception. Earlier, he held engineering and management roles at LSI Logic and microprocessor design roles at Advanced Micro Devices. On November 12, 2026, Form 8-K Item 5.02 reported his resignation effective November 11, 2026. The exit followed disclosures of a personal relationship with a former executive at Singapore data-center firm Megaspeed. On November 23, 2026, a second Form 8-K Item 5.02 reported that the board unanimously reinstated him effective November 22, 2026. His FY2026 reported proxy compensation was $36.3 million.
- **Colette M. Kress — Executive Vice President and Chief Financial Officer.** Hired from outside in September 2013 after serving as SVP and CFO of Cisco's Business Technology and Operations Finance group (2010 to 2013). Earlier, she spent 13 years in finance at Microsoft (including CFO of Server and Tools from 2006) after starting at Texas Instruments. She served as interim CEO during Huang's 11-day departure in November 2026 and returned solely to EVP and CFO upon his reinstatement. Her FY2026 reported proxy compensation was $14.3 million.
- **Harvey C. Jones — Chair of the Board.** An Nvidia director since 1993 and Managing Partner of Square Wave Ventures. Earlier, he served as CEO and Executive Chairman of Synopsys. The board appointed him Nvidia's first-ever Chair of the Board in the November 12, 2026 Form 8-K.

**Insider transactions (`sec-insiders`, CIK `1045810`):** Our local copy records daily Form 4 aggregates rather than per-officer names. Across 38 filing days in 2026 through 2026-12-24, insiders submitted 78 Form 4 filings showing 0 open-market purchases ($0). Over the same span, insiders sold 7,788,608 shares for $1,657.36 million, mostly via Rule 10b5-1 plans and director dispositions.

**Hindsight.** Reviewing a founder-led record after a 27.9-year compounding run knows how prior product bets turned out. Executive history describes governance risk and key-person exposure rather than an investable edge.

## 3. The data

`registry/tickers/NVDA.yaml` registers eight sources: `yahoo-finance` (`NVDA`, daily OHLCV and split/dividend-adjusted closes), `sec-edgar` (`1045810`), `sec-xbrl` (`1045810`), `index-history` (`NVDA`), `sec-insiders` (`1045810`), `alpha-vantage-earnings` (`NVDA`), `sec-13f-filers` (`67066G104`), and `sec-13f-filer-sizes` (`67066G104`).

- **Price tape:** 7,025 daily bars from 1999-01-22 to 2026-12-24 (7,024 returns), with median spacing of 1.0 trading day. There are 0 gaps longer than 7 calendar days (longest 7 days during September 2001). Adjusted closes account for all stock splits (including the 10-for-1 split in June 2024) and cash dividends.
- **Known faults:** `NVDA` is an extreme survivor of the 1999-2002 dot-com bust and multiple crypto and PC cycles. `yahoo-finance` daily bars omit intraday gap risk, borrow fees, and options implied volatility. `sec-insiders` stores daily aggregate counts rather than individual officer identities. `gdelt` news coverage in our store starts in 2023Q1 and runs through 2026-12-13.
- **What our copy cannot show:** Hyperscaler GPU order backlogs, TSMC CoWoS packaging allocation, channel inventory, export-license queues, and options skew. Better sources to consider (`wanted:`) include point-in-time consensus revenue estimates, options implied volatility surface, and BIS export-control docket feeds.

## 4. How it behaves

From 1999-01-22 through 2026-12-24, `NVDA` compounded at 34.32% per year with 59.43% annual volatility, producing a Sharpe ratio over `DTB3` of 0.76 +/- 0.19. That growth came with brutal drawdowns. The largest peak-to-trough loss was 89.72% from 2002-01-03 to 2002-10-09, taking 1,496 trading days to recover. More recently, `NVDA` peaked at $239.24 ($238.86 adjusted) on 2026-10-06 and closed at $141.83 on 2026-12-24. That close left `NVDA` down 40.62% from its peak, down 37.80% in Q4 2026, and down 23.65% for 2026 year to date.

Daily returns show an unusual shape for a mega-cap stock: positive skewness of +0.66 and heavy kurtosis of 14.78 (normal = 3). The upper tail is heavier than the lower tail (Hill tail alpha 2.45 +/- 0.13 upper versus 2.82 +/- 0.15 lower). Raw autocorrelation is near zero at lags 1 (-0.010), 5 (-0.022), and 21 (+0.016) against a 0.012 Bartlett SE. Absolute-return autocorrelation is strong at lags 1 (0.220), 5 (0.217), and 21 (0.181), showing persistent volatility clustering.

Calendar means are positive across weekdays, highest on Wednesday (+0.232%) and lowest on Friday (+0.107%). Monthly means peak around earnings windows in May (+0.475%), November (+0.414%), February (+0.389%), and August (+0.377%). Mild weakness appears in June (-0.072%), July (-0.059%), and September (-0.084%). Across `VIXCLS` and `T10Y2Y` market conditions, mean daily returns peak in Condition 1 (+0.277%, 3.400% daily std, 40.8% of days). They turn slightly negative in Condition 4 (-0.028%, 5.040% daily std, 12.8% of days).

Against benchmarks, `NVDA` correlates at 0.535 with `SPY` (Newey-West beta 1.65 +/- 0.05) and 0.210 with `BTC-USD` (beta 0.18 +/- 0.02). Correlation is near zero with `GLD` (0.062, beta 0.17 +/- 0.05) and `AGG` (-0.011, beta -0.10 +/- 0.22). The latest dependency-graph build records no usable causal edge for `NVDA`.

## 5. What drives it

- **Two-sided platform lock-in.** Nvidia distributes CUDA developer libraries at zero direct charge while capturing 74.8% GAAP gross margins on data-center hardware. [Platform Competition in Two-Sided Markets](../literature/platform-competition-two-sided-markets.md) explains why platforms subsidize single-homing developers and extract surplus from hardware buyers.
- **General purpose technology co-invention cycles.** AI compute acts as an upstream general purpose technology whose demand depends on downstream software and cloud capex. [General Purpose Technologies 'Engines of Growth'?](../literature/general-purpose-technologies.md) formalizes these vertical complementarities and coordination lags. It complements [Technological Revolutions and Stock Prices](../literature/technological-revolutions-stock-prices.md) and [Superstar Firms and the Labor Share](../literature/superstar-firms-labor-share.md).
- **R&D intensity and supply-chain bullwhip.** Expensed R&D creates valuation opacity and higher return volatility ([R&D Valuation and Stock Returns](../literature/rd-valuation-stock-returns.md)). Foundry lead times at `TSM` also amplify inventory swings ([Supply Chain Bullwhip Effect](../literature/supply-chain-bullwhip-effect.md), [Semiconductor Learning Spillovers](../literature/semiconductor-learning-spillovers.md), and [Chip War](../literature/chip-war.md)).
- **Positive skewness and lottery-stock pricing.** [Expected Idiosyncratic Skewness](../literature/expected-idiosyncratic-skewness.md) shows that stocks with high expected skewness earn lower average risk-adjusted returns cross-sectionally. [Do Stocks Outperform Treasury Bills?](../literature/do-stocks-outperform-treasury-bills.md) shows that a tiny fraction of extreme winners creates aggregate wealth. `NVDA` sits on that rare realized right tail.
- **Customer-supplier cross-predictability.** Concentrated hyperscaler customers (`MSFT`, `AAPL`, cloud peers) create cross-firm links studied in [Economic Links and Predictable Returns](../literature/economic-links-predictable-returns.md) and [Customer-Base Concentration](../literature/customer-base-concentration.md).

## 6. What the project knows

No standalone `nvda-*` strategy suite exists yet, and no prior draw targeted `NVDA` directly. However, 19 registered strategies already hold or read `NVDA` as a pair leg, signal, or basket member:

- **Top candidates (6):** `aapl-megacap-tech-winner-take-all` (Sharpe 0.81, CAGR 19.2%), `vgt-mega-cap-core-rotation` (Sharpe 0.80, CAGR 19.0%), and `msft-nvda-cloud-silicon-pair` (Sharpe 0.77, CAGR 14.4%). Also `gev-nvda-ai-power-vs-silicon-switch` (Sharpe 0.76, CAGR 18.0%), `asml-wafer-capex-rotation` (Sharpe 0.64, CAGR 18.5%), and `tsm-nvda-foundry-fabless-switch` (Sharpe 0.62, CAGR 10.6%).
- **Other candidates (8):** `financial-comps-sp100` (Sharpe 0.57), `amd-semi-tech-leaders-rotation` (0.43), `asml-foundry-customer-lead` (0.42), and `amd-nvda-leader-diffusion` (0.39). Also `stx-storage-leaders-rotation` (0.38), `pwr-ai-power-stack-rotation` (0.38), `sndk-semi-vol-managed-trend` (0.35), and `tsm-silicon-stack-winner-take-all` (0.32).
- **Rejected (5):** `narrative-dcf-sp100` (Sharpe 0.27), `pwr-hyperscaler-grid-lead` (0.26), `soxx-nvda-breadth-confirmation` (0.26), `sndk-mu-earnings-diffusion` (0.17), and `smh-megacap-breadth-filter` (0.07).

**Note, 2027-01-02 (#2762):** `sndk-mu-earnings-diffusion` now reads every `MU` earnings release since 2004, where it read those since December 2017. Its Sharpe ratio falls to −0.348, its drawdown is −77.1%, and its DSR is 0.022. The verdict stays `rejected`.

Multi-asset rotations and two-leg switches pairing `NVDA` with cloud (`MSFT`), power (`GEV`), or foundry (`TSM`) counterparts clear project gates reliably. Breadth filters and short-window diffusion signals do not.

## 7. This quarter

### The quarter's news

Q4 2026 was one of the most volatile quarters in Nvidia's public history. It combined a founder resignation and reinstatement, blowout Q3 FY2027 results, Senate testimony, and sweeping export-control legislation. Event-session returns below come from `scripts/ticker_news.py NVDA`:

| Session | Event and timing | NVDA return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-11-12 | Form 8-K Item 5.02 (filed 2026-11-12, effective 2026-11-11): Jensen Huang resigns, Colette Kress named interim CEO, Harvey Jones named Chair (before open) | -4.34% | -3.99% |
| 2026-11-18 | Q3 FY2027 earnings ($115.8B revenue, +103% YoY, $130.0B Q4 guidance) released after close on 2026-11-17 | -2.89% | -2.59% |
| 2026-11-23 | Form 8-K Item 5.02 (filed 2026-11-23, effective 2026-11-22): board reinstates Jensen Huang as President and CEO (before open) | +31.48% | +26.77% |
| 2026-12-04 | Follow-through after Jensen Huang's 2026-12-03 Senate Banking Committee testimony on chip-diversion probes | -7.81% | -6.31% |
| 2026-12-17 | Reports of Anthropic talks for $17B in Nvidia chip financing and broad semiconductor rebound (intraday) | +11.75% | +8.45% |

On 2026-11-20, between earnings and reinstatement, `NVDA` fell to $125.53 before rebounding 31.48% on 2026-11-23. In mid-to-late December 2026, Congress passed the Export Controls Modernization Act of 2026. The bill directs the Commerce Department to block Blackwell and Vera Rubin licenses to China for at least 18 months.

In `gdelt` (74 days of 2026Q4 data through 2026-12-13), `NVDA` drew 94,924 mentions, or 137.8 per 10,000 articles of `_all`. That share more than doubled 2026Q3 (63.2) and was the highest in the 16-quarter record. Joy fell to a record low of 0.35 per 1,000 words (versus 0.43 in 2026Q3 and 0.78 in 2023Q1). Anger rose to 4.54 (from 4.01) and fear rose to 3.98 (from 3.38). The five busiest days matched the governance and hearing shocks: 2026-11-24 (4,262), 2026-11-12 (4,202), 2026-12-03 (3,653), 2026-11-17 (3,645), and 2026-11-23 (3,566). Coverage is dense and unambiguous because `Nvidia` is a distinct name, though the final 11 days after 2026-12-13 are not yet in `gdelt`.

### Ahead

- **Export Controls Modernization Act of 2026:** Presidential action should arrive by late December 2026 or early January 2027. It will set binding rules on Blackwell, Vera Rubin, H200, and overseas cloud-access licensing.
- **Q4 FY2027 earnings release:** Expected in late February 2027 after the late-January fiscal year end. It will test $130.0 billion (+/- 2%) revenue guidance and Vera Rubin NVL72 margins.
- **Emergency succession and governance disclosures:** Nvidia's next annual proxy statement (DEF 14A, expected May 2027) will detail the permanent board-chair structure under Harvey Jones. It will also detail the emergency national-security and leadership committee formed in November 2026.

## 8. Ideas

- **Volatility-managed long trend on `NVDA`:** Strong volatility clustering (0.220 lag-1 absolute autocorrelation) and 59.43% volatility motivate inverse-volatility scaling above trend ([Expected Idiosyncratic Skewness](../literature/expected-idiosyncratic-skewness.md)). Refutation test: net Sharpe fails to beat buy-and-hold or fails the deflated Sharpe gate over 1999-2026 (`data_through: 2026-12-24`).
- **`VIXCLS` calm-regime filter on `NVDA`:** Condition 4 averages -0.028% per day with 5.040% daily standard deviation versus +0.277% in Condition 1. Refutation test: holding `NVDA` only during calm `VIXCLS` regimes fails to improve Sharpe or drawdown over unconditional trend (`data_through: 2026-12-24`).
- **Two-asset barbell with `GLD` or `TLT`:** `NVDA` shows near-zero correlation to `GLD` (0.062) and `AGG` (-0.011), so pairing it with a crisis hedge may cut drawdowns. Refutation test: `NVDA`-`GLD` or `NVDA`-`TLT` switching fails to beat static 1/N or fails the deflated Sharpe gate (`data_through: 2026-12-24`).
- **AI compute stack duels (`SMH`, `QQQ`, `GRID`, `ASML`):** Vertical co-invention in [General Purpose Technologies 'Engines of Growth'?](../literature/general-purpose-technologies.md) and [Platform Competition in Two-Sided Markets](../literature/platform-competition-two-sided-markets.md) motivate monthly relative-strength switches. Refutation test: monthly duels fail to clear the deflated Sharpe ratio or beat equal-weight benchmarks net of costs (`data_through: 2026-12-24`).
- **Yield-curve regime filter (`T10Y2Y`):** High-duration growth equities can react differently across curve regimes. Refutation test: gating `NVDA` by `T10Y2Y` steepness fails to improve risk-adjusted return over unfiltered trend (`data_through: 2026-12-24`).
- **Short-term weekly momentum on `NVDA`:** Slight negative lag-1 (-0.010) and lag-5 (-0.022) autocorrelation suggests fast weekly trend chasing may suffer cost drag. Refutation test: weekly `NVDA` momentum beats monthly trend net of 6.92 bps half-spread (`data_through: 2026-12-24`).
