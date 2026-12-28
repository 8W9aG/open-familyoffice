# The Right-Tail Tax: Twenty-Eight Years of Nvidia, Positive Skewness, and Five StepM Survivors

Published 2026-12-28.

On October 6, 2026, Nvidia (`NVDA`) closed at an all-time high of $239.24. Six weeks later, on November 12, co-founder and chief executive Jensen Huang resigned in a Form 8-K Item 5.02 filing following disclosures of a personal relationship with a former executive at Singapore data-center operator Megaspeed. Five days after that, Nvidia reported Q3 FY2027 revenue of $115.8 billion (up 103% year over year), Data Center revenue of $107.6 billion, GAAP gross margin of 74.8%, and Q4 guidance of $130.0 billion — and the stock fell 2.89% the next session anyway. By Friday, November 20, `NVDA` had crashed to $125.53. On Monday, November 23, the board unanimously reinstated Huang in a second Form 8-K Item 5.02 filing, and the stock surged 31.48% in a single day (+26.77% over `SPY`). Then came December 3 Senate Banking Committee testimony on chip-diversion probes (-7.81% the next session), congressional passage of the Export Controls Modernization Act of 2026 blocking Blackwell and Vera Rubin licenses to China for at least 18 months, and a December 17 relief rally of +11.75% on reports of Anthropic seeking $17 billion in Nvidia chip financing. By Christmas Eve (`2026-12-24`), `NVDA` sat at $141.83: down 37.80% in Q4 2026, down 23.65% for the year, and down 40.62% from its October peak.

That ten-week sequence is a compressed version of Nvidia's entire 27.9-year public history. Between `1999-01-22` and `2026-12-24`, `NVDA` compounded at 34.32% per year — one of the greatest wealth-creation runs in equity market history — while demanding 59.43% annual volatility and an 89.72% peak-to-trough crash in 2002 that took 1,496 trading days to recover. Most systematic investors look at that tape and ask an obvious question: can simple, locked rules tame an unholdable 90% drawdown without forfeiting the compounding engine?

To answer that question without hindsight storytelling, we ran a full research pipeline on `NVDA`: three new academic literature reviews in `docs/literature/`, a complete eight-section quarterly research report in [docs/tickers/NVDA.md](../../docs/tickers/NVDA.md) through `2026-12-24`, and ten distinct systematic strategies tested sequentially over up to 31 years of daily data.

The empirical verdict surprised us. **All ten `nvda-*` strategies passed as `candidate`, and five of the ten cleared Romano-Wolf `StepM` at 10% family-wise error** — one of the strongest survival rates of any single-ticker suite in this repository. Yet **zero of the ten qualified for the shared pool**, and the rules that failed `StepM` exposed a sharp structural law we call the right-tail tax: on a stock with positive daily skewness (+0.66) and a heavier upper tail than lower tail, every extra macro gate (`VIXCLS < 25`, `T10Y2Y > 0`) and every jump in trading speed (weekly rebalancing) quietly amputates the exact post-panic rebounds that drive long-run returns.

## 1. The Economic Architecture: Platform Lock-In, GPT Co-Invention, and Positive Skewness

Before touching a single backtest, we reviewed three foundational papers that frame why `NVDA` behaves unlike an ordinary semiconductor manufacturer or mega-cap technology stock:

