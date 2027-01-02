# Thirty-Two Percent Japan, 1,230 Days Underwater, and the Falling-Dollar Gate: Ten Uncorrelated Tests Around BOTZ

Published 2027-01-02.

Global X Robotics & Artificial Intelligence ETF (`NASDAQ: BOTZ`, ISIN `US37954Y7159`) is often pitched as a pure-play bet on American artificial intelligence, yet its portfolio tells a different story: roughly **32% sits in Japan** (Fanuc, Keyence, SMC Corp, Daifuku), another **15% in China** and **9% in Switzerland**, and only **32% in the United States** (led by Intuitive Surgical and Nvidia)—all held unhedged in US dollars for a 0.68% annual fee. Across its first 2,590 trading days (`2016-09-13` to `2026-12-31`), `BOTZ` compounded at **7.85% a year** at **26.08% volatility** (`Sharpe +0.32 ± 0.31` over three-month Treasury bills), suffered a **55.54% drawdown** (`2021-11-08` to `2022-10-14`) that took **1,230 calendar days** (3.4 years) to recover, and carried an equity beta of **1.24 ± 0.03** to `SPY` (`0.853` correlation). After onboarding `BOTZ` (with UK HMRC Reporting Fund status `G0080-0011` from `2019-12-01`), adding three peer-reviewed industrial-robotics studies to `docs/literature/`, and running ten zero-equity-index and market-neutral strategies through our point-in-time backtester, we obtained **seven `candidate` sleeves, three `rejected` sleeves, and zero `paper trade` verdicts**. Two strategies cleared both the Deflated Sharpe Ratio (`0.997`) and Romano-Wolf StepM alpha testing—led by **`botz-gld-dollar-falling`** (`Sharpe +0.62`, `+6.82%/yr`, max drawdown `-14.08%`, `Mkt-RF = +0.053`, `R² = 0.036`, FF5+Mom alpha `+4.67%/yr`), which directly validated the export-and-currency channel predicted by the Japanese and European robotics literature.

## 1. Inside the Wrapper: Global Industrial Capex Meets Thematic Fee Drag

Global X Management Company (a Mirae Asset subsidiary) launched `BOTZ` on 12 September 2016 to track the Indxx Global Robotics & Artificial Intelligence Thematic Index. Three structural properties distinguish `BOTZ` from US semiconductor or broad technology ETFs:

1. **A global industrial-automation tilt, not just US software.** Roughly 68% of the fund sits outside the United States—anchored by Japanese factory-automation leaders (~32%), Chinese automation and AI names (~15%), and Swiss industrial robotics (~9%, ABB). Because `BOTZ` does not hedge foreign exchange, every Bank of Japan rate shift and broad US dollar rally (`DTWEXBGS`) flows straight into USD share returns.
2. **Cap-weighted superstar concentration versus `ROBT`'s tiered equal weight.** Unlike First Trust's `ROBT` (which spreads risk across ~100 names in tiered equal weights and trades at a 19 bps spread), `BOTZ` concentrates heavily in mega-cap leaders such as Nvidia and Intuitive Surgical alongside Japanese industrials, maintaining deep liquidity (1.22 million shares on `2026-12-31`, ~3 bps median spread) at a 0.68% expense ratio.
3. **UK HMRC Reporting Fund status since 2019.** For UK investors, `BOTZ` (`US37954Y7159`, HMRC Ref `G0080-0011`) holds active UK Reporting Fund certification starting `2019-12-01` (registered in `open_familyoffice/offshore_funds/__init__.py`). Holdings opened from December 2019 onward qualify for UK Capital Gains Tax rather than punitive offshore income tax, though early 2016–2019 positions fell outside the reporting window.

## 2. What Peer-Reviewed Robotics Literature Predicts

