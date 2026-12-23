# Does Intraday Opening Range Breakout Survive Out-of-Sample Testing on U.S. Equity Index Futures?

Opening Range Breakout (ORB) enters an intraday position when price breaks above the high or below the low of a fixed post-open window, exiting flat at the regular session close. We evaluate intraday ORB across 27 years of 5-minute regular-session bars for `SPY` and `QQQ` (6,761 trading days, 2000 to 2026). We also cross-check it directly on CME E-mini `ES=F` and `NQ=F` hourly futures bars (591 trading days, 2024 to 2026, intraday return correlations of 0.9969 and 0.9975). First, we uncover a severe bar-level whipsaw-censoring artifact. Skipping dual-breach bars inflates 5-minute symmetric ORB Sharpe from 0.627 (causal nearest-boundary fill) to 0.838, and inflates hourly `ES=F`/`NQ=F` symmetric ORB from 0.806 to 1.528. Worst-case fills drop to −0.287 and −0.211, while bar-close confirmation drops to −0.087 and 0.062. Applying Zarattini et al.'s (2024) directional-candle filter eliminates dual-breach ambiguity across all windows (zero ambiguous days). At institutional CME E-mini costs (1.25 bps round trip), it earns a full-sample 50/50 `SPY` and `QQQ` net excess Sharpe ratio of 0.635 ($t = 3.34$, CAGR 8.70%, maximum drawdown −28.3%, 24-hour time in market 23.7%). However, out-of-sample performance decays sharply from 1.018 in the 2000s to 0.495 in the 2010s and 0.124 in the 2020s (0.339 in 2024 to 2026). Across our 48-variant causal grid, the best single rule (`QQQ` 60-minute directional-candle midpoint stop, Sharpe 0.610) fails the Deflated Sharpe Ratio (0.653 under grid variance, 0.000 under the repository's 817-strategy variance). Romano–Wolf StepM rejects zero of 48 variants after 2013 ($p = 0.0855$) and after 2024 ($p = 0.3598$), with post-2013 Probability of Backtest Overfitting reaching 0.446. Because daily turnover requires roughly 240 round trips per year, net post-2013 returns turn negative above 3 to 5 bps round-trip cost. Standalone index ORB does not justify deployment as a primary alpha strategy. However, 5-minute directional-candle ORB exhibits high-volatility convexity (Sharpe 0.964 when VIX exceeds 25) and improves buy-and-hold portfolio Sharpe from 0.389 to 0.672 as a capital-efficient futures overlay.

**Status:** Published 2026-12-23. Changes since are in the addenda at the end.

## Introduction

Low-time-in-market intraday strategies appeal to systematic investors because they eliminate overnight gap risk while freeing margin collateral to earn the three-month Treasury bill rate. Opening Range Breakout (ORB) is among the oldest mechanical rules in this bucket. A trader records the high and low of the first $W$ minutes after the 09:30 New York equity open, enters long on an upside breakout or short on a downside breakout, and closes all exposure before the 16:00 close. Because equity index futures (`ES` and `NQ`) trade with tight institutional spreads and minimal margin lockup, practitioners frequently propose intraday ORB as a low-beta diversifier for an equity portfolio.

Yet two critical gaps remain between practitioner lore and out-of-sample evidence. First, earlier studies rely on daily open-high-low-close (OHLC) commodity futures bars that cannot resolve intrabar path order (Holmberg et al., 2013). Other work focuses on short 2016 to 2023 samples of news-driven single stocks ("Stocks in Play") rather than broad index futures (Zarattini et al., 2024). Second, bar-level ORB backtests face a subtle execution trap: whenever a single bar breaches both the opening-range high and low, naively skipping the ambiguous bar censors the exact whipsaw sessions that hurt live stop-order trading. No long-horizon study audits index ORB across 27 years of 5-minute data, direct CME futures cross-checks, explicit intrabar execution bounds, realistic round-trip slippage, and formal multiple-testing corrections.

The contributions of this paper are these:

- A 27-year (2000 to 2026, 6,761 trading days) 5-minute intraday validation of ORB on `SPY` and `QQQ`, paired with a direct CME E-mini futures (`ES=F` and `NQ=F`) hourly cross-check across 591 overlapping trading days (2024 to 2026).
- An explicit audit of four intrabar execution models (`stop_censored`, causal `stop_nearest`, worst-case `stop_adversarial`, and zero-ambiguity `bar_close`) that quantifies the phantom Sharpe inflation caused by whipsaw censoring on 5-minute and hourly bars.
- A formal multiple-testing audit across a 48-variant causal grid using the Deflated Sharpe Ratio (DSR), Romano–Wolf studentized StepM, Combinatorially Symmetric Cross-Validation Probability of Backtest Overfitting (PBO), and 500 random-direction timing placebos.
- A round-trip execution cost sweep (0 to 10 bps), volatility-regime decomposition (`VIXCLS`), opening-range width analysis, and capital-efficient portfolio overlay test against passive buy-and-hold and passive intraday benchmarks.

This paper bears on research question 1 in [`docs/research-questions.md`](../../docs/research-questions.md), on evaluating strategies under realistic execution, costs, out-of-sample splits, and multiple-testing controls.

## Related work

