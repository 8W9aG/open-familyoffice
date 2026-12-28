# The Fortress Balance Sheet and the Positive-Skew Trap: Forty-Six Years of JPMorgan Chase Across Ten Systematic Tests

Published 2026-12-28.

JPMorgan Chase (`JPM`) sits at the center of U.S. finance. Investors often treat the stock as a simple bet on rising interest rates, steep yield curves, and fortress management. Forty-six years of daily market data (`1980-03-17` through `2026-12-24`) and ten systematic backtests tell a sharper, more uncomfortable story.

Across 11,790 trading days, `JPM` compounded at 13.00% a year with 34.85% annualized volatility and a +0.41 Sharpe ratio over three-month Treasury bills. Yet when we built ten literature-backed systematic strategies around `JPM` — spanning volatility-managed trend, high-yield credit spreads, yield-curve slope, VIX regimes, short-term mean reversion, money-center peer rotation, and cross-asset barbells with `TLT`, `GLD`, `SPY`, and `QQQ` — **not a single rule beat buy-and-hold or `1/N` on risk-adjusted Sharpe**. Zero strategies passed StepM multiple-testing control. Zero strategies qualified for the shared pool.

Three strategies did earn `candidate` status by clearing the 0.95 Deflated Sharpe Ratio (DSR) hurdle while cutting `JPM`'s -74.92% peak drawdown down to -28.16% through -45.80%. The reason all ten rules trailed on Sharpe exposes a structural property that most bank-stock models ignore: **`JPM` carries positive daily skew (+0.44), and its biggest up-days cluster right inside the high-volatility panics that trend and macro filters exit.**

---

## 1. What the Academic Literature Says About Big-Bank Equity

Before running a single backtest, we reviewed three foundational banking papers alongside our existing review of Drechsler, Savov and Schnabl (2017) ([`deposits-channel-monetary-policy.md`](../../docs/literature/deposits-channel-monetary-policy.md)). Together, those four studies dismantle the simplest practitioner stories about bank stocks.

1. **Deposit market power hedges duration risk.** In [*Banking on Deposits: Maturity Transformation without Interest Rate Risk*](../../docs/literature/banking-on-deposits-maturity-transformation.md) (*Journal of Finance*, 2021), Drechsler, Savov and Schnabl study U.S. commercial banks from 1955 to 2015. Because retail depositors rarely flee small rate gaps, bank interest-expense betas to the federal funds rate sit near 0.34 to 0.35. Banks match that low liability sensitivity one-for-one by holding long-duration fixed-rate loans and securities with asset income betas near 0.34 to 0.35. Under normal conditions, a dominant deposit franchise neutralizes net interest-rate duration rather than running an unhedged yield-curve bet.
2. **Unexpected rate hikes and curve steepening often hurt bank stocks.** In [*Interest Rate Risk and Bank Equity Valuations*](../../docs/literature/interest-rate-risk-bank-equity.md) (*Journal of Monetary Economics*, 2018), English, Van den Heuvel and Zakrajšek use high-frequency FOMC event windows to isolate exogenous rate-level and yield-curve slope surprises. Contrary to textbook banking intuition, bank equity prices fall significantly after unanticipated rate hikes or curve steepening. Core-deposit-heavy banks suffer sharper drops because higher market yields pull deposits into money-market funds.
3. **Implicit guarantees compress large-bank risk-adjusted returns.** In [*Size Anomalies in U.S. Bank Stock Returns*](../../docs/literature/bank-size-anomalies.md) (*Journal of Finance*, 2015), Gandhi and Lustig show that from 1970 to 2005 the largest U.S. commercial banks earned significantly lower risk-adjusted returns than smaller banks despite carrying higher financial leverage. Investors priced in implicit too-big-to-fail tail protection during systemic crises, lowering required equity returns for giant banks. Post-2010 G-SIB capital surcharges and annual Federal Reserve stress tests reshaped that landscape, making `JPM` a live test of whether scale and fee diversity now outweigh the size discount.

---

## 2. Empirical Anatomy of `JPM` (1980–2026)

Our quarterly research report ([`docs/tickers/JPM.md`](../../docs/tickers/JPM.md)) profiles `JPM` through `2026-12-24` using `scripts/ticker_profile.py JPM`. Four empirical facts define its return distribution:

