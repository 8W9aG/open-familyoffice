# Surviving the Memory Supercycle: Forty-Two Years of Boom, Bust, and HBM in Micron (`MU`)

Micron Technology (`NASDAQ: MU`) is the sole U.S.-headquartered manufacturer of dynamic random-access memory (DRAM), High Bandwidth Memory (HBM), and NAND flash. Across 42.5 years of daily history (`1984-06-01` to `2026-12-22`, 10,723 bars), `MU` compounded at **16.10% per year** at **61.09% annual volatility** (Sharpe **0.49 ± 0.15** over `DTB3`). That long-run average hides the most violent boom-and-bust path in large-cap U.S. equities. After peaking at USD 94.15 (adjusted) on `2000-07-14`, `MU` lost **98.25%** to USD 1.65 on `2008-11-20` and needed **4,793 trading days**—nearly 19 years—to recover. Two decades later, AI data-center HBM demand triggered an **18.8-fold surge** from USD 64.55 on `2025-04-04` to USD 1,213.18 on `2026-06-25`. Shares then fell **−36.2%** to USD 773.91 on `2026-12-22`, leaving a USD 875 billion market capitalisation and **USD 24.21 billion** median daily turnover.

To test how a systematic book should trade `MU` without hindsight, we reviewed twelve empirical finance and industrial-organization literatures. We added four new formal reviews in `docs/literature/`, audited all nine registered datasets in `docs/tickers/MU.md`, and backtested ten strategies. Every backtest ran causally net of spreads, IBKR commissions, and UK capital-gains tax, with one trial per strategy and zero parameter search. **Seven strategies cleared our statistical bar as `candidate` rules**, while three failed. Macro-volatility and trend targeting (`mu-vix-curve-regime`) led single-name results over 36.9 years. It beat `MU` on Sharpe (**+0.62 vs. +0.55**), cut max drawdown (**−42.6% vs. −98.2%**), and passed DSR and StepM. Cross-border Korea DRAM oligopoly lead-lag (`mu-korea-dram-lead-lag`) also beat buy-and-hold over 26.5 years (**+10.5%/yr vs. +8.9%/yr**, Sharpe **+0.404 vs. +0.398**).

