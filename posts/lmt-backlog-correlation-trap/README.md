# The \$292 Billion Backlog and the Correlation Trap: 64 Years of Lockheed Martin (LMT)

Lockheed Martin (`LMT`) sits at the center of U.S. defense procurement: a \$144.3 billion prime contractor generating 72% of its \$75.05 billion in FY2025 revenue from the U.S. government, sitting on a record \$292.0 billion backlog in Q3 2026, and compounding at +13.30% per year since the 1995 Lockheed–Martin Marietta merger with a 0.54 Newey-West beta to `SPY`. Across ten systematic strategies tested on daily history running up to 64 years (`1962-11-02` through `2026-12-24`), nine earned `candidate` verdicts and five cleared StepM multiple-testing control. Yet only one strategy—`lmt-ba-defense-vs-commercial-aero` (+11.96%/yr, Sharpe +0.454 vs +0.353 for `1/N`, max drawdown −61.41% vs −92.03%, post-2013 OOS Sharpe +0.743 vs +0.504)—beat equal weight both full-sample and out-of-sample. Meanwhile, switching between `LMT` and its closest defense peer `GD` (0.66 correlation) failed outright (`lmt-gd-defense-prime-duel`, **rejected**, Sharpe +0.198 vs +0.357, DSR 0.944), and timing `LMT`/`SPY` with FRED's daily Economic Policy Uncertainty index (`USEPUINDXD`) trailed static 50/50 by 25 basis points of Sharpe (+0.376 vs +0.628).

## 1. Sovereign Cash Flows and the 1995 Merger Split

Lockheed Martin is not an ordinary industrial cyclical. Under Chairman, President, and CEO James D. Taiclet (former U.S. Air Force C-141B pilot who led American Tower from \$2 billion to over \$100 billion in market value before becoming Lockheed Martin CEO in June 2020) and CFO Evan T. Scott (a 26-year company veteran appointed in April 2025), the company operates four hardware and systems franchises reported in its FY2025 Form 10-K (\$75.05 billion total sales):

1. **Aeronautics (\$30.26 billion, 40.3% of sales):** Anchored by the F-35 Lightning II fighter program (43 aircraft delivered in Q3 2026, 1,387 cumulative) alongside C-130 transport and F-16 sustainment.
2. **Rotary and Mission Systems (\$17.31 billion, 23.1%):** Sikorsky helicopters, Aegis naval combat systems, and radar/sensor suites.
3. **Missiles and Fire Control (\$14.45 billion, 19.3%):** The fastest-growing division in 2026 (+24% year-over-year in Q3), producing PAC-3 MSE interceptors, THAAD, GMLRS, and PrSM precision munitions.
4. **Space (\$13.03 billion, 17.4%):** Missile-warning satellites, strategic deterrence systems, and national-security space launch payloads.

In Q3 2026 (reported `2026-10-22`, sending `LMT` up +6.96% or +8.14% over `SPY`), sales rose 11% year-over-year to \$20.7 billion, diluted EPS reached \$7.97, free cash flow hit \$3.0 billion, and total backlog jumped 27% sequentially to a record **\$292.0 billion**—a roughly 4.0x book-to-bill ratio propelled by a \$52.5 billion multi-year PAC-3 MSE interceptor award. Management raised FY2026 guidance for the second straight quarter to \$80.0–\$82.0 billion in revenue, \$30.35–\$30.75 in EPS, and \$7.8–\$8.0 billion in free cash flow. Two weeks earlier, on `2026-10-09`, the board raised the quarterly dividend 4.3% to \$3.60 per share (\$14.40 annualized, ~2.30% yield at the `2026-12-24` close of \$624.79), marking 24 consecutive years of dividend increases.

One critical data-hygiene fact governs any 64-year backtest of `LMT`. Our `yahoo-finance` series spans 16,354 trading days from `1962-01-02` to `2026-12-24`, recording a **1.63 split factor on `1995-03-16`**. That 1.63 ratio was not an ordinary stock split: on March 15, 1995, shareholders approved the \$10 billion merger of equals between Lockheed Corporation and Martin Marietta Corporation, exchanging each Lockheed share for 1.63 Lockheed Martin shares (and Martin Marietta 1-for-1). Every bar prior to `1995-03-16`—including the catastrophic **−95.23% drawdown from `1967-07-18` to `1973-12-28`** during Lockheed Corporation's L-1011 TriStar and C-5A near-bankruptcy crisis—belongs to pre-merger Lockheed Corporation.

## 2. Three Papers Behind Sovereign Defense Returns

To ground our ten systematic rules, we reviewed three foundational papers in `docs/literature/` (including closing open literature issue `#4275`):