Empirical work on opening range breakouts spans two distinct eras. Holmberg et al. (2013, [review](../../docs/literature/opening-range-breakout-holmberg.md)) evaluate mechanical ORB rules on roll-adjusted U.S. crude oil futures from 1983 to 2011 using a joint OHLC bootstrap. They find statistically significant positive breakout returns that concentrate in high-volatility regimes, and we adopt their 2013 publication year as our first out-of-sample boundary. Because their study uses daily bars, however, it cannot observe intrabar entry order or intraday stop-loss sequencing. Zarattini et al. (2024, [review](../../docs/literature/opening-range-breakout-zarattini.md)) test 5-minute intraday ORB on U.S. equities from 2016 to 2023. They show that restricting trades to the opening candle's direction and filtering for the top 20 high-relative-volume "Stocks in Play" yields strong backtested Sharpe ratios, whereas unfiltered index ORB is far weaker. We test their directional-candle and ATR-stop rules directly on broad index instruments and treat 2024 to 2026 as a strict post-publication out-of-sample window.

Our findings also connect directly to the broader intraday return literature. Gao et al. (2018, [review](../../docs/literature/market-intraday-momentum.md)) document market intraday momentum on `SPY` from 1993 to 2013, showing that the return from the previous close to 10:00 (largely overnight) predicts the final half-hour return, especially during high-volatility periods. Lou et al. (2019, [review](../../docs/literature/overnight-intraday-tug-of-war.md)) decompose equity returns into overnight and intraday components, showing that overnight returns account for the larger share of the market premium (0.55% versus 0.38% a month) and all of momentum's abnormal return. Heston et al. (2010, [review](../../docs/literature/intraday-periodicity.md)) show that cross-sectional half-hourly return periodicity across NYSE stocks fails to survive bid-ask spreads. Finally, McLean and Pontiff (2016, [review](../../docs/literature/post-publication-decay.md)) document substantial post-publication decay across published return predictors.

To prevent data snooping across opening windows, directional filters, and stop rules, we apply the repository's standard multiple-testing framework. Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) introduce the Deflated Sharpe Ratio, which we pair with the lag-1 autocorrelation Sharpe variance of López de Prado et al. (2026, [review](../../docs/literature/how-to-use-the-sharpe-ratio.md)). Bailey et al. (2017, [review](../../docs/literature/probability-of-backtest-overfitting.md)) measure in-sample selection failure via CSCV Probability of Backtest Overfitting. Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) control the family-wise error rate through studentized stepwise multiple testing (StepM) with a circular block bootstrap.

## Method

**Terms and estimators.** For an intraday-only strategy funded on futures margin or unencumbered cash, idle capital earns the three-month U.S. Treasury bill rate (`DTB3`) continuously. Consequently, the strategy's *excess return* $e_d$ on trading day $d$ equals its net intraday return after transaction costs. The *Sharpe ratio* is $\bar{e} / s_e \times \sqrt{252}$, where $\bar{e}$ and $s_e$ are the daily sample mean and standard deviation. The *Sortino ratio* replaces $s_e$ with the root mean squared negative excess return below a target of zero. *Maximum drawdown* is the largest peak-to-trough percentage decline in compounded excess wealth. *Turnover* is the sum of absolute notional weight changes per trading day (2.0 per completed round trip). We report *time in market* both as a fraction of the 390-minute regular session and as a fraction of 24-hour calendar time (1,440 minutes). *Capital efficiency* equals annualised excess return divided by 24-hour time in market. We define *in-sample* and *out-of-sample* chronologically around the two literature milestones: pre-2013 (2000 to 2012, 3,268 days), post-Holmberg 2013 to 2023 (2,768 days), and strictly post-Zarattini 2024 to 2026 (725 days). *Look-ahead bias* occurs when a backtest uses future price path information, including censoring bars that breach both boundaries. *Data snooping* occurs when selecting the best rule from a multi-parameter search without a *multiple-testing correction*.

**Data and proxy verification.** Historical minute-level CME Globex futures data require a paid Databento subscription (`databento-cme`), whereas Yahoo Finance retains only roughly two years of hourly bars for `ES=F` and `NQ=F`. To obtain 27 years of sub-hourly history, we pull 5-minute regular-session bars (09:30 to 16:00 New York time, `extended_hours=false`, `adjusted=false`) for `SPY` and `QQQ` from Alpha Vantage's `TIME_SERIES_INTRADAY` endpoint (`alpha-vantage-intraday`, personal non-commercial licence). Intersecting both series yields 6,761 common trading days from 3 January 2000 to 22 December 2026. Because intraday positions never cross midnight, ex-dividend and split adjustments do not distort single-session returns. We check the ETF-to-futures proxy directly against the repository's cached Yahoo Finance hourly bars for `ES=F` and `NQ=F` across 591 overlapping trading days (12 July 2024 to 18 December 2026). Regular-session 10:00 to 16:00 return correlations are 0.9969 between `ES=F` and `SPY`, and 0.9975 between `NQ=F` and `QQQ`. Daily volatility regimes use strictly prior-day closing values of FRED's `VIXCLS` series.

**Opening range breakout rules.** On trading day $d$, let $B_{d,W}$ denote the set of 5-minute bars strictly inside $[09{:}30, 09{:}30 + W)$ for opening window $W \in \{5, 15, 30, 60\}$ minutes. The opening range high $H_d(W)$ and low $L_d(W)$ are

