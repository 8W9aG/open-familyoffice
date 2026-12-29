# One Customer, Two Hundred Percent Volatility, and Three Pennies to Thirty-One Dollars: Stress-Testing TSS, Inc. (TSSI)

Published 2026-12-29.

Most equities in our registry look like variations on a familiar theme: decades of steady exchange liquidity, moderate volatility, and a clean correlation to the S&P 500 or the ten-year Treasury yield. **TSS, Inc. (`TSSI`)** breaks every one of those assumptions at once.

Over 21.2 years of daily prices (`2005-09-29` through `2026-12-28`), `TSSI` opened at \$5.05 as a blank-check SPAC, collapsed `99.54%` to \$0.03 on the over-the-counter market in March 2016, survived nearly two decades with a median daily dollar volume of \$8,728, uplisted to The Nasdaq Capital Market in November 2024, rocketed `1,037x` off its trough to \$31.10 in June 2025 on AI server rack integration, and then fell `82.3%` back to \$5.51 by late December 2026. Along the way, it logged `201.69%` annualized volatility, a daily return skewness of `15.95`, kurtosis of `475.77`, Hill tail exponents below `2.0`, and a single-customer revenue concentration near `99%`.

We onboarded `TSSI` (CIK `1320760`) into the repository, pulled and uploaded its full Yahoo Finance, SEC EDGAR, and SEC Insiders histories, reviewed three new academic papers alongside two existing supply-chain reviews, wrote the quarterly research report ([docs/tickers/TSSI.md](../../docs/tickers/TSSI.md)), and backtested **ten systematic strategies** across every structural angle of the stock. The results split cleanly down the middle: **three multi-asset rotation rules passed both the Deflated Sharpe Ratio (DSR) and StepM gates**, while **all seven standalone `TSSI` rules and defensive gold/Treasury barbells failed**. Even more revealingly, the exact rules that worked on blue-chip industrials and mega-cap tech—such as pairing a cyclical stock 1-on-1 with `GLD` via dual momentum—broke down completely under `TSSI`'s 200%-volatility OTC whipsaws.

---

## 1. Anatomy of a Rare OTC Graduate

To understand why `TSSI`'s statistical profile looks so alien, you have to trace its corporate lineage.