1. **Two-sided platform economics — [Rochet & Tirole (2003)](../../docs/literature/platform-competition-two-sided-markets.md).** In *Platform Competition in Two-Sided Markets* (*JEEA* 1(4), 990-1029), Rochet and Tirole prove that when cross-group network externalities connect two user sides, the *price structure* split between them matters even at a fixed total price. Platforms subsidize the single-homing or price-elastic side and extract surplus from the multi-homing or inelastic side. Nvidia's business model is a textbook hardware-software execution of that theorem: it distributes CUDA compilers, libraries, and developer tooling at zero direct price to lock in single-homing AI engineers, while capturing 74.8% GAAP gross margins on data-center accelerators sold to hyperscalers. Competitors can match raw silicon flops without breaking the developer moat.
2. **General purpose technology co-invention — [Bresnahan & Trajtenberg (1995)](../../docs/literature/general-purpose-technologies.md).** In *General Purpose Technologies 'Engines of Growth'?* (*Journal of Econometrics* 65(1), 83-108), Bresnahan and Trajtenberg define general purpose technologies by pervasiveness, continuous technical improvement, and innovational complementarities with downstream user sectors. Because upstream compute advances raise downstream R&D productivity — yet decentralized investment faces coordination lags — capital alternates between upstream silicon (`NVDA`, `ASML`, `TSM`), downstream software platforms (`MSFT`, `QQQ`), and physical energy bottlenecks (`GRID`, `PWR`, `GEV`). That vertical cycle directly motivates testing relative-strength duels across the AI stack.
3. **Expected idiosyncratic skewness — [Boyer, Mitton & Vorkink (2010)](../../docs/literature/expected-idiosyncratic-skewness.md).** In *Expected Idiosyncratic Skewness* (*RFS* 23(1), 169-202), the authors document that stocks in the highest quintile of expected idiosyncratic skewness underperform the lowest quintile by 1.00% per month in Fama-French alpha ($t = 3.78$) because investors overpay for lottery-like right tails. Paired with [Bessembinder (2018)](../../docs/literature/do-stocks-outperform-treasury-bills.md), this creates the central paradox of `NVDA`: cross-sectionally, lottery stocks are a bad bet on average, yet `NVDA` is the extreme right-tail survivor that actually realized the payoff. Alongside [Chan, Lakonishok & Sougiannis (2001)](../../docs/literature/rd-valuation-stock-returns.md) on expensed R&D volatility and [Cohen & Frazzini (2008)](../../docs/literature/economic-links-predictable-returns.md) on customer-supplier links, the literature predicts both massive secular compounding and brutal volatility regimes.

## 2. What the 27.9-Year Tape Actually Shows

Our quantitative profile (`scripts/ticker_profile.py NVDA`, 7,025 daily bars from `1999-01-22` through `2026-12-24`) quantifies the exact statistical signature of `NVDA`:

| Metric | Value (`1999-01-22` to `2026-12-24`) |
| --- | ---: |
| Annualized return (CAGR) | 34.32% |
| Annualized volatility | 59.43% |
| Sharpe ratio over `DTB3` | 0.76 +/- 0.19 |
| Largest drawdown (recovery) | -89.72% (2002-01-03 to 2002-10-09; 1,496d) |
| Daily skewness / kurtosis | +0.66 / 14.78 (normal = 3) |
| Hill tail alpha (lower / upper) | 2.82 +/- 0.15 / 2.45 +/- 0.13 |
| Raw autocorrelation (lag 1 / 5 / 21) | -0.010 / -0.022 / +0.016 (SE 0.012) |
| Absolute autocorrelation (lag 1 / 5 / 21) | 0.220 / 0.217 / 0.181 |
| `SPY` correlation / Newey-West beta | 0.535 / 1.65 +/- 0.05 |
| `GLD` / `AGG` / `BTC-USD` correlation | 0.062 / -0.011 / 0.210 |
| 252d median daily dollar volume | $29.57 billion (149.74M shares) |
| SEC half-spread (`NVDA.yaml`) | 6.92 bps |

Three features of this table matter directly for strategy design:

- **Heavier right tail than left tail.** Almost every equity index and most mature large-cap stocks show negative daily skewness and a heavier left tail. `NVDA` does the opposite: +0.66 skewness and a lower upper-tail Hill exponent (`2.45` versus `2.82`), meaning extreme positive single-day moves (such as +31.48% on `2026-11-23`) are systematically thicker than extreme crashes.
- **Zero raw autocorrelation, massive volatility clustering.** Daily return autocorrelation at lags 1 and 5 is slightly negative (-0.010 and -0.022), warning against fast short-horizon trend chasing. Meanwhile, absolute-return autocorrelation is 0.220 at lag 1, 0.217 at lag 5, and 0.181 at lag 21. Volatility is far more predictable than next-day direction.
- **Extreme liquidity with acute governance and media shocks.** At $29.57 billion in median daily dollar volume and a 6.92 bps half-spread, execution capacity is virtually unlimited. Yet `gdelt` news tracking in `2026Q4` (74 days through `2026-12-13`) recorded 94,924 mentions — 137.8 per 10,000 global articles, more than double Q3's 63.2 — with joy plunging to a 16-quarter low of 0.35 while anger hit 4.54 and fear reached 3.98. And in `sec-insiders`, across 78 Form 4 filings in 2026, insiders recorded zero open-market purchases against 7.79 million shares ($1.66 billion) sold under Rule 10b5-1 plans and director dispositions.