| Metric | Value (`1980-03-17` to `2026-12-24`) |
|---|---:|
| History span | 11,790 daily bars (46.8 years) |
| Annualized total return | +13.00% |
| Annualized volatility | 34.85% |
| Sharpe ratio over `DTB3` | 0.41 ± 0.15 |
| Maximum drawdown | -74.02% (`2000-03-23` to `2002-10-09`, 1,575d recovery) |
| Daily skewness / excess kurtosis | +0.44 / 17.46 (normal = 3) |
| Hill tail exponents (lower / upper) | 2.69 ± 0.11 / 2.44 ± 0.10 |
| Lag-1 autocorrelation (raw / absolute) | -0.034 / 0.312 (Bartlett SE 0.009) |
| `SPY` correlation / Newey-West beta | 0.696 / 1.34 ± 0.05 (`n = 8,534`) |
| `AGG` correlation / Newey-West beta | -0.126 / -0.85 ± 0.20 (`n = 5,847`) |
| `GLD` correlation / Newey-West beta | -0.044 / -0.08 ± 0.05 (`n = 5,559`) |
| `2026-12-24` close / 252d median dollar volume | 311.50 USD / 2,612.21 million USD |

Three features jump off the page:

- **The deepest drawdown was not 2008.** `JPM`'s worst peak-to-trough decline was -74.02% from March 2000 to October 2002, driven by post-merger credit losses across Enron, WorldCom, and telecom debt. The Global Financial Crisis produced a -68.15% drawdown (`2007-05-09` to `2009-03-09`), followed by -43.63% in March 2020, -38.77% in 2021–2022, and a -20.08% pullback from `2026-08-12` (all-time closing high 365.18 USD) to `2026-12-15`. By `2026-12-24`, `JPM` stood at 311.50 USD (-1.47% YTD 2026, -5.37% in Q4 2026).
- **Strong negative bond beta and near-zero gold correlation.** `JPM` carries a -0.85 beta to `AGG` and a -0.044 correlation to `GLD`, directly echoing Drechsler, Savov and Schnabl (2021). Unlike utilities or REITs, a money-center deposit franchise does not trade like a bond proxy.
- **Positive daily skew with extreme volatility clustering.** Most equity indices show negative skew. `JPM` shows +0.44 daily skew alongside 0.312 lag-1 absolute return autocorrelation. That positive skew comes from violent single-day relief rallies inside banking panics: +15.86% on `2008-07-16`, +13.52% on `2008-07-17`, +18.01% on `2020-03-13`, +13.54% on `2020-11-09`, and +11.54% on `2024-11-06`.

Corporate news in Q4 2026 underscored the same tension between strong operations and valuation gravity. On `2026-10-13`, JPMorgan Chase reported Q3 2026 net income of 15.3 billion USD (EPS 5.57 USD, +10% YoY), 27.1 billion USD in net interest income (+13%), and 20% ROTCE, yet cut quarterly share buybacks to 1 billion USD as management balked at repurchasing stock at elevated tangible-book multiples; `JPM` fell -0.86% (-0.85% less `SPY`). On `2026-11-17`, the firm announced that Bregje de Best will succeed Jeremy Barnum as CFO in April 2027 (with Barnum becoming Vice Chairman through early 2028); `JPM` fell -2.44% (-1.42% less `SPY`). On `2026-12-08`, the board declared a 1.65 USD quarterly dividend (`-1.03%`, `-1.48%` less `SPY`), and `gdelt` attention cooled to 8.7 mentions per 10,000 articles across 74 Q4 days.

---

## 3. Ten Systematic Strategies Tested After Costs and Tax

We designed ten distinct strategies across four families: single-asset volatility/trend timing, macro-regime filters (credit spreads, yield curve, VIX), daily pullback mean reversion, and multi-asset rotation (`TLT`, `GLD`, `SPY`, `QQQ`, and the five largest U.S. banks). Every strategy ran through `scripts/backtest.py` under UK tax rules, 1.93 bps effective spread on `JPM`, FRED three-month T-bills (`DTB3`) on idle cash, look-ahead oracle verification, Deflated Sharpe Ratio, StepM family-wise error control, Fama-French five-factor plus momentum regressions, and post-source out-of-sample splits.

