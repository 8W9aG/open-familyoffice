# Turbines, Missiles, and Sixty-Four Years of Gravity: Stress-Testing RTX Across Ten Systematic Rules

Published 2026-12-28.

## 1. The Hybrid Prime Problem

`RTX` (RTX Corporation, NYSE) is one of the most structurally unusual megacap equities in the S&P 100. Formed on 2020-04-03 through the merger of United Technologies Corporation (`UTX`) and Raytheon Company (`RTN`) alongside the spin-offs of Carrier Global and Otis Worldwide, modern `RTX` houses two distinct industrial engines under one ticker. Collins Aerospace and Pratt & Whitney sell commercial avionics, aerostructures, and jet engines whose cash flows track global flight hours and aftermarket maintenance. Raytheon sells missiles, radars, and air-defense interceptors whose demand tracks sovereign defense budgets and geopolitical crises.

That duality creates an immediate analytical trap for quantitative backtesting. In `yahoo-finance`, `RTX` carries 64.7 years of continuous daily prices from 1962-04-02 through 2026-12-24 (16,292 bars). Fifty-eight of those years belong to United Aircraft and United Technologies, a diversified industrial conglomerate that included Carrier heating and cooling and Otis elevators. Only the last 6.7 years reflect the focused aerospace-defense prime. Any systematic rule tested on the full history must survive both conglomerate cycles and modern pure-play aviation and defense regimes.

To separate narrative from evidence, we reviewed three foundational academic papers alongside the repo's existing defense literature, compiled a full quarterly research report ([RTX.md](../../docs/tickers/RTX.md)), and backtested ten distinct systematic strategies across the full available history. Six strategies cleared our Deflated Sharpe Ratio (DSR) gate as `candidate`, four were `rejected`, and zero beat their static benchmarks or cleared StepM for the shared pool.

## 2. What the Literature Predicts

Three new literature reviews join our existing defense, geopolitical-risk, and product-recall library to frame `RTX`'s return-generating process:

- **Contract incentives and aftermarket rents.** [Economic Incentives and the Defense Procurement Process](../../docs/literature/defense-procurement-incentives.md) (Rogerson, 1994) explains why defense primes bid tightly on fixed-price development programs to capture multi-decade sole-source production and aftermarket spares rents. That trade-off exposes contractor equity to sharp cost-overrun shocks during development while creating durable annuity-like cash flows once platforms enter service.
- **Ex-post contract renegotiation.** [Political Influence and the Renegotiation of Government Contracts](../../docs/literature/government-contract-renegotiation.md) (Brogaard, Denes, and Duchin, 2021) analyzes U.S. federal procurement contracts from 2001 to 2012. Politically connected contractors submit initial bids 5.4% lower on average yet renegotiate contract terms roughly three times more often, supporting long-run margin resilience across over \$1.4 trillion in renegotiated federal awards.
- **Supply-chain cross-predictability and its limits.** [Market Segmentation and Cross-Predictability of Returns](../../docs/literature/upstream-downstream-cross-predictability.md) (Menzly and Ozbas, 2010) documents an 8.70% annualized abnormal return from trading upstream and downstream industry links over 1963–2005, but proves that cross-predictability decays sharply where analyst coverage and institutional ownership are dense. As a \$927.67M-per-day S&P 100 prime, `RTX` sits in the highest-attention tier where simple lead-lag edges face rapid arbitrage.

These papers complement [Government Spending, Political Cycles, and the Cross Section of Stock Returns](../../docs/literature/government-spending-political-cycles.md) (Belo, Gala, and Li, 2013), [Measuring Geopolitical Risk](../../docs/literature/measuring-geopolitical-risk.md) (Caldara and Iacoviello, 2022), [Corporate Focus and Spinoffs](../../docs/literature/corporate-focus-spinoffs.md), and [The Impact of Product Recalls on the Wealth of Sellers](../../docs/literature/product-recall-wealth-impact.md). Together they predict three empirical features: strong long-run compounding backed by entrenched backlog, severe episodic drawdowns when commercial aviation halts or a flagship engine fails, and high co-movement with aerospace-defense peers rather than the broad equity market during defense rearmament cycles.

## 3. Sixty-Four Years of Return Mechanics and the 2026 Decoupling

