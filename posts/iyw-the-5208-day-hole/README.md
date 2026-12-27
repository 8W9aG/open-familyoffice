# The 5,208-Day Hole: What Twenty-Six Years of IYW Teach About Tech Taxonomy and Rate Timing

Most investors treat US technology ETFs as interchangeable wrappers around Apple, Microsoft, and Nvidia. Twenty-six and a half years of daily history on the iShares U.S. Technology ETF (`IYW`), paired with three academic pillars and ten systematic backtests, tell a sharper story. `IYW` launched on May 15, 2000—two months after the Nasdaq Composite peaked at 8.55 times book equity—and immediately fell 81.90%, spending 5,208 calendar days (more than fourteen years) underwater before clawing back to break even. Along the way, BlackRock switched its index from Dow Jones to the ICB-based Russell 1000 Technology RIC 22.5/45 Capped Index in September 2021, kept a 0.37% fee that is four times Vanguard's `VGT`, and left `IYW` off HMRC's UK offshore reporting-funds list. Across ten backtested strategies, eight reached `candidate` status and two were `rejected`, with exactly one rule (`iyw-qqq-tech-breadth-duel`) passing `StepM` by pairing `IYW` with `QQQ` and cutting an 84.00% benchmark crash down to 26.85%.

## 1. Structural Anatomy: ICB Taxonomy, RIC Capping, and the Fee-and-Tax Drag

`IYW` (ISIN `US4642877215`, listed on NYSE Arca) is one of the oldest US sector ETFs still trading, managing roughly \$23 billion to \$26 billion with a 252-day median daily volume of 0.82 million shares (\$183.78 million). Its four quarterly distributions in 2026 totaled \$0.289 a share—a trailing yield of roughly 0.13%. Investors own `IYW` purely for long-duration capital appreciation, not income.

Three structural details separate `IYW` from its closest registered peer, `VGT`:

- **ICB versus GICS membership:** Effective September 20, 2021, BlackRock transitioned `IYW` from the Dow Jones U.S. Technology Index to the FTSE Russell `Russell 1000 Technology RIC 22.5/45 Capped Index`. Because FTSE Russell classifies equities under the Industry Classification Benchmark (ICB) rather than GICS, `IYW` holds Meta Platforms and Alphabet inside Technology alongside Apple, Microsoft, Nvidia, and Broadcom. GICS moved Meta and Alphabet into Communication Services in 2018, so `VGT` excludes both.
- **Quarterly RIC 22.5/45 capping:** To preserve Subchapter M Regulated Investment Company tax compliance, FTSE Russell caps any single constituent at 22.5% and caps the combined weight of all issuers above 4.5% at 45% every March, June, September, and December. When mega-cap leaders rally between quarters, the index trims winners mechanically at quarter-end.
- **Fee and UK offshore-tax handicap:** `IYW` charges a 0.37% annual expense ratio versus `VGT`'s 0.09%. Worse for UK taxable accounts, `IYW` is absent from HMRC's approved offshore reporting-funds list (`"IYW": Fund()` in `open_familyoffice/offshore_funds/__init__.py`). Every positive disposal gain in a UK general investment account is taxed as offshore income at marginal income rates rather than capital-gains rates—turning a 0.13%-yielding growth ETF into an income-taxed vehicle outside an ISA or SIPP.

## 2. Statistical Profile Across 6,690 Trading Days

From `2000-05-19` through `2026-12-24` (`6,690` daily bars, `6,689` returns, longest gap 7 calendar days during the September 2001 market closure), `IYW` compounded at **8.88% a year** with **27.27% annualized volatility**, delivering a Sharpe ratio over three-month Treasury bills (`DTB3`) of **0.38 ± 0.19**.

The headline compound return hides a brutal path:

- **The 5,208-day hole:** `IYW` peaked on `2000-07-17` and fell **81.90%** into its `2002-10-09` trough. An investor who bought near launch waited more than fourteen years—5,208 calendar days—just to see a new total-return high.
- **Positive skew and fat tails:** Unlike broad-market or high-dividend ETFs (such as `SPYD`, skew −0.61), `IYW` exhibits **positive daily skew (+0.33)** and heavy tails (kurtosis **10.41**, Hill tail exponents **2.97 ± 0.16** lower and **2.57 ± 0.14** upper). Its five largest single-day rallies (+17.79% on `2001-01-03`, +13.58% on `2025-04-09`, +11.41% on `2002-05-08`, +11.39% on `2000-12-05`, and +11.30% on `2020-03-13`) were larger in magnitude than all but its single worst crash day (−13.62% on `2020-03-16`, followed by −9.92% on `2020-03-12`, −8.38% on `2008-09-29`, −8.13% on `2001-01-02`, and −7.96% on `2001-03-28`).
- **Volatility clustering and VIX regime split:** Lag-1 raw autocorrelation is weakly negative (−0.043, Bartlett SE 0.012), while absolute-return autocorrelation is strongly persistent (0.258 at lag 1, 0.310 at lag 5, and 0.219 at lag 21). Across the four `VIXCLS` and `T10Y2Y` regimes, calm markets (Conditions 1 and 2, 83.5% of days) averaged **+0.090% ± 0.025%** and **+0.072% ± 0.029%** per day at 1.30%–1.53% daily standard deviation. High-VIX regimes (Conditions 3 and 4, 16.4% of days) averaged **−0.277% ± 0.194%** and **−0.062% ± 0.090%** per day at 2.58%–3.26% daily standard deviation.
- **Cross-asset footprint:** `IYW` carries a **1.21 ± 0.03** Newey-West beta to `SPY` (+0.849 correlation), tracks semiconductors tightly (`SOXX` +0.892), correlates moderately with quality dividends (`SCHD` +0.662) and `BTC-USD` (+0.261), and sits nearly uncorrelated with `AGG` (−0.008) and `GLD` (+0.077).
- **Late-2026 drawdown:** Despite finishing 2026 YTD up **+13.51%** through `2026-12-24` (close \$226.35), `IYW` fell **−14.51%** in Q4 2026 and sat **−16.92%** below its `2026-10-06` total-return peak of \$272.46, with sharp late-year swings (+8.61% on `2026-11-23`, −6.93% on `2026-11-05`, −6.50% on `2026-11-20`, and +5.22% on `2026-12-17`).

## 3. Literature Grounding: Three Mechanisms Behind the Numbers

Three peer-reviewed papers—each added to `docs/literature/` as part of this deep dive—frame why `IYW` behaves the way it does:

1. **Industry Taxonomy Drives Comovement ([Bhojraj, Lee, and Oler, 2003](../../docs/literature/industry-classification-schemes.md)):** Testing US equities across 1994–2001, Bhojraj, Lee, and Oler showed that market-oriented industry classifications explain stock return comovement and valuation multiples significantly better than production-based codes, especially among large caps. That mechanism explains why `IYW` (ICB) and `VGT` (GICS) behave as distinct portfolios rather than identical clones whenever Meta and Alphabet diverge from hardware and enterprise software.
2. **Profitability Uncertainty Creates Convex Valuations and Crashes ([Pástor and Veronesi, 2006](../../docs/literature/nasdaq-bubble-late-1990s.md)):** Calibrating a Bayesian learning model to the March 10, 2000 Nasdaq peak (8.55 market-to-book), Pástor and Veronesi showed that uncertainty about average future profitability raises equity valuations convexly—most powerfully when the equity premium is low—while simultaneously generating extreme return volatility. When profitability expectations reset downward in 2000–2002, valuations collapse just as violently. `IYW`'s first 30 months are a textbook realization of that model.
3. **Intangible Capital Dominates Tech Balance Sheets ([Peters and Taylor, 2017](../../docs/literature/intangible-capital-investment-q.md)):** Across 1975–2011 Compustat firms, Peters and Taylor demonstrated that capitalizing R&D and organization capital into Total $q$ lifts investment-$q$ explanatory power most sharply in high-tech industries. Because `IYW`'s constituents invest in intangible software, algorithms, and ecosystems whose cash flows arrive far in the future, they act as long-duration assets—amplifying sensitivity to long-term Treasury yields ([Dechow, Sloan, and Soliman, 2004](../../docs/literature/implied-equity-duration.md)).

## 4. Ten Backtested Strategies on IYW

To test these mechanisms systematically, we designed and backtested ten rules spanning taxonomy spreads, 10-year Treasury duration switches, uncorrelated macro barbells, VIX uncertainty gating, and sector momentum. Every backtest includes transaction costs, look-ahead checks, Deflated Sharpe Ratio (DSR), and Romano-Wolf `StepM` multiple-testing evaluation.