| Strategy | Verdict | Span (bars) | Net Ann | Net Vol | Net Sharpe | BM Sharpe | Max DD (BM) | DSR | FF5+Mom Alpha ($R^2$) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `jpm-gld-crisis-barbell` | **candidate** | 1981–2026 (11,588) | +7.16% | 11.35% | +0.323 | +0.408 | -29.4% (-74.9%) | 0.986 | -0.13% ± 1.57% (16.5%) |
| `jpm-qqq-value-growth-duel` | **candidate** | 1981–2026 (11,588) | +7.17% | 13.12% | +0.298 | +0.434 | -28.2% (-78.2%) | 0.978 | -1.37% ± 1.61% (35.5%) |
| `jpm-vol-managed-long-trend` | **candidate** | 1981–2026 (11,588) | +6.55% | 13.15% | +0.253 | +0.401 | -45.8% (-74.9%) | 0.957 | -2.08% ± 1.72% (26.0%) |
| `jpm-credit-calm-trend` | rejected | 2023–2026 (767) | +11.73% | 16.21% | +0.521 | +0.980 | -18.4% (-24.5%) | 0.819 | -3.28% ± 6.64% (44.9%) |
| `jpm-spy-bank-cycle-duel` | rejected | 1981–2026 (11,588) | +6.13% | 11.23% | +0.240 | +0.408 | -34.2% (-74.9%) | 0.948 | -2.45% ± 1.36% (36.8%) |
| `jpm-tlt-duration-hedge-barbell` | rejected | 1981–2026 (11,588) | +5.34% | 11.22% | +0.172 | +0.346 | -41.6% (-74.9%) | 0.879 | -1.75% ± 1.56% (14.8%) |
| `jpm-vix-calm-regime-trend` | rejected | 1990–2026 (9,309) | +3.95% | 11.30% | +0.149 | +0.450 | -30.7% (-74.4%) | 0.818 | -1.33% ± 1.80% (15.0%) |
| `jpm-yield-curve-steep-trend` | rejected | 1980–2026 (11,658) | +4.47% | 11.33% | +0.088 | +0.397 | -36.0% (-74.9%) | 0.726 | -2.30% ± 1.60% (17.6%) |
| `jpm-money-center-peer-rotation` | rejected | 1973–2026 (13,547) | +4.40% | 14.67% | +0.062 | +0.330 | -47.8% (-76.6%) | 0.675 | -5.13% ± 1.65% (35.1%) |
| `jpm-short-term-pullback-trend` | rejected | 1981–2026 (11,588) | +0.67% | 8.75% | -0.332 | +0.401 | -43.6% (-74.9%) | 0.012 | -5.30% ± 1.26% (12.1%) |

---

## 4. Forensic Diagnosis: Why Each Mechanism Succeeded or Broke

### A. The Positive-Skew Trap in Single-Asset Timing

`jpm-vol-managed-long-trend` (`candidate`, +6.55%/yr, Sharpe +0.253, DSR 0.957) is the cleanest baseline. Scaling `JPM` to a 15% annualized volatility target whenever its 200-day return stays positive cuts peak drawdown from -74.92% to -45.80% while keeping transaction costs to 5% of gross Sharpe. Yet it still lags buy-and-hold Sharpe (+0.253 vs. +0.401) and posts a -2.08% ± 1.72% FF5+momentum alpha.

Adding tighter macro gates only makes the Sharpe drag worse:

- **`jpm-vix-calm-regime-trend`** (`rejected`, Sharpe +0.149, DSR 0.818) exits to bills whenever `VIXCLS >= 22`. That trims max drawdown further to -30.68%, but drops annual return to +3.95% and raises cost drag to 15% of gross Sharpe. When banking panics end, `VIXCLS` remains above 25 for months while `JPM` stages its sharpest V-shaped rebounds.
- **`jpm-yield-curve-steep-trend`** (`rejected`, Sharpe +0.088, DSR 0.726) directly refutes the naive steep-curve bank trade. Requiring `T10Y2Y > 0` kept the portfolio in T-bills throughout the 2023–2024 inverted-curve rally, confirming Drechsler, Savov and Schnabl (2021) and English, Van den Heuvel and Zakrajšek (2018): deposit market power lets `JPM` compound even when the Treasury curve inverts.
- **`jpm-credit-calm-trend`** (`rejected`, Sharpe +0.521, DSR 0.819) suffered from a short local `BAMLH0A0HYM2` series (`2023-12-05` to `2026-12-24`, 767 bars). In a strong three-year rally with no systemic credit crisis, volatility scaling capped upside (+11.73%/yr vs. +27.14%/yr buy-and-hold) without getting tested in a true credit freeze.
- **`jpm-short-term-pullback-trend`** (`rejected`, Sharpe -0.332, DSR 0.012) proved that `JPM`'s mild negative lag-1 autocorrelation (-0.034) is untradable at daily horizons. Buying five-day dips inside 200-day uptrends generated heavy turnover that devoured 82% of gross Sharpe and produced a -5.30% ± 1.26% FF5+momentum alpha.

