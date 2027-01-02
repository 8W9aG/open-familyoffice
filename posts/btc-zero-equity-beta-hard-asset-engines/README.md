# Zero Equity Beta at 67% Volatility: Eleven Years of Bitcoin Across Ten Uncorrelated Engines

Published 2026-12-31.

Bitcoin spent the final quarter of 2026 reminding every allocator why raw spot exposure is so hard to hold. After closing at an all-time high of $124,720.09 on 2025-10-06 on Coinbase Exchange, `BTC-USD` slid through 2026 and dropped 40.22% in Q4 alone, touching a trough close of $43,021.46 on 2026-12-05 (−65.51% from its peak) before rebounding to $49,949.03 on 2026-12-30. Yet across the entire eleven-year Coinbase record from 2015-07-20 to 2026-12-30, that same asset compounded at 57.28% a year with a 0.98 ± 0.30 Sharpe ratio over three-month Treasury bills, a 0.253 correlation with `SPY`, a 0.116 correlation with `GLD`, and a 0.099 correlation with `AGG`.

That tension defines the engineering problem around `BTC-USD`. Bought outright, Bitcoin delivers extraordinary long-run compounding punctuated by 65% to 84% drawdowns and 66.55% annualized volatility. Traded frequently on a regulated US venue, it runs headlong into `coinbase-advanced-us` Intro-tier taker fees of 0.90% per side (1.80% round trip before spread), which have already sent 95 of the 143 existing `BTC-USD` strategies in this repository to a `rejected` verdict. The real question is whether systematic, low-turnover sizing and non-equity pairing can harvest Bitcoin's uncorrelated return engine while keeping equity beta near zero and cutting peak-to-trough losses by more than half.

To answer that question, we performed a full literature review (adding three new peer-reviewed reviews in `docs/literature/`), wrote the quarterly research report in [docs/tickers/BTC-USD.md](../../docs/tickers/BTC-USD.md), designed ten distinct `btc-*` strategies with zero equity tickers, and backtested all ten sequentially net of Coinbase fees and range-estimated spreads. Every single one of the ten strategies earned a `candidate` verdict, six passed both the Deflated Sharpe Ratio (DSR) and Romano-Wolf StepM multiple-testing gates, and market beta (`Mkt-RF`) across the entire suite ranged from −0.033 to +0.080 with Fama-French five-factor plus momentum `R²` between 0.013 and 0.034.

---

## 1. What the Academic Literature Proves — and Where It Stops

Three foundational papers from top-three finance journals anchor our analysis of `BTC-USD`, each newly reviewed in `docs/literature/` alongside the repository's existing crypto reviews ([crypto-risk-factors.md](../../docs/literature/crypto-risk-factors.md), [asymmetric-volatility-cryptocurrencies.md](../../docs/literature/asymmetric-volatility-cryptocurrencies.md), [kaya-mostowfi-low-volatility-crypto.md](../../docs/literature/kaya-mostowfi-low-volatility-crypto.md), [crypto-survivorship-bias.md](../../docs/literature/crypto-survivorship-bias.md), and [crypto-wash-trading.md](../../docs/literature/crypto-wash-trading.md)).

### Low Traditional Factor Exposure and Time-Series Momentum

In *Risks and Returns of Cryptocurrency* (*Review of Financial Studies*, 2021; reviewed in [bitcoin-risks-and-returns.md](../../docs/literature/bitcoin-risks-and-returns.md)), Yukun Liu and Aleh Tsyvinski analyze Bitcoin, Ethereum, and Ripple over 2011–2018 and report three structural properties:

1. **Independence from traditional factors.** Cryptocurrency returns show statistically insignificant exposure to equity CAPM/Fama-French factors, fiat currencies, precious metals, and macroeconomic series in their pre-2019 sample.
2. **Time-series momentum.** Past winners continue to outperform past losers: at the one-week horizon, the top weekly Bitcoin momentum quintile averages 11.22% per week (Sharpe 0.45) versus 2.60% per week (Sharpe 0.19) for the bottom quintile.
3. **Attention over production costs.** Investor attention proxies (Google searches and Twitter post counts) predict 1- to 2-week returns, while electricity and mining-hardware cost factors show no systematic return exposure.