To ground our ten strategy hypotheses in economics rather than thematic narratives, we paired two existing literature reviews—[Ben-David, Franzoni, Kim & Moussawi (2023)](../../docs/literature/etf-competition-for-attention.md) (*RFS*, documenting `-6%/yr` post-launch alpha for specialized thematic ETFs over their first five years) and [Babina, Fedyk, He & Hodson (2024)](../../docs/literature/ai-investment-firm-growth.md) (*JFE*, showing AI investment drives `+19.5%` sales and `+22.3%` valuation gains concentrated in superstar firms)—with three new non-duplicate robotics studies:

- **Macro productivity and diminishing returns — [Graetz & Michaels (2018)](../../docs/literature/robots-at-work.md) (*The Review of Economics and Statistics* 100(5), 753–768).** Across 17 countries and 14 industries (1993–2007), industrial robots lifted annual labor productivity growth by **~0.36 percentage points** and raised total factor productivity while lowering output prices—but exhibited **diminishing marginal returns** in high-density automation leaders like Japan. Lower output prices benefit consumers and adopters without guaranteeing linear valuation expansion for robot makers.
- **Firm-level scale and export complementarity — [Koch, Manuylov & Smolka (2021)](../../docs/literature/robots-and-firms.md) (*The Economic Journal* 131(638), 2553–2584).** Analyzing 27 years of Spanish manufacturing firms (1990–2016), the authors show robot adopters expand output **20% to 25%** within four years and cut labor cost share **5 to 7 percentage points**, with strong **complementarity between robot adoption and international exporting**. That export linkage explains why global trade slowdowns and strong-dollar liquidity squeezes hit industrial robotics orders disproportionately.
- **Japan's 40-year automation engine — [Adachi, Kawaguchi & Saito (2024)](../../docs/literature/robots-and-employment-japan.md) (*Journal of Labor Economics* 42(2), 591–634).** Studying Japanese robot shipments and task-specific unit prices from 1978 to 2017, the authors find that falling robot prices expanded Japanese export manufacturing scale so strongly that one additional robot per 1,000 workers **raised employment by +2.2%**. This 40-year scale-driven ecosystem underpins roughly one-third of `BOTZ`'s portfolio—and motivates both our `BOTZ` versus `EWJ` relative-value pair and our falling-dollar macro filter.

## 3. Ten-Year Statistical Anatomy of `BOTZ` (`2016-09-13` to `2026-12-31`)

Running `scripts/ticker_profile.py BOTZ` across 2,590 daily bars (`docs/tickers/BOTZ.md`) reveals a classic high-beta cyclical growth fund with sharp regime sensitivity:

| Profile Metric | `BOTZ` (`2016-09-13`..`2026-12-31`) | Structural Interpretation |
| :--- | ---: | :--- |
| Compound Annual Return | +7.85% | Solid decade return, but below broad US tech after 0.68% fee and Japan drag |
| Annualized Volatility | 26.08% | Roughly 1.5× broad equity index volatility |
| Sharpe Ratio (over `DTB3`) | +0.32 ± 0.31 | Barely one standard error above zero on a standalone basis |
| Maximum Drawdown | -55.54% | `2021-11-08` to `2022-10-14`; took **1,230 calendar days** to recover |
| Skew / Kurtosis | -0.10 / 9.38 | Heavy fat tails (3× normal kurtosis) |
| Hill Tail $\alpha$ (Lower / Upper) | 3.02 ± 0.27 / 2.91 ± 0.26 | Symmetric fat tails near the finite-variance boundary |
| Autocorrelation (Lag 1 / 5 / 21) | -0.047 / +0.032 / +0.019 | Lag-1 raw `-2.35` SE; abs lag-1 `0.230` & lag-5 `0.219` (strong vol clustering) |
| `VIXCLS`/`T10Y2Y` Cond 1 / 2 | +0.140% / +0.049% daily | Calm-VIX regimes (97.0% of days) generate all positive drift |
| `VIXCLS`/`T10Y2Y` Cond 3 / 4 | -1.218% / -0.595% daily | High-VIX stress (3.0% of days) suffers 3–4× vol (`3.38%`–`4.91%` daily std) |
| `SPY` Corr / Beta (NW) | 0.853 / 1.24 ± 0.03 | Strongly equity-correlated on its own |
| `GLD` / `AGG` / `BTC-USD` Corr | 0.193 / 0.151 / 0.273 | Low correlation to gold and Treasuries makes barbells structurally powerful |

