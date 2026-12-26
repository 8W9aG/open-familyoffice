# Three Stocks, Eight Shares, and the Cost of Stepping Aside: 23 Years of VGT

The Vanguard Information Technology ETF (`VGT`) advertises a diversified basket of roughly 320 U.S. technology stocks for a 0.09% annual fee, yet nearly 45% of its assets sit inside three issuers (`AAPL`, `NVDA`, and `MSFT`), 38% sit in semiconductors, and its daily return correlation with `QQQ` is 0.966 despite excluding Amazon, Alphabet, and Meta. Over 5,763 trading days from `2004-01-30` through `2026-12-24`, `VGT` compounded at +14.29% per year with 22.99% volatility (Sharpe 0.62 ± 0.21), survived a 54.63% financial-crisis drawdown, split 8-for-1 on `2026-04-21`, and absorbed a −13.28% Q4 2026 AI correction. Across ten systematic strategies tested after IBKR commissions, spreads, and UK tax, eight earned `candidate` verdicts, two passed StepM (`vgt-mega-cap-core-rotation` and `vgt-qqq-pure-tech-vs-nasdaq-duel`), two were rejected (`vgt-tlt-duration-barbell` and `vgt-credit-spread-regime`), and zero cleared `excess after costs and tax`. The empirical verdict is sharp: stepping into cash or slower sleeves cuts crisis drawdowns by 9 to 55 percentage points, yet forfeits so much secular compounding that only mega-cap leadership rotation beat its benchmark out-of-sample on Sharpe.

## 1. Structural Anatomy: A 320-Stock ETF Controlled by Three Issuers

`VGT` launched on NYSE Arca on `2004-01-26` as the exchange-traded share class of the Vanguard Information Technology Index Fund, managed by Vanguard's Equity Index Group for a 0.09% annual expense ratio. With \$133 billion to \$153 billion in assets under management and \$454.8 million in median daily dollar volume over the 252 sessions ending `2026-12-24` (4.37 million shares per day after its 8-for-1 forward split), `VGT` is one of the deepest single-sector equity wrappers in the world.

Beneath the low fee and broad constituent count lies an extreme concentration profile governed by two mechanical rules:

- **GICS sector purity:** `VGT` tracks the MSCI US Investable Market Information Technology 25/50 Index. Because GICS assigns Amazon to Consumer Discretionary and Alphabet and Meta to Communication Services, `VGT` holds none of those three hyperscalers. Instead, its exposure concentrates in hardware, software, and semiconductors (~38% of portfolio weight).
- **MSCI 25/50 capping with a 10% buffer:** To preserve U.S. Regulated Investment Company (RIC) tax qualification, no single issuer may exceed 25% of assets, and the sum of all issuers above 5% may not exceed 50%. At quarterly rebalances on the last business day of February, May, August, and November, MSCI enforces a 10% buffer (22.5% single-issuer cap, 45% aggregate cap for weights above 4.5%) using an optimizer that minimizes tracking error against the unconstrained parent index. Even after capping, `AAPL` (~16%–20%), `NVDA` (~12.5%–18%), and `MSFT` (~11%–12.5%) command roughly 45% of the fund, and the top ten holdings exceed 61%.
- **The April 2026 8-for-1 forward split:** Announced on `2026-03-24`, recorded on `2026-04-17`, and effective `2026-04-21`, the split brought `VGT`'s nominal share price down from above \$750 into the \$95–\$130 range (`\$108.91` at `2026-12-24`), boosting retail accessibility and lowering per-share IBKR ticket friction (\$0.005/share = 0.46 bps at `\$108.91`).
- **HMRC approved offshore reporting-fund status:** Unlike non-reporting U.S. ETFs such as `SPY`, `TLT`, and `SCHD`, `VGT` (ISIN `US92204A7028`, HMRC reference `V0021-0007`) holds UK reporting-fund status with effect from `2010-09-01` (matching sibling fund `VHT`). Under SI 2009/3001, UK investors pay Capital Gains Tax rather than marginal income tax on realised gains for holdings opened from `2010-09-01`, with a Regulation 48 deemed-disposal election available for earlier units.

## 2. Twenty-Three Years of Data and the Q4 2026 AI Shock

Our quantitative profile (`scripts/ticker_profile.py VGT`) spans `5,763` daily bars (`5,762` returns) from `2004-01-30` to `2026-12-24` with zero gaps exceeding 7 days:

