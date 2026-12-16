# Bitcoin and Ether While Equity Fear Is Low: Full-Sample Edge, Pre-2020 Engine

Earlier work reports that spillovers between bitcoin and equity markets rose sharply after COVID-19. We evaluate [`crypto-vix-calm`](https://open-familyoffice.com/strategies/crypto-vix-calm.html), a monthly rule that holds equal weights in bitcoin and ether on Coinbase Exchange while the Cboe VIX sits below its trailing 252-day median, and three-month Treasury bills otherwise. From 2 August 2015 to 12 December 2026 (4,151 days), the rule compounds 1 to 325.28x (+66.30% a year, Lo Sharpe +1.20, naive excess Sharpe +1.18, maximum drawdown −52.86%). Over the same days, the monthly-reset 1/N benchmark reaches 311.06x (+65.65% a year, Lo Sharpe +1.09, naive +1.03, maximum drawdown −87.62%). Under protocol version 11, its after-tax Sharpe ratio beats the benchmark by 0.0049 a day despite a negative mean excess of −0.000398 a day, earning the verdict "paper trade". Because the rule holds a mean gross exposure of 53.02%, we compare it with a constant 53.02% matched-exposure control. Over the full sample, the rule beats that control by 6.34x in ending wealth (325.28x vs 51.28x, Newey–West HAC $t = +2.06$, $p = 0.039$). It also outperforms 98.25% of 2,000 random monthly gates ($p = 0.0175$) and 135 of 136 circular shifts ($p = 0.0146$). Yet five findings temper the verdict. First, the paired daily Sharpe lead (+0.152) has a 30-day block bootstrap 95% interval of [−0.302, +0.638], with 26.8% of draws at or below zero, and the rule fails the harness's shared-pool null ($p = 0.080$). Second, the entire full-sample Sharpe edge came before 2020: dropping 2017 cuts the Sharpe lead to +0.006, and dropping 2018 turns it negative (−0.023). Third, from 2020 to 2026 — the exact post-COVID era invoked by the mechanism — the rule trails its matched-exposure control (4.23x vs 5.25x, Sharpe +0.62 vs +0.79, drawdown −52.86% vs −48.19%). That shortfall occurred because the 252-day VIX median kept it in bills during 2020's post-crash rally. Fourth, after Iyer's (2022) publication date (11 January 2022), the rule beats the control in point estimate (+9.37% vs +3.00% a year, Sharpe +0.32 vs +0.11). However, post-Iyer StepM passes 0 of 10 seeds and the Deflated Sharpe Ratio fails even at $N = 1$ trial (0.759). Fifth, establishing the paired Sharpe lead at 80% power requires 149.4 years before tax and 393.0 years after UK tax. Paper trading can check Coinbase execution and spreads, not prove the VIX gate's edge.

**Status:** Published 2026-12-15. Changes since are in the addenda at the end.

## Introduction

Institutional desks and leveraged funds that trade equities also hold large shares of bitcoin and ether. When stock-market volatility spikes, those holders cut gross risk across their books, and forced liquidations on crypto venues amplify the drop. Iyer (2022) documents that spillovers between bitcoin and US equities jumped after the onset of COVID-19. The strategy [`crypto-vix-calm`](https://open-familyoffice.com/strategies/crypto-vix-calm.html) turns that observation into a monthly binary gate: hold equal weights in `BTC-USD` and `ETH-USD` when the Cboe VIX close is below its trailing 252-day median, and hold three-month Treasury bills otherwise.

Under protocol version 11, the repository's evaluation harness awards `crypto-vix-calm` the verdict "paper trade". Before protocol version 11, the excess check required a positive mean excess return over the benchmark after costs and UK tax, which the rule failed (−0.000398 a day), leaving it as a "candidate". Protocol version 11 changed the excess check to compare after-tax excess Sharpe ratios over bills, where the rule beats its benchmark by 0.0049 a day. By the project's rule, every strategy with a "paper trade" verdict receives a full research paper stating the claim, the test, the controls, the failure modes, and what paper trading must show before any capital goes live.

A binary gate that sits in bills nearly half the time (53.02% mean gross exposure) can produce a shallower drawdown or higher raw Sharpe ratio simply through lower exposure or weight resets, rather than through genuine timing skill. Following the template of [the paper on `crypto-dollar-rising-half`](../crypto-dollar-rising-half/README.md), this paper tests whether the VIX gate adds value at the same exposure, and whether that value actually appears in the post-2020 regime that the mechanism predicts.

Our contributions are fivefold:

- A full decomposition of the committed Coinbase Exchange backtest (`backtests/crypto-vix-calm.json`, 4,151 daily bars from 2015-08-02 to 2026-12-12) against matched-exposure (53.02%), matched-volatility (72.43%), and inverted-gate controls across five windows.
- Monthly regime tests across all 137 calendar months (72 in-market, 65 out-of-market) with 2,000-draw permutation tests and 136 circular-shift placebos that preserve the VIX gate's run structure.
- A calendar-year, leave-one-year-out, crisis-window, and trade-by-trade audit across all 21 trades and 21 out-of-market spells, pinpointing where the edge came from and where the 252-day median lagged.
- StepM stability checks across 10 seeds and 6 block/lag pairs, plus Deflated Sharpe Ratio sensitivity from $N = 1$ to $N = 50$ using the empirical cross-sectional Sharpe dispersion of all 20 crypto-macro gate strategies in the repository.
- Paper-trading horizon calculations showing what forward observation can and cannot establish before live deployment.

This paper bears on Research Question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which tracks what strategies with the verdict "paper trade" have actually established.

## Related work

The rule's economic motivation rests on Iyer (2022), an IMF Global Financial Stability Note published on 11 January 2022. Iyer estimates spillovers between bitcoin and equity markets (the S&P 500 and emerging-market indices) using daily returns and volatility, finding that cross-market spillovers rose by roughly 8 to 10 percentage points after the start of COVID-19. Iyer tests no trading rule and does not use the VIX. Turning that spillover finding into a monthly binary VIX-median gate is this strategy's own construction.

Liu and Tsyvinski (2021) provide the counter-hypothesis. Examining cryptocurrency returns prior to 2018, they find minimal exposure to traditional equity-market factors. In later work, Liu et al. (2022, [review](../../docs/literature/crypto-risk-factors.md)) show that three crypto-native factors — crypto market, size, and momentum — price the cross-section of weekly cryptocurrency returns. If crypto remains largely decoupled from equity volatility, a VIX gate sacrifices secular drift without improving risk-adjusted return. Gârleanu and Pedersen (2011, [review](../../docs/literature/margin-based-asset-pricing.md)) supply the funding-constraint channel: when margin requirements tighten during equity stress, leveraged investors demand higher expected returns and liquidate volatile holdings.

Venue quality, survivorship, and benchmark construction all shape crypto backtests. Cong et al. (2023, [review](../../docs/literature/crypto-wash-trading.md)) find no evidence of wash trading on regulated US venues such as Coinbase in 2019, which is why this repository migrated crypto pricing from Yahoo Finance composites to Coinbase Exchange in December 2026. Ammann et al. (2022, [review](../../docs/literature/crypto-survivorship-bias.md)) document that roughly one-third of coins trading between 2014 and 2021 left the market. Selecting bitcoin and ether in 2026 introduces survivor selection bias, though both were already the largest crypto assets by capitalization during most of the sample. DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) motivate the equal-weighted 1/N benchmark used throughout the harness.

Our statistical evaluation relies on the Deflated Sharpe Ratio (DSR) of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) and the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)). Sharpe inference uses Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) for autocorrelation-adjusted standard errors, Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) for Sharpe-difference tests, Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)) for circular-block bootstraps, and Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)) for HAC standard errors. Multiple-testing haircuts and false-discovery control follow Harvey and Liu (2015, [review](../../docs/literature/backtesting-haircut-sharpe.md)) and Benjamini and Hochberg (1995, [review](../../docs/literature/false-discovery-rate.md)). Trading-cost thresholds follow Carver (2015, [review](../../docs/literature/systematic-trading-carver.md)), and forward-testing lengths follow [How long must a paper trade run?](../paper-trading-length/README.md).

