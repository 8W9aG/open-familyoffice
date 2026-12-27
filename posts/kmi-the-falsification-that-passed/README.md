# The Falsification That Passed: Three StepM Survivors, a 73 Percent Hole, and Ten Systematic Tests on Kinder Morgan (KMI)

Published 2026-12-27.

Every systematic research program needs pre-registered falsification tests: strategies you expect to fail based on the asset's statistical profile, run alongside your serious hypotheses to verify that the backtest harness is not handing out free passes. In our [previous deep dive on AngloGold Ashanti (`AU`)](../au-nine-rejections-and-a-90-percent-hole/README.md), a weekly 5-day pullback rule collapsed to −4.70% a year and a −0.853 Sharpe ratio, doing exactly what a falsification test is supposed to do.

When we ran the exact same pre-registered falsification test on Kinder Morgan, Inc. (`KMI`)—buy `KMI` weekly at a 15% volatility target only after a 5-day drop worse than −3% while the 200-day trend is positive—we expected another falling-knife autopsy. Instead, `kmi-short-term-pullback-trend` finished first out of ten strategies. Across 3,785 trading days from December 2011 through December 2026, it compounded at +5.04% a year with 5.04% annualized volatility, a +0.598 Sharpe ratio (2.4 times buy-and-hold's +0.250), a −8.08% maximum drawdown (versus −73.51% for buy-and-hold), a Deflated Sharpe Ratio (DSR) of 0.990, a StepM pass at 10% family-wise error, a 99.1st-percentile exposure-null score (p = 0.010), and +2.53% ± 1.33% annualized Fama-French five-factor plus momentum alpha—while spending just 6.7% of trading days in the market.

That reversal is the centerpiece of this deep dive, but it is only half the story. Across ten systematic strategies built from three new literature reviews and our quarterly research report ([docs/tickers/KMI.md](../../docs/tickers/KMI.md), `data_through: 2026-12-24`), five cleared candidate status, three passed StepM, and five failed. Together, they reveal what Kinder Morgan actually is as a traded instrument: not a bond proxy, not a pure natural gas bet, and not a smooth buy-and-hold income stock, but a leveraged cyclical toll-road whose multi-year uptrends reward buying brief liquidity air-pockets while its credit-crunch downtrends punish anyone who stays unhedged.

---

## 1. What Kinder Morgan Is—and What It Stopped Being

Kinder Morgan, Inc. (`KMI`) is a Delaware C-corporation operating North America's largest natural gas transmission network across four segments: Natural Gas Pipelines, Products Pipelines, Terminals, and CO2. Its interstate and intrastate pipelines move roughly 40% of U.S. natural gas production, primarily under long-term fee-based and take-or-pay reservation contracts rather than direct commodity production.

On the New York Stock Exchange, `KMI` is deeply liquid. Over the 252 trading days ending `2026-12-24`, median daily volume stood at 11.72 million shares, or \$371.92 million in daily dollar volume, with an SEC-derived effective spread of 2.83 basis points (`registry/tickers/KMI.yaml`).

To understand `KMI`'s price chart, however, you have to understand its corporate structure history. Co-founded in February 1997 by Richard D. Kinder (formerly President and COO of Enron from 1990 until he resigned in December 1996, five years before Enron's collapse) and William V. Morgan, Kinder Morgan spent its first seventeen years as the archetype of the Master Limited Partnership (MLP) growth machine. In May 2001, Goldman Sachs underwrote an LLC wrapper (Kinder Morgan Management) that allowed tax-exempt institutions to own Kinder Morgan Energy Partners without triggering Unrelated Business Taxable Income (UBTI). In November 2014, Kinder Morgan rolled its partnerships back into C-corp `KMI`, converting K-1 distributions into standard Form 1099-DIV dividends.

That structure solved institutional tax friction, but it left the combined C-corp carrying heavy balance-sheet leverage right as crude oil collapsed in 2015. In December 2015, management slashed the quarterly dividend by 75% to protect its investment-grade credit rating and fund capital expenditures internally. That decision triggered a five-year deleveraging slog that only finished when U.S. LNG export feedgas and AI data-center power demand reignited natural gas pipeline growth in 2024–2026.

