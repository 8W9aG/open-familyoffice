# Fifteen Years Underwater and the Right-Tail Foundry: Why TSMC Resists Simple Trend Timing

At the close on December 24, 2026, Taiwan Semiconductor Manufacturing Company's NYSE American Depositary Receipt (`TSM`) traded at $348.11—up +15.81% for the year, yet down −23.45% from its October 5, 2026 peak of $485.80. Over 7,348 trading sessions since its October 9, 1997 NYSE listing, `TSM` has compounded at 17.50% per year with 43.67% annualized volatility and a Sharpe ratio of 0.54 ± 0.19. Those headline numbers look uncannily close to Apple's (`AAPL`: 19.42%/yr, 43.57% volatility, 0.54 Sharpe). Yet when we ran the exact same ten-strategy experimental architecture on `TSM` that produced nine `StepM` passes and eight full-sample Sharpe wins on `AAPL`, the result flipped dramatically: only **one** `TSM` strategy passed `StepM`, **zero** beat their full-sample benchmark's Sharpe ratio, and **three** failed outright into rejection.

Why did two mega-cap technology titans with identical 43.6% volatility and identical 0.54 Sharpe ratios respond so differently to trend filtering and volatility targeting? The answer sits directly inside `TSM`'s return distribution. Unlike negatively skewed US mega-caps, `TSM` exhibits **positive daily skew (+0.58)**, a much heavier **right tail than left tail** (Hill tail exponent 2.41 upper versus 3.08 lower), **negative lag-1 autocorrelation (−0.038)**, and its strongest average daily returns inside **turbulent market condition 3 (+0.237%/day at 4.04% daily std)**. Combine that right-tail explosion profile with a **fifteen-year underwater recovery** (3,775 trading days after its −84.63% dot-com collapse from February 2000 to October 2002), and simple 15% volatility-targeted trend switches repeatedly get whipsawed on the way sideways and under-sized right before TSMC's violent upward breakouts.

---

## 1. The Pure-Play Chokepoint in Late 2026