## 3. Ten Systematic Strategies Tested on `NVDA`

To avoid duplicating the 19 existing repository strategies that already reference `NVDA` (such as `msft-nvda-cloud-silicon-pair`, `gev-nvda-ai-power-vs-silicon-switch`, `tsm-nvda-foundry-fabless-switch`, and `amd-nvda-leader-diffusion`), we designed ten new `nvda-*` strategies across three architectural families:

1. **Four single-ticker `NVDA` risk and regime timers:** monthly volatility-managed 200-day trend (`nvda-vol-managed-long-trend`), a `VIXCLS < 25` calm-regime gate (`nvda-vix-calm-regime-trend`), a `T10Y2Y > 0` steep yield-curve gate (`nvda-yield-curve-steep-trend`), and a fast weekly 21-day/63-day momentum rule (`nvda-short-term-momentum-weekly`).
2. **Two non-equity crisis-hedge barbells:** monthly 126-day dual-momentum switches pairing `NVDA` with gold (`nvda-gld-silicon-gold-barbell`) and 20+ year Treasuries (`nvda-tlt-growth-duration-barbell`) at a 12% volatility target.
3. **Four AI-stack and platform-leader duels:** monthly 126-day dual-momentum switches pairing `NVDA` with the semiconductor ETF (`nvda-smh-leader-vs-etf-duel`), Nasdaq-100 (`nvda-qqq-silicon-vs-nasdaq-duel`), electrical-grid infrastructure (`nvda-grid-compute-vs-power-duel`), and EUV lithography monopoly ASML (`nvda-asml-fabless-vs-lithography-duel`) at a 15% volatility target.

All ten rules were backtested sequentially through `2026-12-24` using the repository's full walk-forward harness, spread costs, look-ahead oracle, deflated Sharpe ratio (DSR), Romano-Wolf `StepM`, Fama-French 5-factor plus momentum regressions, and out-of-sample publication splits.

### Full Post-Test Scorecard

| Strategy | Net CAGR | Vol | Net Sharpe | Sortino | Max DD | BM Sharpe | BM Max DD | DSR | StepM | FF5+Mom Alpha | Post-Split OOS Sharpe |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| `nvda-gld-silicon-gold-barbell` | 10.95% | 12.60% | **0.758** | 1.171 | **-25.29%** | 0.715 | -89.72% | 1.000 | **Pass** | +8.03% +/- 2.20% | **1.499** (vs 1.231) |
| `nvda-vol-managed-long-trend` | 12.13% | 14.67% | **0.751** | **1.178** | -33.40% | 0.744 | -89.72% | 1.000 | **Pass** | **+8.52% +/- 2.47%** | 1.442 (vs 1.294) |
| `nvda-grid-compute-vs-power-duel` | 11.97% | 14.81% | **0.733** | 1.139 | -32.67% | 0.703 | -89.72% | 1.000 | **Pass** | +8.08% +/- 2.47% | 1.345 (vs 1.219) |
| `nvda-tlt-growth-duration-barbell` | 10.25% | 12.60% | 0.710 | 1.095 | -27.55% | 0.737 | -82.67% | 1.000 | **Pass** | +7.57% +/- 2.23% | 1.410 (vs 1.260) |
| `nvda-asml-fabless-vs-lithography-duel` | **12.22%** | 14.79% | 0.709 | 1.093 | -39.20% | 0.777 | -88.30% | 1.000 | **Pass** | +7.04% +/- 2.34% | 1.273 (vs 1.257) |
| `nvda-smh-leader-vs-etf-duel` | 11.17% | 15.39% | 0.663 | 1.013 | -35.67% | 0.719 | -84.75% | 1.000 | Fail | +7.27% +/- 2.52% | 1.326 (vs 1.276) |
| `nvda-qqq-silicon-vs-nasdaq-duel` | 10.84% | 15.58% | 0.640 | 0.971 | -29.32% | 0.723 | -87.23% | 1.000 | Fail | +6.36% +/- 2.43% | 1.135 (vs 1.279) |
| `nvda-vix-calm-regime-trend` | 9.77% | 13.70% | 0.627 | 0.988 | -47.38% | 0.744 | -89.72% | 0.999 | Fail | +6.68% +/- 2.41% | 0.982 (vs 1.035) |
| `nvda-yield-curve-steep-trend` | 8.77% | 13.15% | 0.584 | 0.904 | -33.40% | 0.744 | -89.72% | 0.999 | Fail | +5.39% +/- 2.27% | 0.745 (vs 0.778) |
| `nvda-short-term-momentum-weekly` | 7.51% | 11.38% | 0.524 | 0.848 | -41.76% | 0.779 | -89.72% | 0.997 | Fail | +4.44% +/- 2.15% | 0.709 (vs 0.814) |