Today, leadership is deeply tenured and internally promoted. According to Kinder Morgan's 2026 Definitive Proxy Statement (DEF 14A, filed `2026-04-02`):

- **Kimberly A. (Kim) Dang (CEO since August 2023):** Joined in 2001 as Director of Investor Relations, later serving as Treasurer, CFO, and President (from 2018), after six years at Goldman Sachs.
- **David P. Michels (CFO since 2018):** Joined in 2012 as VP of Finance and served as CFO of El Paso Pipeline Partners after energy banking roles at Barclays and Lehman Brothers.
- **Richard D. Kinder (Executive Chairman):** Co-founder taking a \$1 annual base salary and remaining the largest individual shareholder.

Our `sec-insiders` archive for CIK `1506307` through `2026-12-24` shows an unusual signal for a stock near decade highs: calendar year 2026 was a net insider-buying year. Across 29 filing days (48 Form 4 filings), insiders purchased 503,000 shares for \$15.08 million and sold 125,996 shares for \$4.01 million. Across the full 2011–2026 archive, total buys stand at 38.50 million shares (\$945.62 million) versus 247.48 million shares sold (\$7.61 billion), though early 2011–2012 secondary sales by private-equity sponsors after the February 2011 IPO account for most historical selling.

---

## 2. Literature Review: Four Mechanisms Behind a Midstream Equity

Before designing any strategy, we added three new reviews to `docs/literature/`—closing open issue `#2926`—and connected them to four existing reviews in our library:

1. **Weather, Storage, and Natural Gas Volatility — [Mu (2007)](../../docs/literature/weather-storage-natural-gas.md) (*Energy Economics*, closes `#2926`):** Using GARCH models on daily NYMEX natural gas futures (1997–2000), Mu shows that heating-degree-day weather surprises move both conditional mean returns and conditional volatility, while volatility jumps sharply on Mondays and weekly storage release days. For `KMI`, this explains why extreme winter events—such as Winter Storm Fern in Q1 2026—generate sudden non-recurring marketing and storage windfalls even inside a fee-based pipeline network. It also highlights a point-in-time data constraint: our `macro-calendar` `ngs.storage` feed holds EIA's revised series rather than first-release vintages or consensus survey forecasts.
2. **Institutional MLPs and Refinancing Fragility — [Ciccotello and Muscarella (2003)](../../docs/literature/energy-mlp-goes-institutional.md) (*Journal of Applied Corporate Finance*):** A corporate-finance case study centered directly on Kinder Morgan's May 2001 institutional MLP wrapper. In 2003, the authors concluded that UBTI tax savings and public disclosure outweighed contractual governance waivers. Twelve years later, Kinder Morgan's 2014 consolidation and 2015 dividend cut empirically exposed the hidden risk of pairing mandatory high payouts with capital-intensive pipeline buildouts: when high-yield credit markets freeze, external financing disappears.
3. **Crude Oil as the Long-Run Anchor — [Brown and Yücel (2008)](../../docs/literature/natural-gas-price-drivers.md) (*The Energy Journal*):** Estimates an error-correction model showing crude oil led and cointegrated with U.S. natural gas over the pre-shale era, while weather and storage drove short-term deviations. Paired with [Ramberg and Parsons (2012)](../../docs/literature/oil-natural-gas-weak-tie.md), this frames `KMI`'s dual energy exposure: North American shale decoupled spot gas from crude oil, yet crude crashes still widen energy credit spreads and pressure upstream shipper solvency.
4. **Take-or-Pay Contracting, Dividend Cuts, and Rate Risk:** [Masten and Crocker (1985)](../../docs/literature/natural-gas-take-or-pay-contracts.md) explain why pipeline capacity is financed with take-or-pay reservation clauses that prevent post-investment hold-up. [Michaely, Thaler, and Womack (1995)](../../docs/literature/dividend-initiations-omissions.md) document prolonged post-cut negative drift after dividend reductions—the exact mechanism that weighed on `KMI` for years after December 2015. Finally, [Pricing Interest Rate Risk in Stocks](../../docs/literature/pricing-interest-rate-risk-stocks.md) frames why income equities are often marketed as bond substitutes—a claim our empirical profile immediately puts to the test.

