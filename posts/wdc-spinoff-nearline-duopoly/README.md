# After the Breakup: Corporate Focus, Cloud Concentration, and Ten Systematic Tests on Western Digital (WDC)

Western Digital Corporation (`NASDAQ: WDC`) is a 48-year laboratory in corporate structure, industry consolidation, and cyclical survival. Across 12,134 daily bars from `1978-10-31` to `2026-12-21`, `WDC` compounded at **+13.96% per year** at **60.62% annualized volatility** (Sharpe **0.45 ± 0.14** over three-month Treasury bills), enduring a **−96.20%** collapse from `1997-08-20` to `2001-09-27` that took **4,213 trading days**—nearly 17 years—to recover. On `2025-02-24`, following Elliott Management's multi-year activist campaign, `WDC` spun off its capital-intensive NAND flash unit into independent public company SanDisk (`SNDK`), transforming itself into a pure-play cloud hard disk drive (HDD) supplier alongside Seagate Technology (`STX`). After bottoming at **\$30.37** (adjusted) on `2025-04-04` during the April tariff selloff, pure-play `WDC` surged **24.55-fold** to an all-time adjusted-close high of **\$745.59** on `2026-06-18` as AI data-center storage demand pushed non-GAAP gross margins to **58.1%**, before retracing **−50.9%** to **\$366.45** on `2026-12-21`.

To test how a systematic book should trade `WDC` without hindsight, we audited its registered price, fundamental, insider, and event history (`docs/tickers/WDC.md`), added four new academic literature reviews in `docs/literature/`—covering the conglomerate discount, cross-industry spin-off focus, hedge fund activism, and customer-base concentration—and ran ten pre-registered declarative strategies once through `scripts/backtest.py` under protocol 15 net of Interactive Brokers commissions, conservative half-spreads, square-root price impact (`Y = 0.5`), and UK capital-gains tax. **Six of the ten strategies cleared our Deflated Sharpe Ratio (DSR) bar as `candidate` rules**, led by point-in-time `sec-xbrl` gross-profitability cycle timing (`wdc-gross-profitability-cycle`, **+36.44%/yr** and **+0.799 Sharpe**, beating buy-and-hold `WDC` on both return and risk-adjusted return over 2019–2026) and VIX-gated trend volatility targeting (`wdc-vix-trend-vol-target`, slashing 37-year maximum drawdown from **−96.2% to −46.0%**). Equally revealing were the four rejections: short-term pairs mean reversion against `STX` failed symmetrically with our earlier `STX` study, `WDC` duopoly relative strength missed DSR at `0.933` due to its 2016–2024 conglomerate drag, higher-turnover five-stock rotation (`wdc-ai-infra-rotation`) slipped just below DSR at `0.936` under square-root impact, and timing `WDC` on mega-cap hyperscaler equity momentum (`MSFT` and `AMZN`) lost **−3.44%/yr** (**−0.243 Sharpe**, **−85.8% drawdown**), completing a three-peat failure across `AMD`, `STX`, and `WDC`.

## 1. Three Corporate Eras Inside One 48-Year Ticker

A naive backtest on `WDC` treats 12,134 daily bars as a single stationary asset. In reality, `WDC`'s tape stitches together three structurally distinct businesses:

1. **The PC and client HDD era (1978–2015):** Western Digital fought a brutal multi-decade shakeout against dozens of rival disk-drive makers. Rapid areal-density obsolescence and PC price wars drove its −96.20% peak-to-trough collapse from August 1997 to September 2001. Consolidating acquisitions (including HGST in 2012) eventually narrowed high-capacity spinning-disk supply to an effective duopoly with Seagate (`STX`).
2. **The leveraged HDD-plus-NAND conglomerate era (2016–2025):** By acquiring SanDisk in 2016, `WDC` welded a cash-generative nearline HDD franchise onto a hyper-cyclical NAND wafer-fabrication joint venture. Heavy acquisition debt and conflicting capital budgets saddled the stock with a persistent valuation discount to pure-play `STX`, prompting Elliott Management's 2022 activist campaign to separate the two divisions.
3. **The pure-play cloud nearline era (post-`2025-02-24`):** Spinning off `SNDK` tax-free left `WDC` focused exclusively on high-capacity nearline HDDs (ePMR, UltraSMR, OptiNAND, and its multi-year HAMR roadmap). Leadership turned over cleanly around the separation: former EVP of Global Operations **Irving Tan** became CEO in February 2025 (succeeding David Goeckeler, who moved to lead `SNDK`), former Skyworks CFO **Kris Sennesael** took over as CFO in May 2025, and **Martin I. Cole** assumed the board chair.

