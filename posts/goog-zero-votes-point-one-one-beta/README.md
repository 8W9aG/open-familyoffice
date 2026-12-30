# Zero Votes, 0.11 Beta, and Nine Percent Alpha: Twenty-Two Years of Alphabet Class C Across Ten Systematic Tests

Published 2026-12-30.

Alphabet Inc. Class C (`GOOG`) is an unusual equity instrument: a roughly \$3.5 trillion digital-platform empire whose public Class C shares carry zero voting rights, yet compounded at **23.59% a year** from August 2004 through December 2026. Over that 22-year span, `GOOG` delivered a **0.78 ± 0.21** Sharpe ratio over three-month Treasury bills—at the cost of **30.81%** annualized volatility, a **−65.29%** Global Financial Crisis drawdown, and a **1.02** beta to `SPY`.

Then 2026 broke the old Alphabet playbook. The company halted share buybacks, doubled nine-month capital spending to **\$132.0 billion** (pushing Q3 capital expenditures of \$51.4 billion past operating cash flow of \$42.3 billion), issued **\$80.8 billion** of debt, raised roughly **\$62 billion** in equity and convertible preferred stock, and absorbed massive mark-to-market GAAP EPS swings from its **\$75.2 billion** stake in SpaceX. Even as Q3 2026 revenue climbed 25% to \$127.6 billion and Google Cloud surged 103% to \$30.7 billion, `GOOG` fell **−12.29%** on October 29, 2026—its worst earnings session in history—and closed 2026-12-29 at **\$281.75**, down **−29.30%** from its May 13, 2026 peak of \$398.54.

This deep dive examines `GOOG` from first principles: three newly reviewed peer-reviewed papers on keyword auctions, corporate voting premiums, and competitive-bottleneck platforms; a full 22-year statistical profile in [docs/tickers/GOOG.md](../../docs/tickers/GOOG.md); and **ten systematically backtested `goog-*` strategies** designed specifically to prioritize **high Sharpe ratios and low market correlation**. Nine strategies earned `candidate` verdicts (four passing both the Deflated Sharpe Ratio and Romano-Wolf StepM), while one market-neutral long-short rule failed cleanly.

---

## 1. Anatomy of Alphabet Class C and the 2026 Regime Shift

Alphabet operates a three-class share structure (per the Q3 2026 Form 10-Q as of October 21, 2026):

| Class | Ticker | Votes per share | Shares outstanding | Role |
| --- | --- | ---: | ---: | --- |
| Class A | `GOOGL` | 1 | 5,888 million | Public voting common |
| Class B | Unlisted | 10 | 827 million | Founder super-voting control |
| Class C | `GOOG` | 0 | 5,579 million | Public non-voting capital stock |

Co-founders Larry Page and Sergey Brin hold **89.3%** of unlisted Class B shares, controlling **52.7%** of total voting power. Both `GOOG` and `GOOGL` hold identical dividend and liquidation claims, and both trade on Nasdaq at deep institutional liquidity (`GOOG` averaged a 252-day median of **18.69 million shares**, or **\$6.22 billion** per day, with a 3.71 bp SEC-measured quoted spread and ~0.2 bp IBKR commission).

Two data and microstructure nuances matter for systematic research:

1. **The 2014 symbol handoff:** Before April 3, 2014, `GOOG` was the ticker for Google's voting Class A shares. On April 3, 2014, Google created non-voting Class C shares under `GOOG` and moved Class A to `GOOGL`. In our store, `GOOG` links seamlessly across 5,626 daily bars from 2004-08-19 to 2026-12-29 with zero gaps longer than five days.
2. **The S&P 100 double-weighting trap:** Both `GOOG` and `GOOGL` sit in the S&P 100 and share identical `sec-xbrl` consolidated fundamentals. Cross-sectional accounting strategies (`quality-profit-safety-sp100`, `accruals-sp100`) routinely buy both tickers simultaneously, unintentionally doubling Alphabet's portfolio weight.

---

## 2. Literature Review: Auctions, Zero-Value Votes, and Platform Bottlenecks