The catch for live implementation is twofold. First, Liu and Tsyvinski's sample ends in 2018, before regulated US spot Bitcoin ETFs and the 2022 and 2026 Federal Reserve tightening cycles raised Bitcoin's equity correlation to 0.253 over 2015–2026. Second, their gross CoinMarketCap composite returns omit trading costs: a 1.80% taker round-trip fee on Coinbase destroys weekly momentum churn. Capturing their persistence effect in practice requires slower monthly or quarterly trend and macro-regime filters.

### Global Order-Flow Dominance and Single-Venue Reality

In *Trading and Arbitrage in Cryptocurrency Markets* (*Journal of Financial Economics*, 2020; reviewed in [crypto-trading-and-arbitrage.md](../../docs/literature/crypto-trading-and-arbitrage.md)), Igor Makarov and Antoinette Schoar examine tick-level trades across 34 exchanges in 19 countries during 2017–2018. They document over $1 billion (roughly $1.27 billion) in theoretical cross-exchange arbitrage spreads during December 2017–February 2018 driven by cross-border capital controls. More importantly for portfolio design, they decompose signed trading volume into a common global factor and idiosyncratic exchange shocks and find that the **common global order-flow component explains 80% to 85% of Bitcoin return variance**.

That result has an immediate portfolio consequence: diversifying *within* crypto across altcoins fails during liquidity contractions because the same global flow shock hits every coin simultaneously. Genuine diversification requires pairing Bitcoin with assets driven by different balance sheets—physical gold (`GLD`) and US Treasuries (`VGSH`, `VGIT`, `GOVT`)—while executing on one regulated US dollar venue (`coinbase-exchange`) to avoid offshore wash trading and fiat-rail settlement risk.

### Stablecoin Liquidity as a Structural Tail Risk

In *Is Bitcoin Really Untethered?* (*Journal of Finance*, 2020; reviewed in [bitcoin-tether-manipulation.md](../../docs/literature/bitcoin-tether-manipulation.md)), John M. Griffin and Amin Shams trace Omni-layer Tether (USDT) and Bitcoin blockchain flows from March 2017 to March 2018. They find that fewer than 1% of hours with heavy lagged Tether flows from a single large Bitfinex entity coincided with roughly 50% of Bitcoin's 2017 price surge. Subsequent research disputes whether those flows reflect unbacked supply-push manipulation or institutional OTC arbitrage demand, and our repository holds no on-chain stablecoin ledger to trade directly. Still, the structural lesson stands: offshore stablecoin liquidity and sudden regulatory or de-peg shocks can move Coinbase's spot `BTC-USD` price violently, reinforcing the case for strict volatility targeting and non-crypto reserves.

### Volatility Clustering Without Equity-Style Leverage Asymmetry

Baur and Dimpfl (2018) ([asymmetric-volatility-cryptocurrencies.md](../../docs/literature/asymmetric-volatility-cryptocurrencies.md)) show that Bitcoin lacks the classic equity leverage effect (where negative shocks raise volatility far more than positive shocks). Combined with Moreira and Muir's (2017) volatility-managed portfolio framework ([volatility-managed-portfolios.md](../../docs/literature/volatility-managed-portfolios.md)), scaling Bitcoin inversely by trailing realized volatility directly tames its 66.55% baseline variance without inadvertently betting against rebounds.

---

## 2. Eleven Years of `BTC-USD` Under the Microscope

All profile statistics come from `scripts/ticker_profile.py BTC-USD` and the local `coinbase-exchange/BTC-USD.jsonl` store spanning `2015-07-20` ($280.00) to `2026-12-30` ($49,949.03) — 4,182 daily bars with zero gaps longer than one day.