| Metric | `VGT` (2004–2026) | Interpretation |
| --- | ---: | --- |
| Annualized return | +14.29% | Secular compounding well above broad equity averages |
| Annualized volatility | 22.99% | Elevated sector risk; ~6 pp higher than `VHT` (16.88%) |
| Sharpe ratio (over `DTB3`) | 0.62 ± 0.21 | Strong full-sample risk-adjusted return |
| Maximum drawdown | −54.63% | `2007-10-31` to `2008-11-20` (777 trading days to recover) |
| Skew / Kurtosis | −0.05 / 10.54 | Near-symmetric heavy tails (Hill α: 2.87 lower, 2.84 upper) |
| Lag-1 autocorrelation (raw / abs) | −0.078 / 0.249 | 6.0 SE daily mean reversion; strong volatility clustering |
| `SPY` correlation / NW beta | 0.899 / 1.11 ± 0.02 | High-beta cyclical equity engine |
| `AGG` / `GLD` / `BTC-USD` corr | −0.007 / 0.076 / 0.265 | Uncorrelated to aggregate bonds and gold |
| Peer correlations (`QQQ` / `SMH` / `TLT`) | +0.966 / +0.881 / −0.243 | Near-identical to `QQQ`; negative long-bond correlation |

Market-condition segmentation (`VIXCLS` and `T10Y2Y`) reveals clean regime asymmetry: `VGT` earned +0.103% per day (std 1.049%) in calm condition 1 (43.3% of days) and +0.067% (std 1.493%) in condition 2 (47.6% of days), but lost −0.457% per day (std 2.636%) in crisis condition 3 (1.6% of days) and −0.076% (std 2.437%) in condition 4 (7.5% of days).

That tail sensitivity played out vividly in Q4 2026. After hitting a split-adjusted all-time closing high of \$129.80 on `2026-10-06`, `VGT` slid −13.28% over the quarter to close at \$108.91 on `2026-12-24` (+16.06% YTD, −16.04% below its October peak). Because `NVDA` alone carries roughly 12.5%–18% weight and semiconductors sit near 38%, single-name governance and AI capex shocks dominated the tape:

- `2026-10-30`: **−4.32%** (−2.55% less `SPY`) during mega-cap earnings digestion and hyperscaler capex scrutiny.
- `2026-11-05`: **−7.35%** (−2.94% less `SPY`) on 16.17M shares during an aggressive AI and semiconductor sell-off (the 6th worst single day in `VGT`'s 23-year history).
- `2026-11-20`: **−7.00%** (−3.36% less `SPY`) on 18.13M shares amid sudden executive leadership turmoil at Nvidia.
- `2026-11-23`: **+8.98%** (+4.27% less `SPY`) on 9.69M shares after Nvidia reinstated CEO Jensen Huang (the 6th best single day in `VGT`'s history).
- `2026-12-17`: **+5.29%** (+1.99% less `SPY`) on late-quarter macro and tech dip-buying.

## 3. Literature Synthesis: Why Technology Behaves Like a Leveraged Duration Asset

Three newly reviewed foundational papers—paired with our existing ETF and industry-momentum literature—frame every testable hypothesis we ran on `VGT`:

1. **Technological Revolutions and Stock Prices (Pástor and Veronesi, 2009, *AER*):** In general equilibrium with Bayesian learning, early-stage technology uncertainty is largely idiosyncratic, supporting rich valuations without high systematic risk premia. As adoption probability rises toward economy-wide scale, risk shifts from idiosyncratic to systematic, pushing market beta and discount rates upward and triggering sharp corrections even when the technology succeeds. This mechanism explains why `VGT`'s beta sits at 1.11 and why AI adoption surges produce violent volatility clusters (`vgt-vix-vol-managed-trend`, `vgt-credit-spread-regime`).
2. **Implied Equity Duration (Dechow, Sloan, and Soliman, 2004, *RAST*):** Adapting Macaulay bond duration to firm-level cash-flow forecasts demonstrates that growth equities with distant cash flows carry higher market beta, higher volatility, and sharper discount-rate sensitivity than short-duration value stocks. This motivates rotating between long-duration `VGT` and short-duration dividend equities (`SCHD`) using 10-year Treasury yields (`vgt-rates-duration-switch`) and pairing `VGT` with long Treasuries (`vgt-tlt-duration-barbell`).
3. **The Inelastic Markets Hypothesis (Gabaix and Koijen, 2021, NBER WP 28967):** Because institutional and passive mandates hold rigid equity weights, aggregate market demand is highly inelastic, with a flow multiplier near \$5 of market value per \$1 of net inflow. Inside a cap-weighted ETF where three stocks control 45% of assets, inelastic passive inflows reinforce mega-cap leadership (`vgt-mega-cap-core-rotation`) while creating tight co-movement across substitute wrappers (`vgt-qqq-pure-tech-vs-nasdaq-duel`, `vgt-smh-broad-tech-vs-semis-duel`).

## 4. Ten Systematic Strategies Head-to-Head

All ten strategies ran sequentially through `scripts/backtest.py` with full look-ahead oracle checks, IBKR execution costs, spreads, and UK tax (reflecting `VGT`, `VHT`, `GLD`, `SMH`, and `QQQ`'s HMRC reporting-fund status against non-reporting `SPY`, `TLT`, and `SCHD`).

| Strategy | Span | Net Ret/yr | Net Vol | Net Sharpe | Bench Sharpe | Max DD (vs Bench) | DSR | StepM | OOS Sharpe (vs Bench) | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: | --- |
| `vgt-rates-duration-switch` | 2011–2026 | +16.16% | 18.66% | **+0.897** | +0.943 | −31.90% (−32.32%) | 1.000 | No | +1.000 vs +1.035 | candidate |
| `vgt-mega-cap-core-rotation` | 1981–2026 | **+18.99%** | 19.93% | +0.797 | +0.671 | −43.18% (−76.89%) | 1.000 | **Yes** | **+1.224 vs +1.151** | candidate |
| `vgt-gld-tech-gold-barbell` | 2004–2026 | +8.95% | 15.67% | +0.540 | +0.777 | −25.69% (−34.74%) | 0.994 | No | +0.706 vs +1.073 | candidate |
| `vgt-spy-tech-overweight-switch` | 1993–2026 | +8.69% | 13.91% | +0.523 | +0.571 | **−25.17%** (−54.55%) | 0.999 | No | +0.760 vs +0.961 | candidate |
| `vgt-qqq-pure-tech-vs-nasdaq-duel` | 2000–2026 | +8.04% | 15.87% | +0.481 | +0.361 | −28.31% (−82.96%) | 0.994 | **Yes** | +0.768 vs +0.974 | candidate |
| `vgt-smh-broad-tech-vs-semis-duel` | 2001–2026 | +7.85% | 17.46% | +0.450 | +0.518 | −39.15% (−67.52%) | 0.989 | No | +0.877 vs +1.034 | candidate |
| `vgt-vht-growth-vs-defensive-barbell` | 2004–2026 | +6.85% | 14.58% | +0.425 | +0.698 | −28.87% (−47.02%) | 0.977 | No | +0.662 vs +0.964 | candidate |
| `vgt-vix-vol-managed-trend` | 2004–2026 | +6.01% | 13.36% | +0.371 | +0.719 | −31.84% (−54.65%) | 0.961 | No | +0.773 vs +1.025 | candidate |
| `vgt-credit-spread-regime` | 2024–2026 | +9.35% | 14.74% | +0.447 | +0.675 | −13.36% (−27.25%) | 0.741 | No | +0.746 vs +0.827 | **rejected** |
| `vgt-tlt-duration-barbell` | 2003–2026 | +4.83% | 14.83% | +0.289 | +0.604 | −38.35% (−33.71%) | 0.919 | No | +0.594 vs +0.934 | **rejected** |

### The Two StepM Winners: Leadership Persistence vs. Dot-Com Survival

Only two strategies passed StepM, and dissecting their pre-2013 versus post-2013 splits exposes two completely different drivers:

- **`vgt-mega-cap-core-rotation` (StepM pass, OOS Sharpe beat):** Holding the top two qualifying tickers among `VGT`, `AAPL`, `MSFT`, and `NVDA` at 20% target volatility compounded at +18.99%/yr with a +0.797 net Sharpe (beating `1/N`'s +0.671) and slashed max drawdown by 33.7 percentage points (−43.18% vs −76.89%). Crucially, it beat `1/N` on Sharpe both pre-2013 (+0.889 vs +0.841) and post-2013 OOS (+1.224 vs +1.151). Two caveats temper the headline: 20% volatility targeting cut raw annual return below static `1/N` (+18.99% vs +24.33%), so it missed `excess after costs and tax`, and pre-2004 history rotates among `AAPL`, `MSFT`, and `NVDA` before `VGT` launched, embedding survivor hindsight on 2026's top three names.
- **`vgt-qqq-pure-tech-vs-nasdaq-duel` (StepM pass, OOS miss):** Full-sample, rotating between `VGT` and `QQQ` beat `1/N` (+8.04% vs +7.85%, Sharpe +0.481 vs +0.361) and cut max drawdown by a staggering 54.6 percentage points (−28.31% vs −82.96%). Yet the split reveals that the entire victory came from stepping into Treasury bills during the 2000–2002 dot-com bust (pre-2013 Sharpe +0.450 vs +0.125). Post-2013 OOS, rotating between two 0.966-correlated ETFs trailed static `1/N` by 21 bps of Sharpe (+0.768 vs +0.974).

### The Equity-Duration Surprise vs. The Bond-Barbell Rejection

Our two Dechow, Sloan, and Soliman (2004) duration tests produced the sharpest contrast in the entire suite:

- **`vgt-rates-duration-switch` (`VGT`/`SCHD` on `DGS10`):** Switching weekly into `VGT` when 10-year Treasury yields sit at or below their 252-day median and into short-duration dividend equities (`SCHD`) when yields break higher stayed 100% invested, delivered the highest net Sharpe of all ten strategies (**+0.897**), and matched static 50/50 `1/N` to the basis point on annual return (**+16.16% vs +16.16%**) and drawdown (−31.90% vs −32.32%). It missed `1/N`'s +0.943 Sharpe by just 4.6 bps—a gap driven largely by weekly turnover and the fact that `SCHD` lacks HMRC reporting-fund status, triggering UK income tax on realised defensive-leg gains.
- **`vgt-tlt-duration-barbell` (rejected, DSR 0.919):** Despite `VGT` and `TLT` sharing a clean −0.243 daily correlation across 23 years, monthly dual momentum failed DSR (`0.919 < 0.95`), returned only +4.83%/yr against +8.38% for `1/N` (Sharpe +0.289 vs +0.604), and suffered a *worse* max drawdown (−38.35% vs −33.71%). During the 2022–2023 inflation shock, both long-duration assets fell together, causing trend rotation to whipsaw into falling bond prices while non-reporting `TLT` added UK offshore income tax drag.

### The Secular Compounder Penalty and Reporting-Fund Barbells

Across the remaining six strategies, one structural law dominated: **stepping out of a +14.29%/yr secular compounder into Treasury bills or lower-beta sleeves costs far more in missed compounding than it saves in volatility.**

- **`vgt-vix-vol-managed-trend`:** Capping exposure at `VIXCLS < 25` cut drawdown by 22.8 percentage points (−31.84% vs −54.65%), yet sitting in bills 31.7% of the time crushed net return from +15.53%/yr to +6.01%/yr (Sharpe +0.371 vs +0.719). Technology sell-offs routinely rebound while VIX remains elevated (March 2020, April 2025, November 2026).
- **`vgt-credit-spread-regime` (rejected, DSR 0.741):** Point-in-time FRED `BAMLH0A0HYM2` history after the 252-day median warmup left only 526 trading days (`2024-11-19` to `2026-12-24`). Over that short window, the filter halved drawdown (−13.36% vs −27.25%) but gave up 10 percentage points of annual return (+9.35% vs +19.37%) and failed DSR.
- **The reporting-fund barbells (`GLD`, `VHT`, `SMH`) and `SPY` switch:** All four passed DSR (`0.977`–`0.999`) and cut drawdowns substantially—`vgt-spy-tech-overweight-switch` achieved the lowest drawdown among all eight candidates at −25.17% (saving 29.4 pp vs `1/N`), while `vgt-gld-tech-gold-barbell` held drawdown to −25.69% and `vgt-vht-growth-vs-defensive-barbell` to −28.87%. Yet every single one lagged static `1/N` on net Sharpe (`+0.540 vs +0.777` for `GLD`; `+0.425 vs +0.698` for `VHT`; `+0.450 vs +0.518` for `SMH`; `+0.523 vs +0.571` for `SPY`) because monthly rotation exits winners too late and re-enters after sharp tech rebounds.

## 5. Practical Takeaways

1. **For UK investors, `VGT` is structurally superior to non-reporting U.S. tech proxies:** Its 0.09% expense ratio, \$455M daily liquidity, 2026 8-for-1 split, and HMRC approved reporting-fund status from `2010-09-01` make it far more tax-efficient than non-reporting sleeves like `SPY`, `SCHD`, or `TLT`.
2. **Static barbells beat active trend timing on `VGT`:** Across `GLD`, `VHT`, `SMH`, `SPY`, and `TLT`, static 50/50 `1/N` beat monthly dual-momentum rotation on net Sharpe in every single post-2013 out-of-sample window. If you want lower drawdowns than standalone `VGT`'s −54.63%, hold a fixed weight alongside a reporting-fund diversifier (`GLD` or `VHT`) rather than paying turnover and whipsaw costs to time the switch.
3. **Stay 100% invested when testing rate-duration switches:** `vgt-rates-duration-switch` proved that rotating between long-duration tech (`VGT`) and short-duration dividend equities (`SCHD`) on `DGS10` can match `1/N`'s +16.16%/yr compounding without sitting in cash. Replacing non-reporting `SCHD` with an HMRC reporting-fund defensive sleeve (`VHT`) is the cleanest next experiment to test whether eliminating UK offshore income tax closes the final 4.6 bps Sharpe gap.