- **Measuring Economic Policy Uncertainty ([Baker, Bloom and Davis, 2016](../../docs/literature/measuring-economic-policy-uncertainty.md), *QJE*):** Constructs the monthly and daily newspaper-based Economic Policy Uncertainty indices—including FRED's `USEPUINDXD`—and documents that policy uncertainty raises stock volatility and depresses investment specifically in government-dependent sectors like defense. Crucially for backtesting, ALFRED's first real-time vintage for `USEPUINDXD` is `2014-03-27`; earlier values reflect revised historical archives, and newspaper counts frequently lag market drawdowns.
- **Government Spending, Political Cycles, and the Cross Section of Stock Returns ([Belo, Gala and Li, 2013](../../docs/literature/government-spending-political-cycles.md), *JFE*):** Maps BEA Input-Output tables to measure industry revenue dependence on U.S. federal spending and reports up to a +6.9%/yr return spread across U.S. presidential cycles. With 72% U.S. government revenue (63% DoD), `LMT` sits at the extreme top of this exposure spectrum—though fewer than twenty post-war presidential cycles make low-frequency political-cycle timing fragile out of sample.
- **Identifying Government Spending Shocks: It's All in the Timing ([Ramey, 2011](../../docs/literature/identifying-government-spending-shocks.md), *QJE*):** Proves using narrative defense-news shocks (1939–2008) and Survey of Professional Forecasters defense forecast errors (1969–2008) that markets anticipate military buildups long before outlays hit national accounts (yielding fiscal multipliers of 0.6 to 1.2). That anticipation explains why `LMT` reprices immediately on conflict headlines and multi-year contract awards rather than lagging quarterly GDP releases.

These sit alongside existing reviews of [Caldara and Iacoviello (2022)](../../docs/literature/measuring-geopolitical-risk.md) on geopolitical risk and [Frazzini and Pedersen (2014)](../../docs/literature/betting-against-beta.md) on low-beta equities.

## 3. Sixty-Four Years of Tape: Pre-Merger Trauma vs. Modern Compounding

Our `scripts/ticker_profile.py LMT` run through `2026-12-24` and post-1995 decomposition highlight how dramatically Lockheed Martin's risk profile transformed after the 1995 merger:

| Metric | Full History (`1962-01-02`..`2026-12-24`) | Post-Merger (`1995-03-16`..`2026-12-24`) |
|---|---:|---:|
| Trading days | 16,354 | 7,998 |
| Annualized total return | +10.75% | +13.30% |
| Annualized volatility | 34.69% | 26.06% |
| Sharpe ratio (over `DTB3`) | 0.34 ± 0.12 | — |
| Maximum drawdown | −95.23% (`1967-07-18`..`1973-12-28`) | −70.23% (`1998-03-20`..`2000-03-14`) |
| `SPY` correlation / Newey-West beta | 0.388 / 0.54 ± 0.03 | — |
| `AGG` correlation / Newey-West beta | −0.043 / −0.19 ± 0.16 | — |
| `GLD` / `BTC-USD` correlation | 0.036 / 0.066 | — |
| Skew / Kurtosis / Hill `α` (lower / upper) | 0.72 / 15.07 / 2.60 / 2.20 | — |
| 2026 YTD / Q4 2026 total return | +32.30% / +23.42% | +32.30% / +23.42% |
| 252-day median volume / dollar volume | 1.24M shares / \$697.3M | 1.24M shares / \$697.3M |

Four distributional properties stand out:

1. **Unusually heavy right tail:** Positive daily skew (`0.72`) and a heavier upper Hill tail exponent (`2.20` vs `2.60` lower) reflect sudden upside repricings on conflict escalations, merger announcements, and multi-billion-dollar defense awards.
2. **Positive mean return in turbulent markets:** Across our four `VIXCLS`/`T10Y2Y` market conditions, `LMT` earned +0.111%/day in condition 1 (calmest), +0.068% in condition 2, −0.003% in condition 3, and **+0.050%/day** in condition 4 (most turbulent).
3. **Classic low-beta diversifier:** A `0.54` beta to `SPY` and near-zero correlations to `AGG` (−0.043), `GLD` (0.036), and `BTC-USD` (0.066) make `LMT` one of the least market-bound large-cap equities in the S&P 100.
4. **Conflict-driven news anger:** In Q4 2026 (`scripts/ticker_news.py LMT`, 74 days through `2026-12-13`), `LMT` logged 3,492 GDELT mentions (5.1 per 10,000 articles) with 10.32 anger words and 7.87 sadness words per 1,000 words—reflecting military-conflict reporting rather than corporate distress. Meanwhile, `sec-insiders` (CIK `936468`) shows routine executive selling over 20 years (116 sell days totaling \$647.90M vs 14 buy days totaling \$4.29M), with minimal 2026 activity (\$0.00M buys, \$0.12M sells).