### Annual Returns and Liquidity Evolution (2015–2026)

| Year | Start Close | End Close | Annual Return | Median Daily Volume (USD) |
| --- | ---: | ---: | ---: | ---: |
| 2015 (from Jul 20) | $280.00 | $430.35 | +53.7% | $1.9M |
| 2016 | $430.35 | $973.37 | +126.2% | $2.8M |
| 2017 | $973.37 | $13,863.13 | +1,324.2% | $33.0M |
| 2018 | $13,863.13 | $3,691.86 | −73.4% | $71.4M |
| 2019 | $3,691.86 | $7,165.72 | +94.1% | $64.4M |
| 2020 | $7,165.72 | $28,990.08 | +304.6% | $122.0M |
| 2021 | $28,990.08 | $46,211.24 | +59.4% | $747.7M |
| 2022 | $46,211.24 | $16,530.35 | −64.2% | $534.2M |
| 2023 | $16,530.35 | $42,288.06 | +155.8% | $338.0M |
| 2024 | $42,288.06 | $93,354.22 | +120.8% | $710.6M |
| 2025 | $93,354.22 | $87,497.94 | −6.3% | $719.0M |
| 2026 (to Dec 30) | $87,497.94 | $49,949.03 | −42.9% | $556.5M |

Three empirical signatures jump out of this eleven-year distribution:

- **Fat tails on both sides, with slightly heavier right-tail bursts.** Daily skew is −0.04 and kurtosis is 11.30 (normal = 3). Hill tail exponents are 2.80 ± 0.19 on the lower tail and 2.50 ± 0.17 on the upper tail. The single worst day in our record was −38.81% on 2020-03-12 (COVID-19 liquidity dash); the single best day was +27.20% on 2017-07-20.
- **Persistent volatility clustering.** Raw daily autocorrelation is mild (−0.043 at lag 1, +0.023 at lag 5, −0.017 at lag 21; Bartlett IID SE 0.015), whereas absolute-return autocorrelation is strong and durable: 0.209 at lag 1, 0.173 at lag 5, and 0.139 at lag 21. Calm regimes stay calm for weeks, and violent regimes stay violent for weeks — the exact statistical precondition for inverse-volatility sizing.
- **Macro-regime sensitivity.** Across the profile's `VIXCLS` and `T10Y2Y` market-condition buckets, calm condition 1 (30.1% of days, n = 1,260) averages +0.410%/day (SE 0.101%) and condition 2 (66.5%, n = 2,780) averages +0.111%/day (SE 0.062%), whereas stress conditions 3 and 4 average −0.536%/day and −0.259%/day with daily standard deviations spiking to 4.31% and 6.28%.

### Q4 2026: Hawkish Fed Policy Meets Spot ETF Redemptions

In 2026Q4, `BTC-USD` fell 40.22% from $83,556.14 (2026-09-30) to $49,949.03 (2026-12-30). With 10-year Treasury yields above 5% and US spot Bitcoin ETFs recording heavy Q4 net redemptions, the quarter centered on three key sessions measured via `scripts/ticker_news.py BTC-USD`:

- **2026-10-28 (FOMC hold at 3.75%–4.00%):** +0.56% (+0.21% vs `SPY`).
- **2026-12-05 (Capitulation trough at $43,021.46):** −5.30% on a Saturday session (no US equity bar) amid ETF outflows and a brief cryptography panic narrative.
- **2026-12-09 (FOMC 25 bps hike to 4.00%–4.25%):** +6.67% (+6.62% vs `SPY`), a classic oversold relief bounce after the 12–0 unanimous hike was priced in.

---

## 3. Designing Ten High-Sharpe, Uncorrelated `btc-*` Engines

To prioritize **high Sharpe** and **low equity-market correlation** while respecting `coinbase-advanced-us` transaction costs, we deliberately excluded all equity tickers from our ten strategies and restricted rebalancing to monthly or quarterly schedules. Every strategy targets a specific, testable economic hypothesis across four families:

1. **Hard-Asset Trend Barbells (`btc-gld-invvol-barbell`, `btc-eth-gld-digital-gold-triad`):** Pair `BTC-USD` with physical gold `GLD` (and in the triad, `ETH-USD`) using 200-day or 126-day trend gates and 63-day inverse-volatility sizing scaled to 14%–15% target volatility.
2. **Sovereign-Bond & Gold All-Weather Triads (`btc-gld-vgit-all-weather`, `btc-gld-govt-sovereign-triad`, `btc-gld-vgsh-crisis-barbell`, `btc-vgit-risk-parity`):** Combine `BTC-USD` with `GLD` and US Treasuries (`VGIT`, `GOVT`, `VGSH`) at 10%–11% target volatility to test whether zero-equity multi-asset risk parity compresses drawdowns below 20% while maintaining high Sharpe.
3. **Macro-Liquidity Gates on Hard Assets (`btc-gld-dollar-falling`, `btc-gld-vix-calm`, `btc-real-yield-gld-shield`):** Hold inverse-volatility `BTC-USD` + `GLD` only when macro liquidity is supportive — falling broad US dollar (`DTWEXBGS`, quarterly), calm equity volatility (`VIXCLS` below its 252-day median, monthly), or non-rising 10-year TIPS real yields (`DFII10` at or below its 126-day lag, monthly) — and step into three-month Treasury bills otherwise.
4. **Standalone Volatility-Managed Trend (`btc-vol-managed-trend`):** Hold `BTC-USD` alone, scaled by 63-day volatility to a 25% annualized target when its 126-day return is positive, and bills otherwise.

---

## 4. The Complete Post-Test Leaderboard

All ten strategies were backtested sequentially (`--jobs 1`) through `2026-12-30` net of `coinbase-advanced-us` fees and range-estimated spreads. Notice that multi-asset strategies begin when their earliest companion ETF (`GLD` in 2005, `VGIT` in 2010) has sufficient lookback and seamlessly incorporate `BTC-USD` (and `ETH-USD`) upon listing, giving 16 to 21 years of cross-regime stress testing alongside dedicated post-source out-of-sample (OOS) splits (`2018-12-31`, or `2021-12-31` for `btc-gld-vix-calm`).