Every single strategy earned a `candidate` verdict with a deflated Sharpe ratio between 0.997 and 1.000. More revealing is what separated the five `StepM` survivors from the five that lost statistical significance.

## 4. Four Empirical Lessons from the Backtests

### Lesson 1: Volatility Scaling Alone Solves the Unholdable Drawdown

Compare raw buy-and-hold `NVDA` (`1999-12-02` to `2026-12-24`: 32.36% CAGR, 58.85% volatility, 0.744 Sharpe, -89.72% max drawdown) against simple monthly volatility-managed trend (`nvda-vol-managed-long-trend`: 12.13% CAGR, 14.67% volatility, 0.751 Sharpe, 1.178 Sortino, -33.40% max drawdown).

Volatility scaling cut realized risk by three-quarters and chopped 56 percentage points off the worst drawdown while actually *improving* the Sharpe ratio (0.751 vs 0.744), generating the highest Fama-French 5-factor plus momentum alpha in the entire suite (+8.52% +/- 2.47% at just 0.30 market beta and 23.8% $R$-squared), and outperforming buy-and-hold out of sample after 2015 (1.442 vs 1.294 Sharpe). Because `NVDA`'s 63-day realized volatility clusters strongly (0.220 lag-1 absolute autocorrelation), scaling position size inversely to volatility automatically shrinks exposure to roughly 27% on average (73.3% time in market) and slashes exposure during crashes.

### Lesson 2: Gold Is the Cleanest Defensive Partner (`0.758` Sharpe, `-25.29%` Max DD)

Adding a non-equity crisis asset improved risk control even further. `nvda-gld-silicon-gold-barbell` delivered the highest Sharpe ratio (0.758 vs 0.715 for 1/N buy-and-hold), the shallowest maximum drawdown (-25.29% vs -89.72%, a 72% reduction in peak-to-trough loss), the highest post-2013 out-of-sample Sharpe (1.499 vs 1.231), a 1.000 DSR, a `StepM` pass, and +8.03% +/- 2.20% FF5+Mom alpha with just 0.20 market beta and 16.7% $R$-squared.

Gold beat long-duration Treasuries (`nvda-tlt-growth-duration-barbell`, 0.710 Sharpe, -27.55% max DD, also a `StepM` pass) for the exact same reason we saw on `MSFT`, `GRID`, and `VNQ`: during the 2022-2023 inflation and rate-hike shock, `TLT` fell alongside long-duration technology equities, whereas `GLD` held value and later rallied into 2024-2026.

### Lesson 3: The Right-Tail Tax — Why Macro Gates and Fast Rebalancing Backfired

The three biggest surprises in the table are the three rules that *lost* `StepM` despite sounding sensible on paper:

- **`VIXCLS < 25` hurt both return and drawdown.** Gating `NVDA` out of high-VIX months (`nvda-vix-calm-regime-trend`) dropped Sharpe from 0.751 to 0.627, cut CAGR by 2.36 percentage points (9.77% vs 12.13%), and *worsened* maximum drawdown from -33.40% to -47.38%. Why? Because `NVDA`'s positive daily skewness (+0.66) and fat upper tail (Hill alpha 2.45) mean its sharpest upside recoveries happen while `VIX` is still above 25. Volatility scaling already shrinks position size during turbulence without completely unplugging from post-panic rebounds; a hard binary VIX cutoff sells after the drop and misses the snapback.
- **`T10Y2Y > 0` sat out an inverted-curve AI boom.** `nvda-yield-curve-steep-trend` kept the exact same -33.40% maximum drawdown as unconditional trend while slashing CAGR from 12.13% to 8.77% and Sharpe from 0.751 to 0.584. When the U.S. yield curve inverted deeply across 2022 to 2024, hyperscaler AI capex accelerated anyway; a macro recession filter forced the strategy into Treasury bills while `NVDA` multiplied.
- **Weekly rebalancing paid five times the turnover for the worst Sharpe.** `nvda-short-term-momentum-weekly` finished dead last (7.51% CAGR, 0.524 Sharpe, -41.76% max DD). Daily turnover jumped more than fivefold over monthly trend (0.0154 vs 0.0028) and cost drag jumped fivefold, confirming that `NVDA`'s negative lag-1 (-0.010) and lag-5 (-0.022) autocorrelation punishes fast whipsaw.