## 4. Ten Systematic Strategies Tested Through December 2026

We designed ten pre-registered strategies spanning five economic hypotheses: policy-uncertainty timing (`USEPUINDXD`), low-beta equity/growth barbells (`SPY`, `QQQ`), geopolitical/fiscal cross-asset barbells (`GLD`, `TLT`), aerospace-and-defense peer rotations (`GD`, `RTX`, `BA`, and the 4-prime stack), and standalone volatility-managed trend (`VIXCLS < 25`). Every strategy ran sequentially through `scripts/backtest.py` with realistic IBKR commissions, SEC quoted spreads (2.38 bps for `LMT`), and three-month Treasury bills (`DTB3`) when out of market.

| Strategy | Span | Net CAGR | Vol | Net Sharpe | Bench Sharpe | Max DD (vs Bench) | OOS Sharpe (vs Bench) | StepM | Verdict |
|---|---|---:|---:|---:|---:|---:|---:|:---:|---|
| `lmt-vix-vol-managed-trend` | 1990–2026 | +8.62% | 13.23% | **+0.493** | +0.536 (B&H) | −41.86% (−70.43%) | +0.208 (+0.604) | Yes | candidate |
| `lmt-ba-defense-vs-commercial-aero` | 1962–2026 | **+11.96%** | 18.52% | **+0.454** | +0.353 (`1/N`) | −61.41% (−92.03%) | **+0.743** (+0.504) | **Yes** | candidate |
| `lmt-gld-geopolitical-barbell` | 1962–2026 | +9.72% | 13.46% | +0.413 | +0.296 (`1/N`) | −37.70% (−95.31%) | +0.773 (+0.866) | Yes | candidate |
| `lmt-epu-policy-uncertainty-shield` | 1993–2026 | +8.54% | 23.63% | +0.376 | +0.628 (`1/N`) | −65.71% (−50.72%) | +0.580 (+0.894) | No | candidate |
| `lmt-rtx-missiles-vs-engines-duel` | 1962–2026 | +9.89% | 18.26% | +0.350 | +0.368 (`1/N`) | −61.98% (−87.93%) | +0.671 (+0.685) | No | candidate |
| `lmt-spy-low-beta-defense-switch` | 1962–2026 | +8.52% | 13.85% | +0.339 | +0.294 (`1/N`) | **−35.20%** (−95.31%) | +0.541 (+0.920) | Yes | candidate |
| `lmt-qqq-defense-vs-growth-barbell` | 1962–2026 | +8.93% | 17.36% | +0.322 | +0.305 (`1/N`) | −43.17% (−95.31%) | +0.522 (+1.035) | Yes | candidate |
| `lmt-defense-stack-rotation` | 1962–2026 | +9.22% | 18.38% | +0.313 | +0.407 (`1/N`) | −80.52% (−84.33%) | +0.631 (+0.612) | No | candidate |
| `lmt-tlt-fiscal-duration-barbell` | 1962–2026 | +7.48% | 13.36% | +0.263 | +0.268 (`1/N`) | −48.50% (−95.31%) | +0.460 (+0.661) | No | candidate |
| `lmt-gd-defense-prime-duel` | 1962–2026 | +6.70% | 17.78% | +0.198 | +0.357 (`1/N`) | −73.46% (−90.13%) | +0.620 (+0.756) | No | **rejected** |

## 5. Five Structural Lessons From the Backtests

### 1. The Correlation Trap: Why `LMT`/`BA` Won and `LMT`/`GD` Failed

Compare the three aerospace-and-defense duels side by side. As peer correlation falls, dual-momentum switching goes from destructive whipsaw to genuine out-of-sample alpha:

- **`LMT` vs `GD` (0.66 daily correlation):** **Rejected.** Switching every month on 126-day returns destroyed 5.26 percentage points of annual return (+6.70% vs +11.96% for `1/N`), cut Sharpe nearly in half (+0.198 vs +0.357), and failed DSR (`0.944 < 0.95`). Because both firms share the same Pentagon budget cycle, relative strength reverses on quarterly contract noise.
- **`LMT` vs `RTX` (0.56 correlation):** Narrowly trailed `1/N` (+0.350 vs +0.368 Sharpe, +9.89% vs +11.85% CAGR) and failed StepM, though it trimmed max drawdown by 26 percentage points.
- **`LMT` vs `BA` (0.40 correlation):** **The clear winner of the entire suite.** `lmt-ba-defense-vs-commercial-aero` beat `1/N` on CAGR (+11.96% vs +11.55%), full-sample Sharpe (+0.454 vs +0.353), max drawdown (−61.41% vs −92.03%), StepM, **and** post-2013 out-of-sample Sharpe (**+0.743 vs +0.504**, passing `after the source` with an exposure null `p = 0.084`). Commercial aviation crises (post-9/11, 737 MAX groundings, COVID-19, 2024 production setbacks) and defense troughs (1967–1973 L-1011 distress, 1998–2000 post-Cold War trough) happen out of phase. Momentum only works when the two legs live in genuinely different economic cycles.