| Strategy | Verdict | Span | Net Return | Vol | Net Sharpe (BM) | Max DD (BM) | DSR | Time in Market | Beta | StepM |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `iyw-qqq-tech-breadth-duel` | candidate | 2000–2026 | +7.28% | 14.22% | +0.457 (+0.352) | −26.85% (−84.00%) | 0.991 | 75.7% | 0.47 | **Pass** |
| `iyw-spyd-treasury-yield-switch` | candidate | 2015–2026 | +16.43% | 20.78% | +0.819 (+0.784) | −30.47% (−38.64%) | 0.997 | 100.0% | 0.93 | Fail |
| `iyw-spy-sector-momentum-switch` | candidate | 1993–2026 | +8.44% | 13.93% | +0.504 (+0.493) | −24.25% (−68.80%) | 0.998 | 80.7% | 0.52 | Fail |
| `iyw-gld-tech-gold-barbell` | candidate | 2001–2026 | +7.25% | 14.76% | +0.451 (+0.516) | −28.43% (−64.00%) | 0.989 | 82.0% | 0.32 | Fail |
| `iyw-vgt-taxonomy-duel` | candidate | 2001–2026 | +6.81% | 13.86% | +0.439 (+0.531) | −27.17% (−64.00%) | 0.987 | 74.4% | 0.45 | Fail |
| `iyw-schd-growth-quality-duel` | candidate | 2001–2026 | +6.35% | 13.66% | +0.409 (+0.486) | −24.30% (−64.00%) | 0.981 | 74.8% | 0.45 | Fail |
| `iyw-smh-hardware-software-duel` | candidate | 2001–2026 | +5.99% | 14.06% | +0.381 (+0.520) | −32.24% (−66.49%) | 0.973 | 73.5% | 0.41 | Fail |
| `iyw-xom-intangible-physical-switch` | candidate | 2000–2026 | +7.26% | 27.79% | +0.331 (+0.443) | −76.48% (−60.06%) | 0.956 | 100.0% | 1.03 | Fail |
| `iyw-vix-uncertainty-trend` | rejected | 2000–2026 | +4.87% | 11.66% | +0.312 (+0.426) | −25.31% (−73.98%) | 0.944 | 62.4% | 0.28 | Fail |
| `iyw-tlt-duration-barbell` | rejected | 2001–2026 | +4.19% | 14.43% | +0.246 (+0.390) | −35.45% (−56.03%) | 0.894 | 83.5% | 0.30 | Fail |

## 5. Forensic Analysis: Winners, Duration Traps, and Rejections

### The Sole StepM Winner: `iyw-qqq-tech-breadth-duel`

Across all ten tests, only `iyw-qqq-tech-breadth-duel` passed `StepM`. Pairing `IYW` (pure ICB technology with 22.5/45 capping) against `QQQ` (the broader non-financial Nasdaq-100) using monthly 126-day relative strength, a 200-day trend gate, and a 15% volatility target transformed a brutal 26-year path. Buy-and-hold `1/N` of `IYW` and `QQQ` compounded at +7.72% a year with a **−84.00%** maximum drawdown and a +0.352 Sharpe ratio. The strategy delivered **+7.28% a year** at **14.22% volatility**, lifting full-sample net Sharpe to **+0.457** (post-1995 out-of-sample Sharpe **+0.608** versus **+0.442** for `1/N`), cutting maximum drawdown to **−26.85%**, and keeping market beta at **0.47** across 19 trades. The 200-day cash gate stepped aside during the 2000–2002 collapse and 2022 bear market, while `QQQ`'s broader consumer and healthcare cushion dampened pure-tech air pockets.

### The Tale of Two Ten-Year Yield Switches: `SPYD` vs. `XOM`

Comparing `iyw-spyd-treasury-yield-switch` against `iyw-xom-intangible-physical-switch` exposes the single most important macro lesson of this deep dive. Both rules use the exact same signal: hold `IYW` whenever the 21-day mean of the 10-year Treasury yield (`fred.DGS10`) sits at or below its 252-day median, and switch to the short-duration value/physical leg when yields rise above median.