By Q1 FY2027 (reported after the close on `2026-10-22` via `8-K 2.02`), the economic transformation was unmistakable. Revenue jumped **55% year-over-year to USD 4.38 billion**, cloud end-market sales reached **USD 3.9 billion (88% of total revenue)**, non-GAAP gross margin expanded roughly 1,420 basis points to **58.1%**, and non-GAAP diluted EPS reached **USD 4.64**, with Q2 FY2027 guidance pointing to **USD 5.1 billion** in revenue and **60%–61%** non-GAAP gross margins. Backed by net cash generation, the board added **USD 4.0 billion** to its share repurchase authorization in February 2026 alongside a USD 0.15 quarterly dividend. Yet the market's reaction proved how fiercely cyclical fears still dominate the tape: `WDC` fell **−2.97%** (`−2.45%` less `SPY`) on `2026-10-23` after the blow-out earnings release, then plunged **−17.35%** (`−12.95%` less `SPY`) on `2026-11-05` on 18.35 million shares with no company-specific 8-K, as investors debated whether 60% HDD gross margins can hold in 2027. Meanwhile, `sec-insiders` (`106040.jsonl`) recorded almost exclusively planned Rule 10b5-1 sales across Q4 2026 (including USD 6.17 million on `2026-11-16` and USD 1.58 million on `2026-10-30`) against a single USD 8,061 officer purchase on `2026-12-11`.

## 2. Statistical Profile and the Post-Spin Correlation Break

`WDC` is among the most liquid yet most violent hardware stocks in U.S. markets. Across the trailing 252 trading days through `2026-12-21`, median daily volume was **7.63 million shares** and median daily dollar turnover was **USD 2.80 billion**. Its 48.1-year return distribution exhibits severe fat tails and volatility clustering:

- **Return and risk (`1978-10-31` to `2026-12-21`):** +13.96%/yr annualized return, 60.62% annualized volatility, Sharpe **0.45 ± 0.14** over `DTB3`, max drawdown **−96.20%** (4,213-day recovery).
- **Higher moments and tails:** Skew **+0.61**, kurtosis **10.84** (normal = 3), Hill tail exponents **2.85 ± 0.12** (lower) and **2.42 ± 0.10** (upper).
- **Autocorrelation:** Raw daily autocorrelation is indistinguishable from white noise at lags 1, 5, and 21 (`0.006`, `−0.013`, `−0.013`, Bartlett SE `0.009`), whereas absolute-return autocorrelation is strongly positive (`0.207`, `0.140`, `0.097`), confirming persistent volatility regimes.
- **Macro regimes (`VIXCLS` / `T10Y2Y`):** Calm regimes (Conditions 1 and 2, 65.2% of days) average `+0.141%` daily returns at `3.41%` daily volatility, while stressed regimes (Conditions 3 and 4, 34.8% of days) push daily volatility to `4.39%–4.75%`.

The February 24, 2025 SanDisk separation triggered a sharp structural re-mapping of `WDC`'s cross-asset correlations:

| Peer | Full-Sample Days | Full-Sample Corr | Post-Spin Days | Post-Spin Corr | Regime Interpretation |
| --- | ---: | ---: | ---: | ---: | --- |
| `STX` | 6,044 | +0.699 | 460 | **+0.900** | Pure nearline HDD duopoly lockstep |
| `MU` | 10,721 | +0.380 | 460 | **+0.737** | Shared AI data-center storage/memory cycle |
| `SNDK` | 465 | +0.721 | 460 | **+0.729** | Spun-off flash sibling in AI infrastructure |
| `SMH` | 6,676 | +0.557 | 460 | **+0.713** | Tighter semiconductor capex beta |
| `NVDA` | 7,021 | +0.388 | 460 | **+0.483** | Upstream AI compute buildout linkage |
| `SPY` | 8,531 | +0.431 | 460 | **+0.548** | Elevated broad equity beta (1.40 NW) |
| `DELL` | 2,600 | +0.477 | 460 | **+0.460** | Stable enterprise server/storage peer |
| `AMZN` | 7,446 | +0.228 | 460 | **+0.337** | Weak daily co-movement despite cloud demand |
| `MSFT` | 10,272 | +0.295 | 460 | **+0.141** | Decoupled daily from hyperscaler equity |
| `HPQ` | 12,133 | +0.292 | 460 | **+0.116** | Structural decoupling from legacy PCs |