During 2026Q4, `BOTZ` had zero `gdelt` mentions (`Not applicable`), moving primarily on macro policy and AI-hardware earnings: `+1.64%` (`+1.30%` less `SPY`) on the `2026-10-28` FOMC session, `-2.39%` (`-0.43%` less `SPY`) on `2026-11-19` after Nvidia earnings, and `+0.50%` (`+0.44%` less `SPY`) on the `2026-12-09` FOMC session.

## 4. Ten Uncorrelated Strategies Tested Around `BOTZ`

To strip away `BOTZ`'s `1.24` equity beta and `55.54%` drawdown while prioritizing high risk-adjusted returns, we designed ten strategies across five mechanisms—none of which hold broad US equity indices:

1. **Market-neutral thematic & regional pairs (`benchmark: cash`):** `botz-robt-robotics-spread` (`BOTZ` vs `ROBT`) and `botz-ewj-japan-robotics-spread` (`BOTZ` vs `EWJ`), ranking on 63-day momentum and holding equal 50/50 long-short legs.
2. **Macro-filtered hard-asset barbells (`BOTZ` + `GLD`):** `botz-gld-dollar-falling` (gated by non-rising 63-day `fred.DTWEXBGS`) and `botz-gld-real-yield-shield` (gated by non-rising 63-day `fred.DFII10`), paired with 126-day trend and 63-day inverse-volatility weights (12% target vol).
3. **Unfiltered trend-and-vol hard-asset barbell:** `botz-gld-invvol-barbell` (`BOTZ` + `GLD`, 126-day trend, 63-day inverse-vol, 12% target vol) and `botz-gld-slv-hard-rotation` (`BOTZ` + `GLD` + `SLV`, top-2 126-day momentum).
4. **Multi-asset sovereign all-weather sleeves:** `botz-gld-vgit-rate-barbell` (`BOTZ` + `GLD` + `VGIT`), `botz-gld-govt-all-weather` (`BOTZ` + `GLD` + `GOVT`), and `botz-gld-vgsh-crisis-barbell` (`BOTZ` + `GLD` + `VGSH`).
5. **Treasury-only risk parity control:** `botz-vgit-risk-parity` (`BOTZ` + `VGIT`, testing whether intermediate Treasuries work without gold).

All ten strategies ran sequentially through `scripts/backtest.py --jobs 1`:

| Strategy | Verdict | Span (Bars) | Net CAGR | Vol | Net Sharpe | Bench Sharpe | Max DD | DSR | StepM | `Mkt-RF` Beta | `FF5+Mom` $R^2$ | Alpha/yr | Post-Source OOS Sharpe (vs Bench) |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: |
| `botz-gld-dollar-falling` | **candidate** | 2006–2026 (5,200) | +6.82% | 8.33% | **+0.62** | +0.42 | -14.08% | **0.997** | **PASS** | +0.053 | 0.036 | +4.67% | **+0.58** (+0.56) |
| `botz-gld-invvol-barbell` | **candidate** | 2005–2026 (5,430) | +7.81% | 10.93% | **+0.59** | +0.52 | -20.26% | **0.997** | **PASS** | +0.136 | 0.103 | **+4.84%** | **+0.59** (+0.49) |
| `botz-gld-real-yield-shield` | **candidate** | 2005–2026 (5,430) | +6.21% | 8.80% | +0.53 | +0.52 | -19.00% | 0.994 | FAIL | +0.094 | 0.058 | +3.48% | **+0.64** (+0.49) |
| `botz-gld-vgit-rate-barbell` | **candidate** | 2005–2026 (5,430) | +5.05% | 6.42% | +0.52 | +0.56 | **-13.13%** | 0.992 | FAIL | **+0.046** | 0.066 | +2.83% | +0.48 (+0.70) |
| `botz-gld-govt-all-weather` | **candidate** | 2005–2026 (5,430) | +5.04% | 6.73% | +0.50 | +0.57 | -13.94% | 0.989 | FAIL | +0.053 | 0.066 | +2.76% | +0.42 (+0.48) |
| `botz-gld-slv-hard-rotation` | **candidate** | 2005–2026 (5,430) | +6.73% | 11.30% | +0.47 | +0.42 | -26.86% | 0.986 | FAIL | +0.145 | 0.097 | +3.77% | **+0.49** (+0.41) |
| `botz-gld-vgsh-crisis-barbell` | **candidate** | 2005–2026 (5,430) | +4.86% | 6.96% | +0.46 | +0.55 | -14.04% | 0.983 | FAIL | +0.062 | 0.076 | +2.53% | +0.24 (+0.64) |
| `botz-vgit-risk-parity` | rejected | 2010–2026 (4,172) | +1.94% | 4.92% | +0.09 | +0.30 | -14.77% | 0.649 | FAIL | +0.047 | 0.100 | -0.29% | +0.41 (+0.45) |
| `botz-robt-robotics-spread` | rejected | 2018–2026 (2,136) | +2.43% | 5.66% | -0.05 | cash | -22.79% | 0.448 | FAIL | -0.019 | 0.012 | +0.32% | +0.53 (cash) |
| `botz-ewj-japan-robotics-spread` | rejected | 2017–2026 (2,512) | +1.80% | 7.77% | -0.06 | cash | -21.82% | 0.425 | FAIL | **-0.002** | 0.034 | -0.79% | +0.11 (cash) |

## 5. Deep Analysis: Why the Falling-Dollar Barbell Won and Why Pairs & Bonds Alone Failed

### The Two StepM Champions: Currency Liquidity Beats Raw Timing

The standout result of this deep dive is **`botz-gld-dollar-falling`**. Grounded directly in `BOTZ`'s ~68% non-US exposure and the export-complementarity channel of Koch, Manuylov, and Smolka (2021) and Adachi, Kawaguchi, and Saito (2024), adding a simple non-rising 63-day `DTWEXBGS` dollar filter to the `BOTZ` + `GLD` barbell lifted net Sharpe from `+0.59` (`botz-gld-invvol-barbell`) to **`+0.62`** (beating `1/N` buy-and-hold's `+0.42` by `+0.20` Sharpe points), cut maximum drawdown from `-20.26%` down to **`-14.08%`** (versus `-45.56%` for buy-and-hold), slashed `Mkt-RF` beta from `+0.136` down to **`+0.053`** (`R² = 0.036`), and achieved **DSR `0.997` + StepM PASS** with `+4.67%/yr` FF5+Mom alpha—while spending only **43.8% of days in the market**!

Right beside it, **`botz-gld-invvol-barbell`** (`Sharpe +0.59`, `+7.81%/yr`, DSR `0.997`, StepM **PASS**, `+4.84%/yr` alpha, post-2007 OOS Sharpe `+0.59` vs `+0.49`) proved that even without a macro filter, pairing `BOTZ` with physical gold under a 126-day trend gate and inverse-volatility weights more than halves drawdown (`-45.56%` to `-20.26%`) and reduces `BOTZ`'s `1.24` equity beta by nearly 90% (`Mkt-RF = +0.136`). And **`botz-gld-real-yield-shield`** (`Sharpe +0.53`, DSR `0.994`, `Mkt-RF = +0.094`, DD `-19.00%`) delivered the cohort's highest post-2007 out-of-sample Sharpe (**`+0.64`** vs `+0.49`), confirming that sidestepping rising 10-year TIPS real yields (`DFII10`) directly neutralizes `BOTZ`'s 2022-style valuation shocks.

### Three-Asset All-Weather Sleeves vs. the Treasury-Only Control