To ground `GOOG`'s return drivers in peer-reviewed economics, we added three foundational reviews to `docs/literature/` alongside the repository's existing reviews on dual-class governance ([Extreme Governance](../../docs/literature/extreme-governance-dual-class.md)), two-sided platforms ([Platform Competition in Two-Sided Markets](../../docs/literature/platform-competition-two-sided-markets.md)), capital expenditure anomalies ([Capital Investment and Stock Returns](../../docs/literature/capital-investments-stock-returns.md)), and twin stocks ([Location of Trade and Twin Stocks](../../docs/literature/location-of-trade-twin-stocks.md)):

1. **Edelman, Ostrovsky, and Schwarz (2007, *American Economic Review*) — [Generalized Second-Price Auctions](../../docs/literature/generalized-second-price-auctions.md):** Proves that while the Generalized Second-Price (GSP) keyword auction behind Google Search lacks a dominant-strategy truth-telling equilibrium, its locally envy-free equilibria allocate ad slots efficiently and generate at least as much revenue as the Vickrey-Clarke-Groves mechanism. This explains why Search—still over 70% of Alphabet's revenue—monetizes commercial intent automatically as query volume and advertiser willingness to pay expand.
2. **Zingales (1995, *Quarterly Journal of Economics*) — [What Determines the Value of Corporate Votes?](../../docs/literature/value-of-corporate-votes.md):** Studies 94 U.S. dual-class firms and shows that the voting premium (averaging ~10.5% in his sample) is proportional to the product of two terms: the probability that an outside vote is pivotal in a control contest and the magnitude of private benefits of control. At Alphabet, because Page and Brin hold 52.7% of all votes via Class B shares, an outside Class A vote has **zero** probability of being pivotal. Zingales's model therefore predicts a near-zero voting premium—and our data confirms it. Across **3,204 trading days** from April 3, 2014 through December 29, 2026, `GOOGL` traded at a median premium of just **+0.10%** over `GOOG` (ranging from −4.35% to +5.31%, ending at +1.35% on December 29, 2026).
3. **Armstrong (2006, *RAND Journal of Economics*) — [Competition in Two-Sided Markets](../../docs/literature/competition-two-sided-markets.md):** Formalizes the *competitive bottleneck* regime: when one side of a platform single-homes (consumers defaulting to Google Search on Chrome or Android) while the other side multi-homes (advertisers buying across Search, YouTube, and Meta), platforms compete aggressively to win single-homing users and extract monopoly surplus from multi-homing advertisers. This frames the exact economic target of the U.S. search antitrust judgment barring exclusive default distribution contracts.

Finally, Titman, Wei, and Xie's capital-investment anomaly ([Capital Investment and Stock Returns](../../docs/literature/capital-investments-stock-returns.md)) warns that firms doubling capital expenditures tend to underperform in subsequent periods. Alphabet's 2026 transition from asset-light software buybacks to \$132 billion nine-month AI data-center capex and negative Q3 free cash flow directly triggers that empirical risk factor.

---

## 3. Twenty-Two Years of `GOOG`: Statistical Profile and Regime Asymmetry

From `scripts/ticker_profile.py GOOG` through `2026-12-29` (`5,626` daily bars, `5,625` returns):

- **Return and risk:** **+23.59%/yr** annualized return, **30.81%** annualized volatility, **0.78 ± 0.21** Sharpe ratio over `DTB3`.
- **Tail risk and drawdowns:** **−65.29%** maximum drawdown (`2007-11-06` to `2008-11-24`, 1,399 days to recover). Positive skewness (**+0.57**) and heavy kurtosis (**11.70** vs. 3 for normal), with Hill tail exponents of **2.58 ± 0.15** (lower) and **2.45 ± 0.15** (upper). Both tails are fat, and the positive right tail is a critical warning for any timing or shorting rule: missing `GOOG`'s explosive post-drawdown rebounds carries a steep opportunity cost.
- **Autocorrelation:** Raw daily returns are noise at lags 1 (−0.013), 5 (0.000), and 21 (+0.007) against a Bartlett SE of 0.013. Absolute returns show strong volatility clustering at lags 1 (**0.157**), 5 (**0.146**), and 21 (**0.098**), motivating 63-day inverse-volatility sizing.
- **Macro regime asymmetry (`VIXCLS` and `T10Y2Y`):** `GOOG` is a calm-market compounder that bleeds in stress regimes:

| Regime | Share of days | Days | Mean daily return | SE | Daily std |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 (Calm, steep curve) | 41.9% | 2,359 | +0.155% | 0.035% | 1.693% |
| 2 (Moderate) | 48.8% | 2,743 | +0.098% | 0.038% | 2.003% |
| 3 (Stress, inverted) | 1.7% | 93 | −0.475% | 0.317% | 3.057% |
| 4 (High VIX stress) | 7.6% | 430 | −0.029% | 0.118% | 2.439% |

- **Benchmark correlations:** `GOOG` correlates at **0.624** with `SPY` (beta **1.02 ± 0.02**), **0.193** with `BTC-USD` (beta 0.09), **0.036** with `GLD` (beta 0.06), and **0.023** with `AGG` (beta 0.14). That near-zero correlation with gold and Treasuries is the structural foundation of our high-Sharpe, low-beta strategy suite.

---

## 4. Ten Systematic Strategies Around `GOOG`: Full Backtest Results

To prioritize **high Sharpe ratios and low equity correlation**, we designed ten monthly systematic rules spanning four architectures: (1) orthogonal multi-asset triads pairing `GOOG` with `GLD`, `BTC-USD`, `NOC`, and `VHT`; (2) ultra-low-beta Treasury and gold barbells (`VGSH`, `VGIT`, `GLD`); (3) single-stock volatility-managed trend and hyperscaler cloud rotation (`MSFT`); and (4) a zero-beta long-short idiosyncratic momentum spread against `SPY`. Every strategy was backtested sequentially net of commissions, quoted spreads, and UK tax rules through `2026-12-29`.

| Strategy | Span (bars) | Net ret/yr | Vol | Net Sharpe | Sortino | Max DD | Mkt-RF $\beta$ | $R^2$ | FF5+Mom $\alpha$ | OOS Sharpe (vs bench) | DSR / StepM | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `goog-gld-btc-triad` | 2005–2026 (6,708) | +14.02% | 15.18% | **+0.84** | +1.23 | −30.55% | +0.274 | 0.176 | **+9.97% ± 2.94%** | **+0.95** (+0.80) | PASS / PASS | **candidate** |
| `goog-vht-gld-defensive-triad` | 2004–2026 (5,553) | +10.56% | 12.70% | **+0.73** | +1.05 | −27.78% | +0.372 | 0.344 | +4.88% ± 2.12% | **+0.95** (+0.83) | PASS / PASS | **candidate** |
| `goog-gld-platform-barbell` | 2005–2026 (5,406) | +11.17% | 13.57% | **+0.73** | +1.06 | −27.59% | +0.260 | 0.185 | +6.67% ± 2.60% | **+0.83** (+0.78) | PASS / PASS | **candidate** |
| `goog-gld-vgit-all-weather` | 2005–2026 (5,406) | +7.13% | 8.71% | **+0.64** | +0.94 | **−20.16%** | **+0.120** | 0.121 | +4.01% ± 1.75% | **+0.87** (+0.82) | PASS / FAIL | **candidate** |
| `goog-msft-cloud-duel` | 1987–2026 (10,073) | +11.93% | 17.18% | +0.58 | +0.83 | −64.10% | +0.470 | 0.316 | +4.31% ± 2.19% | +0.44 (+0.83) | PASS / FAIL | **candidate** |
| `goog-gld-vgsh-crisis-barbell` | 2005–2026 (5,406) | +6.13% | 8.12% | +0.56 | +0.83 | **−20.16%** | **+0.112** | **0.113** | +3.16% ± 1.67% | +0.68 (+0.76) | PASS / FAIL | **candidate** |
| `goog-noc-gld-orthogonal-triad` | 1982–2026 (11,127) | +10.32% | 12.96% | +0.53 | +0.77 | −38.70% | +0.294 | 0.159 | +2.97% ± 1.84% | **+0.97** (+0.91) | PASS / PASS | **candidate** |
| `goog-vol-managed-trend` | 2005–2026 (5,406) | +9.23% | 17.19% | +0.50 | +0.72 | −45.33% | +0.444 | 0.287 | +3.27% ± 3.21% | +0.78 (+0.81) | PASS / FAIL | **candidate** |
| `goog-vgit-risk-parity` | 2005–2026 (5,406) | +4.87% | 8.28% | +0.40 | +0.58 | −27.44% | +0.145 | 0.162 | +1.56% ± 1.66% | +0.73 (+0.78) | PASS / FAIL | **candidate** |
| `goog-spy-idiosyncratic-spread` | 2005–2026 (5,492) | −1.20% | 11.62% | −0.20 | −0.27 | −64.60% | −0.007 | 0.023 | −2.38% ± 2.49% | −0.04 (+6.70) | FAIL / FAIL | **rejected** |

