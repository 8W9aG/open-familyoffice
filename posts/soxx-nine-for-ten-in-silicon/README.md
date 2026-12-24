# Nine for Ten in Silicon, Two StepM Winners, and Why Equipment Beat the AI King: A Deep Dive on SOXX

Published 2026-12-24 · Data through 2026-12-23 · 6,400 daily bars · 4 literature reviews · 10 pre-registered strategies

## Why a Sector ETF Changes the Game

In our previous deep dive on Coca-Cola (`KO`), sixty-five years of steady compounding produced three passing strategies and zero ways to beat buy-and-hold. Single-name equities carry idiosyncratic earnings gaps, wider spreads, and persistent dividend drift that punish cash-gated rules.

The **iShares Semiconductor ETF (`SOXX`)** sits at the opposite end of the equity spectrum. Launched by BlackRock on July 10, 2001, `SOXX` tracks the 30 largest U.S.-listed semiconductor companies in the modified market-cap-weighted NYSE Semiconductor Index (`ICESEMIT`), capping the top five holdings at 8% each and remaining holdings at 4% at quarterly rebalances. It charges a 0.33% expense ratio, trades with a **1-bp (0.01%) 30-day median bid-ask spread**, and holds roughly \$38B–\$48B in assets after its November 5, 2026 3-for-1 split.

Over 25.5 years (`2001-07-13` to `2026-12-23`, 6,400 daily bars), `SOXX` delivered **+12.85% per year** at **34.17% annualized volatility** (Sharpe **0.47 ± 0.20** over `DTB3`) — edging out `QQQ` (+12.21%/yr) and beating `SPY` (+9.25%/yr), while trailing its more concentrated 20%-capped peer `SMH` (+13.20%/yr). Yet that headline number hides a brutal **−70.21% maximum drawdown** from `2001-08-02` to `2008-11-20` that took **1,910 trading days (7.6 years)** to recover, followed by a violent Q4 2026 drawdown (**−24.37%** in 60 sessions at **73.36% annualized volatility**).

That combination — a **1-bp execution spread**, **34.17% annualized volatility**, and **multi-year cyclical busts** — is the exact environment where systematic risk management and relative-strength rotation have room to work. To test that hypothesis without hindsight bias, we registered `SOXX` in our store, reviewed four foundational academic papers on ETFs, wrote a full ticker profile (`docs/tickers/SOXX.md`), and pre-registered and backtested **ten distinct strategies** across 25 years of daily data.

**The headline verdict:** **9 of 10 strategies passed our Deflated Sharpe Ratio gate (DSR >= 0.95) as `candidate`**, and **2 of 10 beat their passive benchmarks on net Sharpe while clearing StepM** (`soxx-qqq-relative-momentum` at Sharpe **+0.598** vs. buy-and-hold **+0.526**, and `soxx-equity-bond-risk-parity` at Sharpe **+0.578** vs. `1/N` **+0.507**). Even more striking: the **only** strategy rejected out of all ten was the one that used `NVDA` as a breadth gate, while upstream wafer-fab equipment confirmation (`AMAT` + `LRCX`) sailed through with a +0.200 Sharpe advantage.

---

## 1. Anatomy of `SOXX`: Four Eras and Three Statistical Signatures

Unlike a 65-year defensive staple (`KO`, 22.74% vol, 0.55 `SPY` beta), `SOXX` is a high-beta cyclical engine (**1.38 ± 0.04** Newey-West beta to `SPY`, daily correlation **0.768**). Its 25.5-year history divides cleanly into four macro-capex regimes:

| Era | Sessions | Total Return | Annualized (CAGR) | Annual Volatility | Max Drawdown |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2001–2008 Lost Decade | 1,877 | −60.23% | −11.64% | 38.61% | −70.21% |
| 2009–2019 Mobile & Cloud Expansion | 2,768 | +858.10% | +22.84% | 25.39% | −30.50% |
| 2020–2022 Pandemic & Rate Shock | 756 | +39.95% | +11.86% | 40.27% | −45.75% |
| 2023–2026 AI Capex Boom | 998 | +283.67% | +40.43% | 40.98% | −43.44% |
| *2026 YTD (through Dec 23)* | *247* | *+43.05%* | *+44.09%* | *56.25%* | *−43.44%* |
| *2026 Q4 (Oct 1 – Dec 23)* | *60* | *−24.37%* | *−69.06%* | *73.36%* | *−37.20%* |

