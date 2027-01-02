# The Challenger's Edge: Industry Momentum and Relative Strength Across 47 Years of `AMD`

Advanced Micro Devices (`NASDAQ: AMD`) is the sole U.S. fabless challenger competing across both x86 server CPUs (`EPYC` against `INTC`) and frontier AI accelerators (`Instinct` against `NVDA`). Across 46.8 years of daily history (`1980-03-17` to `2026-12-22`, 11,788 bars), `AMD` compounded at **11.33% per year** at **59.61% annual volatility** (Sharpe **0.41 ± 0.15** over `DTB3`). That 47-year average hides two opposite eras. After peaking at USD 47.50 on `2000-06-21`, `AMD` lost **96.59%** to USD 1.62 on `2015-07-27` and needed **1,620 trading days** to recover. Under Dr. Lisa Su, Zen, EPYC, and Instinct drove a **400-fold** rebound from that 2015 trough—culminating in an **8.3-fold surge** from USD 78.21 on `2025-04-08` to an all-time high of USD 649.42 on `2026-10-06` as OpenAI's 6-gigawatt MI450 and Helios rack ramp took center stage. Shares then pulled back **−26.8%** to USD 475.64 on `2026-12-22`, leaving a ~USD 780 billion market capitalisation and **USD 11.68 billion** median daily turnover.

To test how a systematic book should trade `AMD` without hindsight, we reviewed ten empirical finance literatures and added four new formal reviews in `docs/literature/`. We audited all registered datasets in `docs/tickers/AMD.md` and ran ten pre-registered strategies once through `scripts/backtest.py`. Every backtest ran causally net of `AMD`'s conservative 27.63 bp half-spread proxy, IBKR commissions, and UK capital-gains tax, with zero parameter search. **Eight strategies qualified as `candidate` rules**, and **two passed Romano–Wolf StepM**. Semiconductor industry momentum (`amd-smh-industry-momentum`) beat buy-and-hold `AMD` on every metric over 26.3 years (**+10.70%/yr vs. +10.44%/yr**, Sharpe **+0.532 vs. +0.437**, max drawdown **−32.8% vs. −96.2%**). Meanwhile, x86 challenger relative strength (`amd-intc-challenger-spread`) beat `AMD` on Sharpe over 46.5 years (**+0.427 vs. +0.412**) while slashing drawdown from **−96.6% to −32.0%**.

## 1. Fabless financial profile: asset-light operating leverage vs. memory fabs

AMD's SEC XBRL filings (`sec-xbrl`, series `2488.*`, `docs/tickers/AMD.md`) reveal a structural business model that contrasts sharply with capital-heavy memory fabs like `MU`:

| Fiscal Period | Revenue | COGS | Implied GAAP Gross Margin | Operating Income | Net Income | Diluted EPS | Capex | Operating Cash Flow |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **FY2020** | USD 9.76B | USD 5.42B | 44.5% | USD 1.37B | USD 2.49B | USD 2.06 | USD 0.29B | USD 1.07B |
| **FY2021** | USD 16.43B | USD 8.51B | 48.2% | USD 3.65B | USD 3.16B | USD 2.57 | USD 0.30B | USD 3.52B |
| **FY2022** | USD 23.60B | USD 13.00B | 44.9% | USD 1.26B | USD 1.32B | USD 0.84 | USD 0.45B | USD 3.56B |
| **FY2023** | USD 22.68B | USD 12.22B | 46.1% | USD 0.40B | USD 0.85B | USD 0.53 | USD 0.55B | USD 1.67B |
| **FY2024** | USD 25.79B | USD 13.06B | 49.4% | USD 1.90B | USD 1.64B | USD 1.00 | USD 0.64B | USD 3.04B |
| **FY2025 (Ended 2025-12-27)** | **USD 34.64B** | USD 17.49B | **49.5%** | **USD 3.69B** | **USD 4.33B** | **USD 2.65** | **USD 0.97B** | **USD 7.71B** |
| **Q3 2026 (Ended 2026-09-26)** | **USD 13.4B** | — | **54% (56% non-GAAP)** | **USD 2.8B** | — | **USD 1.46** | — | — |

