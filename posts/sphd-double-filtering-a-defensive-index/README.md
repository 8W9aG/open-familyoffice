# Double-Filtering a Defensive Index: Why Ten Timing Rules Lost to Buy-and-Hold on SPHD

Published 2026-12-28.

## 1. Why SPHD Matters After DIV

In our previous deep dive on Global X SuperDividend U.S. ETF (`DIV`), a 50-stock equal-weight high-yield basket delivered just 4.57% a year over 13 years, eroded 37% in unadjusted share price from its 2014 peak, and carried a daily return kurtosis of 55.68 with -2.86 skew. `DIV`'s lesson was stark: chasing raw yield up to 20% across REITs, MLPs, and mid-caps without an index-level profitability or large-cap screen admits distressed dividend traps.

Invesco S&P 500 High Dividend Low Volatility ETF (`SPHD`) tests the exact counterfactual inside the S&P 500. Launched on `2012-10-18`, `SPHD` tracks the S&P 500 Low Volatility High Dividend Index. Twice a year, after the third Friday of January and July, S&P Dow Jones Indices ranks S&P 500 constituents by trailing 12-month dividend yield, selects the top 75 subject to a 10-stock cap per GICS sector, and retains the 50 stocks with the lowest trailing 252-day daily return volatility. Constituents are weighted by trailing dividend yield with a 25% sector cap and a 3% single-stock cap.

The empirical difference across 14 years (`2012-10-26` to `2026-12-24`, 3,560 daily bars) is dramatic:

| Metric (`2012-10-26`..`2026-12-24`) | `SPHD` | `DIV` (`2013-03-12`..`2026-12-24`) |
| --- | ---: | ---: |
| Annual total return | +9.49% | +4.57% |
| Annualized volatility | 16.15% | 16.44% |
| Sharpe ratio (over `DTB3`) | 0.53 ± 0.27 | 0.24 ± 0.27 |
| Maximum drawdown | -41.36% | -52.75% |
| Recovery time from max drawdown | 352 days | 651 days |
| Daily return skewness | -0.67 | -2.86 |
| Daily return kurtosis (normal = 3) | 23.40 | 55.68 |
| Unadjusted price trajectory | \$25.05 to \$51.63 (+106%) | \$29.80 peak to \$18.79 (-37%) |
| 252-day median daily dollar volume | \$45.00M | \$3.99M |
| Expense ratio / 30-day median spread | 0.30% / 2 bps | 0.45% / 5 bps |

At almost identical annualized volatility (16.15% versus 16.44%), `SPHD` more than doubled `DIV`'s annualized total return (+9.49% versus +4.57%), doubled its Sharpe ratio (0.53 versus 0.24), cut kurtosis in half (23.40 versus 55.68), and doubled its unadjusted share price from \$25.05 to \$51.63 (all-time high \$53.55 on `2026-07-28`, +12.92% total return in 2026, +8.39% in Q4 2026).

Yet `SPHD` hides a major structural trap for active trading strategies in our UK tax-aware backtest harness. Unlike `DIV`, which holds HMRC approved offshore reporting-fund status (`G0080-0009`), HMRC's `2026-12-04` master list has no entry for US-domiciled `SPHD` (ISIN `US46138E3624`; only Invesco's Irish UCITS sibling `IE00BWTN6Y99` is a reporting fund). Under `open_familyoffice/offshore_funds/__init__.py`, every profitable disposal of `SPHD` in a UK taxable account is taxed as an offshore income gain at marginal income tax rates rather than Capital Gains Tax rates.

That tax friction, combined with the fact that `SPHD` already embeds a defensive low-volatility filter at the index level, set up a sharp empirical question: **can systematic timing, regime filtering, or cross-asset rotation improve on `SPHD` buy-and-hold after costs and taxes, or does double-filtering an already defensive ETF destroy Sharpe?**

---

## 2. What the Literature Predicts

Before testing a single rule, we added three foundational defensive-equity reviews to `docs/literature/` to sit alongside our existing low-volatility and dividend reviews:

1. **Novy-Marx (2014), [*Understanding Defensive Equity*](../../docs/literature/understanding-defensive-equity.md).** Novy-Marx shows that the apparent CAPM and Fama–French three-factor alpha of low-volatility and low-beta stocks comes from avoiding small, unprofitable growth firms. Once you control for size, value, and profitability, defensive equity alpha disappears, while value and profitability alphas survive when controlling for defensive equity. Because `SPHD` starts inside the S&P 500 — which already excludes unprofitable micro-caps — its live return stream should behave like a large-cap value and profitability tilt rather than an independent anomaly.
2. **Baker, Bradley, and Taliaferro (2014), [*The Low-Risk Anomaly: A Decomposition into Micro and Macro Effects*](../../docs/literature/low-risk-micro-macro.md).** Across U.S. equities (1968–2012) and 31 developed markets (1989–2012), the low-risk anomaly splits into a micro component (picking low-beta stocks inside each sector) and a macro component (tilting toward inherently defensive sectors). `SPHD`'s 10-stock sector cap and 25% sector weight cap deliberately preserve a strong macro tilt toward financials, consumer staples, and utilities while preventing single-sector blowups.
3. **Asness, Frazzini, Gormsen, and Pedersen (2020), [*Betting Against Correlation: Testing Theories of the Low-Risk Effect*](../../docs/literature/betting-against-correlation.md).** By splitting CAPM beta into market correlation (`BAC`, linked to leverage constraints and margin debt) and idiosyncratic volatility or lottery demand (`SMAX`, linked to retail sentiment), the authors show both channels coexist. A long-only ETF that sorts on trailing 252-day total volatility blends both channels without leverage — trimming distressed idiosyncratic dividend traps while keeping a 0.72 market beta during systemic sell-offs.

Taken together, the literature makes three concrete predictions for `SPHD`:

- `SPHD` should avoid the structural capital decay of unfiltered high-yield baskets (`DIV`) because S&P 500 eligibility and low-volatility filtering remove distressed micro-caps.
- `SPHD` will still suffer steep drawdowns in systemic liquidity crashes (its 0.72 equity beta) and rate shocks (its 0.46 `AGG` beta).
- Any active strategy layered on top of `SPHD` faces a steep hurdle: it must overcome both `SPHD`'s already-respectable 0.53 passive Sharpe and the turnover/tax drag of exiting a non-reporting offshore fund.

---

## 3. Empirical Profile of SPHD (`2012-10-26` to `2026-12-24`)

From `scripts/ticker_profile.py SPHD` (summarized in [SPHD.md](../../docs/tickers/SPHD.md)), four statistical features stand out:

1. **Strong short-term mean reversion at lag 1.** Raw daily return autocorrelation is **-0.086** at lag 1 — more than five times the 0.017 Bartlett standard error — flipping to +0.053 at lag 5 and +0.017 at lag 21. That looked like a textbook invitation for a weekly short-term pullback strategy.
2. **Intense volatility clustering.** Absolute return autocorrelation is **0.438** at lag 1, **0.361** at lag 5, and **0.196** at lag 21. Calm regimes stay calm, and crashes cluster violently.
3. **A two-speed VIX and yield-curve regime.** Across 3,559 returns conditioned on `VIXCLS` and `T10Y2Y`:
   - Condition 1 (43.9% of days, 1,562 bars): mean +0.074% ± 0.019%, daily std 0.765%.
   - Condition 2 (53.4% of days, 1,901 bars): mean +0.051% ± 0.021%, daily std 0.922%.
   - Condition 3 (1.0% of days, 34 bars): mean -0.986% ± 0.483%, daily std 2.819%.
   - Condition 4 (1.7% of days, 62 bars): mean -0.519% ± 0.473%, daily std 3.722%.
   Just 2.7% of trading days account for a four-to-five-fold jump in daily volatility and deeply negative daily means.