Three statistical properties stand out in `scripts/ticker_profile.py SOXX`:

1. **ETF-driven negative lag-1 autocorrelation (−0.057, Bartlett SE 0.013).** At −4.4 standard errors, `SOXX`'s next-day reversal is not noise. It is the exact footprint of ETF arbitrage transmitting non-fundamental liquidity shocks into underlying stocks and snapping back.
2. **Massive volatility clustering and regime asymmetry.** Lag-1, lag-5, and lag-21 absolute-return autocorrelations are **0.233**, **0.258**, and **0.193**. Across our four `(VIXCLS, T10Y2Y)` market conditions, calm low-VIX regimes (Condition 1, 40.9% of days) average **+0.124% ± 0.030%/day** at 1.510% daily std, whereas high-VIX regimes post **negative** daily means at more than double the volatility: Condition 3 (inverted curve + high VIX, 2.7% of days) averages **−0.331% ± 0.267%/day** at 3.527% std, and Condition 4 (12.8% of days) averages **−0.069% ± 0.115%/day** at 3.279% std.
3. **Lighter tails than single-name chips, tighter links to equipment than to `NVDA`.** `SOXX`'s daily kurtosis is **7.02** (skew **+0.06**, Hill lower α **3.06**, upper α **2.83**), far tamer than single-name chipmakers (`AMD`, `MU`, `WDC`, `STX`) because 30-name diversification washes out firm-specific blowups. Yet look at constituent correlations with `SOXX`:

| Ticker / Benchmark | Full-Sample Corr | 2026 Corr | Overlap Notes |
| --- | ---: | ---: | --- |
| `SMH` (VanEck Semi ETF) | +0.972 | +0.984 | `SOXX` 12.87%/yr vs. `SMH` 13.20%/yr (2001–2026) |
| `QQQ` (Nasdaq-100 ETF) | +0.866 | +0.903 | `SOXX` 12.87%/yr vs. `QQQ` 12.21%/yr (2001–2026) |
| `SPY` (S&P 500 ETF) | +0.768 | +0.769 | Beta **1.38 ± 0.04** (`SPY` 9.25%/yr) |
| `TLT` (20+ Yr Treasury ETF) | −0.232 | −0.015 | Flight-to-safety hedge weakened in 2026 |
| `AMAT` (Applied Materials) | +0.859 | +0.892 | Highest single-stock correlation full sample |
| `LRCX` (Lam Research) | +0.849 | +0.909 | Highest single-stock correlation in 2026 |
| `TXN` (Texas Instruments) | +0.821 | +0.742 | Broad analog/industrial silicon proxy |
| `AVGO` (Broadcom) | +0.746 | +0.728 | Top `SOXX` weight (~8–9%) |
| `INTC` (Intel) | +0.745 | +0.792 | Legacy IDM bellwether |
| `MU` (Micron Technology) | +0.733 | +0.848 | Memory cycle amplified in 2026 |
| `NVDA` (NVIDIA) | +0.732 | +0.669 | High idiosyncratic AI & governance dispersion |
| `AMD` (Advanced Micro Devices) | +0.663 | +0.851 | Converged sharply toward sector beta in 2026 |

Wafer-fab equipment makers (`AMAT`, `LRCX`) sell tools to every foundry and memory fab on earth, so they track `SOXX` at **+0.85 to +0.91**. `NVDA`, despite dominating headlines, sits at **+0.732** full sample and **+0.669** in 2026 because its idiosyncratic AI monopoly and corporate-governance swings diverge from the 30-stock basket.

---

## 2. What Q4 2026 Taught Us in Real Time

Q4 2026 was a stress test of every mechanism in the ETF literature. After peaking at **\$217.86** on June 22, 2026, `SOXX` plunged **−24.37%** in Q4 at **73.36% annualized volatility**, closing at **\$143.13** on December 23:

- **2026-10-30 (−8.24%, −6.47% vs. `SPY`):** Late-October AI capex valuation repricing across megacap semiconductors.
- **2026-11-05 (−12.15%, −7.74% vs. `SPY`):** `SOXX`'s 3-for-1 split took effect at the open directly into an AI-spending drawdown.
- **2026-11-20 (−10.55%, −6.91% vs. `SPY`):** `NVDA` plunged amid sudden CEO governance turmoil and delayed 10-Q worries.
- **2026-11-23 (+13.63%, +8.92% vs. `SPY`):** `NVDA` staged a massive relief rally on CEO Jensen Huang's reinstatement.
- **2026-12-17 (+8.73%, +5.42% vs. `SPY`):** `MU` posted blowout Q1 FY27 results, an \$8.5B Apple U.S. memory agreement, and a \$19B buyback.
- **2026-12-22 (−4.68%, −4.30% vs. `SPY`):** Following unanimous Senate passage, the U.S. House passed the *Export Controls Modernization Act of 2026* 331–0 late December 21, tightening AI chip tracking and lithography servicing rules.

Even inside a 30-name capped ETF, single-week swings exceeded 10% in both directions. That makes volatility management and trend discipline essential.

---

## 3. Four Pillars from the ETF Literature

We added four new peer-reviewed literature reviews to `docs/literature/` to anchor our strategy designs:

1. **Ben-David, Franzoni & Moussawi (2018, *Journal of Finance*)** — [`etf-volatility-arbitrage`](../../docs/literature/etf-volatility-arbitrage.md): A one-standard-deviation rise in ETF ownership increases daily stock volatility by ~16% because ETF arbitrage propagates non-fundamental liquidity shocks into constituents, creating negative short-horizon autocorrelation. Directly explains `SOXX`'s −0.057 lag-1 autocorrelation and motivates `soxx-lag1-etf-reversion` and `soxx-vix-trend-vol-target`.
2. **Huang, O'Hara & Zhong (2021, *Review of Financial Studies*)** — [`industry-etfs-informed-trading`](../../docs/literature/industry-etfs-informed-trading.md): Hedge funds short industry ETFs to strip out sector beta while buying individual member stocks ahead of positive earnings surprises, reducing post-earnings-announcement drift. Motivates `soxx-nvda-breadth-confirmation` and `soxx-wfe-equipment-lead`.
3. **Ben-David, Franzoni, Kim & Moussawi (2023, *Review of Financial Studies*)** — [`etf-competition-for-attention`](../../docs/literature/etf-competition-for-attention.md): Specialized and thematic ETFs launch into attention-driven overvaluation and lose ~30% in risk-adjusted terms over their first five years. Matches `SOXX`'s 2001–2008 lost decade and motivates `soxx-qqq-relative-momentum` and `soxx-smh-concentration-rotation`.
4. **Israeli, Lee & Sridharan (2017, *Review of Accounting Studies*)** — [`etf-dark-side-information`](../../docs/literature/etf-dark-side-information.md): Higher ETF ownership raises constituent return synchronicity and lowers firm-specific price informativeness, explaining why chip stocks move together at +0.85 to +0.91 correlation in 2026 and why trading the liquid 1-bp ETF with sector-wide signals avoids single-stock spread drag.

---

## 4. The 10-Strategy Scoreboard

Every strategy below was pre-registered in `registry/strategies/soxx-*.yaml` and evaluated by our full harness (`scripts/backtest.py`) with 1-bp `SOXX` spreads, UK capital gains and dividend tax, a one-day backfill delay, a 20% annualized volatility target (63-day window), and three-month Treasury bills (`DTB3`) when out of the market.