**Correction, 24 December 2026 (#4127).** The options results below read Alpha Vantage's implied volatility, which is rounded to steps of about one point. With volatilities computed from the quotes, `mu-options-iv-vol-target` stays a `candidate` (Sharpe +0.72, DSR 0.960). `mu-options-put-call-spread` stays rejected (Sharpe +0.64, maximum drawdown −60.8%). `mu-sndk-options-iv-regime` stays a `candidate`, but its Sharpe ratio of +1.42 is below the +1.54 of 1/N.

## 1. Financial explosion: fixed-cost fab leverage from −9.1% to 87% gross margin

Micron's SEC XBRL filings (`sec-xbrl`, series `723125.*`, `docs/tickers/MU.md`) capture the full arc of a commodity semiconductor bust turning into an AI memory supercycle:

| Fiscal Period | Revenue | COGS | Implied GAAP Gross Margin | Operating Income | Net Income | Diluted EPS | Capex |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **FY2021** | USD 27.71B | USD 17.28B | 37.6% | USD 6.28B | USD 5.86B | USD 5.14 | USD 10.03B |
| **FY2022** | USD 30.76B | USD 16.86B | 45.2% | USD 9.70B | USD 8.69B | USD 7.75 | USD 12.07B |
| **FY2023 (Trough)** | **USD 15.54B** | USD 16.96B | **−9.1%** | **−USD 5.75B** | **−USD 5.83B** | **−USD 5.34** | USD 7.68B |
| **FY2024** | USD 25.11B | USD 19.50B | 22.4% | USD 1.30B | USD 0.78B | USD 0.70 | USD 8.39B |
| **FY2025** | USD 37.38B | USD 22.51B | 39.8% | USD 9.77B | USD 8.54B | USD 7.59 | USD 15.86B |
| **FY2026 (Ended 2026-09-03)** | **USD 133.19B** | USD 25.68B | **80.7%** | **USD 99.34B** | **USD 84.97B** | **USD 74.33** | **USD 30.71B** |
| **Q1 FY2027 (Ended 2026-12-03)** | **USD 63.6B** | — | **~87% (non-GAAP)** | — | — | **USD 41.19 (GAAP)** | — |

**The wafer-cannibalization hinge.** Between FY2023 and FY2026, revenue surged **+757%** while cost of goods sold rose only **+51%**. Wafer-fab depreciation stays fixed in the short run. High Bandwidth Memory (HBM) stacks use three to five times the wafer area of standard DRAM per gigabyte. Diverting cleanrooms to HBM starved conventional DRAM and NAND supply. That lifted FY2026 operating cash flow to **USD 89.68 billion** and free cash flow to **USD 58.96 billion**. Long-term debt dropped from USD 11.53 billion in FY2025 to **USD 2.79 billion** in FY2026. By `2026-12-03`, cash reached **USD 62.49 billion** and equity stood at **USD 184.20 billion**.

**Capital allocation contrasts sharply with `SNDK`.** Sandisk authorized USD 20 billion in buybacks and shrank its share count by 3.9% in six months (`posts/sndk-memory-cycle/`). Micron instead doubled annual capex to **USD 30.71 billion** in FY2026 to build U.S. cleanrooms in Idaho and New York. It also paid down debt and raised its annual dividend from USD 0.46 to USD 0.53 per share. Shares outstanding crept higher from 1,122.5 million in September 2025 to 1,130.7 million in December 2026 (`sec-xbrl`).

**The peak-margin inversion.** On `2026-12-17` after the close, Micron reported USD 63.6 billion in Q1 FY2027 revenue (+366% YoY), 87% non-GAAP gross margin, and USD 41.19 GAAP diluted EPS. Management also reported sold-out calendar 2027 HBM supply and guided Q2 revenue to USD 68.0 billion. On `2026-12-18`, **`MU` fell −6.22% (−7.69% less `SPY`)**. Just as `SNDK` sold off on record August and October 2026 profits, markets stopped rewarding backward-looking peak margins. Investors instead priced rising capex intensity and post-2027 supply risk.

## 2. Return distribution, peer structure, insiders, and news sentiment

**Tail structure and volatility clustering (`scripts/ticker_profile.py MU`).** Across 10,722 daily returns:

- **Fat tails:** Kurtosis is **6.45** with symmetric Hill tail exponents of **2.88 ± 0.12** on both tails, placing `MU` on the boundary of infinite fourth-moment risk.
- **Volatility clustering:** Raw lag-1 autocorrelation is +0.028 (2.8 SE above zero). Absolute-return autocorrelation is **0.203** at lag 1, **0.162** at lag 5, and **0.122** at lag 21. Calm regimes stay calm, while violent memory crashes cluster tightly.
- **Calendar patterns:** Across 42.5 years, Wednesdays averaged **+0.345% ± 0.085%** while Mondays averaged −0.048% ± 0.085%. January averaged **+0.436% ± 0.128%** while September (−0.033%) and October (−0.013%) turned negative.
- **Macro regimes (`VIXCLS`, `T10Y2Y`):** Market beta against `SPY` is **1.63 ± 0.04** (correlation 0.517). In Condition 4 (21.9% of days), daily mean return collapsed to +0.014% ± 0.100% at 4.434% daily dispersion.

**Peer correlation structure (`yahoo-finance`, through `2026-12-22`).** During the 2025–2026 memory supercycle (459 overlapping days), `MU` tightened closely to upstream wafer-fab toolmakers, Korean DRAM rivals, and `SNDK`. All four exceeded `MU`'s daily correlation with AI compute anchor `NVDA`:

| Peer / Benchmark | Full-History Corr (n) | 2025–2026 Corr (n = 459) | Structural Link to `MU` |
| :--- | ---: | ---: | :--- |
| `LRCX` (Lam Research) | 0.465 (10,721) | **0.813** | Upstream etch and deposition wafer-fab equipment |
| `AMAT` (Applied Materials) | 0.525 (10,721) | **0.765** | Upstream semiconductor manufacturing tools |
| `EWY` (MSCI South Korea) | 0.497 (6,691) | **0.761** | Samsung Electronics and SK Hynix DRAM oligopoly proxy |
| `SNDK` (Sandisk) | 0.747 (464) | **0.753** | Pure-play NAND flash memory peer |
| `QQQ` (Nasdaq-100) | 0.588 (6,989) | 0.729 | Broad large-cap technology factor |
| `AMD` / `INTC` / `AVGO` | 0.455–0.536 | 0.584–0.647 | Broader logic and compute semiconductors |
| `NVDA` (Nvidia) | 0.489 (7,021) | 0.580 | Downstream HBM customer with weaker daily co-movement |
| `SPY` (S&P 500) | 0.517 (8,532) | 0.607 | Broad market (Newey-West beta 1.63 ± 0.04) |

**Insider Form 4 flow (`sec-insiders`, series `723125`) and GDELT news (`scripts/ticker_news.py MU`).** Between 2020 and 2025, Micron insiders logged **zero open-market purchases**. Over the same period, annual Form 4 sales expanded nearly tenfold from USD 13.85 million (2020) to USD 134.11 million (2025). In 2026 through October 20, insiders recorded their first open-market buys (**USD 7.82 million**, 23,200 shares) alongside **USD 333.05 million** in Rule 10b5-1 sales. Meanwhile, GDELT news mentions jumped from 837 (0.9 share) in 2025Q2 to 7,720 (8.6 share) in 2026Q3 and 4,971 (7.2 share) in 2026Q4. Fear hit a 16-quarter high of **4.98 words per 1,000**, while joy hit a 16-quarter low of **0.15**.

## 3. What the empirical literature predicts

Twelve peer-reviewed literatures frame systematic trading around `MU`, including four new reviews added in `docs/literature/` for this study:

1. **Semiconductor learning curves ([semiconductor-learning-spillovers.md](../../docs/literature/semiconductor-learning-spillovers.md)):** Irwin and Klenow (1994, *JPE*) estimate 20% internal DRAM learning rates (3× external spillovers). That locks memory into a three-firm oligopoly with 18–24 month fab lags.
2. **Inventory gluts ([inventory-changes-future-returns.md](../../docs/literature/inventory-changes-future-returns.md)):** Thomas and Zhang (2002, *RAST*) prove that inventory increases drive almost all of the accruals anomaly and precede sharp profitability reversals.
3. **Gross profitability ([gross-profitability-premium.md](../../docs/literature/gross-profitability-premium.md)):** Novy-Marx (2013, *JFE*) shows `(revenue - cogs) / assets` predicts cross-sectional returns as powerfully as book-to-market while hedging value.
4. **Capital-cycle overbuilding ([capital-investments-stock-returns.md](../../docs/literature/capital-investments-stock-returns.md)):** Titman, Wei, and Xie (2004, *JFQA*) show aggressive capex waves predict negative future benchmark-adjusted returns.
5. **Options put-call IV spread ([put-call-parity-deviations.md](../../docs/literature/put-call-parity-deviations.md)):** Cremers and Weinbaum (2010, *JFQA*) find matched-strike call-minus-put IV spreads predict ~50 bps/week cross-sectional returns.
6. **Options volatility smirk ([option-volatility-smirk.md](../../docs/literature/option-volatility-smirk.md)):** Xing, Zhang, and Zhao (2010, *JFQA*) link steep OTM put smirks to ~10.9%/yr equity underperformance and worse next-quarter earnings shocks.
7. **Supply-chain lead-lag ([economic-links-predictable-returns.md](../../docs/literature/economic-links-predictable-returns.md)):** Cohen and Frazzini (2008, *JF*) show slow information diffusion across economically linked firms—here linking `MU` to `EWY`, `LRCX`, and `AMAT`.
8. **Volatility management and earnings drift ([volatility-managed-portfolios.md](../../docs/literature/volatility-managed-portfolios.md), [post-earnings-drift.md](../../docs/literature/post-earnings-drift.md)):** Moreira and Muir (2017, *JF*) show inverse-volatility scaling truncates crashes in high-beta stocks. Bernard and Thomas (1989) document post-earnings drift, though cyclical peaks often invert it.

## 4. Ten causal strategies tested in `open-familyoffice`

We wrote every thesis before testing and ran all ten strategies once through `scripts/backtest.py` net of spreads (7.54 bps for `MU`), IBKR commissions, and UK capital-gains tax. **Seven qualified as `candidate` strategies and three were `rejected`:**

| # | Strategy ID | Horizon & Sample | Net Annual | Net Sharpe | Bench Sharpe | Max DD (vs. Bench) | DSR | Verdict |
| :-: | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| 1 | `mu-vix-curve-regime` | Weekly, 1990–2026 (9,307d) | **+14.3%** | **+0.62** | +0.55 | **−42.6%** (−98.2%) | **1.000** | **`candidate`** *(StepM pass)* |
| 2 | `sp100-gross-profitability-capex` | Quarterly, 2010–2026 (4,268d) | **+12.9%** | **+0.85** | +0.95 | **−26.2%** (−36.2%) | **1.000** | **`candidate`** |
| 3 | `mu-options-iv-vol-target` | Weekly, 2021–2026 (1,494d) | **+20.6%** | **+0.75** | +0.94 | **−31.3%** (−57.7%) | **0.966** | **`candidate`** |
| 4 | `mu-capex-discipline-timing` | Quarterly, 2012–2026 (3,764d) | **+17.8%** | **+0.64** | +0.87 | **−69.8%** (−73.8%) | **0.993** | **`candidate`** |
| 5 | `mu-gross-profitability-cycle` | Quarterly, 2012–2026 (3,764d) | +13.8% | +0.49 | +0.87 | −74.1% (−73.8%) | **0.970** | **`candidate`** |
| 6 | `mu-korea-dram-lead-lag` | Weekly, 2000–2026 (6,667d) | **+10.5%** | **+0.40** | +0.40 | **−81.2%** (−98.2%) | **0.981** | **`candidate`** |
| 7 | `mu-wfe-equipment-confirm` | Weekly, 1984–2026 (10,657d) | +9.2% | +0.38 | +0.45 | **−48.0%** (−98.2%) | **0.993** | **`candidate`** |
| 8 | `mu-insider-selling-exhaustion` | Monthly, 2007–2026 (5,004d) | +1.0% | +0.22 | +0.62 | −85.8% (−87.9%) | 0.832 | **rejected** |
| 9 | `mu-options-put-call-spread` | Weekly, 2021–2026 (1,494d) | +1.0% | +0.07 | +0.94 | −44.8% (−57.7%) | 0.564 | **rejected** |
| 10 | `mu-post-earnings-drift` | Daily, 1984–2026 (10,718d) | +3.1% | +0.02 | +0.48 | −40.5% (−98.2%) | 0.563 | **rejected** |

**Note, 2027-01-02 (#2762):** `mu-post-earnings-drift` now reads every earnings release since 2004, where it read those since December 2017. Its Sharpe ratio falls to −0.193, its drawdown is −89.8%, and its DSR is 0.104. The verdict stays `rejected`. The table and the text show the earlier run.

## 5. What worked, what failed, and what it means for 2027

**What worked:**

1. **Macro volatility gating (`mu-vix-curve-regime`, `candidate`, StepM passed):** Across **36.9 years** (1990–2026), 25% vol-targeted `MU` with a positive 126-day trend and `VIXCLS < 30` beat buy-and-hold (**+0.62 vs. +0.55** Sharpe). It cut volatility by two-thirds (**19.4% vs. 58.5%**) and slashed maximum drawdown by **55.6 percentage points** (**−42.6% vs. −98.2%**). It was the only single-name rule to pass both DSR (1.000) and Romano-Wolf StepM.
2. **Seoul–Boise DRAM oligopoly lead-lag (`mu-korea-dram-lead-lag`, `candidate`):** Across **26.5 years** (2000–2026), holding `MU` when `EWY` posted positive 21-day returns ahead of `SPY` beat buy-and-hold on annual return (**+10.5% vs. +8.9%**). It also beat `MU` on Sharpe (**+0.404 vs. +0.398**), volatility (**34.6% vs. 56.5%**), and drawdown (**−81.2% vs. −98.2%**) while invested only 42% of the time.
3. **Options term-structure volatility management (`mu-options-iv-vol-target`, `candidate`):** Across the full 2021–2026 options history, gating out inverted term structure (`term_slope >= 0.05`) with 25% vol targeting earned **+20.6%/yr** (Sharpe +0.75, DSR 0.966). It cut maximum drawdown nearly in half (**−31.3% vs. −57.7%**).
4. **Upstream equipment & cross-sectional quality-capex (`mu-wfe-equipment-confirm`, `sp100-gross-profitability-capex`, `mu-capex-discipline-timing`, `mu-gross-profitability-cycle`):** All four cleared DSR (0.970–1.000). Across 42 years, requiring upstream toolmakers `LRCX` and `AMAT` to confirm uptrends cut `MU`'s maximum drawdown in half (**−48.0% vs. −98.2%**). On the S&P 100, ranking gross profitability minus capex intensity delivered **+12.9%/yr** (Sharpe +0.85) with a **−26.2%** max drawdown (10 points shallower than 1/N).

**What failed—and why:**

- **Routine 10b5-1 insider selling (`mu-insider-selling-exhaustion`, rejected, Sharpe +0.22):** Micron executives sell mechanically into rising stock prices via pre-scheduled 10b5-1 plans. Using aggregate Form 4 sales as an exit signal kicked the book into bills during `MU`'s strongest bull runs while leaving it invested during crashes.
- **Over-constrained static options thresholds (`mu-options-put-call-spread`, rejected, Sharpe +0.07):** Requiring both un-demeaned `iv_spread > 0` and `cp_vol_ratio > 0.50` left the book in cash 75% of the time (370 of 1,494 bars). Relative z-score normalization (`mu-sndk-options-iv-regime`, `candidate`, Sharpe +1.63) or term-structure vol targeting (`mu-options-iv-vol-target`, `candidate`, Sharpe +0.75) is far superior.
- **Narrow event-window cash drag (`mu-post-earnings-drift`, rejected, Sharpe +0.02):** The rule held `MU` on only 5.5% of trading days (585 of 10,718 bars). Daily 3-day momentum whipsaws and bill drag surrendered decades of equity compounding.

**Takeaway for 2027:** Micron enters 2027 with USD 62.5 billion in cash, sold-out HBM supply, and 87% gross margins. Yet December's −6.22% post-earnings selloff and peak GDELT fear (4.98) signal that markets already discount the USD 30.7 billion capex cycle. Our ten causal tests yield a clear blueprint: never hold `MU` unhedged at 61% raw volatility, and skip raw Form 4 sales or narrow earnings windows. Instead, combine **volatility-managed macro-trend gating** (`mu-vix-curve-regime`), **options term-structure risk control** (`mu-options-iv-vol-target`), and **Korean DRAM oligopoly confirmation** (`mu-korea-dram-lead-lag`).