$$
H_{d}(W) = \max_{b \in B_{d,W}} \mathrm{High}(b), \qquad L_{d}(W) = \min_{b \in B_{d,W}} \mathrm{Low}(b).
$$

After $09{:}30 + W$, the strategy permits at most one trade per day and exits any open position at the 16:00 close. We test two directional rules. The *symmetric* rule triggers long on $\mathrm{High}_b > H_d(W)$ or short on $\mathrm{Low}_b < L_d(W)$. The *directional-candle* rule (Zarattini et al., 2024) permits only longs if the opening window closed above its 09:30 open, and only shorts if it closed below. We also test *long-only* and *short-only* decompositions. For exits, we test four stop rules: *close-only* (hold to 16:00), *opposite-range* (stop at $L_d(W)$ for longs or $H_d(W)$ for shorts), *midpoint-range* (stop at $(H_d(W) + L_d(W))/2$), and *ATR-10%* (stop at 10% of strictly prior 14-day average true range).

**Execution models and cost model.** On bar $b$, a symmetric stop rule faces path ambiguity whenever $\mathrm{High}_b > H_d(W)$ and $\mathrm{Low}_b < L_d(W)$ inside the same bar. We compare four execution models: (1) `stop_censored` (diagnostic only, skips dual-breach bars), and (2) `stop_nearest` (our primary causal baseline, fills whichever boundary is closer to bar $b$'s known open $O_b$). We also test (3) `stop_adversarial` (worst-case lower bound, assigns dual-breach bars to whichever side loses by 16:00), and (4) `bar_close` (strictly zero-ambiguity confirmation, enters at bar $b+1$'s open after bar $b$ closes beyond the range). Our baseline institutional CME E-mini *cost model* charges 1.0 bp round trip for `ES`/`SPY` (roughly one 0.25-point tick plus USD 2.25 IBKR commission per contract) and 1.5 bps round trip for `NQ`/`QQQ`, yielding 1.25 bps round trip on the equal-weight 50/50 portfolio. We sweep costs from 0 to 10 bps round trip.

**Multiple testing and placebos.** Our primary causal grid crosses 2 instruments (`SPY`, `QQQ`) $\times$ 4 windows ($5, 15, 30, 60$ min) $\times$ 2 directions (`symmetric`, `directional_candle`) $\times$ 3 range-based stops (`close_only`, `opposite_range`, `midpoint_range`), giving $M = 48$ variants under `stop_nearest`. For DSR (Bailey & López de Prado, 2014), we compute the expected maximum zero-skill Sharpe ratio

$$
\mathrm{SR}_0(M, V) = \sqrt{V}\left[(1 - \gamma)\,\Phi^{-1}\!\left(1 - \frac{1}{M}\right) + \gamma\,\Phi^{-1}\!\left(1 - \frac{1}{M e}\right)\right]
$$

where $\gamma \approx 0.5772$ is the Euler–Mascheroni constant, under both the 48-variant grid variance ($V_{\mathrm{grid}} = 0.0571$) and the repository's 817-strategy library variance ($V_{\mathrm{lib}} = 0.641$). We compute the probabilistic Sharpe ratio against $\mathrm{SR}_0$ using López de Prado et al.'s (2026) lag-1 autocorrelation variance. For StepM (Romano & Wolf, 2005), we run a circular block bootstrap (block length 5 trading days, Newey–West lags 5, 2,000 replicates, seed 42). For CSCV PBO (Bailey et al., 2017), we partition the series into $S = 16$ contiguous blocks (12,870 balanced splits). Finally, we test each flagship rule against 500 Monte Carlo random-direction placebos (matching exact traded days and costs) and against a passive "always long" intraday benchmark from $09{:}30 + W$ to 16:00.

**Animated figure.** Figure 1 reveals the five execution-model curves sequentially across opening windows so that the reader sees how biased dual-breach censoring inflates 5-minute symmetric ORB before comparing it against strictly causal fills and the zero-ambiguity directional-candle rule.

## How severely does bar-level whipsaw censoring distort ORB backtests?

Naively skipping dual-breach bars introduces substantial look-ahead bias on short opening windows and coarse bars, creating a phantom Sharpe ratio that vanishes under unbiased or conservative fills (Figure 1, Table 1). On 5-minute bars across 6,761 trading days, a single post-open bar breaches both $H_d(5)$ and $L_d(5)$ on 520 `SPY` days (7.7%) and 399 `QQQ` days (5.9%). Skipping those choppy sessions inflates the 50/50 portfolio's full-sample Sharpe ratio from 0.627 under causal `stop_nearest` to 0.838 under `stop_censored` (a +0.211 Sharpe illusion). Worse, because 5-minute bars cannot tell which boundary traded first on those 520 days, the worst-case lower bound (`stop_adversarial`) falls to −0.287, and waiting for a 5-minute bar to close beyond the range (`bar_close`) drops Sharpe to −0.087.

![Figure 1. Full-sample excess Sharpe ratios across four execution models and four opening windows.](media/exec_and_decay.svg)