From 1962-04-02 to 2026-12-24, `scripts/ticker_profile.py` records an annualized return of 12.74%, annualized volatility of 27.71%, and a Sharpe ratio over `DTB3` of 0.41 ± 0.12. On 2026-12-24, `RTX` closed at \$211.38, sitting 5.90% below its 2026-08-18 adjusted all-time high of \$224.64, after returning +16.95% year-to-date and +14.29% in Q4 2026.

Its drawdown history reads like a ledger of aviation and macro crises:

| Episode | Peak date | Trough date | Max drawdown | Recovery date | Primary driver |
| --- | --- | --- | ---: | --- | --- |
| Vietnam-era aerospace slump | 1967-06-27 | 1970-07-07 | -76.17% | 1976-06-30 | Legacy United Aircraft defense and airline contraction |
| Global financial crisis | 2007-10-01 | 2009-03-09 | -52.67% | 2010-11-05 | Broad industrial and credit collapse |
| 9/11 aviation halt | 2001-05-18 | 2001-09-20 | -52.10% | 2003-10-16 | Commercial travel freeze (-26.13% on 2001-09-17) |
| COVID-19 travel freeze | 2020-02-07 | 2020-03-23 | -51.98% | 2022-02-07 | Global grounding right before the Raytheon merger |
| GTF powdered-metal recall | 2023-04-18 | 2023-10-05 | -32.84% | 2024-04-08 | Pratt & Whitney geared-turbofan inspection crisis |

Unlike single-name financials with extreme positive skew, `RTX` exhibits nearly symmetric daily returns (skew -0.06), fat tails (kurtosis 11.50, Hill tail exponents 2.93 ± 0.10 lower and 2.97 ± 0.10 upper), and persistent volatility clustering (absolute-return lag-1 autocorrelation 0.191, lag-5 0.160, lag-21 0.106). Raw lag-1 autocorrelation is positive (+0.029 against a 0.008 Bartlett SE), but lags 5 and 21 flip negative (-0.017 each), warning that short-horizon momentum risks whipsaw reversal.

The most striking recent shift is `RTX`'s correlation break from the S&P 500:

| Window | `SPY` | `LMT` | `GD` | `GE` | `BA` |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2010-01-01 to 2026-12-24 (n = 4,270) | 0.630 | 0.559 | 0.675 | 0.540 | 0.597 |
| 2020-04-06 to 2026-12-24 (n = 1,689) | 0.450 | 0.538 | 0.642 | 0.508 | 0.521 |
| 2026-01-01 to 2026-12-24 (n = 246) | 0.192 | 0.697 | 0.591 | 0.548 | 0.374 |

Over the full overlap `RTX` had a 0.618 correlation and 0.90 ± 0.02 Newey-West beta to `SPY`, with near-zero correlation to `AGG` (-0.039) and `GLD` (0.031). In 2026, `SPY` correlation collapsed to 0.192 while `LMT` climbed to 0.697 and `GD` held at 0.591. Operationally, Q4 2026 reinforced that divergence: on 2026-10-20 RTX reported Q3 sales of \$25.0B (+12% organic), adjusted EPS of \$2.26 (+33%), free cash flow of \$2.1B, and a record \$340B backlog (\$176B commercial, \$164B defense), raising full-year 2026 free-cash-flow guidance to \$9.0B–\$9.2B. Meanwhile, `sec-insiders` filings (CIK `101829`) recorded zero open-market insider buys in 2026 against \$41.38M in sales (following \$40.33M in 2025 and \$38.72M in 2024), consistent with steady executive equity monetization.

## 4. Ten Systematic Strategies Tested

We designed ten prelive rules spanning single-name volatility-managed trend, geopolitical and duration barbells, broad-market and technology duels, jet-engine and five-peer aerospace rotations, macro regime filters (`VIXCLS`, `T10Y2Y`), and short-horizon weekly momentum. Every rule was backtested sequentially through `scripts/backtest.py` with realistic spreads (`1.96 bps` on `RTX`), Treasury-bill cash yields (`DTB3`), FF5+momentum factor regressions, Deflated Sharpe Ratio (DSR), StepM, and excess-after-costs checks.