4. **Low correlation to gold, moderate correlation to bonds, high correlation to equities.** `SPHD` correlates 0.754 with `SPY` (Newey-West beta 0.72 ± 0.04), 0.140 with `AGG` (beta 0.46 ± 0.14), 0.142 with `BTC-USD` (beta 0.04 ± 0.01), and just **0.069** with `GLD` (beta 0.07 ± 0.03).

In Q4 2026 (`scripts/ticker_news.py SPHD`), `SPHD` returned +1.57% (+1.96% less `SPY`) on `2026-10-29`, -1.78% (+1.15% less `SPY`) on `2026-12-10`, and +0.78% (-0.69% less `SPY`) on `2026-12-18`, outperforming `SPY` on both late-October and mid-December FOMC stress sessions while paying monthly distributions between \$0.1823 and \$0.2014 per share.

---

## 4. Ten Strategies Tested After Registration

We registered 10 distinct `sphd-*` strategies spanning three families — four single-asset timing/regime rules, two cross-asset defensive barbells, and four intra-equity dividend-style duels — and ran every strategy sequentially through `scripts/backtest.py` against full transaction costs, tax rules, Deflated Sharpe Ratio (`DSR ≥ 0.95`), exposure-null permutations, Fama–French five-factor plus momentum (`FF5+Mom`) regressions, Romano-Wolf `StepM`, and post-publication out-of-sample splits.

Here are the exact net results across all 10 strategies, sorted by net Sharpe ratio:

| Strategy | Verdict | Window | Net Ret/yr | Net Vol | Net Sharpe | BM Sharpe | Net Max DD | BM Max DD | DSR | Time in Mkt | Null p | FF5+Mom Alpha | StepM |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `sphd-gld-defensive-gold-barbell` | **candidate** | `2005-10`..`2026-12` | +8.76% | 11.83% | **+0.630** | +0.654 | -23.38% | -29.41% | **0.998** | 88.3% | 0.492 | +5.62% ± 2.45% | Fail |
| `sphd-schd-yield-quality-duel` | **candidate** | `2012-09`..`2026-12` | +6.02% | 10.37% | **+0.437** | +0.665 | -24.63% | -37.49% | **0.951** | 81.9% | 0.993 | -0.70% ± 2.30% | Fail |
| `sphd-spy-defensive-equity-barbell` | **candidate** | `1993-12`..`2026-12` | +6.03% | 11.36% | **+0.376** | +0.478 | -31.90% | -55.40% | **0.985** | 80.5% | 0.971 | -2.21% ± 1.25% | Fail |
| `sphd-spyd-low-vol-filter-duel` | rejected | `2013-09`..`2026-12` | +4.20% | 9.76% | +0.276 | +0.500 | -19.47% | -44.07% | 0.843 | 75.0% | 0.951 | -1.06% ± 2.32% | Fail |
| `sphd-vol-managed-long-trend` | rejected | `2013-09`..`2026-12` | +4.11% | 9.51% | +0.271 | +0.512 | -20.29% | -41.48% | 0.838 | 70.5% | 0.932 | -1.02% ± 2.28% | Fail |
| `sphd-vig-yield-growth-duel` | rejected | `2007-03`..`2026-12` | +3.85% | 11.69% | +0.270 | +0.524 | -27.38% | -47.01% | 0.885 | 84.0% | 1.000 | -2.81% ± 1.71% | Fail |
| `sphd-tlt-income-duration-barbell` | rejected | `2003-06`..`2026-12` | +2.79% | 10.15% | +0.146 | +0.349 | -28.43% | -27.28% | 0.761 | 72.4% | 0.967 | +1.30% ± 2.05% | Fail |
| `sphd-rate-regime-trend` | rejected | `2013-05`..`2026-12` | +2.06% | 9.05% | +0.060 | +0.480 | -28.13% | -41.48% | 0.587 | 65.2% | 0.986 | -2.43% ± 2.17% | Fail |
| `sphd-vix-calm-regime-trend` | rejected | `2013-05`..`2026-12` | +0.27% | 8.85% | -0.139 | +0.480 | -32.02% | -41.48% | 0.303 | 65.1% | 1.000 | -3.65% ± 2.18% | Fail |
| `sphd-short-term-pullback-trend` | rejected | `2013-08`..`2026-12` | +1.21% | 2.72% | -0.278 | +0.507 | -8.68% | -41.48% | 0.155 | 3.4% | 0.914 | -1.23% ± 0.75% | Fail |