---

## 5. Deep Analysis of the Four Architectural Tiers

### Tier 1: The Four DSR + StepM Survivors (High Sharpe, Low Beta, Real Alpha)

Four multi-asset strategies cleared both the Deflated Sharpe Ratio (`DSR = 1.000`) and Romano-Wolf StepM multiple-testing hurdles, and **all four beat their 1/N buy-and-hold benchmarks out of sample after 2009**:

- **`goog-gld-btc-triad` (Full-sample Sharpe +0.84, OOS +0.95, Alpha +9.97%/yr):** The undisputed risk-adjusted leader. By pairing `GOOG` with `GLD` (0.036 correlation) and `BTC-USD` (0.193 correlation) under a 200-day trend gate and 63-day inverse-volatility sizing (16% vol target), it earned **+14.02%/yr** at half of `GOOG`'s standalone volatility (15.18% vs. 30.81%) and less than half its drawdown (−30.55% vs. −65.29%). Its Fama-French 5 + Momentum alpha of **+9.97% ± 2.94%** ($t = 3.39$) arrives at just **0.274** market beta and **0.176** factor $R^2$—meaning over 82% of its return variance is orthogonal to standard equity factors.
- **`goog-gld-platform-barbell` (Sharpe +0.73, OOS +0.83, Alpha +6.67%/yr):** Strips away crypto entirely to test pure `GOOG` + `GLD`. With zero bond-duration drag, this two-sleeve barbell delivered **+11.17%/yr**, a **+1.06** Sortino ratio, **−27.59%** max drawdown, **0.260** market beta, and **+6.67% ± 2.60%** FF5+Momentum alpha. It proves that gold alone is sufficient to transform `GOOG` into a low-beta, StepM-passing sleeve.
- **`goog-vht-gld-defensive-triad` (Sharpe +0.73, OOS +0.95, Alpha +4.88%/yr):** Adding US healthcare (`VHT`) trimmed volatility further to 12.70% while matching the gold barbell's +0.73 full-sample Sharpe and surging to **+0.95** post-2009 OOS Sharpe (beating 1/N's +0.83). The trade-off is slightly higher equity beta (0.372, $R^2 = 0.344$) because `VHT` brings equity-market co-movement.
- **`goog-noc-gld-orthogonal-triad` (44-year span, Sharpe +0.53 vs. +0.47 1/N, OOS +0.97):** Spanning 1982–2026 (`11,127` bars), this is the only strategy that beat its 1/N benchmark over the full multi-decade history while cutting max drawdown from **−70.26%** to **−38.70%**. Once `GOOG` and `GLD` are both active post-2009, its out-of-sample Sharpe jumps to **+0.97** (the highest OOS Sharpe of all ten strategies!) at just **0.294** market beta (`R^2 = 0.159`). Combining digital search/cloud (`GOOG`), sovereign defense procurement (`NOC`), and physical gold (`GLD`) creates three genuinely independent return streams.

### Tier 2: Ultra-Low-Beta Treasury & Gold Barbells (0.11–0.15 Beta, −20% Max DD)

When maximum drawdown containment and minimal equity beta are the primary constraints, adding sovereign Treasury ETFs (`VGSH` or `VGIT`) dramatically compresses risk:

- **`goog-gld-vgit-all-weather` (Sharpe +0.64, OOS +0.87, Beta +0.120, Max DD −20.16%):** Cuts `GOOG`'s −65.29% drawdown by more than two-thirds and slices market beta to **0.120** (`R^2 = 0.121`), while still earning **+7.13%/yr** net and beating 1/N out of sample post-2015 (+0.87 vs. +0.82).
- **`goog-gld-vgsh-crisis-barbell` (Sharpe +0.56, Beta +0.112, Max DD −20.16%):** Achieves the **lowest positive-Sharpe equity beta (0.112)** and lowest factor $R^2$ (**0.113**) in the entire suite. Substituting short-term `VGSH` for intermediate `VGIT` sacrifices 100 bps/yr of return (+6.13% vs. +7.13%) in exchange for slightly lower volatility (8.12%) and less duration sensitivity.
- **`goog-vgit-risk-parity` (Sharpe +0.40, Beta +0.145, Max DD −27.44%):** Isolating `GOOG` + `VGIT` without gold shows why gold matters so much: removing `GLD` costs **0.24 Sharpe points** (+0.40 vs. +0.64) and widens the maximum drawdown by over 7 percentage points (−27.44% vs. −20.16%), largely because intermediate Treasuries suffered alongside tech equities during the 2022 inflation shock.