---

## 3. Fifteen Years of Data: The 73 Percent Hole and the Bond-Proxy Myth

Running `scripts/ticker_profile.py KMI` across the full `yahoo-finance` record (`2011-02-11` to `2026-12-24`, 3,991 daily bars, zero gaps over 7 days) exposes three structural facts that contradict casual market narratives about pipelines:

- **Modest long-run compounding with severe tail risk:** Over 15.9 years, `KMI` returned +5.45% annualized at 28.36% annualized volatility, producing a Sharpe ratio over three-month Treasury bills (`DTB3`) of just 0.27 ± 0.25. Daily returns are negatively skewed (−0.36) with extreme kurtosis (18.18 versus 3 for a normal distribution) and heavy Hill tail exponents (2.55 ± 0.18 lower, 2.74 ± 0.19 upper).
- **The 72.71% drawdown:** From its unadjusted peak of \$44.57 on `2015-04-23` through the December 2015 dividend cut to its pandemic trough of \$9.98 on `2020-03-18` (including single-day crashes of −13.87% on `2020-03-16` and −21.04% on `2020-03-18`), `KMI` lost 72.71% on a total-return basis and took 1,699 trading days to recover.
- **Zero bond correlation, strong equity beta, and violent stress regimes:** Despite its high dividend yield, `KMI` shows only **0.051** daily correlation with aggregate bonds (`AGG`, beta 0.30 ± 0.31), **0.048** with gold (`GLD`), and **0.110** with Bitcoin (`BTC-USD`). Its true risk factor is equities: **0.507** correlation with `SPY` (Newey-West beta 0.84 ± 0.04). Conditioning on `VIXCLS` and `T10Y2Y` splits its daily returns cleanly: +0.102% ± 0.033% per day (std 1.444%) in calm Condition 2 versus **−1.311% ± 0.661% per day** (std 3.853%) in stress Condition 3 and −0.134% (std 4.117%) in Condition 4.
- **Volatility clustering without raw-return autocorrelation:** Raw return autocorrelation is indistinguishable from zero (−0.009 at lag 1, 0.007 at lag 5, −0.022 at lag 21; Bartlett SE 0.016), while absolute return autocorrelation is very strong (0.338 at lag 1, 0.296 at lag 5, 0.131 at lag 21).

### Q3/Q4 2026 Fundamentals and News Tape

By `2026-12-24`, `KMI` had closed at \$34.06, up +28.57% year to date and +13.97% in Q4 2026 (2026 intraday range \$26.59 on `2026-01-06` to \$34.81 on `2026-05-19`). Two primary events drove the quarter:

- **Q3 2026 earnings (`2026-10-21` after close, `sec-edgar` 8-K Item 2.02; absorbed `2026-10-22`):** GAAP net income rose 22% year over year to \$764 million (\$0.34 per share), Adjusted EPS grew 21% to \$0.35, and Adjusted EBITDA rose 9% to \$2.18 billion. The project backlog reached a record \$14.4 billion (\$13.2 billion in natural gas infrastructure), Net Debt to Adjusted EBITDA improved to 3.5x, and the quarterly dividend stood at \$0.2975 (\$1.19 annualized). From `scripts/ticker_news.py KMI`, shares gained +1.19% (+0.67% less `SPY`) ahead of the release on `2026-10-21` and slipped −0.74% (+0.45% less `SPY`) on `2026-10-22`.
- **Preliminary 2027 budget (`2026-12-08`):** Management projected nearly \$9.2 billion in 2027 Adjusted EBITDA, \$1.50 in Adjusted EPS (roughly +4% normalized excluding \$335 million pre-tax of non-recurring 2026 storm and geopolitical windfalls), \$4.4 billion in discretionary capex (up from ~\$3.4 billion in 2026), a \$1.21 annualized dividend (tenth consecutive annual increase), and 3.7x year-end leverage. `KMI` returned +0.73% (+0.28% less `SPY`) on `2026-12-08` and −1.08% (−1.14% less `SPY`) on `2026-12-09`.