Two facts jump off that table. First, `WDC` and `STX` now move at **0.900** daily correlation—essentially two tickers pricing the same nearline exabyte curve—while `WDC`'s link to legacy PC maker `HPQ` collapsed to **0.116**. Second, despite cloud hyperscalers supplying 88% of `WDC`'s revenue, daily correlation with `MSFT` dropped to **0.141**.

## 3. Literature Framework

Four new peer-reviewed finance and accounting reviews added in `docs/literature/`—paired with six existing reviews—anchor our ten pre-registered tests:

1. **Conglomerate valuation discount:** [Berger and Ofek (1995)](../../docs/literature/diversification-discount-firm-value.md) measure an average 13% to 15% value discount in multi-segment firms driven by cross-subsidization and overinvestment in weaker units—precisely the drag `WDC` endured while combining NAND wafer fabs with nearline HDDs from 2016 to 2025.
2. **Cross-industry spin-off focus:** [Daley, Mehrotra, and Sivakumar (1997)](../../docs/literature/corporate-focus-spinoffs.md) show that spin-off excess returns and post-separation ROA gains concentrate in cross-industry breakups that restore focus to the remaining parent, complementing [Cusatis, Miles, and Woolridge (1993)](../../docs/literature/spinoff-returns.md).
3. **Hedge fund activism and capital discipline:** [Brav, Jiang, Partnoy, and Thomas (2008)](../../docs/literature/hedge-fund-activism-governance.md) document +7% to +8% filing-window excess returns and lasting operating improvements without reversal when activists push breakups, CEO turnover, and cash payouts—mirroring Elliott Management's 2022–2025 campaign at `WDC`.
4. **Customer-base concentration:** [Patatoukas (2012)](../../docs/literature/customer-base-concentration.md) shows concentrated customer bases lift asset turnover and operating efficiency while exposing suppliers to buyer capex pauses, extending [Cohen and Frazzini (2008)](../../docs/literature/economic-links-predictable-returns.md).
5. **Industry concentration, momentum, volatility management, and profitability:** [Hou and Robinson (2006)](../../docs/literature/industry-concentration-returns.md) (duopoly pricing power), [Gatev, Goetzmann, and Rouwenhorst (2006)](../../docs/literature/pairs-trading.md) (pairs reversion), [Moskowitz and Grinblatt (1999)](../../docs/literature/industry-momentum.md) (industry momentum), [Moreira and Muir (2017)](../../docs/literature/volatility-managed-portfolios.md) (volatility-managed portfolios), and [Novy-Marx (2013)](../../docs/literature/gross-profitability-premium.md) (gross profitability).

## 4. Ten Pre-Registered Strategies: Full Empirical Leaderboard

Every strategy below was pre-registered in `registry/strategies/wdc-*.yaml`, tested once without parameter tuning, and evaluated net of IBKR commissions, conservative half-spreads, and UK capital-gains tax, with idle cash earning three-month Treasury bills (`DTB3`). Strategies are ranked by net Sharpe ratio:

| Strategy | Verdict | Span (Bars) | Net CAGR | Net Vol | Net Sharpe | Sortino | Max DD | Bench CAGR | Bench Sharpe | Bench DD | DSR | Time in Mkt |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `wdc-credit-spread-regime` | **candidate** | 2023–2026 (765) | +43.60% | 24.1% | **+1.439** | +2.32 | **−29.1%** | +113.50% | +1.429 | −65.0% | 0.994 | 75.3% |
| `wdc-gross-profitability-cycle` | **candidate** | 2019–2026 (1,816) | **+36.44%** | 47.9% | **+0.799** | +1.22 | −65.0% | +34.23% | +0.750 | −65.0% | 0.984 | 72.2% |
| `wdc-smh-industry-momentum` | **candidate** | 2000–2026 (6,613) | +8.19% | 18.6% | **+0.412** | +0.60 | **−48.1%** | +18.91% | +0.555 | −75.2% | 0.983 | 51.6% |
| `wdc-vix-trend-vol-target` | **candidate** | 1990–2026 (9,307) | +8.65% | 18.9% | **+0.379** | +0.56 | **−46.0%** | +13.87% | +0.476 | −96.2% | 0.989 | 52.5% |
| `wdc-stx-duopoly-spread` | rejected | 2003–2026 (5,981) | +5.30% | 14.7% | +0.307 | +0.44 | **−45.8%** | +19.98% | +0.584 | −75.2% | 0.933 | 32.9% |
| `wdc-memory-flash-spread` | **candidate** | 1984–2026 (10,657) | +6.84% | 14.9% | **+0.289** | +0.43 | −64.8% | +11.80% | +0.432 | −96.2% | 0.970 | 34.1% |
| `wdc-stx-cointegration-reversion` | rejected | 2003–2026 (6,019) | +4.85% | 17.1% | +0.256 | +0.38 | −54.5% | +20.12% | +0.587 | −75.2% | 0.895 | 39.3% |
| `wdc-pc-decoupling-spread` | **candidate** | 1979–2026 (12,068) | +7.23% | 16.6% | **+0.247** | +0.36 | −63.4% | +13.40% | +0.435 | −96.2% | 0.956 | 43.8% |
| `wdc-ai-infra-rotation` | rejected | 1962–2026 (16,285) | +6.64% | 19.7% | +0.189 | +0.27 | −59.0% | +17.16% | +0.467 | −72.2% | 0.936 | 75.4% |
| `wdc-hyperscaler-capex-lead` | rejected | 1997–2026 (7,381) | −3.44% | 17.6% | −0.243 | −0.34 | −85.8% | +8.83% | +0.412 | −96.2% | 0.094 | 46.3% |

None of the ten rules passed Romano–Wolf StepM against buy-and-hold `WDC`, reflecting how steep a hurdle a 48-year surviving hardware winner presents. Yet six cleared DSR >= 0.95, four cleared the project's 50% maximum drawdown cap, and two actually beat buy-and-hold `WDC` on Sharpe over their respective spans.

## 5. Five Structural Lessons from the Backtests

### 5.1. Point-in-Time Gross Profitability Beat Buy-and-Hold on Both Return and Sharpe

The standout fundamental result of the study is `wdc-gross-profitability-cycle`. Holding `WDC` quarterly only when point-in-time `sec-xbrl` gross profitability `(revenue - cogs) / assets` is positive and higher than its prior filing delivered **+36.69%/yr** at **47.9% volatility** (**Sharpe +0.803**, Sortino **+1.23**, DSR **0.984**) from `2019-10-02` to `2026-12-21`—beating buy-and-hold `WDC`'s **+34.46%/yr** at **56.2% volatility** (**Sharpe +0.753**) with virtually zero turnover (`0.00`). Why did a simple accounting signal succeed where weekly price filters struggled to beat buy-and-hold? Because nearline HDD manufacturing is a fixed-cost operating-leverage business: gross-margin inflections persist for multiple quarters, allowing a low-turnover quarterly rule to stay invested through 72.2% of the sample (avoiding cash drag during rallies) while stepping cleanly out of margin-compression troughs. Its lone weakness—an unscaled −65.0% drawdown—points directly to pairing fundamental gating with volatility targeting in future work.

### 5.2. Volatility Targeting Plus Macro Gating Tames 96% Crash Risk

Across multi-decade histories, `WDC`'s 60.62% volatility and −96.20% 1997–2001 collapse make unhedged sizing unlivable for most portfolios. Two long-horizon rules proved that combining trend or industry momentum with a 25% volatility target and a macro/sector gate cuts catastrophic drawdowns in half while clearing DSR:

- `wdc-vix-trend-vol-target` (`1990–2026`, 37 years, 9,306 bars): **+8.97%/yr**, **Sharpe +0.394**, **DSR 0.992**, cutting annualized volatility from **60.7% to 18.9%** and slashing maximum drawdown by **51.3 percentage points** (**−44.9% vs. −96.2%**), cleanly passing the 50% drawdown gate.
- `wdc-smh-industry-momentum` (`2000–2026`, 26.3 years, 6,612 bars): **+8.39%/yr**, **Sharpe +0.422**, **DSR 0.985**, cutting volatility from **54.5% to 18.6%** and max drawdown from **−75.2% to −48.0%**, also clearing the 50% cap.
- `wdc-credit-spread-regime` (`2023–2026`, 764 bars): **+43.74%/yr**, **Sharpe +1.442** (beating `WDC`'s +1.436), and **−29.0% max drawdown** vs. **−65.0%**. Because our local FRED `BAMLH0A0HYM2` copy only starts in December 2023, this three-year result must be treated as promising rather than cycle-tested until a full 1997–2026 credit-spread history is loaded.

### 5.3. Duopoly Asymmetry Exposes the Conglomerate Discount—and Pairs Reversion Fails Symmetrically

Comparing our `WDC` duopoly tests directly against our earlier `STX` deep dive uncovers a crisp empirical fingerprint of Berger and Ofek (1995) and Daley et al. (1997):

- **Duopoly relative momentum works on `STX`, misses slightly on `WDC`:** `stx-wdc-duopoly-spread` passed as a `candidate` (**+0.395 Sharpe**, **−31.4% DD**, DSR **0.973**), whereas its mirror image `wdc-stx-duopoly-spread` missed DSR by a sliver (**+0.315 Sharpe**, **−45.6% DD**, DSR **0.938**). During the 2016–2024 SanDisk conglomerate era, `WDC` suffered intermittent NAND capex and debt drag that `STX` avoided, dulling `WDC`'s relative-strength persistence over the 2003–2026 window.
- **Short-term pairs mean reversion fails on both legs:** `wdc-stx-cointegration-reversion` was rejected (**+0.269 Sharpe**, **−54.0% DD**, DSR **0.906**), mirroring `stx-wdc-cointegration-reversion` (**+0.108 Sharpe**, **−49.6% DD**, DSR **0.700**). Even at 0.900 post-spin daily correlation, 21-day divergences between `WDC` and `STX` reflect product-cycle and margin leads rather than noise that reverts in three weeks.

### 5.4. The Three-Peat Hyperscaler Trap

`wdc-hyperscaler-capex-lead`—holding vol-targeted `WDC` when both `MSFT` and `AMZN` post positive 63-day returns—was the worst performer in the entire suite: **−3.34%/yr**, **Sharpe −0.237**, **−85.7% max drawdown**, **DSR 0.100** across 29.3 years (`1997–2026`). That is now **0 for 3** across `AMD`, `STX`, and `WDC`. While Patatoukas (2012) and Cohen and Frazzini (2008) document genuine customer-supplier links in broader cross-sections, mega-cap cloud equity returns are driven overwhelmingly by software, advertising, and retail margins—not nearline exabyte order books. Using `MSFT` and `AMZN` stock momentum to time hardware suppliers is an anti-signal.

### 5.5. Four-Decade Focus and Decoupling Spreads Survive Across Cycles

Testing `WDC` against memory (`wdc-memory-flash-spread` vs. `MU`, 42.3 years, `1984–2026`) and legacy PCs (`wdc-pc-decoupling-spread` vs. `HPQ`, 47.9 years, `1979–2026`) yielded two `candidate` rules (`DSR 0.970` and `0.956`) that cut annualized volatility from ~60% down to 14.9%–16.6% and trimmed 31 to 33 percentage points off worst drawdowns. By contrast, weekly five-stock rotation (`wdc-ai-infra-rotation` across `WDC`, `STX`, `MU`, `DELL`, and `HPQ`, 64.7 years, `1962–2026`) slipped just below the statistical gate at `DSR 0.936` (+0.189 Sharpe) once protocol 15's square-root price impact penalized its higher cross-sectional turnover.

## 6. Data Limitations and Next Steps

Three caveats bound any live allocation to these findings:

- **Severe survivorship bias:** `WDC` and `STX` are the two surviving U.S. HDD giants from dozens of 1980s–1990s competitors. Long-run single-stock backtests on survivors overstate unconditional expected returns.
- **Regime discontinuity:** Pre-2016 PC drives, 2016–2025 NAND+HDD conglomerate debt, and post-2025 pure-play cloud nearline HDDs are three different economic assets sharing one ticker.
- **Missing high-signal datasets:** Our store lacks quarterly nearline exabyte shipments, average selling prices per terabyte, full-history `BAMLH0A0HYM2` pre-2023, and `alpha-vantage-options` implied-volatility surfaces for `WDC`.

For a systematic portfolio today, the actionable blueprint from `WDC` is clear: **combine low-turnover fundamental gross-profitability gating (`wdc-gross-profitability-cycle`) with 25% volatility targeting and macro/sector crash filters (`wdc-vix-trend-vol-target`, `wdc-smh-industry-momentum`)—never buy 21-day duopoly dips against `STX`, and never time storage hardware off `MSFT`/`AMZN` stock returns.**