**Figure 1.** Annualised excess Sharpe ratio over 2000–2026 for equal-weight 50/50 `SPY` and `QQQ` intraday ORB (close-only exit, 1.25 bps round-trip cost) across 5-, 15-, 30-, and 60-minute opening windows. Skipping dual-breach bars (`stop_censored`) inflates 5-minute symmetric ORB to 0.838, while bar-close confirmation drops to −0.087. The directional-candle filter incurs zero dual-breach days across all four windows, preserving positive Sharpe under both causal stops (0.635) and bar-close confirmation (0.447) at 5 minutes.

**Table 1.** Execution-model sensitivity for equal-weight 50/50 `SPY` and `QQQ` intraday ORB (close-only exit, 1.25 bps round trip, 2000–2026). Ambiguous days count sessions where a single 5-minute bar breaches both $H_d(W)$ and $L_d(W)$ on `SPY`/`QQQ`.

| Window | Direction | Execution model | Ambig. (`SPY`/`QQQ`) | Full SR | Full $t$ | Pre-2013 SR | 2013–2023 SR | 2024–2026 SR |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 5m | Symmetric | `stop_censored` | 520 / 399 | +0.838 | +4.48 | +0.922 | +0.758 | +0.768 |
| 5m | Symmetric | `stop_nearest` | 520 / 399 | +0.627 | +3.40 | +0.681 | +0.576 | +0.602 |
| 5m | Symmetric | `stop_adversarial` | 520 / 399 | −0.287 | −1.54 | −0.308 | −0.329 | −0.076 |
| 5m | Symmetric | `bar_close` | 0 / 0 | −0.087 | −0.46 | −0.152 | −0.054 | +0.181 |
| 5m | Dir. candle | `stop_nearest` | 0 / 0 | +0.635 | +3.34 | +0.818 | +0.433 | +0.339 |
| 5m | Dir. candle | `bar_close` | 0 / 0 | +0.447 | +2.39 | +0.624 | +0.244 | +0.155 |
| 15m | Dir. candle | `stop_nearest` | 0 / 0 | +0.379 | +1.99 | +0.404 | +0.377 | +0.305 |
| 30m | Dir. candle | `stop_nearest` | 0 / 0 | +0.426 | +2.30 | +0.686 | −0.006 | +0.457 |
| 60m | Dir. candle | `stop_nearest` | 0 / 0 | +0.450 | +2.39 | +0.712 | −0.054 | +0.739 |

By contrast, Zarattini et al.'s (2024) directional-candle filter eliminates dual-breach ambiguity completely because the rule watches only one boundary per day. Across all four opening windows, `stop_censored`, `stop_nearest`, and `stop_adversarial` yield identical results (zero ambiguous days). At 5 minutes, directional-candle ORB earns a full-sample Sharpe of 0.635 ($t = 3.34$) on causal stops and remains positive at 0.447 ($t = 2.39$, CAGR 5.33%) even when waiting for a full 5-minute bar close before entering. The 0.188 Sharpe gap between stop-order entry and bar-close confirmation quantifies the cost of delaying execution by up to five minutes during a fast breakout.

## Does opening range breakout survive 27 years of out-of-sample and CME futures testing?

Across 27 years of causal `stop_nearest` testing, 5-minute ORB is the only opening window that remains positive across all three historical regimes, yet its performance decays substantially after 2013 (Table 2). For the equal-weight 50/50 `SPY` and `QQQ` book, 5-minute directional-candle close-only ORB earns a Sharpe ratio of 0.818 before Holmberg et al. (2013), drops by nearly half to 0.433 during 2013 to 2023, and slips further to 0.339 in the 2024 to 2026 post-Zarattini window. Longer windows perform much worse out of sample. The 15-minute symmetric rule averages −0.013 over the full sample and −0.346 in 2024 to 2026. Both 30-minute and 60-minute directional-candle rules go flat to slightly negative throughout 2013 to 2023 (−0.006 and −0.054) before rebounding in 2024 to 2026 (0.457 and 0.739).

**Table 2.** Causal (`stop_nearest`) equal-weight 50/50 `SPY` and `QQQ` intraday ORB performance across opening windows and stop rules (1.25 bps round trip, 2000–2026). TIM 24h is mean holding minutes divided by 1,440.

| Window | Direction | Stop rule | Full SR | Full $t$ | CAGR | Max DD | TIM 24h | Pre-2013 SR | 2013–2023 SR | 2024–2026 SR |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5m | Symmetric | Close only | +0.627 | +3.40 | +9.05% | −29.7% | 24.8% | +0.681 | +0.576 | +0.602 |
| 5m | Dir. candle | Close only | +0.635 | +3.34 | +8.70% | −28.3% | 23.7% | +0.818 | +0.433 | +0.339 |
| 5m | Dir. candle | Opp. range | +0.149 | +0.80 | +0.97% | −34.1% | 9.1% | +0.094 | +0.240 | +0.175 |
| 5m | Dir. candle | Midpoint | +0.032 | +0.17 | −0.01% | −42.9% | 5.6% | −0.063 | +0.262 | −0.282 |
| 5m | Dir. candle | ATR 10% | +0.246 | +1.28 | +1.60% | −32.9% | 6.5% | +0.212 | +0.427 | −0.152 |
| 15m | Symmetric | Close only | −0.013 | −0.07 | −1.44% | −69.6% | 25.4% | +0.126 | −0.170 | −0.346 |
| 15m | Dir. candle | Close only | +0.379 | +1.99 | +4.50% | −42.5% | 21.7% | +0.404 | +0.377 | +0.305 |
| 30m | Symmetric | Close only | +0.154 | +0.81 | +1.19% | −75.2% | 23.8% | +0.438 | −0.534 | +0.920 |
| 30m | Dir. candle | Close only | +0.426 | +2.30 | +4.96% | −38.7% | 19.5% | +0.686 | −0.006 | +0.457 |
| 60m | Dir. candle | Close only | +0.450 | +2.39 | +4.85% | −51.4% | 15.3% | +0.712 | −0.054 | +0.739 |
| 60m | Dir. candle | Midpoint | +0.517 | +2.84 | +4.33% | −22.6% | 9.7% | +0.727 | +0.479 | −0.734 |