### B. Why Cross-Asset Barbells Outperformed Single-Asset and Peer Rotation

The two strongest strategies in the suite paired `JPM` with an orthogonal asset class or opposing duration profile:

- **`jpm-gld-crisis-barbell`** (`candidate`, +7.16%/yr, Sharpe +0.323, DSR 0.986) delivered the highest Sharpe among full-history tests and sliced `1/N`'s -74.92% drawdown down to -29.42% (a 61% reduction). Its FF5+momentum alpha was essentially flat (-0.13% ± 1.57%, $R^2 = 16.5\%$) with low cost drag (6% of gross Sharpe). Pairing a cyclical credit engine (`JPM`) with non-yielding gold (`GLD`, -0.044 correlation) gives trend following a productive refuge during monetary and banking stress rather than sitting idly in T-bills.
- **`jpm-qqq-value-growth-duel`** (`candidate`, +7.17%/yr, Sharpe +0.298, DSR 0.978) achieved the lowest full-history maximum drawdown of any rule (-28.16% vs. -78.23% for `1/N`, a 64% reduction). Rotating between deposit-hedged banking (`JPM`) and long-duration technology growth (`QQQ`) exploits opposing sensitivities to inflation and rate regimes.
- **`jpm-spy-bank-cycle-duel`** (`rejected`, Sharpe +0.240, DSR 0.948) missed the 0.95 DSR threshold by just 0.002. Because `JPM` and `SPY` share a 0.696 daily correlation, rotating between them provides less crisis diversification than pairing `JPM` with `GLD` or `QQQ`.
- **`jpm-tlt-duration-hedge-barbell`** (`rejected`, Sharpe +0.172, DSR 0.879) was the biggest surprise. Despite `JPM`'s -0.85 beta to `AGG`, `JPM`/`TLT` lagged `JPM`/`GLD` by 0.15 Sharpe points. Two structural reasons explain why: `TLT` only listed in 2002 (leaving 21 years of the 1981–2026 run as single-asset `JPM` trend), and `TLT`'s 2022–2024 inflation bear market broke its hedge value just when equities fell.
- **`jpm-money-center-peer-rotation`** (`rejected`, Sharpe +0.062, DSR 0.675, 1973–2026) tested cross-sectional momentum across `JPM`, `BAC`, `GS`, `MS`, and `WFC`. Over 53.7 years, rotating into the top two banks generated a -5.13% ± 1.65% FF5+momentum alpha and burned 23% of gross Sharpe in transaction costs. Because all five G-SIB peers load on the same macro credit and regulatory cycle, intra-bank momentum chases noise and whipsaws on mean-reverting peer spreads.

---

## 5. Limitations and Practical Takeaways

Two methodological caveats matter before drawing portfolio conclusions:

1. **Survivorship bias.** Selecting `JPM` in 2026 selects the victorious consolidator of Chemical Bank, Chase Manhattan, J.P. Morgan, Bank One, Bear Stearns, Washington Mutual, and First Republic. Buy-and-hold's 13.00%/yr compound return overstates what an investor could have expected from a randomly chosen 1980 money-center bank — which makes the fact that even survivor-biased `JPM` resists active timing even more sobering.
2. **Missing bank-fundamental series.** Our store lacks quarterly FR Y-9C deposit betas, Common Equity Tier 1 (CET1) ratios, unrealized held-to-maturity bond marks, and net charge-off rates. Price-only and aggregate-FRED rules cannot see balance-sheet stress before market spreads widen.

**Bottom line for portfolio design:** Do not build standalone timing, yield-curve, VIX-cutoff, or intra-bank peer-rotation strategies around `JPM`. Its deposit franchise neutralizes naive yield-curve signals, and its positive daily skew punishes rules that exit into cash during panics. If you hold `JPM` inside a systematic book, use it as the cyclical equity leg of a low-correlation barbell — paired with gold (`GLD`) or long-duration growth (`QQQ`) — where volatility targeting cuts 75% crisis drawdowns to under 30% without chasing intra-sector noise.