1. **The SPAC Origin (2005–2013):** `TSSI` began as *Fortress America Acquisition Corp.*, a blank-check SPAC that held its IPO in July 2005 targeting mission-critical facilities and data centers. In 2006–2007 it acquired VTC, LLC—doing business as **Total Site Solutions (TSS)**—for roughly \$38.5 million and renamed itself *Fortress International Group, Inc.* In June 2013, stockholders renamed the parent company **TSS, Inc.**
2. **The OTC Twilight Zone (2005–2024):** Across `4,814` trading days prior to November 14, 2024, `TSSI` traded over-the-counter (OTCQB) with a median daily dollar volume of just **\$8,728**. From its September 5, 2007 peak to its March 8, 2016 trough at \$0.03, shareholders endured a **99.54% drawdown** that required **3,120 trading days** to recover.
3. **The AI Rack-Integration Pivot and Nasdaq Uplisting (2022–2026):** In November 2022, TSS hired **Darryll E. Dewan**—a decade-long Dell Technologies sales executive—as President and CEO, followed by CPA **Daniel M. ("Danny") Chism** as CFO in June 2024. Operating out of Georgetown, Texas (minutes from Dell's Round Rock headquarters), TSS pivoted hard into **Systems Integration**: assembling, cabling, testing, and deploying direct liquid-cooled AI server racks and high-performance computing clusters, alongside its legacy Procurement and Facilities Management segments. On **November 14, 2024**, `TSSI` uplisted to **The Nasdaq Capital Market** (Form 8-K, 2024-11-12). Across its `530` post-uplist Nasdaq sessions through `2026-12-28`, median daily dollar volume jumped **1,412-fold** to **\$12.32M** (trailing 252-day median: **\$8.48M**).

That operational scale-up accelerated into late 2026. On **October 6, 2026**, TSS announced a seven-year lease for approximately **380,000 square feet** of additional Georgetown warehouse and staging space to handle next-generation AI rack ramps. On **November 5, 2026** (after the close, 21:18 UTC), TSS reported Q3 2026 revenue of **\$50.1M** (`+20%` YoY), driven by a **75% YoY surge in Systems Integration revenue to \$16.1M** at a **35.4%** segment gross margin. Net income swung to **\$1.1M** (`\$0.04`/share) from a prior-year loss, Adjusted EBITDA rose `225%` YoY to **\$4.7M**, and management raised full-year 2026 Adjusted EBITDA guidance to **\$21M–\$23M**.

Yet beneath the headline growth sits the defining structural risk of the business: SEC filings (Form 10-K, 2026-03-18) disclose that **roughly 99% of TSS's revenue and virtually all accounts receivable come from one U.S. IT OEM customer**, widely recognized as **Dell Technologies (`DELL`)**. TSS is effectively a dedicated, leveraged, micro-cap rack-integration appendage to Dell's enterprise AI server backlog.

---

## 2. Leadership, Insider Timing, and Q4 2026 Market Reactions

`TSSI`'s 2026 Form 4 trail provides a stark case study in small-cap volatility and insider positioning:

- **Spring 2026 sales near \$15–\$17:** As `TSSI` traded between \$15 and \$17 in April–June 2026 (already half off its June 2025 peak of \$31.10), insiders sold aggressively. Chairman **Peter H. Woodward** (principal of MHW Capital Management) sold `300,000` shares at \$15.48–\$16.07 on May 29 and June 2, 2026. CEO **Darryll E. Dewan** sold `150,000` shares across three tranches at \$15.00–\$17.00 in April and May 2026. CFO **Daniel M. Chism** sold `25,000` shares at \$15.00 on April 14, and COO **Karl Todd Marrott** sold `39,649` shares at \$15.00–\$15.11 on April 14–17.
- **December 2026 buying near \$4.11–\$4.16:** After the stock slid more than `70%` from those spring sales into the low \$4s, Chairman Peter Woodward stepped back in on **December 15, 2026**, buying **70,000 shares on the open market at \$4.11 to \$4.16** (Form 4 filed after the close on December 17). On December 22, CEO Darryll Dewan exercised `150,000` options at \$0.62 (filed December 23).

Running `scripts/ticker_news.py TSSI` across Q4 2026's five material sessions shows how sharply the market repriced both operational news and Chairman Woodward's open-market purchase—even while `gdelt` recorded **zero** matched news mentions for `TSSI` all quarter:

| Session | Event and primary source | Timing | Session Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-06 | 7-year lease for 380,000 sq ft Georgetown warehouse (TSS press release) | Pre-market / intraday | +3.38% | +2.83% |
| 2026-11-06 | Q3 2026 earnings: \$50.1M rev, Systems Integration +75%, FY26 Adj EBITDA guide \$21M–\$23M (Form 8-K, 2026-11-05) | After close 2026-11-05 | +12.61% | +12.29% |
| 2026-11-17 | Investor conference participation release (TSS press release) | Pre-market | -1.05% | -0.04% |
| 2026-12-18 | Chairman Peter Woodward Form 4: 70,000-share open-market buy at \$4.11–\$4.16 (Form 4, 2026-12-17) | After close 2026-12-17 | +16.70% | +15.23% |
| 2026-12-24 | CEO Darryll Dewan Form 4: 150,000-option exercise at \$0.62 (Form 4, 2026-12-23) | After close 2026-12-23 | +2.59% | +1.80% |

Woodward's Form 4 triggered a **+16.70%** single-day surge (`+15.23%` over `SPY`), outpacing even the Q3 earnings beat (`+12.61%`). Still, hindsight caution applies: knowing insiders sold at \$15–\$17 and bought at \$4.11 describes past events rather than proving a systematic edge.

---

## 3. Five Pillars of Academic Literature

To frame `TSSI` rigorously before writing a single strategy rule, we paired two existing supply-chain reviews in `docs/literature/` with three new reviews written specifically for this deep dive:

1. **The Efficiency Upside of Customer Concentration — [Patatoukas (2012)](../../docs/literature/customer-base-concentration.md):** Across 25,389 U.S. supplier firm-years in *The Accounting Review*, Patatoukas shows that higher customer-base concentration correlates positively with return on assets via lower SG&A overhead and faster inventory turnover. Close coordination with a dominant buyer removes sales-force redundancy and streamlines fulfillment—precisely how TSS scaled Systems Integration gross margins to `35.4%` alongside Dell without a bloated enterprise sales organization.
2. **The Cost-of-Capital Penalty of Corporate Concentration — [Dhaliwal, Judd, Serfling, and Shaikh (2016)](../../docs/literature/customer-concentration-cost-of-equity.md):** In the *Journal of Accounting and Economics*, Dhaliwal et al. document the mirror image: corporate customer concentration significantly raises a supplier's ex-ante cost of equity and cost of debt because any buyer slowdown or contract loss creates an immediate revenue cliff. Crucially, they find the sign reverses for *government* customers (which lack default risk)—explaining why a defense prime like `LMT` enjoys steady valuation multiples while a 99%-corporate-OEM supplier like `TSSI` trades with extreme risk premia.
3. **Relationship-Specific Assets and Supply-Chain Contagion — [Hertzel, Li, Officer, and Rodgers (2008)](../../docs/literature/supply-chain-distress-linkages.md):** Studying 250–300+ corporate distress events in the *Journal of Financial Economics*, Hertzel et al. show that upstream suppliers suffer significant negative abnormal returns when major customers hit distress, and losses deepen sharply when suppliers hold relationship-specific assets. TSS's seven-year 380,000 sq ft Georgetown lease and liquid-cooled AI rack integration lines are textbook relationship-specific investments built around Dell's deployment cadence.
4. **Customer-to-Supplier Return Predictability — [Cohen and Frazzini (2008)](../../docs/literature/economic-links-predictable-returns.md):** In the *Journal of Finance*, Cohen and Frazzini demonstrate that lagged returns of economically linked customers predict supplier stock returns because investors process supply-chain links slowly. That directly motivates testing `DELL` (and upstream AI silicon leaders `NVDA` and `SMH`) as leading signals for `TSSI`.
5. **The OTC Twilight Zone and Rare Exchange Graduation — [Brüggemann, Kaul, Leuz, and Werner (2018)](../../docs/literature/otc-regulatory-regimes-market-quality.md):** Analyzing more than 10,000 U.S. OTC stocks in *The Review of Financial Studies*, Brüggemann et al. show that OTC tiers suffer thin liquidity, wide spreads, and severe crash risk, and that very few OTC entrants ever graduate to Nasdaq or NYSE. Their findings explain `TSSI`'s 19-year illiquidity, its `-0.179` lag-1 bid-ask bounce, and the severe **survivorship caveat** embedded in any full-history backtest of an OTC graduate.

---

## 4. The Statistical Profile: Variance Drag in Extreme Form

Running `scripts/ticker_profile.py TSSI` over `2005-09-29` through `2026-12-28` (`5,344` daily bars, `0` gaps > 7 days) reveals one of the most extreme return distributions in our entire equity store:

| Statistic | Full Sample (`2005-09-29`..`2026-12-28`) | Structural Interpretation |
| --- | ---: | --- |
| Annualized geometric return (CAGR) | +0.41% | Barely above zero despite a 1,037x trough-to-peak rally |
| Annualized volatility | 201.69% | Extreme OTC micro-cap swings + AI boom-bust cycle |
| Arithmetic Sharpe (over `DTB3`) | +0.62 ± 0.22 | Positive arithmetic drift crushed by $\frac{1}{2}\sigma^2$ variance drag |
| Max drawdown / recovery | -99.54% (3,120d) | 2007-09-05 to 2016-03-08 (\$0.03 low) |
| Skewness / Kurtosis | 15.95 / 475.77 | Extreme right-tail lottery jumps; massive fat tails |
| Hill tail $\alpha$ (lower / upper) | 1.78 ± 0.11 / 1.66 ± 0.10 | Both tails < 2.0 (theoretically infinite variance) |
| Lag-1 raw / abs autocorrelation | -0.179 / 0.192 | Strong OTC bid-ask bounce (SE 0.014) + vol clustering |
| Daily corr / $\beta$ vs `SPY` | 0.060 / 0.63 ± 0.10 | Near-zero daily market correlation across OTC years |
| Daily corr / $\beta$ vs `GLD` | 0.015 / 0.16 ± 0.13 | Statistically indistinguishable from zero correlation |

Look closely at the first three rows. How can a stock have an arithmetic Sharpe ratio of **`+0.62 ± 0.22`** over 21 years yet compound at just **`+0.41%`** per year? Because at `201.69%` annualized volatility, variance drag ($\frac{1}{2}\sigma^2$) consumes more than a hundred percentage points of annual arithmetic return. Buy-and-hold `TSSI` is a textbook demonstration that high arithmetic drift is worthless if volatility is left unmanaged.

Two more diagnostic features stand out:

- **Macro Condition Asymmetry:** In Condition 1 (`VIXCLS` calm, `T10Y2Y` positive; `42.1%` of days), `TSSI` averaged **`+0.940% ± 0.380%/d`** at `18.028%` daily standard deviation. In Condition 4 (high VIX, inverted curve; `8.0%` of days), it averaged **`-0.477% ± 0.335%/d`**.
- **Bid-Ask Bounce:** Lag-1 raw autocorrelation of **`-0.179`** is more than twelve standard errors below zero (`SE = 0.014`), while lag-5 drops to `-0.037` and lag-21 flips to `+0.030`. That sharp lag-1 negativity is the classic footprint of illiquid OTC closing prints bouncing between bid and ask.

---

## 5. Testing Ten Systematic Strategies on TSSI

We translated our literature review and statistical profile into ten distinct, pre-registered strategy specifications in `registry/strategies/tssi-*.yaml` and ran every one through `scripts/backtest.py` with realistic costs, volatility targeting, deflated Sharpe ratio (DSR) testing, Romano-Wolf StepM multiple-testing control, and post-publication out-of-sample (OOS) splits.

### Full Ten-Strategy Results Table

| Strategy | Horizon | Window (Bars) | Net CAGR | Vol | Sharpe | Sortino | Max DD | Benchmark (CAGR / SR / DD) | OOS Sharpe (vs BM) | DSR / StepM | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | --- | --- |
| `tssi-ai-rack-infra-stack` | Monthly | 1999–2026 (6,808) | +16.26% | 19.88% | +0.761 | +1.176 | -43.98% | 1/N: +23.72% / +0.645 / -89.72% | +1.350 vs +1.154 | Pass / Pass | **candidate** |
| `tssi-power-grid-infra-rotation` | Monthly | 1998–2026 (7,060) | +12.46% | 18.71% | +0.622 | +0.931 | -59.33% | 1/N: +11.85% / +0.453 / -90.81% | +1.135 vs +0.945 | Pass / Pass | **candidate** |
| `tssi-dell-supplier-switch` | Monthly | 2006–2026 (5,129) | +8.40% | 18.46% | +0.470 | +0.762 | -48.37% | 1/N: +2.53% / +0.614 / -99.23% | +0.781 vs +0.856 | Pass / Pass | **candidate** |
| `tssi-dell-customer-leadlag` | Monthly | 2016–2026 (2,530) | +8.86% | 17.11% | +0.460 | +0.727 | -22.56% | B&H: -100.0% / -0.404 / -100.0% | +0.618 vs -0.316 | Fail / Pass | rejected |
| `tssi-gld-microcap-gold-barbell` | Monthly | 2005–2026 (5,341) | +3.61% | 14.21% | +0.206 | +0.297 | -50.22% | 1/N: +10.18% / +0.505 / -83.33% | +0.307 vs +0.756 | Fail / Fail | rejected |
| `tssi-vol-managed-trend` | Monthly | 2006–2026 (5,129) | +3.09% | 15.12% | +0.184 | +0.285 | -44.08% | B&H: +0.07% / +0.646 / -99.39% | +0.600 vs +0.854 | Fail / Fail | rejected |
| `tssi-vix-curve-regime-gate` | Weekly | 2006–2026 (5,274) | +2.72% | 16.94% | +0.160 | +0.246 | -34.87% | B&H: +0.19% / +0.637 / -99.39% | +0.270 vs +0.748 | Fail / Fail | rejected |
| `tssi-nvda-capex-gate` | Monthly | 2006–2026 (5,274) | +2.04% | 18.34% | +0.118 | +0.185 | -44.96% | B&H: +0.19% / +0.637 / -99.39% | +0.227 vs +0.649 | Fail / Fail | rejected |
| `tssi-tlt-treasury-barbell` | Monthly | 2003–2026 (5,931) | +1.36% | 12.57% | +0.030 | +0.044 | -41.15% | 1/N: +6.49% / +0.435 / -78.91% | +0.340 vs +0.707 | Fail / Fail | rejected |
| `tssi-weekly-reversal-bounce` | Weekly | 2006–2026 (5,135) | -1.63% | 8.30% | -0.395 | -0.611 | -38.47% | B&H: +0.10% / +0.646 / -99.39% | -0.085 vs +0.824 | Fail / Fail | rejected |

---

### A. The Three DSR + StepM Survivors: Why Multi-Asset Rotation Won

Every single one of the three candidates puts `TSSI` inside a **multi-asset, volatility-targeted, dual-momentum rotation basket** alongside liquid peers in its own economic value chain:

1. **`tssi-ai-rack-infra-stack` (`+16.26%/yr`, `+0.761` Sharpe, `-43.98%` DD — candidate):** Rotating monthly into the top two of `[TSSI, DELL, NVDA, AVGO, ANET]` by 126-day return whenever 200-day trend is positive, scaled to `20%` volatility, delivered the highest Sharpe (`+0.761` vs `+0.645` for `1/N`), cut max drawdown in half (`-43.98%` vs `-89.72%`), passed both DSR and StepM, and **beat `1/N` out of sample after 2013 (`+1.350` vs `+1.154` Sharpe across 3,266 trading days)**. Why did it work? During `TSSI`'s 2007–2023 OTC winter, the 200-day absolute-momentum filter and top-2 selector kept capital in liquid compounders (`NVDA`, `AVGO`, `ANET`, `DELL`). When `TSSI` ignited in 2024–2025, it naturally rotated into a top-2 slot at capped `20%` volatility—harvesting the rack-integration boom without ever suffering the `-99.54%` collapse.
2. **`tssi-power-grid-infra-rotation` (`+12.46%/yr`, `+0.622` Sharpe, `-59.33%` DD — candidate):** Pairing `TSSI` with physical AI data-center power and silicon bottlenecks (`PWR`, `GRID`, `SMH`) actually **beat `1/N` buy-and-hold in raw CAGR (`+12.46%` vs `+11.85%`), Sharpe (`+0.622` vs `+0.453`), and drawdown (`-59.33%` vs `-90.81%`)**, while also winning out of sample after 2013 (`+1.135` vs `+0.945` Sharpe). Passing both DSR and StepM confirms that `TSSI`'s economic value is best harvested as one rotating spoke in a physical data-center infrastructure wheel.
3. **`tssi-dell-supplier-switch` (`+8.40%/yr`, `+0.470` Sharpe, `-48.37%` DD — candidate):** Directly operationalizing Dhaliwal et al. (2016), switching monthly between single-buyer supplier `TSSI` and anchor OEM `DELL` lifted geometric return by **587 bps/yr** over `1/N` (`+8.40%` vs `+2.53%`) and **1,162 bps/yr** over buy-and-hold (`-3.22%`), while slashing max drawdown from `-99.23%` to `-48.37%`. It passed both DSR and StepM, though post-2013 OOS Sharpe trailed `1/N` slightly (`+0.781` vs `+0.856`).

---

### B. The Seven Rejections: Four Sharp Empirical Lessons

The seven rejections are just as informative as the three winners—especially where they overturn patterns that worked cleanly on large-cap equities:

1. **The Anchor-Customer Lead-Lag Gate Worked Economically, Failed on Sample Length (`tssi-dell-customer-leadlag`):** Holding `TSSI` only when `DELL`'s 63-day return was positive produced **`+8.86%/yr`**, **`+0.460` Sharpe**, and **`-22.56%` max drawdown**—the shallowest drawdown in the entire 10-strategy suite! It passed both **StepM** and the post-publication OOS check (`+0.618` Sharpe). Why was it rejected? Because `DELL` was private from 2013 to 2016, limiting the joint test window to `2,530` trading days (`2016-12-02`..`2026-12-28`), which wasn't long enough to clear the strict DSR threshold. That makes Cohen-Frazzini customer gating on `DELL` a genuinely compelling live-monitoring hypothesis, not a debunked one—just one whose historical runway is too short for promotion.
2. **Why Gold and Treasury Barbells Broke on `TSSI` (`tssi-gld-microcap-gold-barbell` and `tssi-tlt-treasury-barbell`):** Across our earlier deep dives on `TXT`, `MSFT`, `VIG`, `VNQ`, and `SPYD`, pairing an equity 1-on-1 with `GLD` via dual momentum was one of our most reliable drawdown-crushing templates. On `TSSI`, it **failed badly**: `tssi-gld-microcap-gold-barbell` returned just `+3.61%/yr` (`+0.206` Sharpe, `-50.22%` DD) versus `+10.18%/yr` (`+0.505` Sharpe) for `1/N`, and `tssi-tlt-treasury-barbell` slumped to `+1.36%/yr` (`+0.030` Sharpe). **Why?** Raw 126-day return rankings do not adjust for volatility. A `200%`-volatility OTC micro-cap regularly posts random +40% to +80% six-month spikes that easily beat `GLD`'s steady +10% drift—tricking the selector into abandoning gold at the exact peak of an OTC noise burst right before `TSSI` mean-reverted. Lesson: *never pair a 200%-vol micro-cap 1-on-1 against a 15%-vol defensive asset using unnormalized raw return rankings.*
3. **Volatility Targeting Cures Variance Drag, Not Signal Quality (`tssi-vol-managed-trend`):** Scaling `TSSI` above its 200-day trend to `20%` volatility raised geometric CAGR by **+302 bps/yr** over buy-and-hold (`+3.09%` vs `+0.07%`) and slashed max drawdown from **`-99.39%` to `-44.08%`**. That confirms the variance-drag arithmetic directly. Yet `+0.184` Sharpe is far too weak to clear DSR or StepM because a standalone trend rule on a 19-year OTC stock still eats repeated false breakouts.
4. **Macro Gates, Upstream Semiconductor Gates, and Bid-Ask Bounce Reversals All Failed (`tssi-vix-curve-regime-gate`, `tssi-nvda-capex-gate`, `tssi-weekly-reversal-bounce`):**
   - `tssi-vix-curve-regime-gate` (`+2.72%/yr`, `+0.160` SR) cut drawdown to `-34.87%` but bled on weekly rebalancing across OTC noise.
   - `tssi-nvda-capex-gate` (`+2.04%/yr`, `+0.118` SR) suffered a classic regime mismatch: `TSSI` only became an AI GPU rack-integration play in 2023–2024, so gating it on `NVDA` and `SMH` back to 2006 imposed an irrelevant semiconductor filter across 17 years of legacy facilities maintenance.
   - `tssi-weekly-reversal-bounce` (`-1.63%/yr`, `-0.395` SR) was the worst performer in the suite, decisively proving that `TSSI`'s `-0.179` lag-1 negative autocorrelation is untradable OTC bid-ask bounce rather than a harvestable weekly mean-reversion edge.

---

## 6. Practical Takeaways and What to Watch in 2027

Three concrete conclusions emerge from putting `TSSI` through the full research and backtest pipeline:

- **Never trade `TSSI` standalone—or rank it unnormalized against low-vol hedges.** Standalone buy-and-hold (`+0.41%/yr`, `-99.54%` DD) and all five single-ticker rules failed DSR. Even zero-correlation `GLD` and `TLT` barbells failed because `TSSI`'s `200%` volatility hijacks raw-return momentum selectors.
- **If you own `TSSI` systematically, embed it inside a liquid AI infrastructure stack.** All three DSR + StepM candidates (`tssi-ai-rack-infra-stack`, `tssi-power-grid-infra-rotation`, `tssi-dell-supplier-switch`) surrounded `TSSI` with liquid economic peers (`DELL`, `NVDA`, `AVGO`, `ANET`, `PWR`, `GRID`, `SMH`) under volatility targeting. That structure keeps capital productive during multi-year micro-cap droughts while allowing `TSSI` to contribute during genuine AI build-out surges.
- **Respect the OTC survivorship seam and 2027 operating leverage.** Because `4,814` of `5,344` bars come from a thinly traded OTC era (`\$8,728`/day median volume), treat full-history backtests as an upper bound on historical tradability. Looking into Q1 2027, the FY2026 Form 10-K (expected March 2027) will test three critical fundamentals: whether TSS hit its raised **\$21M–\$23M** FY2026 Adjusted EBITDA target, how the fixed overhead of its new **380,000 sq ft** seven-year Georgetown lease affects margins if Dell's AI rack cadence pauses, and whether customer concentration budges below `99%`.