Tight intraday stop-losses sharply cut time in market—from 23.7% of calendar hours down to 5.6%–9.1%—yet systematically degrade expectancy on 5-minute index breakouts. Adding an opposite-range stop, midpoint stop, or Zarattini et al.'s (2024) 10%-of-ATR stop reduces 5-minute directional-candle Sharpe from 0.635 to 0.149, 0.032, and 0.246, respectively, and turns midpoint and ATR stops negative in 2024 to 2026 (−0.282 and −0.152). On broad equity indices, morning mean reversion frequently triggers tight stops before afternoon trend continuation develops.

Direct testing on CME E-mini futures hourly bars (`ES=F` and `NQ=F`, 12 July 2024 to 18 December 2026, 591 trading days) reproduces both the ETF findings and the whipsaw-censoring trap (Table 3). We use the 09:00 to 10:00 New York hour as the opening range (ending 30 minutes after the cash open) and hold intraday until 16:00. Skipping the 77 `ES=F` and 54 `NQ=F` dual-breach hours inflates symmetric ORB Sharpe to an artificial 1.528 ($t = 2.74$, CAGR 19.71%). Under unbiased `stop_nearest`, equal-weight futures Sharpe drops to 0.806 ($t = 1.46$, statistically indistinguishable from zero over 2.35 years), while `stop_adversarial` falls to −0.211 and `bar_close` falls to 0.062. The zero-ambiguity directional-candle rule earns 0.739 ($t = 1.39$, CAGR 8.38%) on stop fills and 0.280 ($t = 0.42$) on bar-close confirmation, closely tracking the 2024 to 2026 30- and 60-minute `SPY` and `QQQ` results.

**Table 3.** Direct CME E-mini futures (`ES=F` and `NQ=F`) hourly ORB cross-check (09:00–10:00 ET opening range, 10:00–16:00 ET hold, 12 July 2024 to 18 December 2026, 591 days, 1.0 bp `ES` / 1.5 bps `NQ` RT).

| Direction | Execution model | Ambig. (`ES`/`NQ`) | `ES=F` SR | `NQ=F` SR | 50/50 EW SR | EW $t$ | EW CAGR |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Symmetric | `stop_censored` | 77 / 54 | +1.490 | +1.464 | +1.528 | +2.74 | +19.71% |
| Symmetric | `stop_nearest` | 77 / 54 | +0.938 | +0.634 | +0.806 | +1.46 | +10.08% |
| Symmetric | `stop_adversarial` | 77 / 54 | −0.334 | −0.094 | −0.211 | −0.39 | −3.58% |
| Symmetric | `bar_close` | 0 / 0 | +0.031 | +0.082 | +0.062 | +0.09 | +0.16% |
| Dir. candle | `stop_nearest` | 0 / 0 | +0.743 | +0.658 | +0.739 | +1.39 | +8.38% |
| Dir. candle | `bar_close` | 0 / 0 | +0.328 | +0.205 | +0.280 | +0.42 | +1.56% |

## Does the strategy survive multiple-testing corrections and execution costs?

Once we account for testing 48 causal ORB variants across instruments, windows, directions, and stops, no individual variant clears the repository's formal promotion hurdles out of sample (Table 4). Across the 48-variant `stop_nearest` grid, the cross-sectional annualised Sharpe variance is $V_{\mathrm{grid}} = 0.0571$, implying a zero-skill expected maximum hurdle of $\mathrm{SR}_0 = 0.540$. The highest full-sample variant (`QQQ` 60-minute directional-candle midpoint stop, Sharpe 0.610, post-2013 Sharpe 0.353, post-2024 Sharpe −0.430) achieves a grid DSR of only 0.653—far below the 0.95 candidate threshold—and collapses to 0.000 under the repository's 817-strategy variance ($V_{\mathrm{lib}} = 0.641$, $\mathrm{SR}_0 = 1.810$). Romano–Wolf studentized StepM rejects 5 of 48 variants at the 5% family-wise error rate over the full 27-year sample (minimum adjusted $p = 0.0055$). Out of sample, it rejects zero of 48 variants after 2013 (minimum $p = 0.0855$) and zero of 48 variants after 2024 (minimum $p = 0.3598$). Simultaneously, CSCV Probability of Backtest Overfitting rises from 0.165 over the full sample to 0.446 after 2013, meaning an in-sample winner selected post-2013 lands below the out-of-sample median nearly half the time.