The headline outcome is unambiguous and humbling: **3 candidates, 7 rejections, 0 StepM passes, and 0 strategies out of 10 beat their passive buy-and-hold or 1/N benchmark on full-sample net Sharpe.**

---

## 5. Deep Post-Mortem Across All Three Strategy Buckets

### Bucket A: Single-Asset Timing Filters (0/4 Candidates)

Every single-asset timing rule failed badly, and examining *why* exposes three classic backtesting traps:

1. **The lag-1 autocorrelation trap (`sphd-short-term-pullback-trend`, Sharpe -0.278, DSR 0.155).** `SPHD`'s profile showed -0.086 lag-1 daily autocorrelation (>5x Bartlett SE). Yet buying weekly -2.5% pullbacks inside a 200-day uptrend spent only 3.4% of days in the market, earned just +1.21%/yr (below Treasury bills, hence negative Sharpe -0.278), and posted -1.23% ± 0.75% `FF5+Mom` alpha. Why? Daily lag-1 reversal is a 1-day microstructure/ex-dividend bounce, not a 5-day weekly swing; waiting for a weekly -2.5% drop on a low-volatility ETF mostly catches the early leg of a macro drawdown rather than a benign dip.
2. **The hindsight VIX trap (`sphd-vix-calm-regime-trend`, Sharpe -0.139, DSR 0.303, exposure-null p = 1.000).** Conditioned in-sample on `VIXCLS`, calm days averaged +0.05% to +0.07% while stress days averaged -0.52% to -0.99%. Yet trading `VIXCLS < 25` weekly with a 126-day trend gate crushed returns to +0.27%/yr, still suffered a -32.02% drawdown, and ranked at the **0th percentile** of random-timing exposure nulls (`p = 1.000`). Exiting *after* `VIXCLS` crosses 25 locks in the initial crash leg and sits in cash during the violent V-shaped rebound when `VIXCLS` stays elevated above 25 (April–June 2020 and late 2022).
3. **The rate-cap trap (`sphd-rate-regime-trend`, Sharpe +0.060, DSR 0.587).** Capping exposure at `DGS10 < 4.5%` cut returns to +2.06%/yr (versus +8.07%/yr buy-and-hold) and missed `SPHD`'s 2024–2026 rally when 10-year yields hovered near or above 4.5%.
4. **The volatility-management trade-off (`sphd-vol-managed-long-trend`, Sharpe +0.271, DSR 0.838).** Monthly 63-day inverse-volatility sizing inside a 200-day uptrend actually did its risk-control job — slicing max drawdown in half from -41.48% to **-20.29%** and cutting volatility from 16.44% to 9.51%. Yet net return fell from +8.64%/yr to +4.11%/yr because de-leveraging after volatility spikes plus realized offshore-income-gain tax on every rebalance shaved more than 4.5% a year off compounding.

### Bucket B: Cross-Asset Defensive Barbells (1/2 Candidates)