| Strategy | Span | Net Return | Vol | Net Sharpe | Sortino | Max DD | B&H Sharpe | Mkt Beta | FF5+Mom Alpha (SE) | R² | OOS Sharpe (vs B&H) | DSR | StepM | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: |
| `btc-vol-managed-trend` | 2015–2026 | +25.94% | 23.81% | **+1.00** | +1.51 | −44.00% | +1.01 | 0.073 | +25.19% (7.70%) | 0.020 | +0.89 (+0.90) | 1.000 | Fail | `candidate` |
| `btc-eth-gld-digital-gold-triad` | 2005–2026 | +15.94% | 14.69% | **+0.98** | +1.42 | −28.99% | +0.88 | 0.080 | +13.83% (3.20%) | 0.031 | +0.95 (+0.91) | 1.000 | **Pass** | `candidate` |
| `btc-gld-dollar-falling` | 2006–2026 | +12.75% | 13.04% | **+0.85** | +1.27 | −34.12% | +0.74 | 0.047 | +11.27% (3.06%) | 0.017 | **+1.18** (+0.82) | 1.000 | **Pass** | `candidate` |
| `btc-gld-invvol-barbell` | 2005–2026 | +12.28% | 13.08% | **+0.83** | +1.21 | −31.06% | +0.76 | 0.050 | +10.80% (2.80%) | 0.034 | **+1.01** (+0.82) | 1.000 | **Pass** | `candidate` |
| `btc-gld-vgit-all-weather` | 2005–2026 | +8.55% | 8.83% | **+0.81** | +1.18 | **−16.87%** | +0.74 | **0.000** | +7.26% (1.91%) | 0.025 | +0.97 (+0.81) | 1.000 | **Pass** | `candidate` |
| `btc-gld-govt-sovereign-triad` | 2005–2026 | +8.35% | 8.69% | +0.77 | +1.11 | −23.45% | +0.76 | 0.017 | +6.78% (1.88%) | 0.020 | +0.90 (+0.81) | 1.000 | **Pass** | `candidate` |
| `btc-gld-vix-calm` | 2005–2026 | +10.38% | 11.63% | +0.75 | +1.10 | −33.07% | +0.75 | 0.011 | +8.89% (2.63%) | **0.013** | **+0.86** (+0.27) | 1.000 | **Pass** | `candidate` |
| `btc-vgit-risk-parity` | 2010–2026 | +6.21% | 6.85% | +0.69 | +1.03 | −20.15% | +0.80 | **−0.033** | +5.62% (1.78%) | 0.021 | +0.94 (+0.84) | 0.998 | Fail | `candidate` |
| `btc-gld-vgsh-crisis-barbell` | 2005–2026 | +6.05% | 7.32% | +0.63 | +0.91 | **−15.34%** | +0.73 | 0.012 | +4.64% (1.58%) | 0.021 | +0.77 (+0.81) | 0.998 | Fail | `candidate` |
| `btc-real-yield-gld-shield` | 2005–2026 | +7.39% | 10.55% | +0.57 | +0.81 | −27.43% | +0.75 | 0.049 | +5.39% (2.28%) | 0.018 | **+1.06** (+0.82) | 0.996 | Fail | `candidate` |

---

## 5. Deep-Dive Autopsy: What Actually Worked, What Surprised Us, and Why

### 1. The Zero-Beta All-Weather Standout: `btc-gld-vgit-all-weather`

If an allocator wants one engine that embodies "high Sharpe and uncorrelated," `btc-gld-vgit-all-weather` is the cleanest proof of concept in the study. Pairing `BTC-USD`, `GLD`, and intermediate US Treasuries (`VGIT`) under a 200-day trend filter and 63-day inverse-volatility sizing (11% target vol) produced:

- **Literally zero equity beta:** `Mkt-RF = 0.000` (SE `0.011`), with `R² = 0.025` against the full six-factor Fama-French + Momentum model.
- **High risk-adjusted return with shallow drawdown:** +8.55%/yr at 8.83% volatility (Sharpe +0.81, Sortino +1.18) and a maximum drawdown of **−16.87%**, compared with −81.34% for buy-and-hold.
- **Strong out-of-sample persistence:** Post-2018 OOS Sharpe rose to **+0.97** versus +0.81 for buy-and-hold, passing both DSR (1.000) and StepM with +7.26%/yr alpha (SE 1.91%).

Why did `VGIT` beat both `VGSH` (`btc-gld-vgsh-crisis-barbell`, Sharpe +0.63, StepM fail) and `GOVT` (`btc-gld-govt-sovereign-triad`, Sharpe +0.77, DD −23.45%)? Short-term bills in `VGSH` offer too little duration convexity to offset gold and Bitcoin drawdowns, while broad-duration `GOVT` (combined with a faster 126-day trend gate) suffered deeper whipsaws during the 2022 bond shock. Intermediate duration (`VGIT`) with a 200-day filter hit the sweet spot between carry, crisis offset, and turnover control.

### 2. The Post-2018 Macro-Liquidity Champion: `btc-gld-dollar-falling`

Quarterly rebalancing on the broad US dollar (`DTWEXBGS` falling over 63 trading days) paired with inverse-volatility `BTC-USD` and `GLD` delivered the **highest post-2018 out-of-sample Sharpe in the entire study: +1.18 versus +0.82 for buy-and-hold** (across 2,921 post-2018 sessions!). Full-sample Sharpe reached +0.85 (+12.75%/yr, 13.04% vol, Sortino +1.27), FF5+Mom alpha hit +11.27%/yr (SE 3.06%), market beta stayed at 0.047 (`R² = 0.017`), and time in market was just 51.5%.