**The fabless hinge.** After spinning off GlobalFoundries in 2009, AMD outsourced wafer fabrication to TSMC. In FY2025, AMD spent only **USD 0.97 billion** on capital expenditure—just **2.8% of revenue**—whereas Micron spent USD 30.71 billion (23.1% of revenue) building cleanrooms in FY2026 (`posts/mu-memory-supercycle/`). That asset-light model prevented negative gross margins during the 2023 PC and server digestion trough. Instead, GAAP gross margin stayed between 44.9% and 49.5% from FY2022 to FY2025 while operating cash flow quadrupled from USD 1.67 billion (FY2023) to **USD 7.71 billion** (FY2025).

**GAAP amortization noise vs. cash flow.** Following the 2022 Xilinx acquisition, non-cash intangible amortization depressed GAAP operating income to USD 0.40 billion in FY2023 even as operating cash flow stayed at USD 1.67 billion. Combined with immediate GAAP R&D expensing, reported operating income systematically understates core cash generation during chiplet and ROCm software ramps.

**The Q3 2026 AI rack inflection.** On `2026-11-03` after the close, AMD reported Q3 2026 revenue of **USD 13.4 billion** (+45% YoY) and GAAP diluted EPS of **USD 1.46** (non-GAAP USD 2.09, +74% YoY). Data Center revenue nearly doubled (+97% YoY) to **USD 8.5 billion** on initial volume shipments of Instinct MI450 accelerators and EPYC CPUs. Management guided Q4 2026 revenue to **~USD 17 billion** (+66% YoY) as Helios rack-scale systems and 6th-generation EPYC "Venice" processors scale. Yet the rack-assembly transition shifted the balance sheet: long-term debt jumped from USD 2.35 billion in June 2026 to **USD 7.08 billion** in September 2026 alongside a ~USD 3 billion inventory build (`sec-xbrl`). On `2026-11-04`, `AMD` gained only **+1.01% (−0.64% less `SPY`)** before sliding to USD 404.40 on `2026-11-05`.

## 2. Return distribution, peer structure, insiders, and news sentiment

**Tail structure and volatility clustering (`scripts/ticker_profile.py AMD`).** Across 11,787 daily returns (`1980-03-17` to `2026-12-22`):