**Table 4.** Multiple-testing audit across the 48-variant causal (`stop_nearest`) ORB grid over the full sample (2000–2026), the 2013–2026 window after Holmberg et al. (2013), and the 2024–2026 window after Zarattini et al. (2024).

| Test / Metric | 2000–2026 | 2013–2026 | 2024–2026 |
| --- | ---: | ---: | ---: |
| Best variant Sharpe | +0.610 (`QQQ` 60m dir. mid.) | +0.427 (`QQQ` 5m sym. close) | +0.765 (`QQQ` 60m dir. close) |
| Grid DSR ($V = 0.0571$, $\mathrm{SR}_0 = 0.540$) | 0.653 | — | — |
| Library DSR ($V = 0.641$, $\mathrm{SR}_0 = 1.810$) | 0.000 | — | — |
| StepM rejections (5% FWER, 48 trials) | 5 / 48 | 0 / 48 | 0 / 48 |
| StepM minimum adjusted $p$-value | 0.0055 | 0.0855 | 0.3598 |
| CSCV PBO ($S = 16$, 12,870 splits) | 0.165 | 0.446 | — |

Transaction costs impose an equally binding constraint (Figure 2). Because intraday ORB executes roughly 240 round trips per year, each additional basis point of round-trip slippage drains roughly 2.4 percentage points of annual return and roughly 0.16 Sharpe points. For 5-minute directional-candle ORB (50/50 `SPY` and `QQQ`), full-sample Sharpe falls from 0.829 gross (0 bps) to 0.674 at 1 bp, 0.518 at 2 bps, 0.053 at 5 bps, and −0.724 at 10 bps. In the 2013 to 2026 out-of-sample window, net Sharpe drops from 0.656 gross to 0.461 at 1 bp, 0.266 at 2 bps, and −0.320 at 5 bps. For 30-minute and 60-minute directional-candle ORB, post-2013 net Sharpe already turns negative at 2 bps round trip (−0.056 and −0.040). Only institutional CME E-mini execution below 2 bps all-in—including stop-order market impact during volatile opening-range breaks—retains positive post-2013 net returns.

![Figure 2. Round-trip execution cost sensitivity from 0 to 10 basis points.](media/cost_sensitivity.svg)

**Figure 2.** Annualised excess Sharpe ratio as a function of round-trip transaction cost (0 to 10 bps) for equal-weight 50/50 `SPY` and `QQQ` directional-candle ORB (close-only exit, causal `stop_nearest`). High daily turnover creates a steep linear cost slope of roughly −0.16 Sharpe per basis point, pushing 2013–2026 out-of-sample 5-minute ORB negative between 3 and 4 bps and 30-minute ORB negative before 2 bps.

## When does opening range breakout earn its return, and does it add overlay value?

Decomposing 5-minute directional-candle ORB by decade, volatility regime, and placebo controls clarifies why the strategy looks appealing over long samples yet disappoints recently (Figure 3, Table 5). First, the breakout direction itself carries genuine historical information. Full-sample 5-minute directional-candle ORB (Sharpe 0.635) beats 500 random-direction placebos (5th to 95th percentile −0.574 to +0.071, $p = 0.002$). It also beats holding `SPY` and `QQQ` passively from 09:35 to 16:00 (Sharpe −0.151, CAGR −4.22%, contrasting with the positive overnight equity premium documented by Lou et al., 2019). Every directional-candle window from 5 to 60 minutes beats its random-direction placebo at $p \le 0.006$.

![Figure 3. Structural decay by decade, VIX regime convexity, and 500 random-direction placebos.](media/regimes_and_placebo.svg)

**Figure 3.** Annualised excess Sharpe ratio for 5-minute directional-candle ORB (50/50 `SPY` and `QQQ`, 1.25 bps RT) across three decades, three prior-day `VIXCLS` volatility buckets, and 500 random-direction placebos. Performance decays monotonically from the 2000s (+1.02) to the 2010s (+0.50) and 2020s (+0.12), while peaking in high-volatility markets (`VIX > 25`, +0.96).

**Table 5.** Regime decomposition and portfolio overlay test for equal-weight 50/50 `SPY` and `QQQ` intraday ORB (close-only exit, 1.25 bps round trip, 2000–2026). Overlay adds a 1x-notional intraday ORB sleeve on top of 50/50 `SPY` and `QQQ` daily buy-and-hold excess returns.

| Panel / Slice | Days | 5m Dir. Candle SR | 5m Dir. $t$ | 30m Dir. Candle SR | 30m Dir. $t$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Decade: 2000–2009 | 2,514 | +1.018 | +3.22 | +0.746 | +2.53 |
| Decade: 2010–2019 | 2,516 | +0.495 | +1.63 | +0.065 | +0.23 |
| Decade: 2020–2026 | 1,731 | +0.124 | +0.34 | +0.238 | +0.58 |
| Low volatility (`VIX < 15`) | 2,099 | +0.660 | +1.91 | +0.208 | +0.65 |
| Normal volatility (`VIX 15–25`) | 3,381 | +0.511 | +1.89 | +0.734 | +2.91 |
| High volatility (`VIX > 25`) | 1,280 | +0.964 | +2.23 | +0.250 | +0.57 |
| Narrow opening range (Q1) | 1,688 | +0.433 | +1.11 | +0.774 | +2.04 |
| Mid opening range (Q2 / Q3) | 3,374 | +1.005 / +0.957 | +2.75 / +2.57 | −0.056 / +1.437 | −0.14 / +3.87 |
| Wide opening range (Q4) | 1,688 | +0.460 | +1.24 | +0.021 | +0.06 |
| Buy-and-hold 50/50 baseline | 6,761 | Full SR +0.389 (DD −72.3%) | — | Post-2013 SR +0.834 | — |
| Buy-and-hold + 1x ORB overlay | 6,761 | Full SR +0.672 (DD −65.6%) | — | Post-2013 SR +0.918 (5m) / +0.767 (30m) | — |

