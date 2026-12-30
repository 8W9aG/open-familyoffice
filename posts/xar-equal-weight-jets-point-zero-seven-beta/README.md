# Equal-Weight Jets at 0.07 Beta: Harvesting Diversification Return Around XAR

Published 2026-12-30.

Most investors treat aerospace and defense as a single monolithic trade: buy the mega-cap prime contractors when geopolitical headlines flare and hold through the budget cycle. The SPDR S&P Aerospace & Defense ETF (`XAR`) breaks that mold. By tracking the modified equal-weighted S&P Aerospace & Defense Select Industry Index across roughly 45 to 50 U.S. defense and aerospace equities, `XAR` replaces top-heavy prime concentration with quarterly mechanical weight resets across mid-cap component makers, propulsion specialists, defense electronics firms, and traditional primes.

Over 15.2 years of live trading (`2011-09-29` through `2026-12-29`), that construction delivered **17.09% annualized return** at **22.80% volatility** (`0.73 ± 0.26` Sharpe over `DTB3`) with a **0.746** daily correlation to `SPY`—meaningfully lower than cap-weighted peer `PPA` (`0.843`). Yet equal-weighting does not eliminate crash risk. `XAR` fell **46.36%** in 28 trading days during the 2020 COVID-19 aviation freeze, dropped **27.55%** during the 2022 rate-tightening cycle, and lost **-1.372% per day** in high-VIX stress Condition 3.

This deep dive asks a concrete portfolio-construction question: **how do you extract high-Sharpe, genuinely uncorrelated returns around `XAR` without getting steamrolled by sudden aviation crashes or rate shocks?** We onboarded `XAR` into the registry, reviewed three foundational papers alongside the repository's defense literature, profiled all 3,834 daily bars, and backtested **10 systematic strategies** spanning uncorrelated multi-asset risk parity, equal-versus-cap defense rotation, single-name volatility/VIX filtering, and a pure market-neutral `XAR`/`SPY` spread.

The results divide cleanly. **Nine of ten strategies pass Deflated Sharpe Ratio (DSR) as `candidate`, four clear StepM at 10% family-wise error against zero, and one fails cleanly as `rejected`.** The central lesson is unambiguous: forcing zero equity beta through a two-asset long-short spread (`xar-spy-idiosyncratic-spread`, `+0.056` Sharpe, `rejected`) destroys the risk premium and leaves whipsaw noise, whereas pairing `XAR` with orthogonal non-equity sleeves (`GLD`, `VGIT`, `BTC-USD`) delivers **+0.75 to +0.89 full-sample Sharpe (+0.83 to +0.97 post-source)** at **0.07 to 0.22 equity beta**.

---

## 1. Anatomy of `XAR`: Mechanics, Costs, and Offshore Tax Reality

State Street Global Advisors launched `XAR` (ISIN `US78464A6313`, CUSIP `78464A631`) on 2011-09-28 on NYSE Arca. SSGA Funds Management, Inc. manages the fund passively against the S&P Aerospace & Defense Select Industry Index for a **0.35% gross expense ratio**—23 basis points cheaper than cap-weighted peer `PPA` (0.58%).

The structural difference between `XAR` and cap-weighted defense ETFs drives every return and risk property that follows:

- **Modified equal-weighting vs mega-cap concentration:** Cap-weighted `PPA` places more than 60% of its assets in its top ten holdings, anchored near 9%–10% each in GE Aerospace, `RTX`, and `LMT`. `XAR` resets roughly 45 to 50 constituents quarterly (third Friday of March, June, September, and December) toward modified equal weights subject to float and liquidity caps. Top-ten concentration sits near **32% to 34%**, with individual names clustering around **3.0% to 3.5%** at rebalance. Mid-cap aerospace suppliers, aftermarket parts specialists (such as TransDigm and HEICO), shipbuilding (`HII`), and defense-tech innovators carry the same starting weight as mega-cap primes.
- **Liquidity and execution friction:** Over the 252 trading days ending `2026-12-29`, `XAR` traded a median of **236,050 shares ($61.05 million)** per day—higher dollar turnover than `PPA` ($36.92 million). State Street reports a **0.11% (11 bps)** 30-day median bid-ask spread, recorded directly in `registry/tickers/XAR.yaml`. That 11 bps half-spread makes high-frequency churning expensive but leaves monthly rebalancing virtually frictionless (costs consume roughly 5% of gross Sharpe across our monthly strategies, well inside Carver's one-third threshold).
- **U.K. HMRC offshore tax status:** A live check of HMRC's `2026-12-04` approved offshore reporting funds list confirms that `XAR` (`US78464A6313`) is **not** a U.K. reporting fund. Under `open_familyoffice/offshore_funds/__init__.py` and `open_familyoffice/costs/tax.py`, U.K. disposal gains are therefore taxed as **offshore income gains** at marginal income tax rates without the annual capital gains allowance. U.S., Australian, New Zealand, and UAE investors follow standard U.S. ETF rules (0% / 15% / 30% dividend withholding). Every backtest in this study applies full transaction costs and U.K. offshore-fund tax rules by default.

---

## 2. Literature Synthesis: Why Rebalancing and Procurement Dispersion Matter

To ground our hypotheses before running a single backtest, we added three literature reviews to `docs/literature/` and integrated them with the repository's existing defense-economics corpus:

1. **Booth and Fama (1992), *Diversification Returns and Asset Contributions*** (`docs/literature/diversification-returns-asset-contributions.md`): Formalizes why a constantly rebalanced portfolio compounds faster than the weighted average of its constituents' standalone geometric returns. An asset's contribution to a rebalanced portfolio equals its arithmetic mean minus half its *covariance with the portfolio*, rather than half its *own variance*. Inside `XAR`, quarterly weight resets harvest this gap across 45–50 imperfectly correlated aerospace and defense names. At the portfolio level, pairing `XAR` with low-covariance non-equity assets (`GLD`, `VGIT`, `BTC-USD`) amplifies the same mathematical mechanism.
2. **Willenbrock (2011), *Diversification Return, Portfolio Rebalancing, and the Commodity Return Puzzle*** (`docs/literature/diversification-return-portfolio-rebalancing.md`): Clarifies that passive variance reduction alone does *not* generate diversification return. The active rebalancing transaction—selling relative winners and buying relative losers back to target weights—is what harvests the excess geometric growth rate. Willenbrock also supplies the crucial caveat: in a single strongly trending asset without mean reversion, frequent rebalancing trims winners early and trails buy-and-hold.
3. **Capelle-Blancard and Couderc (2008), *What Drives the Market Value of Firms in the Defense Industry?*** (`docs/literature/defense-industry-market-value.md`): Examines the 58 largest global defense firms from 1995 to 2005 with GARCH abnormal-return screens matched to public news. Alongside routine earnings and analyst revisions, defense equities jump on sector-specific catalysts—contract awards, bid rumors, M&A consolidation, and geopolitical conflicts. Those idiosyncratic firm-level jumps create wide cross-sectional dispersion inside `XAR`, which equal-weighting diversifies while volatility bursts demand explicit risk scaling.
4. **Repository defense and equal-weight canon:** [Plyakha, Uppal, and Vilkov (2021)](../../docs/literature/equal-or-value-weighting.md) decompose equal-weight outperformance into ~58% systematic size/value tilt and ~42% contrarian rebalancing alpha. [Fisher and Peters (2010)](../../docs/literature/defense-stock-fiscal-shocks.md) show defense stock excess returns capitalize unanticipated government spending shocks ahead of national accounts. [Berndt, Lustig, and Yeltekin (2012)](../../docs/literature/fiscal-shocks-debt-financing.md) link defense-equity fiscal shocks to Treasury bond financing. [Apergis et al. (2018)](../../docs/literature/geopolitical-risk-defense-volatility.md) show geopolitical risk predicts defense *volatility* rather than returns, while [Caldara and Iacoviello (2022)](../../docs/literature/measuring-geopolitical-risk.md) tie geopolitical spikes to broad equity drawdowns.

Together, this literature predicts three testable regularities: (1) `XAR` should carry a higher long-run return and higher volatility than cap-weighted `PPA` due to mid-cap tilts and quarterly rebalancing; (2) geopolitical and aviation shocks should cluster strongly in volatility, making volatility-managed sizing essential; and (3) combining `XAR` with orthogonal macro assets should outperform single-name timing on both Sharpe and equity-beta neutrality.

---

## 3. Empirical Profile: 15.2 Years of `XAR` (`2011-09-29` to `2026-12-29`)

Running `scripts/ticker_profile.py XAR` across all **3,834 daily bars** (`3,833` daily returns, zero gaps longer than 7 calendar days; longest gap 5 days during Hurricane Sandy, `2012-10-26` to `2012-10-31`) yields a remarkably crisp statistical fingerprint:

| Statistic | `XAR` (`2011-09-29`..`2026-12-29`) | Benchmark / Reference |
| --- | ---: | ---: |
| Last Close (`2026-12-29`) | $237.35 | -19.92% below `2026-08-14` ATH ($296.39 adj) |
| Annualized Return | +17.09% | `PPA` full-span (2005–2026): +13.14% |
| Annualized Volatility | 22.80% | `PPA` full-span: 20.79% |
| Sharpe Ratio (over `DTB3`) | 0.73 ± 0.26 | `PPA` full-span: 0.61 ± 0.22 |
| Max Drawdown | -46.36% (`2020-02-12`..`2020-03-23`) | Recovered in 297 calendar days |
| 2022 Rate-Shock Drawdown | -27.55% (`2022-03-24`..`2022-09-30`) | Deeper than `PPA` (-18.37%) |
| Skew / Excess Kurtosis | -0.27 / 10.92 (normal = 3) | Mild left skew, fat tails |
| Hill Tail $\alpha$ (Lower / Upper) | 2.87 ± 0.21 / 2.87 ± 0.21 | Perfectly symmetric power-law tails |
| Raw Autocorr (Lag 1 / 5 / 21) | -0.011 / +0.007 / -0.017 | Bartlett IID SE: 0.016 (no raw serial signal) |
| Abs Autocorr (Lag 1 / 5 / 21) | 0.264 / 0.242 / 0.151 | Persistent volatility clustering |

### Regime Asymmetry: Calm Markets Pay Everything, High-VIX Regimes Destroy Capital

Cross-tabulating `XAR` daily returns against `VIXCLS` and the `T10Y2Y` yield curve exposes the sharpest structural feature in the dataset:

| Market Condition (`VIXCLS`, `T10Y2Y`) | Share of Days | Count (`n`) | Daily Mean | Std Error | Daily Std Dev |
| --- | ---: | ---: | ---: | ---: | ---: |
| Condition 1 (Calm VIX, normal curve) | 46.6% | 1,785 | +0.104% | 0.026% | 1.094% |
| Condition 2 (Calm VIX, flat/inverted) | 49.6% | 1,903 | +0.089% | 0.033% | 1.461% |
| Condition 3 (High VIX, normal curve) | 0.9% | 34 | **-1.372%** | 0.543% | 3.168% |
| Condition 4 (High VIX, flat/inverted) | 2.9% | 111 | **-0.252%** | 0.328% | 3.458% |

Calm-VIX regimes represent **96.2% of trading days** and account for **over 100% of `XAR`'s cumulative wealth creation** at 1.09%–1.46% daily volatility. The remaining **3.8% of high-VIX sessions** suffer negative daily means—peaking at **-1.372%/day** in Condition 3—at **triple the daily standard deviation (3.17%–3.46%)**.

### Correlations and Orthogonal Macro Anchors

Over all overlapping daily bars, `XAR`'s benchmark exposures reveal why it is an unusually versatile building block for low-beta multi-asset sleeves:

- **`SPY` (`n = 3,833`):** correlation **0.746**, Newey-West beta **1.01 ± 0.02** (nearly 10 correlation points more independent of the S&P 500 than `PPA` at 0.843).
- **`AGG` (`n = 3,832`):** correlation **0.071**, beta **0.34 ± 0.17** — virtually orthogonal to investment-grade fixed income.
- **`GLD` (`n = 3,833`):** correlation **0.114**, beta **0.15 ± 0.03** — near-zero daily co-movement with physical bullion despite shared geopolitical tailwinds.
- **`BTC-USD` (`n = 2,878`):** correlation **0.214**, beta **0.09 ± 0.01** — low correlation with spot bitcoin.

Calendar patterns show firmer Mondays (+0.103% ± 0.056%) and Fridays (+0.103% ± 0.049%) than mid-week sessions (+0.050% to +0.060%), with November (+0.212% ± 0.089%) and February (+0.162% ± 0.081%) leading while March (-0.069%) and September (-0.063%) lag.

### Q4 2026 Tape: Mid-Cap Beta Around Elections and the Fed

In 2026 year-to-date through `2026-12-29`, `XAR` finished slightly negative (**-1.43%**) after pulling back 19.92% from its `2026-08-14` peak, while posting **+2.70%** in Q4 2026 (`scripts/ticker_news.py XAR`). Major Q4 catalysts amplified `XAR`'s mid-cap dispersion relative to `SPY`:

- **`2026-10-26` (+2.60%, +1.89% less `SPY`):** Q3 defense earnings and backlog expansions lifted aerospace suppliers.
- **`2026-11-04` (-3.65%, -5.30% less `SPY`) and `2026-11-05` (-5.01%, -0.60% less `SPY`):** Following the November 3 U.S. midterm elections, investors repriced potential NDAA budget scrutiny sharply across mid-cap contractors.
- **`2026-11-09` (+5.53%, +3.16% less `SPY`):** Dip-buying on NATO rearmament backlogs snapped back more aggressively in `XAR` than in `PPA` (+4.00%).
- **`2026-12-09` (+2.85%, +2.80% less `SPY`):** Following the FOMC's unanimous 25-bps hike to 4.00%–4.25%, `XAR` decoupled sharply upward against flat broad equities.

---

## 4. Ten Systematic Strategies: Complete Backtest Results

We designed **10 strategies** across four structural families—all prioritizing high risk-adjusted return and low market correlation—and ran every rule sequentially through `scripts/backtest.py` with full transaction costs, look-ahead oracle verification, Fama-French 5-factor + momentum regressions, Deflated Sharpe Ratio (DSR), Romano-Wolf StepM multiple-testing correction, and U.K. offshore-fund taxation.

*Note on multi-asset backtest spans:* The harness simulates over the union of constituent histories (buying late-listing tickers like `XAR` in 2011 and `BTC-USD` in 2015 upon listing). We therefore report both the **full-sample net Sharpe** and the **post-source out-of-sample Sharpe** (post-2010 or post-2015, where all sleeves trade live).

| Strategy | Net CAGR | Net Vol | Full SR | Post-Source SR (vs B&H) | Max DD | Mkt Beta | FF5+Mom Alpha | DSR | StepM | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: |
| `xar-gld-btc-triad` | +15.17% | 15.27% | **+0.892** | **+0.97** (+0.87) | -24.28% | +0.218 | +11.75% ± 3.13% | 1.000 | **Pass** | `candidate` |
| `xar-gld-geopolitical-barbell` | +11.86% | 13.29% | **+0.778** | **+0.83** (+0.77) | -23.56% | +0.191 | +8.07% ± 2.68% | 1.000 | **Pass** | `candidate` |
| `xar-gld-vgit-all-weather` | +8.74% | 9.52% | **+0.751** | **+0.86** (+0.75) | -18.39% | **+0.074** | +6.13% ± 1.97% | 1.000 | **Pass** | `candidate` |
| `xar-vht-gld-defensive-triad` | +9.63% | 11.96% | +0.683 | +0.87 (+0.88) | -24.13% | +0.307 | +4.41% ± 2.10% | 0.999 | Fail | `candidate` |
| `xar-vix-regime-vol-target` | +11.37% | 14.81% | +0.663 | +0.68 (+0.71) | -31.48% | +0.481 | +4.20% ± 3.19% | 0.995 | Fail | `candidate` |
| `xar-gld-vgsh-crisis-barbell` | +6.21% | 7.47% | +0.619 | +0.75 (+0.75) | -15.34% | **+0.066** | +3.74% ± 1.55% | 0.998 | Fail | `candidate` |
| `xar-ppa-equal-vs-cap-duel` | +9.09% | 13.27% | +0.582 | **+0.82** (+0.77) | -24.10% | +0.349 | +4.07% ± 2.42% | 0.996 | **Pass** | `candidate` |
| `xar-vol-managed-trend` | +9.79% | 15.16% | +0.579 | +0.57 (+0.71) | -40.54% | +0.555 | +1.15% ± 3.12% | 0.986 | Fail | `candidate` |
| `xar-vgit-risk-parity` | +5.15% | 6.68% | +0.534 | **+0.81** (+0.77) | **-11.50%** | +0.120 | +1.99% ± 1.54% | 0.984 | Fail | `candidate` |
| `xar-spy-idiosyncratic-spread` | +1.92% | 7.52% | +0.056 | +0.29 (+6.57) | -20.27% | -0.007 | +0.47% ± 1.86% | 0.585 | Fail | `rejected` |

---

## 5. Deep Post-Mortem: What Worked, What Failed, and Why

### Tier 1: The Three Uncorrelated StepM Winners (0.07–0.22 Beta, +0.75–+0.89 Full Sharpe)

The three strongest strategies in the entire experiment share an identical architecture: **monthly 200-day trend filtering (`return(price, 200) > 0`) combined with 63-day inverse-volatility weighting across orthogonal macro engines**, parking excluded sleeves in three-month Treasury bills (`DTB3`). Every one of the three cleared both DSR (`1.000`) and StepM (`Pass`) AND beat its buy-and-hold benchmark on both full-sample and post-source Sharpe:

1. **`xar-gld-btc-triad` (+15.17%/yr, +0.892 Sharpe, -24.28% DD, +0.218 beta):** Combining physical defense capacity (`XAR`), physical bullion (`GLD`), and digital scarcity (`BTC-USD`) at a 16% volatility target produced the highest full-sample Sharpe (+0.892 vs +0.815 buy-and-hold), the highest post-2015 Sharpe (**+0.97** vs +0.87), and **+11.75% ± 3.13%** annualized FF5+Mom alpha (`R^2 = 0.137`). Critically, inverse-volatility sizing prevented `BTC-USD` from hijacking portfolio risk, slashing the 1/N buy-and-hold drawdown from **-80.80%** to **-24.28%**.
2. **`xar-gld-geopolitical-barbell` (+11.86%/yr, +0.778 Sharpe, -23.56% DD, +0.191 beta):** For allocators who exclude crypto, pairing just `XAR` and `GLD` at a 14% volatility target is remarkably clean. Both assets benefit from geopolitical rearmament and sovereign fiscal stress yet correlate at only **0.114** daily. The barbell beat 1/N buy-and-hold on full-sample Sharpe (+0.778 vs +0.750) and post-2015 Sharpe (+0.83 vs +0.77), cut max drawdown from -39.52% to -23.56%, and generated **+8.07% ± 2.68%** FF5+Mom alpha (`R^2 = 0.145`).
3. **`xar-gld-vgit-all-weather` (+8.74%/yr, +0.751 Sharpe, -18.39% DD, +0.074 beta):** This is the purest low-correlation workhorse in the suite. Adding intermediate Treasuries (`VGIT`) to `XAR` and `GLD` at a 12% volatility target drove market beta down to **+0.074** (down-market beta +0.085, up-market beta +0.063) and FF5+Mom `R^2` to **0.087**, while still generating **+6.13% ± 1.97%** annualized alpha and lifting post-2010 Sharpe to **+0.86** against the benchmark's +0.75. Notice why the 200-day trend filter matters so much here: during the 2022 bond bear market, the trend gate stepped `VGIT` into bills, keeping total drawdown to -18.39% instead of -32.38%.

### Tier 2: Equal-Weight vs Cap-Weight Defense Rotation (`xar-ppa-equal-vs-cap-duel`)

Our fourth StepM winner proves that `XAR` and `PPA` are structural complements, not duplicates. `xar-ppa-equal-vs-cap-duel` rotates monthly into the trailing 126-day leader between modified equal-weight `XAR` and cap-weight `PPA` (at 16% target volatility, stepping to bills when both are negative).

- **Full-sample:** `+9.09%/yr`, `+0.582` Sharpe (vs `+0.574` B&H), cutting max drawdown by more than half from **-57.44%** to **-24.10%** at `+0.349` market beta (`+4.07% ± 2.42%` FF5+Mom alpha, **StepM Pass**).
- **Post-2015 (when both ETFs trade live):** Sharpe jumps to **+0.82** against the benchmark's **+0.77**.

The economic mechanism directly validates Plyakha, Uppal, and Vilkov (2021): during risk-on mid-cap aerospace expansions, `XAR`'s equal-weight mid-cap tilt leads; during rate-tightening cycles like 2022 (`XAR` -27.55% vs `PPA` -18.37%), mega-cap primes in `PPA` cushion the drawdown, and the absolute momentum gate exits both into bills when the entire sector breaks down.

### Tier 3: Why Single-Name Timing and Ultra-Low-Vol Bond Sleeves Missed StepM

Five strategies passed DSR (`0.984`–`0.999`) as `candidate` but missed StepM on alpha—and each miss teaches a specific lesson:

- **`xar-vix-regime-vol-target` (+11.37%/yr, +0.663 SR, -31.48% DD) vs `xar-vol-managed-trend` (+9.79%/yr, +0.579 SR, -40.54% DD):** Comparing the two single-name rules directly shows that **gating `XAR` by `VIXCLS < 25` beats a 200-day moving-average filter by +0.084 Sharpe and 906 bps of drawdown protection**. Why did both still trail `XAR` buy-and-hold's +0.703 Sharpe? Because the 2020 COVID aviation collapse unfolded in just **28 trading days** (`2020-02-12` to `2020-03-23`)—faster than a monthly rebalance can react—and then snapped back to all-time highs in 297 days, leaving a monthly trend filter under-invested during the V-shaped recovery.
- **`xar-gld-vgsh-crisis-barbell` (+6.21%/yr, +0.619 SR, -15.34% DD, +0.066 beta) and `xar-vgit-risk-parity` (+5.15%/yr, +0.534 SR, -11.50% DD, +0.120 beta):** Replacing intermediate Treasuries with ultra-short `VGSH` achieved the lowest positive equity beta in the entire study (**+0.066**), while pairing `XAR` with `VGIT` alone achieved the smallest maximum drawdown (**-11.50%**) and a strong **+0.81** post-2010 Sharpe (vs +0.77 B&H). Both missed StepM solely because `VGSH` and `VGIT` dominated inverse-volatility weights during low-vol bond regimes, capping total upside in the pre-2011 portion of the union window.
- **`xar-vht-gld-defensive-triad` (+9.63%/yr, +0.683 SR, -24.13% DD, +0.307 beta):** Adding healthcare (`VHT`) raised market beta from +0.191 (`xar-gld-geopolitical-barbell`) to +0.307 and `R^2` from 0.145 to 0.327, diluting alpha (+4.41% vs +8.07%). Two equities plus gold is simply more correlated to the S&P 500 than one equity plus gold and Treasuries.

### Tier 4: The Falsification — Why `xar-spy-idiosyncratic-spread` Failed (`rejected`)

The single rejection in the study—`xar-spy-idiosyncratic-spread` (`+1.92%/yr`, `+0.056` Sharpe, `-20.27%` max drawdown, DSR `0.585`, `rejected`)—is arguably the most important result for anyone chasing uncorrelated returns.

On paper, a monthly long-short 126-day momentum spread between `XAR` and `SPY` looks ideal: it delivered **-0.007 market beta** (`R^2 = 0.068`). In practice, shorting `SPY` (or shorting `XAR`) inside a two-asset pair forfeits the secular equity risk premium while exposing the portfolio to sharp, mean-reverting relative-performance whipsaws around election cycles, budget headlines, and aviation shocks. Zero beta achieved by shorting a correlated equity index produced **+0.056 Sharpe**; near-zero beta achieved by combining `XAR` with genuinely orthogonal positive-carry assets (`GLD`, `VGIT`, `BTC-USD`) produced **+0.751 to +0.892 Sharpe**.

---

## 6. Practical Takeaways for Portfolio Construction

1. **Use `XAR` as a diversifying equity sleeve inside a multi-asset risk-parity engine, not as a standalone market-timing trade.** `xar-gld-vgit-all-weather` (+0.751 full SR, +0.86 post-2010 SR, +0.074 beta, -18.39% DD) and `xar-gld-geopolitical-barbell` (+0.778 full SR, +0.83 post-2015 SR, +0.191 beta) deliver institutional-grade risk-adjusted returns with minimal equity correlation.
2. **If your mandate permits spot crypto, `xar-gld-btc-triad` is the highest-Sharpe uncorrelated engine in the suite** (+0.892 full SR, +0.97 post-2015 SR, +11.75% FF5+Mom alpha, +0.218 beta, -24.28% DD vs -80.80% buy-and-hold).
3. **If you want a pure defense equity allocation, rotate between `XAR` and `PPA` rather than betting on one weighting scheme forever.** `xar-ppa-equal-vs-cap-duel` clears StepM, halves buy-and-hold drawdown (-24.10% vs -57.44%), and lifts post-2015 Sharpe to +0.82.
4. **Watch U.K. offshore tax drag.** Because `XAR` is not an HMRC reporting fund, U.K. taxable investors should evaluate UCITS-domiciled equivalents with confirmed reporting-fund status or tax-sheltered wrappers before deploying high-turnover sleeves; U.S. investors face no offshore-fund penalty and benefit from `XAR`'s low 0.35% expense ratio.

---

## References and Artifacts

- Quarterly ticker research report: [docs/tickers/XAR.md](../../docs/tickers/XAR.md)
- New literature reviews: [Booth & Fama (1992)](../../docs/literature/diversification-returns-asset-contributions.md), [Willenbrock (2011)](../../docs/literature/diversification-return-portfolio-rebalancing.md), [Capelle-Blancard & Couderc (2008)](../../docs/literature/defense-industry-market-value.md)
- Strategy specifications and backtest results: `registry/strategies/xar-*.{yaml,md}` and `backtests/xar-*.json`