In `gdelt` through `2026-12-08`, `KMI` logged just 53 mentions across 29 days in `2026Q4` (0.2 share per 10,000 `_all` articles), peaking on `2026-10-21` (8 mentions). Formal board approval of the 2027 budget arrives alongside Q4 2026 earnings on `2027-01-20`.

---

## 4. Ten Systematic Strategies Tested on `KMI`

We designed ten strategies covering credit-spread gating, VIX regime filtering, volatility-managed trend, midstream and energy-major duels, Treasury and equity barbells, dividend-quality rotation, and our pre-registered 5-day pullback falsification test. All ten ran sequentially through `scripts/backtest.py` with realistic transaction costs, three-month Treasury bills for cash, and full DSR, StepM, exposure-null, and FF5+momentum factor checks.

| Strategy | Verdict | Span (Bars) | Net Ann. Return | Vol | Net Sharpe | Benchmark Sharpe | Max DD (vs BM) | DSR | StepM | FF5+Mom Alpha |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| `kmi-short-term-pullback-trend` | **candidate** | 2011–2026 (3,785) | +5.04% | 5.04% | **+0.598** | +0.250 (B&H) | **−8.08%** (−73.51%) | **0.990** | **Pass** | +2.53% ± 1.33% |
| `kmi-lng-midstream-export-duel` | **candidate** | 1995–2026 (8,027) | +8.31% | 13.16% | **+0.471** | +0.446 (1/N) | −36.72% (−97.84%) | **0.996** | **Pass** | +4.10% ± 2.23% |
| `kmi-spy-income-equity-barbell` | **candidate** | 1993–2026 (8,322) | +7.34% | 13.08% | **+0.445** | +0.414 (1/N) | −31.97% (−55.40%) | **0.995** | Fail | −1.38% ± 1.54% |
| `kmi-xom-pipeline-oil-duel` | **candidate** | 1962–2026 (16,142) | +8.90% | 13.20% | +0.364 | +0.403 (1/N) | −52.67% (−64.46%) | **0.998** | Fail | +0.00% ± 1.50% |
| `kmi-wmb-gas-pipeline-duel` | **candidate** | 1982–2026 (11,125) | +7.89% | 13.68% | **+0.353** | +0.336 (1/N) | −29.77% (−98.06%) | **0.990** | **Pass** | +0.76% ± 1.94% |
| `kmi-hy-credit-spread-trend` | rejected | 2023–2026 (767) | +14.95% | 13.97% | +0.694 | +1.004 (B&H) | −12.10% (−18.53%) | 0.887 | Fail | +6.60% ± 7.51% |
| `kmi-schd-dividend-quality-duel` | rejected | 2011–2026 (3,787) | +5.60% | 12.27% | +0.351 | +0.478 (1/N) | −31.05% (−49.10%) | 0.914 | Fail | −1.00% ± 2.89% |
| `kmi-vix-calm-regime-trend` | rejected | 2011–2026 (3,863) | +5.11% | 11.15% | +0.328 | +0.279 (B&H) | −16.74% (−73.51%) | 0.901 | Fail | +1.95% ± 2.84% |
| `kmi-vol-managed-long-trend` | rejected | 2011–2026 (3,787) | +4.21% | 12.45% | +0.236 | +0.255 (B&H) | −37.15% (−73.51%) | 0.820 | Fail | −0.30% ± 3.14% |
| `kmi-tlt-yield-duration-barbell` | rejected | 2003–2026 (5,930) | +1.72% | 10.24% | +0.043 | +0.218 (1/N) | −25.78% (−46.20%) | 0.582 | Fail | +0.88% ± 2.00% |

---

## 5. Inside the Five Candidates—and Why the Falsification Overturned Our Prior

### 5.1 `kmi-short-term-pullback-trend`: The Surprising Winner

This rule was explicitly pre-registered as a falsification test on `KMI` alone, using zero external tickers and zero listing-date distortion (`2011-12-06` to `2026-12-24`, 3,785 trading days). Every week, it buys `KMI` at a 15% annualized volatility target only when two conditions hold simultaneously: trailing 5-day return is below −3%, and trailing 200-day return is positive. Otherwise, it sits in three-month Treasury bills.

The numbers were striking:

- **Return and risk:** +5.04% annualized return—slightly beating buy-and-hold `KMI`'s +4.82% over the exact same dates—at **5.04% annualized volatility** versus buy-and-hold's 28.37%.
- **Risk-adjusted efficiency:** Net Sharpe of **+0.598** (Sortino +1.15) versus +0.250 for buy-and-hold, with a maximum drawdown of just **−8.08%** versus −73.51%.
- **Statistical validation:** Cleared **DSR 0.990**, passed **StepM** at 10% family-wise error, achieved an **exposure-null percentile of 0.991** (`p = 0.010`, beating 99.1% of random timing paths matched for exposure), and generated **+2.53% ± 1.33%** FF5+momentum alpha (`R² = 0.027`).
- **Low time in market:** Active on only **6.7%** of sessions (255 trading days out of 3,785; 4.6% mean gross exposure; daily turnover 0.017).

Why did this rule pass on `KMI` after failing so violently on `AU` (−0.853 Sharpe)? Two structural mechanisms interact. First, the `return(price, 200) > 0` gate completely sidelined the strategy during the multi-year 2015–2016 dividend-cut collapse and the March 2020 COVID oil crash. Second, when a contracted toll-road pipeline operator is in a genuine multi-quarter uptrend (2012–2014, 2021–2022, 2024–2026), a sudden −3% weekly drop is usually triggered by rate-scare headlines, macro risk-off dips, or temporary natural-gas volatility rather than impairment of take-or-pay pipeline contracts—so institutional income buyers step in and snap price back. Still, caution is essential: 255 in-market trading days is a modest sample of trades, and any strategy discovered by overturning a falsification prior must be treated as a hypothesis for forward out-of-sample monitoring rather than a proven law.

### 5.2 Midstream Peers (`kmi-lng-midstream-export-duel` and `kmi-wmb-gas-pipeline-duel`)

Both pure natural-gas infrastructure duels passed **DSR** and **StepM**:

- **`kmi-lng-midstream-export-duel` (`KMI` vs `LNG`):** Compounded at +8.31% a year at 13.16% volatility (Sharpe **+0.471** vs 1/N +0.446), cutting maximum drawdown from a catastrophic **−97.84%** (Cheniere's pre-export near-death crash) to **−36.72%**, with **+4.10% ± 2.23%** FF5+momentum alpha (`DSR 0.996`, `StepM Pass`).
- **`kmi-wmb-gas-pipeline-duel` (`KMI` vs `WMB`):** Compounded at +7.89% a year at 13.68% volatility (Sharpe **+0.353** vs 1/N +0.336), cutting maximum drawdown from **−98.06%** (Williams Companies' 2002 telecom/energy collapse) to **−29.77%** (`DSR 0.990`, `StepM Pass`).

**Important listing-date caveat:** Both multi-asset backtests start decades before `KMI`'s February 2011 IPO (`1995` for `LNG`, `1982` for `WMB`). Before `2011-02-11`, each rule trades only the older partner ticker against Treasury bills; `KMI` enters the two-stock rotation upon listing. That means the massive drawdown savings reflect avoiding `LNG`'s 2008 crash and `WMB`'s 2002 crash as well as `KMI`'s 2015–2020 drawdown. Both also scored low on the exposure-null test (`0.148` and `0.155`), showing that most of their raw return came from staying long strong secular trends rather than sharp short-term timing.

### 5.3 Broad Equity and Oil-Major Barbells (`kmi-spy-income-equity-barbell` and `kmi-xom-pipeline-oil-duel`)

- **`kmi-spy-income-equity-barbell` (`KMI` vs `SPY`):** Earned +7.34% a year at 13.08% volatility, Sharpe **+0.445** vs 1/N +0.414, DD −31.97% vs −55.40%, `DSR 0.995`, but failed StepM and posted negative FF5+momentum alpha (−1.38% ± 1.54%, `R² = 0.523`). Post-2013 out-of-sample Sharpe (+0.513) trailed 1/N (+0.557).
- **`kmi-xom-pipeline-oil-duel` (`KMI` vs `XOM`):** Earned +8.90% a year over 16,142 bars (`1962`–`2026`), `DSR 0.998`, but trailed 1/N on Sharpe (+0.364 vs +0.403), suffered a −52.67% maximum drawdown, failed StepM, and delivered zero factor alpha (+0.00% ± 1.50%). Rotating between a gas pipeline and an integrated oil major did not escape sector-wide energy drawdowns.

---

## 6. Why the Five Rejections Failed—and What They Teach

1. **`kmi-hy-credit-spread-trend` (Rejected, `DSR 0.887` — Data-Length Truncation):** Economically, gating a leveraged pipeline stock on ICE BofA High Yield OAS (`BAMLH0A0HYM2 < 5.0%`) is our cleanest fundamental thesis. In practice, our store's overlapping `BAMLH0A0HYM2` history only started on `2023-12-05` (767 trading days), capturing three years of a roaring post-2023 bull market where buy-and-hold `KMI` returned +28.37%/yr (Sharpe +1.004) and the gated rule returned +14.95%/yr (Sharpe +0.694, DD −12.10%). With no 2015–2016 or 2020 credit crunch inside the 767-day window, the test could not validate credit gating and failed DSR.
2. **`kmi-vix-calm-regime-trend` (Rejected, `DSR 0.901` — Near Miss With Real Risk Control):** Holding `KMI` only when `VIXCLS < 25` and 126-day trend is positive slashed maximum drawdown by **56.8 percentage points** (−16.74% vs −73.51%) and beat buy-and-hold Sharpe (+0.328 vs +0.279) across the full 15-year `KMI` sample (`2011`–`2026`). Before 2016 it crushed buy-and-hold (+0.549 vs −0.222 Sharpe), but post-2015 it lagged (+0.437 vs +0.579) and stopped just short of the 0.95 DSR bar.
3. **`kmi-schd-dividend-quality-duel` (Rejected, `DSR 0.914` — Single-Name Dilution):** Pairing `KMI` with `SCHD` over `2011`–`2026` returned +5.60%/yr (Sharpe +0.351, DD −31.05%), lagging 1/N `KMI`/`SCHD` (+9.09%/yr, Sharpe +0.478). Switching out of a diversified 100-stock quality dividend ETF into a single leveraged pipeline stock during transient strength hurt risk-adjusted compounding.
4. **`kmi-vol-managed-long-trend` (Rejected, `DSR 0.820` — Sideways Whipsaw):** Simple monthly 200-day trend plus 15% vol scaling cut `KMI`'s max drawdown in half (−37.15% vs −73.51%), but whipsawed during `KMI`'s choppy 2016–2023 range, ending at +4.21%/yr and +0.236 Sharpe (below buy-and-hold's +0.255).
5. **`kmi-tlt-yield-duration-barbell` (Rejected, `DSR 0.582` — The Broken Bond Hedge):** Worst performer of the suite (+1.72%/yr, Sharpe +0.043 vs 1/N +0.218, DD −25.78%). Despite `KMI`'s near-zero bond correlation (0.051 with `AGG`), pairing it with 20+ year Treasuries failed because `TLT`'s post-2020 inflation bear market bled capital whenever `KMI` paused.

---

## 7. Bottom Line

Kinder Morgan is a clean lesson in why you test every narrative against the data—and why you keep pre-registered falsification tests honest:

- **Forget the bond-proxy label.** `KMI` has 0.051 correlation with `AGG` and 0.507 correlation with `SPY`, and pairing it with `TLT` produced the worst Sharpe (+0.043) of all ten tests.
- **Simple monthly trend alone is not enough on `KMI`.** It cuts the 73% drawdown in half, but sideways range whipsaws drag Sharpe below buy-and-hold.
- **Combining long-term trend with either peer rotation or brief pullback entry changes the distribution.** `kmi-lng-midstream-export-duel` (+0.471 Sharpe, StepM pass) and `kmi-wmb-gas-pipeline-duel` (+0.353 Sharpe, StepM pass) survived full multi-decade histories, while our pre-registered falsification test—`kmi-short-term-pullback-trend` (+0.598 Sharpe, −8.08% max DD, DSR 0.990, StepM pass, 99.1st-percentile exposure null)—showed that buying brief −3% weekly air-pockets inside confirmed `KMI` uptrends was the single cleanest systematic edge across all fifteen years of Kinder Morgan's public history.