### Lesson 4: Orthogonal Partners Beat Correlated Tech Baskets

Among the four AI-stack duels, the two partners with genuinely different macro or capex cycles passed `StepM`:

- **`nvda-grid-compute-vs-power-duel`** (11.97% CAGR, 0.733 Sharpe vs 0.703 1/N, -32.67% max DD, +8.08% alpha, `StepM` pass) captured the rotation between AI silicon and physical electrical-grid bottlenecks (`GRID`).
- **`nvda-asml-fabless-vs-lithography-duel`** delivered the highest net CAGR in the entire ten-strategy suite (12.22% over 31 years from `1996-01-03` to `2026-12-24`, 0.709 Sharpe, `StepM` pass), though shared wafer-fab cyclicality left a wider -39.20% drawdown.

By contrast, pairing `NVDA` with tightly correlated semiconductor or tech indices — `SMH` (0.663 Sharpe, 0.35 market beta, `StepM` fail) and `QQQ` (0.640 Sharpe, 0.41 market beta, `StepM` fail) — diluted `NVDA`'s upside while sharing its equity drawdowns. Both trailed standalone `nvda-vol-managed-long-trend` (0.751).

## 5. Why Zero Strategies Entered the Shared Pool — and Honest Caveats

Even with ten `candidate` verdicts and five `StepM` passes, **zero of the ten strategies qualified for the shared pool**. Look at the exposure-null $p$-values: `0.614` on `nvda-vol-managed-long-trend`, `0.692` on `nvda-grid-compute-vs-power-duel`, `0.799` on `nvda-smh-leader-vs-etf-duel`, `0.854` on `nvda-asml-fabless-vs-lithography-duel`, and `0.969` on `nvda-qqq-silicon-vs-nasdaq-duel`.

The repository's pool gate asks whether a strategy's timing beats a random draw with the same average market exposure on the exact same ticker. On a 27.9-year extreme survivor that compounded at 34.32% per year, random exposure-matched entries on `NVDA` already earn a high Sharpe ratio. That result is not a flaw in the backtests — it is the honest statistical truth:

1. **Extreme survivorship bias.** Testing `NVDA` from 1999 to 2026 selects the single biggest winner of the GPU and AI compute eras after the fact. A 15%-volatility scaler turns an unholdable -89.72% roller coaster into a holdable 11%-12% CAGR, 0.75 Sharpe stream — not because the signal creates alpha out of thin air, but because volatility targeting makes a wildly volatile winner survivable.
2. **Low average exposure explains the CAGR gap.** Keeping realized volatility near 12%-15% on a 59%-volatility stock forces average gross exposure down to 27%-37%. You cannot get 34% unlevered CAGR while holding 70% Treasury bills; what you get instead is a 63%-72% reduction in maximum drawdown.
3. **Regime-break risk is live right now.** Q4 2026 showed two risks that never dominated the 2016-2025 tape: sudden key-person governance shocks (Huang's 11-day resignation and reinstatement) and binding legislative export controls on Blackwell and Vera Rubin sales to China. Past volatility scaling cannot eliminate overnight gap risk like the -14% drop on November 20 or the +31.48% jump on November 23.

Across the broader repository, these ten tests fit cleanly alongside existing `NVDA` strategies such as `msft-nvda-cloud-silicon-pair` (0.77 Sharpe), `gev-nvda-ai-power-vs-silicon-switch` (0.76 Sharpe), and `tsm-nvda-foundry-fabless-switch` (0.62 Sharpe). If an investor wants systematic exposure to `NVDA`, the data across 28 years points to one clear conclusion: **use monthly volatility-managed trend — alone or paired with an orthogonal real-asset hedge like `GLD` or physical power infrastructure like `GRID` — and skip the binary macro gates and weekly whipsaw that charge a steep right-tail tax.**