Second, the regime breakdown reveals strong secular decay alongside high-volatility convexity. Across decades, 5-minute directional-candle ORB drops monotonically from 1.018 ($t = 3.22$) in the 2000s to 0.495 ($t = 1.63$) in the 2010s and 0.124 ($t = 0.34$) in the 2020s. At the same time, matching Holmberg et al. (2013), 5-minute ORB earns its highest Sharpe when prior-day `VIXCLS` exceeds 25 (0.964, $t = 2.23$ for directional-candle, and 1.100, $t = 2.60$ for symmetric). Opening-range width shows an inverted-U pattern rather than a monotonic narrow-range advantage. Middle quartiles (Q2 and Q3) earn 1.005 and 0.957 on 5-minute directional-candle ORB, whereas extreme wide ranges (Q4) fall to 0.460 because much of the daily move already occurred inside the first five minutes.

Third, intraday ORB holds zero overnight equity exposure and exhibits near-zero market beta. Running a 1x-notional 5-minute directional-candle ORB sleeve as a capital-efficient overlay on 50/50 `SPY` and `QQQ` buy-and-hold lifts full-sample Sharpe from 0.389 to 0.672 and cuts maximum drawdown from −72.3% to −65.6%. It also improves post-2013 Sharpe from 0.834 to 0.918. By contrast, overlaying 30-minute directional-candle ORB cuts full-sample drawdown to −48.8% but drags post-2013 Sharpe down from 0.834 to 0.767.

## Discussion

Taken together, these four experiments explain why opening range breakout persists in practitioner folklore despite failing institutional out-of-sample screens. First, intraday index ORB genuinely beat random timing and passive daytime holding during the 2000s, when slower institutional execution and wider intraday trends allowed early-session breakouts to carry through to the 16:00 close. Second, as electronic market-making, intraday arbitrage, and systematic momentum desks crowded the cash open after 2010, the post-open breakout premium decayed sharply—mirroring the post-publication decay documented by McLean and Pontiff (2016). Third, bar-level backtests that omit dual-breach bars or ignore breakout stop-order slippage routinely overstate net Sharpe by 0.20 to 0.70 points, making a marginal strategy appear strong.

Our results also reconcile the apparent tension with Zarattini et al. (2024). Their headline Sharpe ratio of 2.81 comes from restricting 5-minute ORB to the top 20 high-relative-volume single stocks driven by overnight news catalysts ("Stocks in Play"), not from trading broad equity index futures. On `ES` and `NQ` (`SPY` and `QQQ`), index-level arbitrage dampens single-name post-open drift, leaving an edge too small to clear 48-trial multiple-testing gates or retail slippage above 3 bps.

## Limitations

Several limitations bound our conclusions:

- **ETF proxy for 2000 to 2023.** Because we lack historical tick-level CME Globex data (`databento-cme`), our 27-year 5-minute series uses `SPY` and `QQQ` rather than front-month `ES` and `NQ` contracts. Although overlapping 2024 to 2026 regular-session correlations exceed 0.996, ETF bars omit overnight Globex ranges and pre-09:30 futures price discovery.
- **5-minute bar granularity for stops.** Even without dual-breach entry ambiguity on the directional-candle rule, 5-minute bars cannot observe whether a tight stop-loss (such as 10% of ATR) triggers inside the entry bar itself, nor can they model exact order-book queue priority during 09:35 stop cascades.
- **No dynamic volatility or overnight-gap sizing.** We tested fixed 1x notional exposure and static opening windows. Conditioning position size on prior-day `VIXCLS`, overnight gap magnitude, or relative opening volume could improve risk-adjusted returns, though adding conditioning parameters would raise the multiple-testing hurdle further.
- **Before-tax futures returns.** Our net results charge explicit round-trip execution costs (1.0 to 1.5 bps) but do not model short-term capital-gains tax (or U.S. Section 1256 60/40 futures tax treatment), which further reduces live after-tax compounding for taxable investors.

## Conclusion

Intraday Opening Range Breakout on U.S. equity index futures (`ES`/`NQ`, proxied over 27 years by 5-minute `SPY`/`QQQ` and checked on 2024 to 2026 `ES=F`/`NQ=F` hourly bars) does not hold up out of sample as a standalone alpha strategy. Removing bar-level whipsaw censoring leaves the 48-variant causal family unable to pass formal gates. It fails the Deflated Sharpe Ratio (0.653 grid, 0.000 library), produces zero Romano–Wolf StepM rejections after 2013 ($p = 0.0855$), and shows a 0.446 post-2013 Probability of Backtest Overfitting. Performance decays from 1.02 Sharpe in the 2000s to 0.12 in the 2020s, and turns net negative above 3 to 5 bps round-trip execution cost. Its only defensible institutional role is as a tightly cost-controlled (< 2 bps round trip), low-time-in-market 5-minute directional-candle overlay to harvest high-volatility (`VIX > 25`) intraday convexity alongside a core equity book.