### 2. Newspaper Policy Uncertainty (`USEPUINDXD`) Is a Coincident Barometer, Not a Timing Signal

Directly testing Baker, Bloom, and Davis (2016) via `lmt-epu-policy-uncertainty-shield` produced a decisive empirical lesson: switching into `LMT` when 30-day `USEPUINDXD` rises above its 1-year median underperformed static 50/50 `LMT`/`SPY` by 3.96% per year (+8.54% vs +12.50%), dropped Sharpe from +0.628 to +0.376, and *worsened* maximum drawdown (−65.71% vs −50.72%). Just as `option-side-policy-uncertainty` found in options, newspaper uncertainty counts react after equity sell-offs are already underway—and in `LMT`'s case, U.S. fiscal debt-ceiling and defense-sequester headlines spike `USEPUINDXD` at the exact moments defense stocks suffer policy-driven drawdowns.

### 3. Cross-Asset Barbells Destroyed Tail Risk—At the Cost of Post-2013 Upside

Across the 64-year span, pairing `LMT` with `GLD`, `SPY`, or `QQQ` under a 200-day trend gate and 15%–20% volatility target passed StepM and obliterated the pre-merger −95.31% catastrophe:

- `lmt-spy-low-beta-defense-switch` cut max drawdown by **60.1 percentage points** (−35.20% vs −95.31%).
- `lmt-gld-geopolitical-barbell` delivered **+9.72%/yr** at just **13.46% volatility** (Sharpe +0.413 vs +0.296, DD −37.70% vs −95.31%, OOS +0.773 vs +0.866), proving that combining corporate defense cash flows with physical gold (`0.036` correlation) creates an extraordinarily resilient geopolitical sleeve.
- `lmt-tlt-fiscal-duration-barbell`, by contrast, suffered from the 2020–2024 Treasury bear market, finishing below `1/N` (+0.263 vs +0.268) and failing StepM.

### 4. The VIX Cap Split: Great Pre-2015, Broken Post-2015

`lmt-vix-vol-managed-trend` posted the highest full-sample Sharpe of all ten strategies (**+0.493** over 1990–2026), cutting volatility in half (13.23% vs 25.94%) and slashing max drawdown from −70.43% to −41.86%. Yet its sample split exposes a regime break: pre-2015 Sharpe was **+0.929** (vs +0.663 buy-and-hold), while post-2015 OOS collapsed to **+0.208** (vs +0.604 buy-and-hold). Why? Because in the 2020s, `LMT`'s sharpest rallies—including the 2022 geopolitical rearmament surge—happened *during* `VIXCLS > 25` turbulence. Capping exposure on VIX works when `LMT` behaves like an ordinary industrial stock, and fails when geopolitical shocks turn `LMT` into a crisis beneficiary.

### 5. Static Diversification Still Rules Within Pure Defense

Across all four aerospace-and-defense primes (`LMT`, `GD`, `RTX`, `BA`), static equal-weight `1/N` compounded at **+12.72%/yr** (Sharpe +0.407) over 64 years—beating `lmt-defense-stack-rotation` (+9.22%/yr, Sharpe +0.313) by 3.5 percentage points annually. Unless a rotation exploits a true structural divide like defense vs. commercial airliners (`LMT`/`BA`), holding a diversified basket of primes without trying to time quarterly contract headlines remains the hardest benchmark to beat.

## 6. Bottom Line

Lockheed Martin enters 2027 with a \$292.0 billion backlog, 72% sovereign revenue, a 0.54 market beta, and 24 consecutive years of dividend raises. Our 64-year systematic test suite shows how to use it—and how not to. Do not try to time `LMT` with newspaper policy-uncertainty counts (`USEPUINDXD`), do not whipsaw between closely correlated defense primes (`LMT`/`GD`), and be wary of rigid `VIXCLS < 25` caps during geopolitical conflict regimes. Instead, `LMT` shines in two roles: as the sovereign-defense counterbalance to commercial aviation (`lmt-ba-defense-vs-commercial-aero`, the sole strategy to beat `1/N` both full-sample and post-2013 OOS) and as half of a low-volatility geopolitical barbell alongside gold (`lmt-gld-geopolitical-barbell`, 13.46% vol, −37.70% max drawdown over 64 years).