| Strategy | Verdict | StepM | Span (Days) | Net CAGR | Vol | Net Sharpe | Max DD | Time In | DSR | OOS Sharpe | Benchmark (Sharpe / DD) |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `soxx-qqq-relative-momentum` | **candidate** | **PASS** | 2002–2026 (6,271) | +9.16% | 14.05% | **+0.598** | −29.60% | 48.2% | **0.999** | +0.731 | B&H (+0.526 / −69.06%) |
| `soxx-equity-bond-risk-parity` | **candidate** | **PASS** | 2002–2026 (6,263) | +10.37% | 18.07% | **+0.578** | −41.68% | 84.1% | **0.998** | +0.803 | 1/N (+0.507 / −51.26%) |
| `soxx-smh-concentration-rotation` | **candidate** | fail | 2001–2026 (6,470) | +8.78% | 17.55% | +0.496 | −39.39% | 67.8% | 0.994 | +0.606 | 1/N (+0.514 / −72.98%) |
| `soxx-yield-curve-cycle` | **candidate** | fail | 2002–2026 (6,271) | +7.93% | 15.48% | +0.479 | −36.25% | 58.7% | 0.992 | +0.690 | B&H (+0.526 / −69.06%) |
| `soxx-wfe-equipment-lead` | **candidate** | fail | 2001–2026 (6,333) | +7.18% | 14.58% | +0.458 | −29.08% | 53.3% | 0.989 | +0.786 | B&H (+0.529 / −69.06%) |
| `soxx-dollar-headwind-regime` | **candidate** | fail | 2006–2026 (5,209) | +5.89% | 11.73% | +0.413 | −23.18% | 36.6% | 0.970 | +0.565 | B&H (+0.630 / −66.87%) |
| `soxx-vix-trend-vol-target` | **candidate** | fail | 2002–2026 (6,194) | +7.03% | 16.48% | +0.395 | −47.07% | 66.4% | 0.975 | +0.917 | B&H (+0.537 / −66.87%) |
| `soxx-rate-relief-regime` | **candidate** | fail | 2002–2026 (6,271) | +5.32% | 11.39% | +0.379 | −39.88% | 30.6% | 0.971 | +0.595 | B&H (+0.526 / −69.06%) |
| `soxx-lag1-etf-reversion` | **candidate** | fail | 2002–2026 (6,198) | +5.26% | 11.67% | +0.377 | −25.66% | 28.2% | 0.969 | **+0.920** | B&H (+0.549 / −66.87%) |
| `soxx-nvda-breadth-confirmation` | **rejected** | fail | 2001–2026 (6,333) | +4.42% | 14.80% | +0.258 | −30.72% | 56.0% | 0.902 | +0.554 | B&H (+0.529 / −69.06%) |

---

## 5. Five Empirical Lessons from the Sweep

### 1. Relative Momentum Against `QQQ` Is the Cleanest Way to Own `SOXX`

`soxx-qqq-relative-momentum` is the standout winner of the entire study: **Sharpe +0.598** (DSR **0.999**, **StepM PASS**), beating buy-and-hold `SOXX` (+0.526) by **+0.072 Sharpe** while cutting maximum drawdown from **−69.06% to −29.60%** — a **39.5 percentage-point** reduction — and spending only **48.2%** of days in the market.

Why did `SOXX > QQQ` work so well where unconditional trend or macro gates fell short? Because Ben-David et al. (2023) are right about specialized ETFs: semiconductors go through multi-year periods where they lag broad technology (2002–2008, 2011–2013, 2022). Requiring `SOXX` to beat `QQQ` over 126 trading days while in an absolute uptrend automatically keeps the book in T-bills during semiconductor-specific gluts and puts it back to work the moment silicon leadership returns.

### 2. `SOXX` + `TLT` Dual Momentum Beat `1/N` and Cleared StepM

`soxx-equity-bond-risk-parity` rotated monthly into whichever of `SOXX` or `TLT` had the higher positive 126-day return (scaled to 20% vol), earning **+10.37%/yr** at **18.07% vol** (**Sharpe +0.578**, DSR **0.998**, **StepM PASS**, post-2009 OOS **+0.803**). It beat equal-weight `{SOXX, TLT}` (+0.507 Sharpe, −51.26% DD) by **+0.071 Sharpe** with 9.6 percentage points less drawdown.

Crucially, adding the absolute-momentum cash gate (`return > 0`) solved the 2022 inflation trap: when both `SOXX` and `TLT` fell simultaneously in 2022, the rule rotated into three-month Treasury bills instead of forcing capital into a falling bond hedge.