- **Over 2015–2026 (`iyw-spyd-treasury-yield-switch`):** The rule topped the entire table on both return (**+16.43% a year** versus +14.84% for `1/N`) and Sharpe (**+0.819** versus +0.784), while cutting maximum drawdown from −38.64% to **−30.47%** (`DSR 0.997`). During the 2022 inflation shock, rising `DGS10` yields moved the portfolio out of `IYW` and into `SPYD` before tech multiples compressed.
- **Over 2000–2026 (`iyw-xom-intangible-physical-switch`):** On the full 26-year span, the exact same `DGS10` rule suffered a **−76.48%** drawdown (worse than `1/N`'s −60.06%) and trailed on Sharpe (+0.331 versus +0.443). Why did a rule that worked brilliantly in 2022 blow up in 2000–2002? Because **falling 10-year yields mean two opposite things across regimes**. In 2020–2021 and 2023–2024, falling or capped yields fueled tech multiple expansion. In 2000–2002, 10-year yields fell because of a deflationary tech bust and flight to safety—keeping the `DGS10` switch pinned 100% inside `IYW` all the way down its −81.90% collapse. Rate-level switches work in inflation-driven bear markets and fail catastrophically in deflationary growth busts unless paired with a price-trend stop.

### Why VIX Gating Still Lost Despite Cutting Drawdown by 49 Points

On paper, `iyw-vix-uncertainty-trend` looked tailor-made for `IYW`: its profile showed negative daily means in both high-VIX conditions (−0.277% and −0.062%). In backtest, exiting whenever `VIXCLS >= 25` or 126-day return turned negative slashed maximum drawdown from **−73.98% to −25.31%** and cut volatility from 26.86% to **11.66%** (`beta 0.28`). Yet the strategy was **rejected** (+4.87% a year, Sharpe **+0.312** versus buy-and-hold **+0.426**, `DSR 0.944`, 53 trades).

The culprit is `IYW`'s **+0.33 positive skew**. Technology's biggest single-day rallies (+17.79% in January 2001, +13.58% in April 2025, +11.30% in March 2020) erupt right in the middle of high-VIX panics when `VIXCLS` sits well above 25. A hard VIX cap locks out the crash tails, but it also forfeits the explosive right-tail relief rallies that pay for holding tech volatility.

### Why Long Treasuries Failed as a Partner (`iyw-tlt-duration-barbell`)

The second rejection, `iyw-tlt-duration-barbell` (+4.19% a year, Sharpe **+0.246** versus +0.390, drawdown **−35.45%**, `DSR 0.894`), confirms the duration diagnosis from Dechow, Sloan, and Soliman (2004). Pairing `IYW` with `TLT` puts two long-duration assets in the same portfolio. When inflation surged in 2022–2023, both legs sold off simultaneously, leaving dual momentum whipsawing between two falling duration assets.

### The Four Risk-Control Candidates and the Cost of Volatility Targeting

Four other rules—`iyw-spy-sector-momentum-switch` (+8.44%/yr, Sharpe **+0.504** vs +0.493, DD **−24.25%** vs −68.80%), `iyw-gld-tech-gold-barbell` (+7.25%/yr, Sharpe +0.451 vs +0.516, DD −28.43% vs −64.00%), `iyw-vgt-taxonomy-duel` (+6.81%/yr, Sharpe +0.439 vs +0.531, DD −27.17% vs −64.00%), `iyw-schd-growth-quality-duel` (+6.35%/yr, Sharpe +0.409 vs +0.486, DD −24.30% vs −64.00%), and `iyw-smh-hardware-software-duel` (+5.99%/yr, Sharpe +0.381 vs +0.520, DD −32.24% vs −66.49%)—all earned `candidate` verdicts (`DSR 0.973`–`0.998`) and cut drawdowns by 34 to 45 percentage points. Notice the pattern in `iyw-vgt-taxonomy-duel`: ICB-versus-GICS rotation does not generate free alpha over a static 50/50 split when forced through a 15% volatility target, because cutting gross exposure to 60%–67% during the post-2012 mega-cap bull market surrendered more compounding than taxonomy drift could recover.

## 6. Practical Takeaways

### Lesson 1: Never Treat Rate-Level Switches as Crash Protection

The divergence between `iyw-spyd-treasury-yield-switch` (+16.43%/yr, −30.47% DD in 2015–2026) and `iyw-xom-intangible-physical-switch` (−76.48% DD in 2000–2026) proves that `DGS10` protects tech portfolios against *inflationary* rate shocks but traps them inside *deflationary* earnings busts. Any duration switch on technology needs a price-trend circuit breaker.

### Lesson 2: Price Trend Beats VIX Caps on Positively Skewed Tech

`iyw-qqq-tech-breadth-duel` (200-day trend + Nasdaq-100 breadth, `StepM` pass, +0.457 Sharpe) and `iyw-spy-sector-momentum-switch` (+0.504 Sharpe, −24.25% DD) both beat `iyw-vix-uncertainty-trend` (+0.312 Sharpe, rejected). Respecting price trend without a hard VIX ceiling captures more of tech's right-tail rebounds while still avoiding multi-year holes like 2000–2002.

### Lesson 3: Account for the Wrapper Before Picking `IYW` Over `VGT`

Unless a portfolio explicitly wants ICB's inclusion of Meta Platforms and Alphabet inside a single sector ticker, `IYW`'s 0.37% expense ratio (28 bps above `VGT`) and lack of UK HMRC offshore reporting-fund status create a permanent structural drag—especially for UK taxable accounts where disposal gains are taxed as income rather than capital gains.