| Strategy | Horizon | Span | Net ret | Vol | Net Sharpe | BM Sharpe | Max DD | BM DD | DSR | FF5+Mom alpha | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `rtx-aerospace-defense-peer-rotation` | Monthly | 1962–2026 | +10.04% | 14.91% | +0.403 | +0.419 | -60.06% | -77.34% | 0.999 | -0.35% ± 1.54% | candidate |
| `rtx-ge-jet-engine-duopoly-duel` | Monthly | 1962–2026 | +8.56% | 14.32% | +0.325 | +0.381 | -34.70% | -71.21% | 0.995 | -0.78% ± 1.50% | candidate |
| `rtx-gld-geopolitical-barbell` | Monthly | 1963–2026 | +7.47% | 11.16% | +0.287 | +0.392 | -32.40% | -76.51% | 0.989 | +0.17% ± 1.31% | candidate |
| `rtx-qqq-hard-assets-vs-tech-duel` | Monthly | 1963–2026 | +7.52% | 13.89% | +0.263 | +0.396 | -31.88% | -76.51% | 0.982 | -1.49% ± 1.44% | candidate |
| `rtx-vol-managed-long-trend` | Monthly | 1963–2026 | +7.52% | 13.16% | +0.262 | +0.383 | -39.18% | -76.51% | 0.982 | -0.92% ± 1.52% | candidate |
| `rtx-spy-defense-decoupling-duel` | Monthly | 1963–2026 | +6.95% | 13.61% | +0.227 | +0.363 | -43.66% | -76.51% | 0.965 | -2.44% ± 1.45% | candidate |
| `rtx-vix-calm-regime-trend` | Weekly | 1990–2026 | +4.76% | 11.39% | +0.220 | +0.504 | -28.32% | -52.89% | 0.909 | -0.55% ± 1.78% | rejected |
| `rtx-tlt-duration-hedge-barbell` | Monthly | 1963–2026 | +6.36% | 11.20% | +0.197 | +0.346 | -41.82% | -76.51% | 0.942 | -0.49% ± 1.35% | rejected |
| `rtx-yield-curve-steep-trend` | Monthly | 1976–2026 | +5.91% | 12.56% | +0.174 | +0.426 | -48.22% | -52.89% | 0.892 | -2.49% ± 1.62% | rejected |
| `rtx-short-term-momentum-weekly` | Weekly | 1962–2026 | +4.54% | 11.49% | +0.051 | +0.383 | -39.47% | -76.51% | 0.658 | -2.05% ± 1.41% | rejected |

## 5. Deep Diagnostic Analysis: Why Six Survived DSR and Zero Beat Buy-and-Hold

### 5.1 Aerospace-Native Rotations Outperformed Every Single-Name Timing Rule

The two highest-Sharpe strategies in the suite were not macro filters on `RTX` alone. They were aerospace-native cross-sectional rotations: `rtx-aerospace-defense-peer-rotation` (+10.04%/yr, Sharpe +0.403, DSR 0.999) and `rtx-ge-jet-engine-duopoly-duel` (+8.56%/yr, Sharpe +0.325, DSR 0.995).

Why did sector-internal rotation beat single-ticker gating? Aerospace and defense crises are frequently idiosyncratic rather than sector-wide. When Boeing suffered grounding shocks or Pratt & Whitney absorbed the 2023 GTF powdered-metal recall, rival propulsion (`GE`) or pure-play defense primes (`LMT`, `GD`) kept compounding. Rotating inside the ecosystem kept capital invested (91.6% time in market for the five-peer stack, 80.5% for the `RTX`–`GE` duopoly duel) rather than parking in Treasury bills during recoveries.

Even so, the two top strategies expose an important risk trade-off. The five-peer rotation nearly matched `1/N` on Sharpe (+0.403 vs. +0.419), but its -60.06% maximum drawdown breached the harness's 50% cap. By contrast, `rtx-ge-jet-engine-duopoly-duel` cut `1/N`'s -71.21% drawdown in half to -34.70% while keeping cost drag at 12% of gross Sharpe. It delivered the cleanest risk-adjusted profile of the ten rules.

### 5.2 The Geopolitical Gold Barbell Was the Only Positive-Alpha Strategy