Crucially, checking the macro gate only **once per quarter** kept turnover at 0.0061 per day, neutralizing `coinbase-advanced-us` fees. When the dollar strengthened aggressively in 2022 and again during late-2026 Federal Reserve tightening, the quarterly dollar gate moved the book cleanly into three-month Treasury bills.

### 3. The Bear-Market Shield: `btc-gld-vix-calm`

`btc-gld-vix-calm` tests Iyer's (2022) post-COVID equity-spillover thesis on a hard-asset barbell (`BTC-USD` + `GLD`) gated by `VIXCLS < median(VIXCLS, 252)`. Because Iyer's publication date sets the OOS split at `2021-12-31`, its out-of-sample window covers the exact brutal 2022–2026 regime — including both the 2022 Terra/FTX collapse and the 2026Q4 −40.22% crash.

In that post-2021 OOS window, buy-and-hold `BTC-USD` + `GLD` sagged to a **+0.27 Sharpe**, while `btc-gld-vix-calm` delivered a **+0.86 OOS Sharpe** — more than triple the benchmark — with a `0.011` equity beta, the lowest factor `R²` in the study (`0.013`), +8.89%/yr alpha, and full DSR (1.000) and StepM passes.

### 4. Does Adding Ether (`ETH-USD`) Help or Hurt?

Before running the backtest, Makarov and Schoar's (2020) finding that a single common order-flow factor drives 80%–85% of Bitcoin variance gave us reason to suspect that adding `ETH-USD` would merely add correlated volatility and Coinbase fee drag. The data surprised us: `btc-eth-gld-digital-gold-triad` posted the **highest full-sample Sharpe among all StepM-passing strategies (+0.98)**, compounding at +15.94%/yr with 14.69% volatility, −28.99% max drawdown (vs −73.14% B&H), +13.83%/yr FF5+Mom alpha (SE 3.20%), and 0.080 market beta.

Why did it work? Under 63-day inverse-volatility sizing and a 126-day trend filter, `GLD` still absorbs the majority of capital weight while `BTC-USD` and `ETH-USD` each take small, volatility-capped sleeves that turn off independently when either coin breaks its six-month trend. In post-2018 OOS, it still beat buy-and-hold (+0.95 vs +0.91) while cutting max drawdown by 44 percentage points.

### 5. Why the Four StepM Misses Still Inform Portfolio Construction

Even the four strategies that passed DSR (`0.996–1.000`) and earned `candidate` but missed StepM reveal sharp structural lessons:

- **`btc-vol-managed-trend` (Sharpe +1.00, alpha +25.19%/yr, Mkt-RF 0.073):** Achieved the highest headline Sharpe (+1.00) and Sortino (+1.51) of all ten strategies while cutting Bitcoin's −83.80% drawdown nearly in half (−44.00%). Yet over its shorter 2015–2026 single-asset span (4,047 bars), its +25.19%/yr alpha carried a wide 7.70% standard error, and its post-2018 OOS Sharpe (+0.89) merely matched buy-and-hold (+0.90). Volatility management alone cuts drawdown dramatically, but pairing with `GLD` is what unlocks StepM-verified alpha.
- **`btc-vgit-risk-parity` (Sharpe +0.69, Mkt-RF −0.033, OOS +0.94 vs +0.84):** Delivered the only **negative equity beta** (−0.033, SE 0.008) in the suite and beat buy-and-hold out of sample (+0.94 vs +0.84) with a −20.15% max drawdown. Without gold, however, it had no inflation hedge during 2022 when both bonds and Bitcoin fell together, costing it StepM.
- **`btc-gld-vgsh-crisis-barbell` (Sharpe +0.63, Max DD −15.34%, Mkt-RF 0.012):** Produced the shallowest maximum drawdown of all ten strategies (−15.34%), making it the tightest capital-preservation sleeve, but diluting risk into 1–3 year Treasuries lowered alpha (+4.64%/yr) just below the StepM bar.
- **`btc-real-yield-gld-shield` (Sharpe +0.57 full-sample, OOS +1.06 vs +0.82):** Look closely at the split: before 2019, real-yield gating lagged buy-and-hold (+0.51 vs +0.78), because gold and early Bitcoin were not yet tightly tethered to 10-year TIPS yields. After 2018 — when institutional ETFs and Federal Reserve tightening cycles made real yields the dominant macro lever — its OOS Sharpe **more than doubled to +1.06 versus +0.82 for buy-and-hold**.