## Method

**Data and market.** The committed backtest (`backtests/crypto-vix-calm.json`, run on 2026-12-13) uses daily closes for `BTC-USD` and `ETH-USD` from Coinbase Exchange, spanning 2 August 2015 to 12 December 2026 (4,151 daily bars across 137 calendar months). Because `ETH-USD` lists on Coinbase in May 2016, both the strategy and its benchmark hold `BTC-USD` alone until ether lists, then hold equal weights reset monthly. The signal reads FRED's daily Cboe VIX closing series (`VIXCLS`) as known at each bar, respecting FRED's one-business-day publication lag. Idle cash earns FRED's three-month Treasury bill rate (`DTB3`).

**Rule and benchmark.** On the first bar of each calendar month, the strategy compares the latest public `VIXCLS` value against its trailing median over the prior 252 daily observations (roughly one year of US equity trading days). If `VIXCLS` is strictly below that median, the portfolio holds equal weights in the listed coins long-only until the next monthly check. Otherwise, the entire portfolio sits in three-month Treasury bills. The harness's benchmark is the monthly-reset 1/N portfolio of the same coins (`+31,005.9%` total return vs `+17,688.3%` for buy-and-hold without resets).

**Costs, tax, and venue migration.** Each fill pays Coinbase Advanced fees plus half of a monthly proportional spread estimated from daily highs and lows, subject to a 10% bar-volume fill cap. An important correction from the earlier strategy note: on Yahoo Finance's noisy composite bars (2014–2026), estimated costs consumed 83% of pre-cost Sharpe. After the December 2026 migration to Coinbase Exchange, costs take only **9%** of pre-cost Sharpe — comfortably inside Carver's cost limit. All return series reported in our tables are net of Coinbase trading costs and before tax. The harness applies the UK individual tax regime (without selling open positions at the end) solely in its `excess after costs and tax` check.