## References

- Bailey, D. H., Borwein, J. M., López de Prado, M., & Zhu, Q. J. (2017). *The probability of backtest overfitting*. Journal of Computational Finance, 20(4), 39–69. [doi.org/10.21314/JCF.2016.322](https://doi.org/10.21314/JCF.2016.322).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Gao, L., Han, Y., Li, S. Z., & Zhou, G. (2018). *Market intraday momentum*. Journal of Financial Economics, 129(2), 394–414. [doi.org/10.1016/j.jfineco.2018.05.009](https://doi.org/10.1016/j.jfineco.2018.05.009).
- Heston, S. L., Korajczyk, R. A., & Sadka, R. (2010). *Intraday patterns in the cross-section of stock returns*. Journal of Finance, 65(4), 1369–1407. [doi.org/10.1111/j.1540-6261.2010.01573.x](https://doi.org/10.1111/j.1540-6261.2010.01573.x).
- Holmberg, U., Lönnbark, C., & Lundström, C. (2013). *Assessing the profitability of intraday opening range breakout strategies*. Finance Research Letters, 10(1), 27–33. [doi.org/10.1016/j.frl.2012.09.001](https://doi.org/10.1016/j.frl.2012.09.001).
- López de Prado, M., Lipton, A., & Zoonekynd, V. (2026). *How to use the Sharpe ratio*. ADIA Lab Research Paper Series, No. 19. [SSRN 5520741](https://ssrn.com/abstract=5520741).
- Lou, D., Polk, C., & Skouras, S. (2019). *A tug of war: Overnight versus intraday expected returns*. Journal of Financial Economics, 134(1), 192–213. [doi.org/10.1016/j.jfineco.2019.03.011](https://doi.org/10.1016/j.jfineco.2019.03.011).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?*. The Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Zarattini, C., Barbon, A., & Aziz, A. (2024). *A profitable day trading strategy for the U.S. equity market*. [SSRN 4729284](https://doi.org/10.2139/ssrn.4729284).

## Appendices

### Appendix A: Reproducing the results

We generate the empirical results in [`results.jsonl`](results.jsonl) from 5-minute regular-session `SPY` and `QQQ` bars pulled from Alpha Vantage's `TIME_SERIES_INTRADAY` endpoint (`2000-01` through `2026-12`, 6,761 common trading days). We combine those bars with cached local observations for `yahoo-finance/ES=F@hourly`, `yahoo-finance/NQ=F@hourly`, `yahoo-finance/SPY`, `yahoo-finance/QQQ`, `fred/VIXCLS`, and `fred/DTB3`. All bootstrap procedures (Romano–Wolf StepM with 2,000 replicates and block length 5, and 500 random-direction placebos) use deterministic seed `42`. The figure pipeline regenerates every SVG directly from `results.jsonl` via:

```bash
uv run python scripts/paper_figures.py
uv run pytest tests/test_paper_figures.py tests/test_papers.py
```

### Appendix B: Top variants in the 48-variant causal grid

**Table B1.** Top eight individual variants from the 48-variant causal (`stop_nearest`) grid ranked by full-sample (2000–2026) annualised excess Sharpe ratio, with post-2013 and post-2024 out-of-sample Sharpe ratios, grid DSR ($V = 0.0571$), and Romano–Wolf StepM adjusted $p$-values.

| Variant | Full SR | Post-2013 SR | Post-2024 SR | Grid DSR | StepM $p$ (Full) | StepM $p$ (Post-2013) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `QQQ` 60m dir. candle, midpoint stop | +0.610 | +0.353 | −0.430 | 0.653 | 0.0055 | 0.532 |
| `QQQ` 5m symmetric, close only | +0.589 | +0.427 | +0.620 | 0.601 | 0.013 | 0.440 |
| `QQQ` 5m dir. candle, close only | +0.585 | +0.387 | +0.435 | 0.595 | 0.019 | 0.491 |
| `QQQ` 30m dir. candle, opp. range stop | +0.585 | +0.290 | +0.183 | 0.597 | 0.011 | 0.667 |
| `QQQ` 30m dir. candle, close only | +0.495 | +0.218 | +0.339 | 0.405 | 0.059 | 0.774 |
| `SPY` 5m dir. candle, close only | +0.494 | +0.342 | +0.128 | 0.405 | 0.062 | 0.544 |
| `QQQ` 60m dir. candle, opp. range stop | +0.489 | +0.326 | +0.261 | 0.387 | 0.043 | 0.590 |
| `QQQ` 60m dir. candle, close only | +0.481 | +0.155 | +0.765 | 0.378 | 0.062 | 0.850 |

### Appendix C: Model disclosures

An automated research agent assisted in pulling intraday data, writing and executing the backtest and multiple-testing scripts, generating SVG figures, and drafting this manuscript. An independent read-only research subagent reviewed all citations against `docs/literature/` before publication. The maintainer reviewed and commissioned the research question.