### Tier 3: The Positive-Skew Trap in Single-Stock and Peer Rotation

- **`goog-vol-managed-trend` (Sharpe +0.50 vs. +0.67 B&H, Max DD −45.33%):** Applying a 200-day trend gate and 18% vol target to `GOOG` alone cut max drawdown by 20 percentage points (−45.33% vs. −65.29%) and halved market beta to 0.444, passing DSR (0.990). Yet it surrendered half of buy-and-hold's annual return (+9.23% vs. +18.59%) and 0.17 Sharpe points. Just as we observed in our Nvidia and JPMorgan studies, trend-filtering a single positive-skew (+0.57) compounder forces the portfolio into cash right before sharp post-drawdown V-shaped recoveries.
- **`goog-msft-cloud-duel` (40-year span, Sharpe +0.58 vs. +0.79 1/N, OOS +0.44):** Rotating monthly into the 126-day winner between `GOOG` and `MSFT` suffered severe whipsaws across four decades (−64.10% max drawdown) and lagged 1/N badly post-2009 (+0.44 vs. +0.83). Even though their 2026 correlation fell to 0.23, over full cycles both hyperscalers are structural winners; switching out of one after a temporary pullback consistently sold the next leg up.

### Tier 4: Why Market-Neutral Long-Short Failed (`goog-spy-idiosyncratic-spread`)

- **`goog-spy-idiosyncratic-spread` (Sharpe −0.20, Ret −1.20%/yr, Max DD −64.60%, Rejected):** Achieving a literal zero market beta (**−0.007**, $R^2 = 0.023$) by going long the 126-day winner and short the loser between `GOOG` and `SPY` destroyed capital. Every time `GOOG` paused after a multi-month rally, the rule flipped short `GOOG` just in time to absorb a +15% earnings gap or right-tail rebound; whenever `GOOG` led, shorting `SPY` fought the equity risk premium directly. The lesson is unambiguous: **achieve low beta around `GOOG` through inverse-volatility pairing with uncorrelated positive-drift assets (`GLD`, `VGIT`, `VGSH`, `NOC`, `BTC-USD`), never by shorting `SPY` or shorting `GOOG`.**

---

## 6. Practical Takeaways and Risk Caveats

1. **Best high-Sharpe, low-correlation sleeves:** For maximum risk-adjusted alpha at ~0.26–0.29 beta, `goog-gld-btc-triad` (+0.84 SR, +9.97% alpha), `goog-gld-platform-barbell` (+0.73 SR, +6.67% alpha), and `goog-noc-gld-orthogonal-triad` (+0.97 post-2009 OOS SR) all pass both DSR and StepM. For ultra-low beta (~0.11–0.12) and a −20% drawdown cap, `goog-gld-vgit-all-weather` (+0.64 SR, +0.87 OOS) and `goog-gld-vgsh-crisis-barbell` (+0.56 SR) deliver institutional-grade capital preservation.
2. **Survivorship bias:** Selecting `GOOG` in 2026 embeds massive ex-post hindsight over 2004–2026. The strong post-2009 and post-2015 out-of-sample Sharpes on the multi-asset triads (+0.83 to +0.97) mitigate parameter-overfitting concerns, but cannot eliminate the fact that Alphabet won the search wars.
3. **2026 fundamental inflection:** Alphabet is no longer an asset-light buyback machine. With \$132 billion in nine-month capex, \$80.8 billion in new debt, \$27.6 billion in remaining at-the-market share issuance capacity, pending US search and ad-tech antitrust appeals, and SpaceX mark-to-market EPS volatility, `GOOG`'s volatility regime may remain elevated. That makes trend-gated, inverse-volatility multi-asset wrappers more relevant in 2027 than static buy-and-hold.