`rtx-gld-geopolitical-barbell` finished third on Sharpe (+0.287, DSR 0.989), cut `1/N`'s -76.51% drawdown by 58% to -32.40%, kept cost drag at 8% of gross Sharpe, and produced the suite's only positive FF5+momentum alpha (+0.17% ± 1.31%, $R^2 = 13.4\%$). That alpha is statistically indistinguishable from zero, yet the structural contrast with `rtx-tlt-duration-hedge-barbell` (rejected, Sharpe +0.197, DSR 0.942, DD -41.82%) is revealing.

Long Treasuries fail as a geopolitical hedge when inflation or fiscal deficits drive both defense spending and rising bond yields simultaneously (as in 2022–2024). Gold carries no duration penalty during fiscal-expansion defense cycles, making `GLD` a far cleaner crisis partner for `RTX` than `TLT`.

### 5.3 Why Macro Gates (`VIXCLS`, `T10Y2Y`) and Weekly Momentum Failed

The profile numbers in `docs/tickers/RTX.md` looked tempting on paper: `RTX` averaged +0.111%/day in low-VIX steep-curve regimes versus -0.005%/day in high-VIX inverted regimes. Yet both macro-gated strategies were `rejected`:

- `rtx-vix-calm-regime-trend` delivered the shallowest drawdown in the entire suite (-28.32% vs. -52.89% for buy-and-hold over 1990–2026), but sitting in bills 44.7% of the time missed violent V-shaped post-crisis rebounds (such as March–April 2020, when `RTX` posted +15.76% on 2020-03-24 and +15.28% on 2020-04-06 while VIX remained elevated). Its net Sharpe fell to +0.220 versus buy-and-hold's +0.504.
- `rtx-yield-curve-steep-trend` fared even worse (Sharpe +0.174 vs. buy-and-hold +0.426, DSR 0.892, FF5+momentum alpha -2.49% ± 1.62%). Waiting for a positive 10y–2y spread forced the rule out of `RTX` during the 2022–2024 yield-curve inversion—precisely when sovereign rearmament and commercial travel recovery powered defense-aerospace earnings.
- `rtx-short-term-momentum-weekly` confirmed the autocorrelation warning in section 3. Positive lag-1 autocorrelation (+0.029) vanishes by lag 5 (-0.017) and lag 21 (-0.017). Rebalancing weekly on a 21-day signal turned whipsaws into a 43% cost drag on gross Sharpe (the only strategy failing Carver's 33% trading-speed limit), collapsing net Sharpe to +0.051 and DSR to 0.658.

### 5.4 The Benchmark Reality

Across all ten rules, not one strategy beat its static `1/N` or buy-and-hold benchmark on net Sharpe, and none cleared StepM or the shared-pool exposure-null test. Volatility targeting and trend filters reliably slash `RTX`'s 52% to 76% crisis drawdowns down to 28%–44%, which matters for leveraged or drawdown-constrained books. However, as a standalone alpha engine, simple price-and-macro rules cannot overcome the opportunity cost of sitting in bills against a 64-year industrial compounder earning +12.74%/yr.

## 6. Practical Takeaway and What Data Would Move the Needle

For a diversified portfolio, `RTX` is best understood as a structural diversifier whose correlation to `SPY` has fallen to 0.192 in 2026 while maintaining tight exposure to sovereign defense rearmament and global commercial flight hours. If a portfolio requires capped drawdowns on aerospace-defense exposure, the `rtx-ge-jet-engine-duopoly-duel` (-34.70% max DD, Sharpe +0.325) and `rtx-gld-geopolitical-barbell` (-32.40% max DD, Sharpe +0.287) cut historical tail losses by more than half at modest 8%–12% cost drag. If the mandate seeks pure excess Sharpe over static ownership, none of these ten price-based rules qualifies.

Finding genuine alpha in `RTX` likely requires fundamental data that our store does not yet hold: quarterly segment book-to-bill ratios, fixed-price versus cost-plus contract mix (Rogerson, 1994), DoD contract modification awards (Brogaard, Denes, and Duchin, 2021), and Pratt & Whitney GTF shop-visit turnaround telemetry. Until those series enter the store, `RTX` belongs in the research ledger as a well-documented benchmark component rather than a standalone systematic edge.
