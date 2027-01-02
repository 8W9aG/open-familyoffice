# Twenty-Two Months of Pure NAND Volatility: Trading the Sandisk (SNDK) Spin-Off Cycle

Sandisk Corporation (`NASDAQ: SNDK`) is a pure-play, vertically integrated NAND flash memory manufacturer spun off tax-free from Western Digital (`WDC`) on February 21, 2025 (regular-way trading began February 24, 2025). In less than 22 months as an independent public equity, `SNDK` compressed an entire textbook semiconductor supercycle—spin-off re-rating, AI data center price explosion, S&P 100 inclusion, an 8-for-1 forward split, and a −74.78% cyclical repricing—into 463 daily bars. Shares opened regular trading at a split-adjusted USD 6.07, dipped to USD 3.70 on 2025-04-22 during the April 2025 tariff selloff (−19.74% and −21.30% on consecutive days), surged to a closing high of USD 291.88 on 2026-06-25 (the session immediately following Micron's Q3 results 8-K), collapsed to USD 73.61 on 2026-11-25, and stood at USD 96.55 on 2026-12-17 (~USD 110 billion market cap, ~USD 13.5 billion median daily turnover across 110.6 million post-split shares).

We reviewed eight empirical finance and industrial-organization literatures (adding six new reviews in `docs/literature/` closing `#2320`, `#1369`, and `#1366`), audited our registered datasets for `SNDK`, pulled weekly `alpha-vantage-options` history for `SNDK` and `MU` onto the Volume, added native `since(split)` support, and causally backtested ten strategies across `SNDK`, semiconductor peers, spin-offs, and the S&P 100. Four strategies cleared our statistical bar as **`candidate`** rules—led by Micron options IV-spread timing on memory stocks (Sharpe +1.63 vs. +1.54, max drawdown −39.1% vs. −63.8%) and an S&P 100 buyback-minus-asset-growth composite (Sharpe +0.88 vs. +0.77, max drawdown −33.9% vs. −38.1%)—while six failed.

**Correction, 24 December 2026 (#4127).** The options results below read Alpha Vantage's implied volatility, which is rounded to steps of about one point. With volatilities computed from the quotes, `mu-sndk-options-iv-regime` keeps the label `candidate`, but it no longer beats 1/N. Its Sharpe ratio is +1.42 against +1.54, not +1.63, and its maximum drawdown is −56.5%, not −39.1%. Its strategy page has the new result.

## 1. Financial explosion and Flash Ventures operating leverage

Sandisk's 2025–2026 filings (`sec-xbrl`, `sec-text`, `docs/tickers/SNDK.md`) show a classic price-driven memory supercycle:

| Metric | FY2025 (Spin-Off) | FY2026 (Ended ~Jun 2026) | Q1 FY2027 (Ended 2026-10-02) | Structural Driver |
| :--- | :--- | :--- | :--- | :--- |
| **Revenue** | USD 7.36B | USD 20.25B (+175% YoY) | +378% YoY (~USD 11.0B run-rate) | Driven by ASP (+150–180%/GB), not volume (mid-teens bit growth) |
| **Datacenter Mix** | ~12–20% | +437% YoY | **+1,685% YoY** (~38–50% mix) | Structural pivot from consumer flash to AI inference eSSDs |
| **Gross Margin** | Baseline | +4,100 bps (~84.6% Q4 non-GAAP) | +5,500 bps (~85.1% non-GAAP) | Extreme fixed-cost leverage from wafer joint venture |
| **Net Income / EPS** | Loss (USD 1.8B goodwill write-off) | USD 11.43B GAAP (incl. USD 807M Nanya gain) | USD 52.60/sh diluted (pre-split) | Non-operating Nanya DRAM stake gain adds earnings noise |
| **Balance Sheet** | Post-spin debt | Zero LT debt (from 2026-04-03) | USD 25.79B assets, USD 18.13B equity, USD 5.14B cash | Fortress balance sheet removes financial distress risk |
| **Capital Returns** | None | USD 20.0B buybacks authorized (Apr & Aug 2026) | USD 5.0B repurchased (~3M pre-split sh); USD 10.5B left | ~3.9% share shrink in six months; zero cash dividend |

**The Kioxia Flash Ventures fixed-cost hinge.** Sandisk procures substantially all NAND wafers from **Flash Ventures**, its 49.9%-owned Japanese joint venture with Kioxia (Yokkaichi and Kitakami fabs), extended in 2026 through **December 31, 2034** with USD 1.165 billion in collaboration payments scheduled across 2026–2029. Sandisk pays half of the joint venture's fixed costs regardless of wafer off-take, and contracts restrict external sourcing. When NAND prices surge, incremental revenue drops almost straight to operating income (~85% gross margins); when prices roll over, fixed-cost absorption flips margins negative just as quickly.

**Multi-year contracts vs. cyclical skepticism.** Management contracted roughly 50% of FY27 bits and two-thirds of FY28 bits under multi-year agreements with pricing floors. Equity markets did not wait for accounting earnings to roll over: after peaking on 2026-06-25, `SNDK` fell **−6.81%** on 2026-08-06 and **−13.47%** on 2026-10-30 even as both releases printed record profits. Whether hyperscalers honor fixed-floor NAND contracts during a real supply glut remains the central bull-versus-bear divide for 2027.

## 2. Ownership overhangs, insider flow, and peer correlations

- **WDC overhang liquidation:** Western Digital kept 28.83 million shares (19.9%) at the spin-off, monetizing 21.31 million shares on 2025-06-09 and 5.82 million on 2026-02-18 via debt-for-equity exchanges, leaving 1.69 million shares unrestricted from 2026-03-19.
- **Insider Form 4 flow (`sec-insiders`):** From 2025-02-14 to 2026-12-09, insiders recorded **zero open-market purchases** and sold USD 0.25 million in 2025 plus **USD 137.0 million in 2026** (including USD 51.7 million and USD 53.3 million September 2026 sales matching CEO David Goeckeler's May 2026 10b5-1 plan, clustered near the S&P 100 addition rather than the November trough).
- **Peer correlation structure (457 daily returns, 2025-02-25 to 2026-12-17):**

| Benchmark / Peer | Daily Correlation with `SNDK` | Structural Role |
| :--- | ---: | :--- |
| `MU` (Micron Technology) | **0.778** | Direct memory peer; files 8-K Item 2.02 results 5–7 weeks before `SNDK` |
| `LRCX` (Lam Research) | **0.712** | Wafer-fab equipment supplier (etch/deposition for 3D NAND) |
| `AMAT` (Applied Materials) | **0.649** | Wafer-fab equipment supplier |
| `QQQ` (Nasdaq-100) | 0.600 | Broad tech / growth factor |
| `SPY` (S&P 500) | 0.465 | Market beta **2.76 ± 0.36** |
| `NVDA` (Nvidia) | 0.414 | AI compute anchor |
| `BTC-USD` / `GLD` / `AGG` | 0.178 / 0.174 / 0.010 | Low cross-asset correlation |

- **Repository data caveats:** (1) `#3562`: Yahoo Finance's action-only row (`Stock Splits: 8.0`) on 2026-11-20 overwrote that day's prices, merging −16.05% and +10.69% into one −7.08% bar on 2026-11-23; (2) `sec-xbrl` share counts before 2026-10-30 are pre-split while Form 4 counts switch post-split after 2026-11-20; (3) `alpha-vantage-earnings` lacks consensus EPS for `SNDK`; (4) 463 standalone bars hold one boom and one crash, requiring cross-sectional testing across semiconductor and S&P 100 peers.

## 3. What the empirical literature predicts

Eight peer-reviewed research streams frame systematic trading around `SNDK`, all now reviewed in `docs/literature/`:

1. **Corporate spin-offs ([spinoff-returns.md](../../docs/literature/spinoff-returns.md)):** Cusatis, Miles, and Woolridge (1993, *JFE*) find +25.0% (24-month) and +33.6% (36-month) matched-firm returns after tax-free spin-offs, while Greenblatt highlights parent-overhang selling.
2. **Semiconductor learning curves ([semiconductor-learning-spillovers.md](../../docs/literature/semiconductor-learning-spillovers.md)):** Irwin and Klenow (1994, *JPE*) estimate ~20% internal learning rates (3× external spillovers), forcing memory supply into a high-fixed-cost oligopoly with 18–24 month fab lags.
3. **Buybacks vs. capex ([share-repurchase-underreaction.md](../../docs/literature/share-repurchase-underreaction.md), [capital-investments-stock-returns.md](../../docs/literature/capital-investments-stock-returns.md)):** Ikenberry, Lakonishok, and Vermaelen (1995, *JFE*) document multi-year buyback underreaction, while Titman, Wei, and Xie (2004, *JFQA*) show aggressive capex predicts negative future returns.
4. **Economic links and lead-lag ([economic-links-predictable-returns.md](../../docs/literature/economic-links-predictable-returns.md)):** Cohen and Frazzini (2008, *JF*, `#2320`) show investor inattention delays price transmission across economically linked firms (>150 bp/month customer-supplier alpha).
5. **Post-earnings drift vs. cyclical inversion ([post-earnings-drift.md](../../docs/literature/post-earnings-drift.md)):** Bernard and Thomas (1989) document PEAD, but in deep cyclicals falling prices on record profits signal forward ASP skepticism.
6. **Splits and index inclusion ([stock-splits-signal.md](../../docs/literature/stock-splits-signal.md), [index-premium-hidden-cost.md](../../docs/literature/index-premium-hidden-cost.md)):** Ikenberry, Rankine, and Stice (1996, *JFQA*, `#1369`) report +7.93% year-one post-split excess returns, while Petajisto (2011, *JEF*, `#1366`) documents +8.8% S&P 500 addition price pressure followed by reversion.
7. **Attention and filing text ([in-search-of-attention.md](../../docs/literature/in-search-of-attention.md), [lazy-prices.md](../../docs/literature/lazy-prices.md)):** Barber and Odean (2008) link attention surges to overheating (`SNDK` GDELT mentions peaked in 2026Q3 at 4.0/10,000 before fear rose to 3.67/1,000 in 2026Q4).
8. **High-beta volatility management ([volatility-managed-portfolios.md](../../docs/literature/volatility-managed-portfolios.md), [betting-against-beta.md](../../docs/literature/betting-against-beta.md)):** Moreira and Muir (2017, *JF*) show inverse-variance scaling truncates left-tail drawdowns in high-beta assets (`SNDK` β = 2.76).

## 4. Ten strategies tested causally in open-familyoffice

We implemented and ran all ten strategies causally net of spreads, fees, and UK tax (one trial each, zero parameter search). Four qualified as **`candidate`** strategies and six were **`rejected`**:

| # | Strategy ID | Horizon & Sample | Net Annual | Net Sharpe | Bench Sharpe | Max DD (vs. Bench) | DSR | Verdict |
| :-: | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| 1 | `mu-sndk-options-iv-regime` | Weekly, 2023–2026 (871d) | **+118.8%** | **+1.63** | +1.54 | **−39.1%** (−63.8%) | 0.9988 | **`candidate`** |
| 2 | `sp100-buyback-capex-discipline` | Quarterly, 2010–2026 (4,267d) | **+14.0%** | **+0.88** | +0.77 | **−33.9%** (−38.1%) | 0.9999 | **`candidate`** |
| 3 | `sp100-post-split-drift` | Monthly, 2009–2026 (4,519d) | +9.8% | +0.67 | +0.80 | **−20.1%** (−38.1%) | 0.9978 | **`candidate`** |
| 4 | `sndk-semi-vol-managed-trend` | Weekly, 1972–2026 (13,624d) | +10.1% | +0.37 | +0.52 | **−67.5%** (−80.7%) | 0.9965 | **`candidate`** |
| 5 | `sp100-gdelt-attention-exhaustion` | Weekly, 2023–2026 (933d) | +7.7% | +0.26 | +0.91 | −22.1% (−18.8%) | 0.6941 | **rejected** |
| 6 | `spinoff-overhang-cleared` | Monthly, 2001–2026 (6,345d) | +3.4% | +0.18 | +0.56 | −62.0% (−57.6%) | 0.5227 | **rejected** |
| 7 | `sndk-mu-earnings-diffusion` | Daily, 1993–2026 (8,525d) | +3.5% | +0.18 | +0.70 | −31.4% (−77.9%) | 0.8512 | **rejected** |
| 8 | `sp100-earnings-price-divergence` | Monthly, 2010–2026 (4,229d) | +2.7% | +0.18 | +0.78 | −25.7% (−38.1%) | 0.7661 | **rejected** |
| 9 | `sp100-post-inclusion-fade` | Monthly, 1962–2026 (16,351d) | +4.6% | — | — | 0.0% (0% exposure) | — | **rejected** |
| 10 | `sndk-memory-wfe-pairs` | Daily, 1984–2026 (10,656d) | −40.0% | −3.12 | — | −100.0% | 0.0000 | **rejected** |

**Note, 2027-01-02 (#2762):** `sndk-mu-earnings-diffusion` now reads every `MU` earnings release since 2004, where it read those since December 2017. Its Sharpe ratio falls to −0.348, its drawdown is −77.1%, and its DSR is 0.022. The verdict stays `rejected`. `sp100-earnings-price-divergence` reads the older releases too. Its Sharpe ratio is now +0.402 against +0.809 for 1/N, and its DSR is 0.952. So its verdict is now `candidate`, by a very small margin, and five of the ten rules are candidates. The table and the text show the earlier run.

## 5. What worked, what failed, and takeaway for 2027

**What worked:**

1. **Options surface timing on memory (`mu-sndk-options-iv-regime`, `candidate`):** Unlike single-name biotech options timing (`kod-options-iv-spread`, rejected), gating `MU` and `SNDK` by `MU`'s matched-strike call-minus-put IV spread (`zscore > 0`) and avoiding extreme front-month inversion (`term_slope < 0.15`) beat 1/N Sharpe (+1.63 vs. +1.54) while cutting maximum drawdown by **24.7 percentage points** (−39.1% vs. −63.8%, DSR 0.9988). Because the 3.5-year options sample spans one AI memory boom, it requires continued out-of-sample tracking.
2. **Capital-allocation composite (`sp100-buyback-capex-discipline`, `candidate`):** Ranking S&P 100 members quarterly on diluted share-count shrink minus total asset growth outperformed both standalone `share-count-shrink-sp100` (Sharpe 0.81) and `asset-growth-sp100` (Sharpe 0.69), beating 1/N on return (+14.0% vs. +13.1%), Sharpe (+0.88 vs. +0.77), and drawdown (−33.9% vs. −38.1%) at just 1.8% quarterly turnover (DSR 0.9999).
3. **Post-split drift (`sp100-post-split-drift`, `candidate`):** Using the new `since(split)` operator (days 2 to 365 after forward split ex-dates, inverse-vol weighted) cut maximum drawdown nearly in half (−20.1% vs. −38.1%) at 0.66% turnover (DSR 0.9978).
4. **Volatility-managed semiconductor trend (`sndk-semi-vol-managed-trend`, `candidate`):** Across 54 years (1972–2026), Moreira-Muir 20% volatility targeting on a 126-day trend filter cut maximum semiconductor drawdown by 13.2 points (−67.5% vs. −80.7%, DSR 0.9965).

**What failed—and why:**

- **Daily short-horizon pairs (`sndk-memory-wfe-pairs`, −40%/yr, Sharpe −3.12):** Shorting runaway semiconductor breakouts at 16.9% daily turnover and borrow costs wiped out capital.
- **Event-window cash drag (`sndk-mu-earnings-diffusion`, `sp100-earnings-price-divergence`, `spinoff-overhang-cleared`):** Sitting in Treasury bills outside narrow earnings or calm-volatility gates gave up secular equity compounding and failed DSR.
- **S&P 100 inclusion sparsity (`sp100-post-inclusion-fade`):** Effective-date S&P 100 additions with top-quintile run-ups were too rare on monthly rebalances to fire (0% exposure); testing Petajisto (2011) properly requires S&P 500 or Russell 2000 announcement dates.
- **High-turnover fear-momentum filtering (`sp100-gdelt-attention-exhaustion`):** Weekly 33.7% turnover eroded gross returns; simpler weekly Wikipedia attention (`sp100-attention`, Sharpe 0.79, `candidate`) remains superior.

Heading into 2027, `SNDK`'s fundamental test is whether multi-year NAND contracts and USD 10.5 billion in remaining buybacks can floor margins if hyperscale storage demand pauses. Quantitatively, the lesson from ten causal tests is unambiguous: do not short semiconductor trends or sit in cash waiting for narrow event windows; instead, combine **capital-allocation discipline** (`sp100-buyback-capex-discipline`), **post-split drift** (`sp100-post-split-drift`), **volatility targeting** (`sndk-semi-vol-managed-trend`), and **liquid peer options-surface regime filters** (`mu-sndk-options-iv-regime`).