- **Extreme fat tails:** Kurtosis is **12.34** (normal = 3, nearly twice `MU`'s 6.45) with Hill tail exponents of **2.81 ± 0.12** (lower) and **2.73 ± 0.11** (upper). Both tails sit inside the infinite fourth-moment zone.
- **Zero linear autocorrelation, strong volatility clustering:** Raw lag-1 autocorrelation is **0.004** (within 0.009 IID SE). Absolute-return autocorrelation is **0.147** at lag 1, **0.091** at lag 5, and **0.064** at lag 21.
- **Calendar patterns:** Across 46.8 years, Mondays averaged **+0.197% ± 0.079%** while Fridays averaged **−0.051% ± 0.076%**. November led all months at **+0.385% ± 0.130%**, whereas September (**−0.193%**) and June (**−0.175%**) turned negative.
- **Macro regimes (`VIXCLS`, `T10Y2Y`):** Market beta against `SPY` is **1.59 ± 0.06** (correlation 0.480). In Condition 4 (21.9% of days), daily mean return turned negative at **−0.029% ± 0.099%** at peak dispersion (**4.433%** daily std).

**Peer correlation structure (`yahoo-finance`, through `2026-12-22`).** During 2025–2026 (495 overlapping days), `AMD` correlated more tightly with broad Nasdaq tech, wafer-fab equipment toolmakers, and HBM memory supplier `MU` than with direct GPU incumbent `NVDA` or hyperscaler buyers `MSFT` and `META`:

| Peer / Benchmark | Full-History Corr (n) | 2025–2026 Corr (n = 495) | Structural Link to `AMD` |
| :--- | ---: | ---: | :--- |
| `QQQ` (Nasdaq-100) | 0.559 (6,989) | **0.749** | Broad large-cap technology factor |
| `LRCX` (Lam Research) | 0.423 (10,741) | **0.710** | Upstream TSMC foundry etch and deposition tools |
| `AMAT` (Applied Materials) | 0.464 (11,787) | **0.666** | Upstream leading-edge semiconductor equipment |
| `MU` (Micron Technology) | 0.455 (10,722) | **0.642** | High Bandwidth Memory (HBM) supplier for Instinct GPUs |
| `SPY` (S&P 500) | 0.480 (8,532) | 0.642 | Broad market (Newey-West beta 1.59 ± 0.06) |
| `INTC` (Intel) | 0.465 (11,787) | 0.580 | Direct x86 server and PC CPU incumbent rival |
| `AVGO` (Broadcom) | 0.436 (4,371) | 0.570 | Custom AI ASIC and data-center networking rival |
| `QCOM` (Qualcomm) | 0.330 (8,817) | 0.564 | Fabless semiconductor peer reliant on TSMC |
| `NVDA` (Nvidia) | 0.481 (7,022) | **0.542** | Dominant AI GPU incumbent (lower daily co-movement than WFE) |
| `META` / `MSFT` | 0.305–0.356 | **0.293–0.347** | Anchor hyperscaler cloud buyers of EPYC and Instinct |

**Insider Form 4 flow (`sec-insiders`, series `2488`) and GDELT news (`scripts/ticker_news.py AMD`).** Across 2020–2026, AMD insiders logged **USD 1.37 billion** in open-market sales—peaking at **USD 406.81 million** in 2026 through December 17—mostly under scheduled Rule 10b5-1 plans. The lone open-market buy cluster since 2020 occurred in 2025 (**USD 1.50 million**, 13,445 shares) during the pullback toward USD 78. Meanwhile, GDELT news mentions surged to a 16-quarter high of **4,595** (6.7 per 10,000 articles) in 2026Q4 (74 days to `2026-12-13`), with anger (**4.79**) and fear (**5.10**) both hitting 16-quarter highs.

## 3. What the empirical literature predicts

Ten peer-reviewed literatures frame systematic trading around `AMD`, including four new reviews added in `docs/literature/` for this study:

1. **Industry momentum ([industry-momentum.md](../../docs/literature/industry-momentum.md)):** Moskowitz and Grinblatt (1999, *JF*) show that industry momentum accounts for a large share of individual stock momentum, motivating `SMH` sector-momentum conditioning for `AMD`.
2. **Intra-industry leader diffusion ([industry-information-diffusion.md](../../docs/literature/industry-information-diffusion.md)):** Hou (2007, *RFS*) proves that large industry leaders lead smaller rivals via slow intra-industry information diffusion—directly motivating `NVDA`-to-`AMD` lead-lag tests.
3. **Technological links ([technological-links-returns.md](../../docs/literature/technological-links-returns.md)):** Lee, Sun, Wang, and Zhang (2019, *JFE*) show that technology-linked peers predict focal-firm returns (~117 bps/month alpha) through sluggish price adjustment, linking `AMD` to `INTC`, `NVDA`, `AVGO`, `MU`, `QCOM`, and `LRCX`.
4. **R&D accounting and volatility ([rd-valuation-stock-returns.md](../../docs/literature/rd-valuation-stock-returns.md)):** Chan, Lakonishok, and Sougiannis (2001, *JF*) show that immediate R&D expensing distorts GAAP earnings and raises stock volatility, motivating cash-flow leverage signals over raw GAAP operating income.
5. **Supply-chain lead-lag ([economic-links-predictable-returns.md](../../docs/literature/economic-links-predictable-returns.md)):** Cohen and Frazzini (2008, *JF*) document slow diffusion across customer-supplier chains—tested here both upstream (`LRCX`, `AMAT`) and downstream (`MSFT`, `META`).
6. **Gross profitability, volatility targeting, and PEAD ([gross-profitability-premium.md](../../docs/literature/gross-profitability-premium.md), [volatility-managed-portfolios.md](../../docs/literature/volatility-managed-portfolios.md), [post-earnings-drift.md](../../docs/literature/post-earnings-drift.md)):** Novy-Marx (2013, *JFE*) establishes gross profitability; Moreira and Muir (2017, *JF*) show inverse-volatility scaling truncates high-beta crashes; Bernard and Thomas (1989) document post-earnings drift.

## 4. Ten causal strategies tested in `open-familyoffice`

We pre-registered every thesis before testing and ran all ten strategies once through `scripts/backtest.py` net of `AMD`'s conservative 27.63 bp half-spread proxy, IBKR commissions, and UK capital-gains tax. **Eight qualified as `candidate` strategies (two passing Romano–Wolf StepM), and two were `rejected`:**

| # | Strategy ID | Horizon & Sample | Net Annual | Net Sharpe | Bench Sharpe | Max DD (vs. Bench) | DSR | Verdict |
| :-: | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| 1 | `amd-smh-industry-momentum` | Weekly, 2000–2026 (6,613d) | **+10.70%** | **+0.532** | +0.437 | **−32.8%** (−96.2%) | **0.997** | **`candidate`** *(StepM pass)* |
| 2 | `amd-intc-challenger-spread` | Weekly, 1980–2026 (11,719d) | **+10.32%** | **+0.427** | +0.412 | **−32.0%** (−96.6%) | **0.998** | **`candidate`** *(StepM pass)* |
| 3 | `amd-gross-profitability-cycle` | Quarterly, 2013–2026 (3,454d) | **+30.12%** | **+0.770** | +0.939 | −74.4% (−65.4%) | **0.998** | **`candidate`** |
| 4 | `amd-operating-leverage-cashflow` | Quarterly, 2013–2026 (3,454d) | **+20.17%** | **+0.631** | +0.939 | −65.4% (−65.4%) | **0.990** | **`candidate`** |
| 5 | `amd-semi-tech-leaders-rotation` | Weekly, 1980–2026 (11,719d) | **+13.01%** | **+0.455** | +0.647 | **−75.4%** (−82.0%) | **0.999** | **`candidate`** |
| 6 | `amd-nvda-leader-diffusion` | Weekly, 1999–2026 (6,997d) | +8.16% | +0.396 | +0.505 | **−42.5%** (−96.6%) | **0.982** | **`candidate`** |
| 7 | `amd-vix-trend-vol-target` | Weekly, 1990–2026 (9,307d) | +8.96% | +0.389 | +0.473 | **−59.2%** (−96.6%) | **0.991** | **`candidate`** |
| 8 | `amd-wfe-foundry-confirm` | Weekly, 1984–2026 (10,677d) | **+9.29%** | **+0.378** | +0.373 | **−44.2%** (−96.6%) | **0.993** | **`candidate`** |
| 9 | `amd-hyperscaler-capex-diffusion` | Weekly, 2012–2026 (3,605d) | +8.70% | +0.426 | +0.847 | **−35.3%** (−65.4%) | 0.947 | **rejected** |
| 10 | `amd-post-earnings-drift` | Daily, 1980–2026 (11,783d) | +4.52% | +0.095 | +0.413 | −50.5% (−96.6%) | 0.743 | **rejected** |

**Note, 2027-01-02 (#2762):** `amd-post-earnings-drift` now reads every earnings release since 2004, where it read those since February 2018. Its Sharpe ratio falls to −0.137, its drawdown is −94.4%, and its DSR is 0.175. The verdict stays `rejected`. The table and the text show the earlier run.

## 5. What worked, what failed, and what it means for 2027

**What worked:**

1. **Semiconductor industry momentum (`amd-smh-industry-momentum`, `candidate`, StepM passed):** Across **26.3 years** (2000–2026), holding 25% vol-targeted `AMD` only when `SMH` posted a positive 63-day return ahead of `SPY` beat buy-and-hold `AMD` on every metric. Net return rose to **+10.70%/yr vs. +10.44%/yr**, Sharpe rose to **+0.532 vs. +0.437**, volatility fell by **69%** (**18.9% vs. 61.7%**), and maximum drawdown fell by **63.4 percentage points** (**−32.8% vs. −96.2%**) while invested only 51.6% of days.
2. **x86 challenger relative strength (`amd-intc-challenger-spread`, `candidate`, StepM passed):** Across **46.5 years** (1980–2026, 11,719 bars), holding 25% vol-targeted `AMD` only when its 63-day return was positive and beat `INTC` cleared both DSR (**0.998**) and Romano–Wolf StepM. It beat `AMD` on net Sharpe (**+0.427 vs. +0.412**) while cutting volatility by **72%** (**16.8% vs. 59.6%**) and slashing the historic **−96.6%** collapse to **−32.0%**.
3. **Upstream wafer-fab equipment confirmation (`amd-wfe-foundry-confirm`, `candidate`):** Across **42.4 years** (1984–2026), requiring upstream toolmakers `LRCX` and `AMAT` to confirm uptrends beat buy-and-hold `AMD` on both net annual return (**+9.29% vs. +8.07%**) and Sharpe (**+0.378 vs. +0.373**), cutting max drawdown from **−96.6% to −44.2%**.
4. **Fabless profitability & cash-flow leverage (`amd-gross-profitability-cycle`, `amd-operating-leverage-cashflow`, `candidate`):** Point-in-time `sec-xbrl` fundamental filters delivered the highest raw compounding (**+30.12%/yr**, Sharpe **+0.770**, DSR **0.998** for gross profitability; **+20.17%/yr**, Sharpe **+0.631**, DSR **0.990** for operating cash-flow margin). However, annual 10-K filing lag leaves both rules vulnerable to intra-year drawdowns (−65.4% to −74.4%).
5. **GPU-leader diffusion, VIX-trend, and 7-name silicon rotation (`amd-nvda-leader-diffusion`, `amd-vix-trend-vol-target`, `amd-semi-tech-leaders-rotation`):** All three cleared DSR (**0.982–0.999**) and cut volatility by half to two-thirds. Notably, `AMD`'s conservative 27.63 bp spread proxy penalized higher-turnover 21-day `NVDA` signals more heavily than 63-day `SMH` or `INTC` signals.

**What failed—and why:**

- **Downstream hyperscaler customer diffusion (`amd-hyperscaler-capex-diffusion`, rejected, DSR 0.947):** Despite cutting drawdown from −65.4% to −35.3%, the rule missed the 0.95 DSR bar by 0.003. `MSFT` and `META` equity trends are dominated by enterprise software and digital advertising rather than silicon cycles (daily correlations just 0.293–0.347), so requiring both to trend up missed `AMD`'s strongest turnaround phases over the shorter post-2012 `META` sample.
- **Narrow event-window PEAD (`amd-post-earnings-drift`, rejected, Sharpe +0.095, DSR 0.743):** Exactly mirroring `mu-post-earnings-drift`, holding `AMD` only on 5.6% of trading days (657 of 11,783 bars) while flipping on 3-day momentum paid repeated 27.63 bp spreads and surrendered four decades of equity compounding to Treasury bills.

**Takeaway for 2027:** AMD enters 2027 with USD 15.77 billion in cash and short-term investments, Data Center revenue nearly doubling to USD 8.5 billion per quarter, and Q4 guidance near USD 17 billion on the Helios and EPYC "Venice" ramp. Yet the −26.8% autumn pullback, USD 406.8 million in 2026 insider sales, rising USD 7.08 billion debt for rack inventory, and 16-quarter-high GDELT fear (5.10) warn against unhedged 60% volatility exposure. Our ten causal tests yield a clear blueprint: skip narrow earnings windows and noisy downstream customer proxies, and instead anchor `AMD` exposure in **semiconductor industry momentum** (`amd-smh-industry-momentum`), **x86 challenger relative strength** (`amd-intc-challenger-spread`), and **upstream wafer-fab equipment confirmation** (`amd-wfe-foundry-confirm`)—all scaled to a 25% volatility target.