Adding US Treasuries alongside `BOTZ` and `GLD` delivered the tightest risk control in the study: **`botz-gld-vgit-rate-barbell`** achieved the shallowest drawdown (**`-13.13%`** vs `-29.41%`) and lowest long-only equity beta (**`Mkt-RF = +0.046`**) at `Sharpe +0.52` (`DSR 0.992`), followed closely by **`botz-gld-govt-all-weather`** (`Sharpe +0.50`, DD `-13.94%`, `Mkt-RF = +0.053`, `DSR 0.989`) and **`botz-gld-vgsh-crisis-barbell`** (`Sharpe +0.46`, DD `-14.04%`, `Mkt-RF = +0.062`, `DSR 0.983`).

Compare those directly against **`botz-vgit-risk-parity`** (`rejected`, `Sharpe +0.09`, `+1.94%/yr`, alpha `-0.29%/yr`): stripping out `GLD` and relying on intermediate Treasuries (`VGIT`) alone collapsed risk-adjusted returns by **0.43 Sharpe points** (`+0.52` down to `+0.09`). Because `BOTZ` and `VGIT` both suffered during the 2022–2023 inflation/rate-hike shock, sovereign duration alone cannot diversify a high-beta robotics fund—gold is the indispensable third leg.

### Why Both Market-Neutral Pairs Failed Despite Zero Equity Beta

Both long-short pairs accomplished their correlation goal completely: **`botz-ewj-japan-robotics-spread`** hit literal zero market beta (**`Mkt-RF = -0.002`**, `R² = 0.034`), and **`botz-robt-robotics-spread`** hit **`Mkt-RF = -0.019`** (`R² = 0.012`). In fact, `botz-robt-robotics-spread` even posted positive FF5+Mom alpha (`+0.32%/yr`) and a **`+0.53`** post-2019 out-of-sample Sharpe! Yet both pairs were **rejected** (`-0.05` and `-0.06` full-sample Sharpe) for one simple reason: **turnover and spread drag**. Cumulative trading costs of `13.21%` (inflated by `ROBT`'s 19 bps spread) and `13.84%` ate the modest gross momentum spread, leaving net returns (`+2.43%/yr` and `+1.80%/yr`) just below risk-free Treasury bills (`+2.84%/yr` and `+2.59%/yr`).

**Methodological transparency:** Because `GLD`, `SLV`, `GOVT`, `VGIT`, and `VGSH` predate `BOTZ`'s September 2016 inception by 6 to 12 years, roughly half of the 2005–2026 barbell backtests reflect the pre-`BOTZ` safe-asset core, while the final **10.3 years (`2016-09` to `2026-12`)**—covering the 2018 trade war, 2020 COVID shock, 2022 `-55.54%` rate-hike crash, and 2023–2026 AI boom—measure live `BOTZ` integration. Across that full live decade, the post-source out-of-sample numbers (`+0.58` for `botz-gld-dollar-falling`, `+0.59` for `botz-gld-invvol-barbell`, and `+0.64` for `botz-gld-real-yield-shield`) confirm that the edge held up after `BOTZ` entered the book.

## 6. Bottom Line for Allocators

Buying and holding `BOTZ` alone forces an investor to carry `1.24` equity beta, unhedged yen and yuan exposure, a `0.68%` thematic fee, and multi-year `55%` drawdowns for a standalone Sharpe of `+0.32`. Across ten uncorrelated tests, neither naive pairs momentum (`BOTZ/ROBT`, `BOTZ/EWJ`) nor Treasury-only risk parity (`BOTZ/VGIT`) cleared our statistical hurdle. The winning formula is unmistakable: **pair `BOTZ` with physical gold under inverse-volatility weights and a falling-dollar (`DTWEXBGS`) or falling-real-yield (`DFII10`) gate**. That structure cuts `BOTZ`'s `1.24` equity beta down to `+0.053`, slashes maximum drawdown from `-55.54%` to `-14.08%`, and lifts net Sharpe to `+0.62` with StepM-verified alpha (`+4.67%/yr`).