TSMC sits at the physical center of modern computing. Each NYSE ADS (`TSM`, CIK `1046179`) represents five ordinary shares traded on the Taiwan Stock Exchange (`2330`), trading a median 12.46 million ADSs ($4.73 billion) per day in 2026. Under Chairman and Chief Executive Officer **C.C. Wei** (CEO since June 2018, Chairman since June 2024 after Mark Liu's retirement) and Chief Financial Officer **Wendell Huang** (CFO since September 2019), TSMC operates a near-monopoly in leading-edge logic wafers for `NVDA`, `AAPL`, `AMD`, and `AVGO`.

TSMC's 2026 operating trajectory was extraordinary even by AI-era standards:

- **Q3 2026 results (reported October 15, 2026):** Consolidated revenue hit a record US$46.72 billion (NT$1,494.24 billion, +41.2% YoY in USD), gross margin reached 66.4%, operating margin reached 58.7%, and net income surged 68.7% YoY to NT$763.06 billion. Advanced nodes (7nm and below) accounted for 79% of wafer revenue—3nm at 33%, 5nm at 28%, 7nm at 10%, and the new **2nm node ramping from 3% in Q2 to 8% in Q3**.
- **Monthly revenue momentum through November 2026:** October 2026 set an all-time monthly record of NT$586.89 billion (+59.7% YoY), and November 2026 added NT$561.91 billion (+63.5% YoY), pushing eleven-month revenue past NT$5.05 trillion (~US$158 billion) toward Q4 guidance of US$52.3 billion to US$54.3 billion.
- **The twin overhangs:** Despite record earnings, `TSM` fell −23.45% in Q4 2026 (including a −1.80% drop on Q3 earnings day October 15, −10.78% on November 5, −9.48% on November 20, and −4.72% on December 10, punctuated by a +14.08% rebound on November 23). Two structural tensions weigh on valuation: (1) **$60 billion to $64 billion in 2026 capex** plus **3% to 4% projected gross-margin dilution** from overseas fabs in Arizona, Japan, and Europe starting into 2027, and (2) persistent Taiwan Strait geopolitical and US tariff risk.

---

## 2. Statistical Anatomy of 29 Years of `TSM`

All figures below come from `scripts/ticker_profile.py TSM` across 7,348 daily bars (`1997-10-09` to `2026-12-24`).

| Statistic | `TSM` (1997–2026) | Contrast vs `AAPL` (1980–2026) |
| --- | ---: | --- |
| Annualized return | 17.50% | Similar compounder (vs 19.42%) |
| Annualized volatility | 43.67% | Nearly identical (vs 43.57%) |
| Sharpe ratio (over `DTB3`) | 0.54 ± 0.19 | Identical headline Sharpe (vs 0.54 ± 0.15) |
| Max drawdown & recovery | −84.63% / 3,775d (~15 yrs) | Much slower recovery (vs −81.80% / 650d) |
| Daily skew / Kurtosis | **+0.58** / 8.97 | Opposite skew sign (vs −0.36 / 21.79) |
| Hill tail α (lower / upper) | 3.08 ± 0.16 / **2.41 ± 0.13** | Heavier RIGHT tail (vs symmetric 2.86 / 2.88) |
| Return autocorr (lags 1, 5, 21) | **−0.038** / −0.007 / −0.023 | Significant lag-1 bounce (SE 0.012) |
| Absolute return autocorr (1, 5, 21) | **0.261 / 0.241 / 0.195** | Even stronger vol clustering (vs 0.213) |
| Condition 3 / Condition 4 daily mean | **+0.237%** / +0.013% | Positive in high vol (vs +0.074% / −0.066%) |
| `SPY` correlation / NW beta | 0.570 / **1.28 ± 0.04** | Higher market beta (vs 0.486 / 1.10) |
| `AGG` / `GLD` / `BTC-USD` corr | −0.060 / 0.105 / 0.169 | Negative bond beta (−0.40 ± 0.15) |

Two distributional details explain almost everything that happened in our backtests:

1. **Right-tail asymmetry kills aggressive vol capping.** When a stock's upper tail exponent (2.41) is far heavier than its lower tail (3.08) and its turbulent condition-3 daily mean is +0.237%/day (more than double calm conditions 1 and 2), cutting exposure to a 15% volatility target during volatility spikes systematically amputates the stock's biggest rallies (+22.74% on 2000-10-19, +21.07% on 2008-10-28, +12.29% on 2025-04-09, +14.08% on 2026-11-23).
2. **Fifteen years underwater creates chronic trend whipsaw.** After peaking in February 2000, `TSM` did not reclaim its split-and-dividend-adjusted high for 3,775 trading days. Across those fifteen years of choppy cyclical rebounds and pullbacks, a 200-day trend gate toggled repeatedly without a clean secular uptrend to ride.

---

## 3. What the Academic Literature Says

To anchor this deep dive, we added three new literature reviews to `docs/literature/` and integrated them with existing semiconductor and ADR reviews:

- **Acemoglu, Carvalho, Ozdaglar & Tahbaz-Salehi (2012), *The Network Origins of Aggregate Fluctuations* (`docs/literature/network-origins-aggregate-fluctuations.md`):** In production networks with heavy-tailed out-degree distributions, idiosyncratic shocks to a central hub supplier do not diversify away—they generate aggregate fluctuations. TSMC is the canonical firm-level hub in global electronics: holding `NVDA`, `AAPL`, `AMD`, and `AVGO` together does not diversify away a Taiwan foundry shock.
- **Barrot & Sauvagnat (2016), *Input Specificity and the Propagation of Idiosyncratic Shocks in Production Networks* (`docs/literature/input-specificity-production-networks.md`):** Natural-disaster shocks to suppliers propagate sharply to downstream customers only when the input is highly specific and non-substitutable (proxied by R&D intensity and patenting). Because 2nm/3nm foundry capacity and CoWoS packaging cannot be replaced on short notice, supply-chain links tie `TSM` tightly to `ASML` upstream and `NVDA`/`AAPL` downstream.
- **Doidge, Karolyi & Stulz (2004), *Why Are Foreign Firms Listed in the U.S. Worth More?* (`docs/literature/foreign-firms-us-cross-listing.md`):** Level II and III NYSE/NASDAQ ADRs earn valuation premia through SEC disclosure bonding and global investor access. Paired with Froot & Dabora (1999, `location-of-trade-twin-stocks.md`) and `adr-multi-market-arbitrage.md`, this explains why `TSM` co-moves heavily with US tech (`SPY` beta 1.28) and periodically trades at wide premia over Taipei `2330` ordinary shares.

---

## 4. Ten Strategies Around `TSM`: Full Backtest Results

We implemented and backtested ten strategies spanning orthogonal macro hedges (`GLD`, `TLT`, `SPY`), supply-chain and customer pairs (`ASML`, `NVDA`, `AAPL`, `SMH`), a five-link leading-edge silicon stack rotator (`TSM`, `ASML`, `NVDA`, `AVGO`, `AMD`), a weekly `VIXCLS` trend filter, and a weekly dip-reversion test.

| Strategy | Span | Trades | TiM | Net CAGR | Net Vol | Net Sharpe | BM Sharpe | Net DD | BM DD | DSR | StepM | OOS Sharpe (vs BM) | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| `tsm-nvda-foundry-fabless-switch` | 1998–2026 | 15 | 82.2% | +10.60% | 15.29% | **+0.619** | +0.750 | −51.95% | −81.58% | 1.000 | Fail | **+0.994 vs +0.923** | candidate |
| `tsm-aapl-foundry-integrator-switch` | 1981–2026 | 27 | 71.2% | +10.22% | 14.12% | +0.496 | +0.510 | −38.74% | −81.41% | 1.000 | **Pass** | +0.933 vs +1.023 | candidate |
| `tsm-spy-foundry-market-switch` | 1993–2026 | 23 | 83.5% | +8.44% | 14.07% | +0.493 | +0.586 | −36.29% | −68.32% | 0.998 | Fail | +0.819 vs +0.999 | candidate |
| `tsm-gld-foundry-gold-barbell` | 1998–2026 | 17 | 79.7% | +6.06% | 14.37% | +0.348 | +0.539 | −39.87% | −84.63% | 0.968 | Fail | +0.595 vs +0.981 | candidate |
| `tsm-vix-vol-managed-trend` | 1998–2026 | 67 | 61.5% | +5.95% | 14.57% | +0.330 | +0.608 | **−30.10%** | −84.63% | 0.961 | Fail | +0.853 vs +1.049 | candidate |
| `tsm-asml-foundry-lithography-switch` | 1996–2026 | 20 | 76.8% | +5.95% | 13.96% | +0.323 | +0.664 | −42.54% | −86.47% | 0.964 | Fail | +0.655 vs +0.987 | candidate |
| `tsm-silicon-stack-winner-take-all` | 1981–2026 | 27 | 76.0% | +8.28% | 16.99% | +0.323 | +0.538 | −58.85% | −90.85% | 0.986 | Fail | +1.067 vs +1.090 | candidate |
| `tsm-smh-foundry-sector-switch` | 1998–2026 | 18 | 77.3% | +5.39% | 14.07% | +0.308 | +0.570 | −51.03% | −85.85% | 0.950 | Fail | +0.819 vs +1.042 | **rejected** |
| `tsm-tlt-foundry-duration-switch` | 1998–2026 | 23 | 80.8% | +3.02% | 13.98% | +0.137 | +0.488 | −42.86% | −78.75% | 0.767 | Fail | +0.474 vs +0.979 | **rejected** |
| `tsm-post-drop-reversion` | 1998–2026 | 91 | 6.8% | +2.01% | 4.59% | **−0.005** | +0.608 | −16.98% | −84.63% | 0.488 | Fail | +0.463 vs +0.660 | **rejected** |

---

## 5. Five Lessons From the `TSM` Backtests

### Lesson 1: Right-Tail Positive Skew Punishes 15% Volatility Targeting

Not one of the ten rules beat its full-sample benchmark's Sharpe ratio. Even `tsm-gld-foundry-gold-barbell`—the exact architecture that crushed `AAPL` out of sample (+1.114 vs +1.003)—trailed `1/N` on `TSM` (+0.348 vs +0.539 full sample; +0.595 vs +0.981 post-2013). The culprit is distributional geometry: when a stock's volatility spikes in condition 3 (+0.237%/day) and its upper tail exponent is 2.41, scaling position size down to 14% realized volatility trims the very rallies that carry TSMC's long-run compounding.

### Lesson 2: Downstream Customer Switches Outperformed Upstream and Sector Pairs

Look at the hierarchy inside the semiconductor supply chain:

- **`tsm-nvda-foundry-fabless-switch`** posted the highest full-sample Sharpe (+0.619), highest CAGR (+10.60%/yr), highest Sortino (+0.948), and was the **only strategy to beat its benchmark out of sample (+0.994 vs +0.923 after 2004)** across just 15 trades.
- **`tsm-aapl-foundry-integrator-switch`** was the **only strategy to pass `StepM`**, cutting max drawdown by 42.7 percentage points (−38.74% vs −81.41%) while nearly matching `1/N` Sharpe (+0.496 vs +0.510).
- By contrast, pairing `TSM` with its upstream toolmaker (`tsm-asml-foundry-lithography-switch`, Sharpe +0.323 vs +0.664) or its own ETF (`tsm-smh-foundry-sector-switch`, DSR 0.9496, DD −51.03%, **rejected**) suffered from synchronized capex-cycle whipsaw.

### Lesson 3: Drawdown Compression Still Works—At a Steep Return Price

If an allocator's sole objective is avoiding another 15-year, −84.6% foundry collapse, two wrappers delivered dramatic risk reduction: **`tsm-vix-vol-managed-trend`** capped max drawdown at **−30.10%** (−54.5 percentage points versus buy-and-hold), and **`tsm-spy-foundry-market-switch`** capped drawdown at **−36.29%** (versus −68.32%) while keeping a +0.493 Sharpe. Neither beat buy-and-hold's Sharpe, because insurance against an −85% crash is not free.

### Lesson 4: Long-Duration Treasuries (`TLT`) Failed as a Foundry Hedge

Despite `TSM`'s negative correlation to `AGG` (−0.060, beta −0.40), **`tsm-tlt-foundry-duration-switch`** was rejected outright (+3.02%/yr, Sharpe +0.137, DSR 0.7669). Switching into long bonds during `TSM`'s choppy 2000–2017 years and post-2021 rate regime destroyed compounding without offering better drawdown protection (−42.86%) than `SPY` (−36.29%) or `GLD` (−39.87%).

### Lesson 5: Negative Lag-1 Autocorrelation Does Not Rescue Weekly Dip-Buying

We specifically tested `tsm-post-drop-reversion` because `TSM`—unlike `AAPL` or `LLY`—exhibits statistically significant negative lag-1 autocorrelation (−0.038, SE 0.012) and positive skew (+0.58). Even so, weekly 5-day dip-buying failed completely: 91 trades, 6.8% time in market, +2.01%/yr (below Treasury bills), Sharpe −0.005, DSR 0.488. Whatever overnight Taipei-to-NYSE bounce exists at lag 1 dissipates well before a 5-day weekly horizon.

---

## 6. Practical Takeaways and Caveats

1. **Respect the survivorship and missing-data boundaries.** Registering `TSM` in 2026 selects the undisputed foundry winner after the fact, and our store still lacks Taipei `2330.TW` ordinary share prices and `USDTWD` FX to track the live ADR premium.
2. **Use `TSM` for unlevered structural exposure or pair it with downstream leaders, not high-turnover timing.** Among the ten rules tested, **`tsm-aapl-foundry-integrator-switch`** (sole `StepM` pass, DD −38.74%) and **`tsm-nvda-foundry-fabless-switch`** (sole OOS winner, +0.994 vs +0.923) were the clear standouts, while **`tsm-spy-foundry-market-switch`** (−36.29% DD) and **`tsm-vix-vol-managed-trend`** (−30.10% DD) serve strictly as crash-cap wrappers.
3. **Skip `TLT`, `SMH`, and weekly dip-buying on `TSM`.** All three failed outright into rejection.