**Sample splits.** We evaluate five windows: the full sample (4,151 days), the harness's source split at Iyer's publication date of 11 January 2022, and a mechanism split at 1 January 2020. The source split gives 2,355 days through 2022-01-11 (`pre_iyer`) and 1,796 days after (`post_iyer`). The 2020 split gives 1,613 days before (`pre_2020`) and 2,538 days from 2020 onward (`post_2020`), matching Iyer's post-COVID spillover claim.

**Controls and tests.** All computations live in `scripts/crypto_vix_calm_study.py` and `scripts/crypto_vix_calm_helpers.py`, writing 925 structured rows to `papers/crypto-vix-calm/results.jsonl`. We construct three controls from the committed daily benchmark and bill series:

- *Matched-exposure control*: holds a constant fraction $w$ of the monthly-reset 1/N benchmark and $1 - w$ in bills each day, where $w = 53.02\%$ on the full sample (and each sub-period's own time-in-market share in sub-window tables).
- *Matched-volatility control*: holds $w = 72.43\%$ in the benchmark and $27.57\%$ in bills so its full-sample daily excess volatility exactly matches the strategy's 53.04%.
- *Inverted gate*: holds bills on the 2,215 in-market days and the benchmark on the 1,936 out-of-market days.

We annualize crypto Sharpe ratios by $\sqrt{365}$ (naive excess Sharpe $S_{\text{naive}}$) and also report Lo's (2002) autocorrelation-adjusted Sharpe $S_{\text{Lo}}$. Note that the backtest JSON's `out of sample` summary quotes raw-return Sharpe ratios without subtracting bills (+0.43 vs +0.19 post-Iyer), whereas our tables and DSR/StepM tests use excess returns over bills (+0.32 vs +0.11 post-Iyer). Paired Sharpe differences use a 5,000-draw circular-block bootstrap (30-day blocks, seed 0), and daily return differences use Newey–West HAC t-statistics (10 lags). Monthly regime and placebo tests aggregate the 4,151 days into 137 calendar months (72 with at least 50% of days in-market, 65 out-of-market), using 2,000 random monthly gates (seed 1) and all 136 circular shifts.

## Does the VIX gate add value at the same exposure?

Over the full 2015–2026 record, the VIX gate beats its constant-exposure control in ending wealth, compound return, and drawdown, though its Sharpe-ratio lead sits inside bootstrap noise. Table 1 summarizes the full-sample runs and Figure 1 plots weekly wealth and drawdowns across three macro eras.

**Table 1.** Full-sample performance (2015-08-02 to 2026-12-12, 4,151 days), net of Coinbase costs, before tax. Excess Sharpe ratios subtract three-month Treasury bills and annualize by $\sqrt{365}$.

| Run | Exposure | Growth of 1 | CAGR | Volatility | $S_{\text{naive}}$ | $S_{\text{Lo}}$ | Sortino | Max DD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VIX gate (`crypto-vix-calm`) | 53.0% | 325.28x | +66.30% | 53.04% | +1.18 | +1.20 | +1.85 | −52.86% |
| Benchmark (1/N monthly reset) | 100.0% | 311.06x | +65.65% | 73.24% | +1.03 | +1.09 | +1.51 | −87.62% |
| Matched-exposure control | 53.0% | 51.28x | +41.37% | 38.83% | +1.03 | +1.09 | +1.51 | −63.44% |
| Matched-volatility control | 72.4% | 127.84x | +53.19% | 53.04% | +1.03 | +1.09 | +1.51 | −76.14% |
| Inverted gate (high VIX only) | 46.6% | 0.73x | −2.69% | 50.51% | +0.16 | +0.18 | +0.22 | −87.10% |

At the same 53.0% mean exposure, the VIX gate compounds 1 to 325.28x versus 51.28x for the constant-exposure control — a 6.34x wealth advantage (+24.93 percentage points a year) with a 10.58-point shallower maximum drawdown (−52.86% vs −63.44%). Against the 72.4% volatility-matched control, the gate delivers 2.54x the ending wealth (325.28x vs 127.84x) and cuts maximum drawdown by 23.29 percentage points (−52.86% vs −76.14%). Holding crypto only when VIX is at or above its 252-day median (the inverted gate) loses money over 11.4 years (0.73x, −2.69% a year, $S_{\text{naive}} = +0.16$).

![Figure 1. Weekly growth of 1 on a log10 scale and drawdown from peak for the VIX gate, the 53.0% matched-exposure control, and the monthly-reset 1/N benchmark, 2015–2026.](media/wealth.svg)

**Figure 1.** Cumulative wealth (top, log10 scale) and drawdown from peak (bottom, %), net of Coinbase costs before tax, 2015-08-02 to 2026-12-12. Vertical lines mark 1 January 2020 (COVID onset) and 11 January 2022 (Iyer 2022 publication). The animation steps through 2015–2019, 2020–2021, and 2022–2026.

Yet formal inference on the Sharpe difference is much less decisive than the wealth ratio suggests. Because scaling a portfolio with bills leaves its excess Sharpe ratio unchanged, the strategy's naive Sharpe lead over the benchmark, the matched-exposure control, and the matched-volatility control is identical: $\Delta S = +0.152$. On a 5,000-draw paired circular-block bootstrap (30-day blocks, seed 0), the 95% interval spans [−0.302, +0.638], and 26.8% of replicates fall at or below zero (Table 2). The Newey–West HAC t-statistic on daily return differences is +2.06 ($p = 0.039$) against the 53.0% control, +0.70 ($p = 0.485$) against the 72.4% volatility control, and −0.87 ($p = 0.384$) against the full benchmark. Only against the inverted gate is the Sharpe lead clearly separated from zero ($\Delta S = +1.020$, 95% CI [+0.130, +1.909], $p = 0.013$). Consistent with this noise, the harness's own exposure-null test returns $p = 0.080$, missing the 0.05 threshold required to enter the shared strategy pool.

**Table 2.** Paired comparisons of `crypto-vix-calm` against controls across five time windows. $\Delta S$ is naive annualized excess Sharpe difference. The 95% CI and $p \le 0$ come from 5,000 circular-block bootstrap draws (30-day blocks, seed 0), and HAC $t$ uses 10 lags on daily return differences.

| Window | Against | $\Delta S$ | 95% CI | Boot $p \le 0$ | Wealth ratio | HAC $t$ ($p$) |
| --- | --- | --- | --- | --- | --- | --- |
| Full sample, 2015–2026 | Matched-exposure (53.0%) | +0.152 | [−0.302, +0.638] | 26.8% | 6.34x | +2.06 (0.039) |
| Full sample, 2015–2026 | Matched-volatility (72.4%) | +0.152 | [−0.302, +0.638] | 26.8% | 2.54x | +0.70 (0.485) |
| Full sample, 2015–2026 | Benchmark (100%) | +0.152 | [−0.302, +0.638] | 26.8% | 1.05x | −0.87 (0.384) |
| Full sample, 2015–2026 | Inverted gate | +1.020 | [+0.130, +1.909] | 1.3% | 443.32x | +2.48 (0.013) |
| 2015–2019 (pre-2020) | Matched-exposure (59.3%) | +0.491 | [−0.167, +1.160] | 7.1% | 6.92x | +2.70 (0.007) |
| 2020–2026 (post-2020) | Matched-exposure (49.6%) | −0.170 | [−0.798, +0.474] | 70.1% | 0.81x | +0.11 (0.916) |
| Pre-Iyer, to 2022-01-11 | Matched-exposure (54.2%) | +0.084 | [−0.505, +0.667] | 39.6% | 4.39x | +1.94 (0.052) |
| Post-Iyer, after 2022-01-11 | Matched-exposure (52.3%) | +0.203 | [−0.555, +0.998] | 30.0% | 1.34x | +0.64 (0.525) |

## Monthly regimes, placebos, and the pre-2020 reversal

At the monthly decision frequency, the full-sample separation looks strong — until we split the record at 2020. Across all 137 calendar months, the benchmark earned a mean excess return of +11.35% a month (median +6.63%) in the 72 calm-VIX months versus +1.77% (median +3.31%) in the 65 fearful-VIX months. That +9.59-point gap gives Welch $t = +2.25$, permutation $p = 0.0135$, and circular-shift $p = 0.0146$. In the monthly placebo test (Figure 2, left), 2,000 random 72-of-137-month gates yield a median monthly Sharpe of 0.67 (95th percentile 0.93). Only 1.75% reach the rule's observed monthly Sharpe of 1.00, and only 1.10% match its monthly wealth ratio over the constant-exposure control (8.65x). Preserving the gate's persistence via 136 circular shifts yields only 1 shift at or above 1.00 ($p = 0.0146$).

![Figure 2. Left: distribution of 2,000 random monthly gates and 136 circular shifts. Right: annualized excess Sharpe of the VIX gate versus its matched-exposure control across five time windows.](media/placebo_and_regimes.svg)

**Figure 2.** Left: histogram of monthly excess Sharpe ratios across 2,000 random gates with 72 in-market months (seed 1), with 136 circular shifts as orange ticks below the axis and the observed rule (1.00) as a blue line. Right: annualized naive excess Sharpe ratios for the VIX gate and its matched-exposure control in each sub-period.

However, splitting at 2020 exposes a striking contradiction with the strategy's own thesis (Figure 2, right, and Table 3). Iyer (2022) argues that crypto-equity spillovers emerged *after* COVID-19. Yet:

- **2015–2019 (pre-2020, 1,613 days, 53 months):** The VIX gate earned +167.15% a year ($S_{\text{naive}} = +1.84$, max DD −47.86%) against the 59.3% control's +72.46% ($S_{\text{naive}} = +1.35$, max DD −68.04%). That 6.92x wealth lead gives HAC $t = +2.70$ ($p = 0.007$). Monthly benchmark excess averaged +20.02% in calm months versus −2.97% in fearful months (gap +22.99 points, Welch $t = +2.95$, permutation $p = 0.004$).
- **2020–2026 (post-2020, 2,538 days, 84 months):** The VIX gate *underperformed* its 49.6% matched-exposure control on every metric: 4.23x vs 5.25x ending wealth (+23.05% vs +26.93% a year) and deeper drawdown (−52.86% vs −48.19%). Its Sharpe trailed at +0.62 vs +0.79 ($\Delta S = -0.170$, 70.1% of bootstrap draws $\le 0$). The monthly regime gap evaporated to +0.61 points (+4.80% in vs +4.19% out, Welch $t = +0.14$, permutation $p = 0.465$).
- **Post-Iyer, after 2022-01-11 (1,796 days, 59 months):** Once 2020–2021 is excluded, the rule leads in point estimate at 1.55x (+9.37% a year, $S_{\text{naive}} = +0.32$). The 52.3% control reaches 1.16x (+3.00% a year, $S_{\text{naive}} = +0.11$), and the benchmark falls to 0.74x (−5.81% a year). Even here, the post-Iyer drawdown is deeper than the control's (−52.29% vs −41.86%), the monthly gap (+3.86 points, Welch $t = +0.84$, permutation $p = 0.193$) sits inside noise, and 30.0% of bootstrap draws give $\Delta S \le 0$.

**Table 3.** Sub-period performance and monthly regime separation (VIX gate vs matched-exposure control).

| Window | Days | Rule CAGR | Control CAGR | Rule $S_{\text{naive}}$ | Control $S_{\text{naive}}$ | Rule DD | Control DD | Monthly gap (Welch $t$, perm $p$) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015–2019 (pre-2020) | 1,613 | +167.15% | +72.46% | +1.84 | +1.35 | −47.86% | −68.04% | +22.99 pp ($t = +2.95$, $p = 0.004$) |
| 2020–2026 (post-2020) | 2,538 | +23.05% | +26.93% | +0.62 | +0.79 | −52.86% | −48.19% | +0.61 pp ($t = +0.14$, $p = 0.465$) |
| Pre-Iyer, to 2022-01-11 | 2,355 | +128.93% | +82.00% | +1.62 | +1.54 | −52.86% | −64.33% | +13.42 pp ($t = +2.09$, $p = 0.013$) |
| Post-Iyer, after 2022-01-11 | 1,796 | +9.37% | +3.00% | +0.32 | +0.11 | −52.29% | −41.86% | +3.86 pp ($t = +0.84$, $p = 0.193$) |

## Calendar years, crisis windows, and leave-one-year-out sensitivity

Calendar-year returns (Table 4) and crisis episodes explain exactly why the pre-2020 and post-2020 records diverge.

**Table 4.** Calendar-year returns, time in market, and leave-one-year-out (LOYO) Sharpe difference against the matched-exposure control.

| Year | Days | Time in | Rule | Benchmark | Control (53%) | Bills | LOYO $\Delta S$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | 152 | 59.9% | +2.1% | +51.2% | +27.0% | +0.0% | +0.213 |
| 2016 | 366 | 66.9% | +47.4% | +31.6% | +20.9% | +0.3% | +0.144 |
| 2017 | 365 | 100.0% | +4,469.9% | +4,468.2% | +764.4% | +0.9% | +0.006 |
| 2018 | 365 | 18.1% | −10.5% | −75.8% | −47.0% | +2.0% | −0.023 |
| 2019 | 365 | 51.8% | +24.9% | +40.9% | +29.5% | +2.1% | +0.175 |
| 2020 | 366 | 17.8% | +87.9% | +396.7% | +159.3% | +0.4% | +0.254 |
| 2021 | 365 | 67.1% | +67.5% | +200.8% | +98.8% | +0.0% | +0.266 |
| 2022 | 365 | 25.2% | −36.1% | −65.4% | −38.4% | +2.0% | +0.093 |
| 2023 | 365 | 91.8% | +95.5% | +121.7% | +59.9% | +5.3% | +0.158 |
| 2024 | 366 | 50.0% | +18.7% | +80.2% | +45.4% | +5.2% | +0.216 |
| 2025 | 365 | 42.7% | +33.8% | −6.0% | +2.6% | +4.2% | +0.103 |
| 2026 | 346 | 52.9% | −32.3% | −48.1% | −25.6% | +3.7% | +0.156 |

Two years drive nearly the entire full-sample edge. In 2017, equity volatility remained muted all year, so the gate stayed open on 365 of 365 days and captured the full +4,469.9% crypto boom (Trade 4: 2016-12-02 to 2018-02-01, 427 days, +5,095.5%). Immediately after February 2018's "Volmageddon" VIX spike, the gate slammed shut for 89.5% of the February–December 2018 bear market. Spell 4 lasted 242 days (benchmark −57.6%) and Spell 5 lasted 117 days (benchmark −37.7%), limiting the 2018 loss to −10.5% versus the benchmark's −75.8% and the control's −47.0%. Leave-one-year-out checks (Figure 3, left) show how concentrated this edge is: dropping 2017 collapses the full-sample Sharpe lead over the matched-exposure control from +0.152 to +0.006 (wealth ratio 1.28x), and dropping 2018 flips it negative to −0.023.

By contrast, 2020–2021 reveals a structural flaw in a trailing 252-day VIX median. The gate sat 100% in bills during the 72-day COVID crash (2020-02-19 to 2020-04-30: +0.1% vs benchmark −21.7%). Yet March 2020 left the VIX above its pre-crash trailing median for months. As a result, the rule stayed in bills through 1 December 2020 (Spell 8: 301 days, benchmark +159.4%) and exited again in February–March 2021 (Spell 9: 59 days, benchmark +58.5%). Across the May 2020 to November 2021 rally (559 days), the rule was in the market only 45.4% of the time and earned +151.5% against +1,312.5% for the benchmark and +362.9% for the control. In 2022, the gate helped by staying out 74.8% of the year (Spell 12: −40.1%, Spell 13: −17.5%), losing −36.1% against the benchmark's −65.4% and edging the control's −38.4%. In the 2025–2026 drawdown (2025-10-01 to 2026-12-12), it was in-market 56.4% of days and lost −34.9% versus −61.6% for the benchmark and −35.7% for the control, helped by sitting out the final 40-day drop of 2026 (−36.5%). Across all 21 trades, only 10 beat bills, and across all 21 out-of-market spells, the benchmark trailed bills in 11.

![Figure 3. Left: leave-one-year-out Sharpe difference against the matched-exposure control. Right: Deflated Sharpe Ratio across N = 1 to 50 effective trials for the full sample and post-Iyer.](media/loyo_and_dsr.svg)

**Figure 3.** Left: full-sample naive Sharpe difference (VIX gate minus matched-exposure control) when each calendar year is omitted in turn. Orange bars highlight 2017 (+0.01) and 2018 (−0.02). Right: Deflated Sharpe Ratio as a function of effective trials $N$, using the cross-sectional Sharpe standard deviation (0.356) of all 20 crypto-macro gate strategies in the repository.

## Multiple testing, StepM stability, and factor exposures

The strategy declares a single-trial family ($N = 1$), so the harness reports DSR = 1.000 on the full sample. In practice, however, the repository has tested **20** macro-gated crypto strategies on the same Coinbase BTC/ETH pair. That cohort includes `crypto-vix-calm`, four credit/Baa gates, four dollar gates, two Nasdaq-trend gates, two real-yield gates, two M2 liquidity gates, lending standards, junk rally, quality-flight exit, small-caps lead, and Fed holdings growth. Five of those 20 reach "paper trade", 10 are "candidate", and 5 are "rejected". Among all 20 peers, `crypto-vix-calm` posts the shallowest maximum drawdown (−52.9%) and the fourth-highest Sharpe ratio (+1.20), behind three dollar-gate rules (+1.54, +1.45, +1.30).

Using the empirical cross-sectional Sharpe standard deviation across all 20 crypto-macro peers (0.356 a year), Figure 3 (right) and Table 5 show how the DSR behaves as $N$ grows from 1 to 50. On the full sample, DSR remains above the 0.95 bar through $N = 20$ (0.957) and drops below 0.95 at $N = 50$ (0.896). That high full-sample DSR reflects crypto's secular drift (+1.03 Sharpe even for un-gated 1/N), not the gate's incremental Sharpe (+0.152). After Iyer's publication date (2022–2026), DSR falls to **0.759** even at $N = 1$, and collapses to 0.213 at $N = 20$.

**Table 5.** Deflated Sharpe Ratio sensitivity (peer annualized Sharpe std = 0.356) and StepM stability checks.

| Metric / Test | Full sample, 2015–2026 | Post-Iyer, 2022–2026 |
| --- | --- | --- |
| DSR at $N = 1$ / $N = 5$ / $N = 20$ / $N = 50$ | 1.000 / 0.995 / 0.957 / 0.896 | 0.759 / 0.406 / 0.213 / 0.137 |
| StepM seeds passed (10% / 5% FWER) | 10/10 / 10/10 | 0/10 / 0/10 |
| StepM block/lag pairs passed (10% / 5% FWER) | 6/6 / 6/6 | 0/6 / 0/6 |
| StepM leave-one-year-out (10% FWER) | 12/12 | — |

StepM mirrors that split. On the full sample, StepM rejects zero alpha across 10 of 10 random seeds and all 6 block/lag pairs (`(5,3)` through `(90,30)`) at both 10% and 5% family-wise error, as well as all 12 leave-one-year-out subsets. On the post-Iyer sample alone, StepM passes **0 of 10** seeds and **0 of 6** block/lag pairs at both 10% and 5% FWER.

Equity factor regressions recorded by the harness (`backtests/crypto-vix-calm.json`, 2,829 overlapping equity trading days) show a modest positive equity-market loading. Carhart `Mkt-RF` beta is 0.19 (SE 0.05) with annualized alpha of 61.8% (SE 16.9%, $R^2 = 0.012$). Fama–French five-factor plus momentum gives `Mkt-RF` beta 0.14 (SE 0.05), negative profitability loading (`RMW` −0.46, SE 0.12), and annualized alpha 62.9% (SE 16.9%, $R^2 = 0.017$). Overall market beta is 0.27 (down-market beta 0.35, up-market beta 0.17), showing that even while gated, crypto retains asymmetric downside correlation with equities.

## What could make it fail

Five concrete failure modes could break this rule in live trading:

1. **Regime-lag whip-saw after volatility shocks.** A 252-day trailing median adjusts slowly after a sudden VIX spike. As 2020 demonstrated, a VIX that normalizes from 80 to 25 still sits above its pre-crash median of 15, keeping the portfolio in bills through the sharpest recovery months.
2. **Concentration in two historical years.** If the 2017–2018 VIX alignment with crypto's four-year halving cycle was coincidental rather than causal — as Liu and Tsyvinski's (2021) pre-2018 decoupling result suggests — the full-sample Sharpe edge disappears.
3. **Heavy tails and non-normal error bounds.** The harness estimates a lower tail exponent of 1.92 $\pm$ 0.13 (more than two standard errors below 4), and daily excess kurtosis is 15.09. Normal and kurtosis-based Sharpe standard errors understate tail risk.
4. **Tax drag and turnover.** The rule switches 21 times (42 round-trip legs, daily turnover 1.13%), turning long-term gains into realized taxable events. Under UK capital gains tax, mean excess over the benchmark is negative (−0.000398 a day), and the after-tax paired Sharpe lead shrinks to 0.094 a year.
5. **Capacity, crowding, and venue rules.** While Coinbase Exchange spot liquidity for BTC and ETH easily accommodates family-office allocations today, a monthly first-bar switch concentrates all flow into one day. Regulatory changes to US crypto custody, stablecoin rails, or Coinbase fee tiers would change live net returns.

**Refutation criteria.** Three outcomes refute the rule in live or forward testing. First, realized Coinbase execution costs exceed one-third of pre-cost Sharpe. Second, the strategy trails its matched-exposure constant-weight control over a full equity-volatility cycle (both a VIX spike and the subsequent recovery). Third, its post-Iyer out-of-sample excess Sharpe drops below the benchmark's.

## What paper trading must show, and for how long

Following [How long must a paper trade run?](../paper-trading-length/README.md), we compute the forward duration needed for an 80%-power one-sided test at the 5% significance level ($z_{0.95} + z_{0.80} = 2.486$):

- **Beating bills:** Establishing $S > 0$ at the full-sample Sharpe (+1.18) takes **4.4 years**. At the post-Iyer Sharpe (+0.32), it takes **61.2 years**.
- **Beating the matched-exposure control (pre-tax):** Strategy and benchmark daily excess returns correlate at $\rho = 0.722$ full-sample ($\rho = 0.638$ post-Iyer). Establishing the paired Sharpe lead requires $T = 2(1 - \rho)(2.486 / \Delta S)^2$: **149.4 years** at the full-sample $\Delta S = +0.152$, or **108.2 years** at the post-Iyer $\Delta S = +0.203$.
- **Beating the benchmark after UK tax:** At the harness's protocol-v11 after-tax lead ($\Delta S = 0.004898 \times \sqrt{365} = +0.0936$), an 80%-power test requires **393.0 years**.

Paper trading therefore cannot prove whether the VIX gate adds alpha over a constant-exposure control in a human lifetime. Instead, a 6-to-12-month paper trade serves three practical goals. First, it checks that automated monthly orders on Coinbase Exchange reproduce the FRED `VIXCLS` publication-lag signal without look-ahead errors. Second, it measures realized quoted spreads and slippage against the harness's 9% cost share, replacing the `wanted` historical orderbook dataset with live fills. Third, it observes whether any live VIX-spike transition avoids the multi-month re-entry lag seen in 2020. Until live execution is checked and the post-2020 lag is addressed, the rule does not merit live capital ahead of simpler constant-exposure or dollar-gated crypto allocations.

## Discussion

The empirical record of `crypto-vix-calm` splits cleanly into two incompatible halves. Across the full 2015–2026 sample, the VIX gate earns its "paper trade" label under protocol version 11. It compounds 6.34x more wealth than a constant 53.0% exposure control, cuts maximum drawdown from −87.6% to −52.9%, and beats 98.25% of random monthly gates. Yet that headline performance rests almost entirely on two pre-COVID years (2017 and 2018), the exact period when Liu and Tsyvinski (2021) found crypto decoupled from equities. In the post-2020 era where Iyer (2022) documents rising crypto-equity spillovers, the trailing 252-day VIX median lags after volatility shocks and underperforms a constant-exposure control. After Iyer's publication date in January 2022, the point estimate recovers (+0.32 vs +0.11 Sharpe), but the sample is too short for StepM or DSR to separate it from noise.

## Limitations

This study analyzes the committed daily return series in `backtests/crypto-vix-calm.json` rather than re-simulating alternative VIX windows or thresholds. That choice prevents adding undocumented parameter trials to the family, but it leaves open whether a faster volatility measure (such as a 63-day median or VIX term-structure slope) would fix the 2020 re-entry lag. Our matched-exposure control blends daily benchmark and bill returns without charging monthly rebalancing costs on the control, which slightly favors the control by a few basis points a year. Finally, the harness reports UK tax only in its summary check rather than per trade.

## Conclusion

The VIX gate on bitcoin and ether adds value at matched exposure over 2015–2026, primarily by riding 2017 in full and sitting out 2018. However, its paired Sharpe lead (+0.152) is statistically noisy, disappears without 2017 or 2018, turns negative across 2020–2026, and fails both StepM and the DSR after Iyer (2022). Because establishing the paired edge requires more than a century of forward data, a short paper trade should focus strictly on Coinbase execution and realized spreads rather than expecting statistical proof of the gate.

## References

- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. Working paper, University of St. Gallen. [Literature review](../../docs/literature/crypto-survivorship-bias.md).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [Literature review](../../docs/literature/deflated-sharpe-ratio.md).
- Benjamini, Y., & Hochberg, Y. (1995). *Controlling the false discovery rate: a practical and powerful approach to multiple testing*. Journal of the Royal Statistical Society: Series B, 57(1), 289–300. [Literature review](../../docs/literature/false-discovery-rate.md).
- Carver, R. (2015). *Systematic Trading: A Unique New Method for Designing Trading and Investing Systems*. Harriman House. [Literature review](../../docs/literature/systematic-trading-carver.md).
- Cong, L. W., Li, X., Tang, K., & Yang, Y. (2023). *Crypto wash trading*. Management Science, 69(11), 6427–6454. [Literature review](../../docs/literature/crypto-wash-trading.md).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: how inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [Literature review](../../docs/literature/optimal-versus-naive-diversification.md).
- Gârleanu, N., & Pedersen, L. H. (2011). *Margin-based asset pricing and deviations from the law of one price*. Review of Financial Studies, 24(6), 1980–2022. [Literature review](../../docs/literature/margin-based-asset-pricing.md).
- Harvey, C. R., & Liu, Y. (2015). *Backtesting*. Journal of Portfolio Management, 42(1), 13–28. [Literature review](../../docs/literature/backtesting-haircut-sharpe.md).
- Iyer, T. (2022). *Cryptic connections: spillovers between crypto and equity markets*. [IMF Global Financial Stability Note 2022/001](https://www.imf.org/en/Publications/global-financial-stability-notes/Issues/2022/01/10/Cryptic-Connections-511776), 11 January 2022.
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [Literature review](../../docs/literature/sharpe-ratio-difference-test.md).
- Liu, Y., & Tsyvinski, A. (2021). *Risks and returns of cryptocurrency*. Review of Financial Studies, 34(6), 2689–2727. [DOI 10.1093/rfs/hhaa113](https://doi.org/10.1093/rfs/hhaa113).
- Liu, Y., Tsyvinski, A., & Wu, X. (2022). *Common risk factors in cryptocurrency*. Journal of Finance, 77(2), 1133–1177. [Literature review](../../docs/literature/crypto-risk-factors.md).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [Literature review](../../docs/literature/statistics-of-sharpe-ratios.md).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [Literature review](../../docs/literature/newey-west-hac.md).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In Exploring the Limits of Bootstrap (pp. 263–270). [Literature review](../../docs/literature/circular-block-bootstrap.md).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [Literature review](../../docs/literature/stepwise-multiple-testing.md).

## Appendices

### Reproduction

Run `PYTHONPATH=. uv run python scripts/crypto_vix_calm_study.py` to rebuild `papers/crypto-vix-calm/results.jsonl` (925 rows) directly from `backtests/crypto-vix-calm.json` and the 19 peer crypto-macro backtests in `backtests/`. Run `uv run python scripts/paper_figures.py` to regenerate the three figures in `papers/crypto-vix-calm/media/`.

## Addenda

*None yet.*

### 2026-12-16

**The verdict is now candidate, for its drawdown (#3118).** From protocol version 13 (#3118), a paper trade's maximum drawdown must be at most 50%, or at most 50% once vol-targeted to its benchmark's volatility. On the rerun of 16 December 2026, the rule's maximum drawdown is 52.9%. The rule is already less volatile than its benchmark, so vol-targeting does not scale it down, and the exemption does not apply. So its verdict is now *candidate*. Its other checks still pass.