1. **The lone out-of-sample bright spot (`sphd-gld-defensive-gold-barbell`, candidate, Sharpe +0.630, DSR 0.998).** Pairing `SPHD` with `GLD` (0.069 daily correlation) under monthly 126-day dual momentum and a 12% volatility target delivered our #1 net return (+8.76%/yr), lowest barbell volatility (11.83%), reduced max drawdown (-23.38% versus -29.41% 1/N), and the only statistically meaningful `FF5+Mom` alpha in the entire 10-strategy suite (**+5.62% ± 2.45%**). Crucially, in the post-publication out-of-sample window after `2020-12-31` (1,502 sessions), `sphd-gld-defensive-gold-barbell` **beat its 1/N benchmark** (+0.955 Sharpe versus +0.861 benchmark Sharpe). Even here, full-sample net Sharpe (+0.630) trailed 1/N (+0.654), exposure-null p-value was 0.492, and StepM did not pass — because switching out of `SPHD` incurs non-reporting offshore tax and because gold's 2024–2026 surge rewarded passive 50/50 holding too.
2. **Duration drag (`sphd-tlt-income-duration-barbell`, rejected, Sharpe +0.146, DSR 0.761).** Unlike gold, pairing `SPHD` with 20+ year Treasuries (`TLT`) failed completely (+2.79%/yr, -28.43% drawdown — worse than 1/N's -27.28%), because the 2022–2023 inflation rate shock hit long bonds and bond-proxy dividend equities simultaneously.

### Bucket C: Intra-Equity Dividend Duels (2/4 Candidates)

1. **`sphd-schd-yield-quality-duel` (candidate, Sharpe +0.437, DSR 0.951) and `sphd-spy-defensive-equity-barbell` (candidate, Sharpe +0.376, DSR 0.985).** Both cleared the DSR ≥ 0.95 threshold and cut maximum drawdowns materially (-24.63% versus -37.49% for `SCHD`; -31.90% versus -55.40% for `SPY`). Yet both trailed passive 1/N on full-sample net Sharpe (+0.437 versus +0.665; +0.376 versus +0.478), carried negative `FF5+Mom` alphas (-0.70% and -2.21%), and scored above 0.97 on exposure-null p-values — confirming Novy-Marx (2014): rotating monthly between two highly correlated U.S. large-cap equity baskets mostly generates churn and tax drag without capturing an orthogonal risk premium.
2. **The clean A/B filter duel (`sphd-spyd-low-vol-filter-duel`, rejected, Sharpe +0.276, DSR 0.843).** Rotating between `SPHD` (S&P 500 top 75 yield -> 50 lowest vol) and `SPYD` (S&P 500 top 80 yield, equal-weighted, no vol filter) slashed drawdown by more than half (-19.47% versus -44.07% 1/N), yet lagged 1/N on net Sharpe (+0.276 versus +0.500). And `sphd-vig-yield-growth-duel` (rejected, Sharpe +0.270, DSR 0.885, `FF5+Mom` alpha -2.81% ± 1.71%) suffered the same rotation drag against `VIG`.

---

## 6. Methodological Caveats and Practical Takeaways

Two methodological warnings belong up front for any reader interpreting the table above:

- **Pre-2012 start dates on multi-asset pairs.** Because `GLD` (2005), `TLT` (2003), `SPY` (1993), `VIG` (2007), and `SCHD` (2012) predate `SPHD`'s October 2012 launch, the harness starts each multi-asset backtest from the earliest available ticker in the pair and flags `benchmark tickers`. The single-asset strategies and `SPHD`/`SPYD` duel (`2013`..`2026`) measure pure post-inception `SPHD` behavior.
- **UK non-reporting offshore fund tax drag.** Every active strategy in our harness pays full UK offshore income gain tax on profitable `SPHD` disposals. For a UK taxable investor, holding `SPHD` in an actively rebalanced strategy is structurally penalized compared to either holding the HMRC-reporting UCITS sibling (`IE00BWTN6Y99`) or holding inside a tax-exempt ISA/SIPP wrapper.

**Bottom line:** `SPHD` is a dramatically healthier defensive income vehicle than raw high-yield `DIV` — doubling annual total return (+9.49% versus +4.57%), preserving capital (\$25.05 to \$51.63), and cutting tail kurtosis in half. Precisely *because* `SPHD` already bakes a disciplined S&P 500 low-volatility filter into the index, layering a second VIX, rate, pullback, or equity-rotation filter on top of it is counterproductive. Across ten live tests, the only combination that added genuine orthogonal alpha (+5.62% ± 2.45% `FF5+Mom`) and beat its benchmark out-of-sample (+0.955 versus +0.861 after 2020) was pairing `SPHD` with a genuinely uncorrelated asset — gold (`GLD`) — rather than trying to out-time `SPHD` itself.