### 3. Upstream Equipment (`AMAT` + `LRCX`) Crushed the AI King (`NVDA`)

The sharpest controlled experiment in our sweep was comparing two identical weekly 63-day breadth gates over the exact same 6,333 trading days (`2001-10-23` to `2026-12-23`):

- **`soxx-wfe-equipment-lead` (`AMAT > 0` and `LRCX > 0`):** **candidate**, +7.18%/yr, **Sharpe +0.458**, DD **−29.08%**, DSR **0.989**, post-2014 OOS **+0.786**.
- **`soxx-nvda-breadth-confirmation` (`NVDA > 0` and `SOXX > 0`):** **rejected**, +4.42%/yr, **Sharpe +0.258**, DD **−30.72%**, DSR **0.902**, post-2016 OOS **+0.554**.

This is a textbook lesson in hindsight bias. Judging from 2023–2026, `NVDA` looks like the obvious barometer of the semiconductor universe. Across 25 years, however, `NVDA` spent more than a decade as a choppy graphics-chip stock with idiosyncratic drawdowns that repeatedly whipsawed `SOXX` out of healthy sector uptrends. Wafer-fab equipment makers (`AMAT`, `LRCX`) sit upstream of every fab and memory maker, making them a cleaner 25-year silicon capex thermometer by **+0.200 Sharpe**.

### 4. Short-Term ETF Reversal and VIX-Trend Exploded Out of Sample After 2015

Two rules grounded directly in Ben-David, Franzoni & Moussawi (2018) posted ordinary full-sample Sharpes (+0.377 and +0.395) because of 2002–2008 whipsaws, yet delivered the **two highest post-sample Sharpes of the entire sweep**:

- **`soxx-lag1-etf-reversion`** (buy 5-day dips in a 200-day uptrend): **+0.920 Sharpe post-2015**, −25.66% max DD, invested only **28.2%** of days.
- **`soxx-vix-trend-vol-target`** (200-day trend + `VIXCLS < 30`): **+0.917 Sharpe post-2015**, −47.07% max DD.

That post-2015 regime shift aligns directly with the explosion in ETF ownership and leveraged semiconductor ETFs (`SOXL`/`SOXS`) over the past decade, which amplified both short-horizon arbitrage reversals and volatility clustering.

### 5. `SOXX` vs. `SMH` Rotation Adds Almost Nothing Over `1/N`

`soxx-smh-concentration-rotation` cleared DSR (0.994, Sharpe +0.496, DD −39.39% vs. −72.98%), but trailed equal-weight `{SOXX, SMH}` (+0.514) and failed StepM. With a **+0.972** daily correlation (+0.984 in 2026), `SOXX` and `SMH` are nearly the same risk factor. Almost all of the strategy's drawdown reduction came from the 200-day cash gate, not from switching between an 8%-capped and a 20%-capped chip ETF.

---

## 6. Bottom Line: How to Use `SOXX` in a Portfolio

Compared with our earlier single-name deep dives (`KO`, `XOM`, `PBR`, `WDC`, `STX`, `AMD`, `MU`), **`SOXX` is the cleanest systematic trading vehicle we have tested in equities**:

1. **Avoid unconditional buy-and-hold if you cannot stomach 70% drawdowns and seven-year recoveries.** `SOXX`'s 2001–2008 lost decade and Q4 2026 −24.37% air pocket show that silicon cycles remain unforgiving.
2. **Pair `SOXX` with relative-strength (`soxx-qqq-relative-momentum`) or cross-asset dual momentum (`soxx-equity-bond-risk-parity`).** Both cleared DSR >= 0.998, beat their passive benchmarks on net Sharpe after spreads and UK tax, and passed StepM.
3. **Trust upstream breadth (`AMAT`/`LRCX`) over single-stock heroes (`NVDA`).** Over multi-decade samples, capital-equipment breadth beats yesterday's or today's hottest chip designer.
4. **Watch the modern ETF microstructure.** Post-2015, both `soxx-lag1-etf-reversion` (+0.920 OOS Sharpe) and `soxx-vix-trend-vol-target` (+0.917 OOS Sharpe) reflect an ETF market increasingly shaped by arbitrage flows and volatility spikes.