---

## 6. Execution Friction, Tax, and Structural Caveats

Several practical constraints keep all ten strategies in `prelive` status rather than immediate live deployment:

1. **Coinbase fee drag and range-estimated spreads.** Every `BTC-USD` and `ETH-USD` trade pays `coinbase-advanced-us` Intro-tier taker fees (0.90% per side) plus a bar-range spread estimate. Although monthly and quarterly rebalancing kept turnover low (`0.0048` to `0.0111` daily), quoted Coinbase order-book spreads (#2648) are needed to verify exact execution slippage during violent days like 2020-03-12 or 2026-12-05.
2. **Excess-after-costs-and-tax check.** None of the ten strategies passed the harness's `excess after costs and tax` check against raw buy-and-hold `BTC-USD` + `GLD`, because buy-and-hold pays zero rebalancing fees and defers capital gains indefinitely while riding Bitcoin's +57.28%/yr 2015–2026 run. What these strategies trade away in raw compounded total return, they convert into a 50 to 65 percentage point reduction in maximum drawdown and near-zero equity beta.
3. **Survivorship and single-venue limits.** `BTC-USD` is the surviving flagship of crypto, and Coinbase Exchange omits offshore perpetuals and US spot ETF flows. Meanwhile, offshore stablecoin liquidity shocks ([bitcoin-tether-manipulation.md](../../docs/literature/bitcoin-tether-manipulation.md)) remain an unmodeled tail risk.
4. **Hindsight caution.** Every design choice in this study was informed by data through `2026-12-30`. The true test of these six StepM-passing engines — especially `btc-gld-vgit-all-weather` (0.000 equity beta), `btc-gld-dollar-falling` (+1.18 post-2018 OOS Sharpe), and `btc-gld-vix-calm` (+0.86 post-2021 OOS Sharpe) — begins on `2026-12-31` forward.

---

## 7. Bottom Line

You do not need equity beta — or an 84% drawdown — to harness Bitcoin in a systematic portfolio. Across ten zero-equity strategies tested net of Coinbase's 90 bps taker fees, three conclusions stand out clearly:

- **Pair, don't just time.** Standalone volatility-managed trend (`btc-vol-managed-trend`) halves Bitcoin's drawdown to −44.0% at a +1.00 Sharpe, but pairing `BTC-USD` with `GLD` and `VGIT` (`btc-gld-vgit-all-weather`) cuts drawdown to **−16.87%** at a **0.000 equity beta**, +0.81 full-sample Sharpe (+0.97 OOS), and passes StepM.
- **Macro liquidity gates shine out of sample.** Quarterly dollar-weakness gating (`btc-gld-dollar-falling`, +1.18 post-2018 OOS Sharpe) and monthly calm-VIX gating (`btc-gld-vix-calm`, +0.86 vs +0.27 post-2021 OOS Sharpe) both pass StepM while keeping equity `R²` below 0.018.
- **Slow rebalancing is mandatory on regulated US crypto venues.** Quarterly and monthly schedules keep turnover low enough that all ten designs survive Coinbase fees as `candidate` strategies, whereas faster crypto timing rules in the repository overwhelmingly fail.
