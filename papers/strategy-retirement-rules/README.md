# Strategy Retirement Rules Head to Head: Drawdown Multiples, PSR Floors, and SPRT

Live trading desks often retire a strategy when its drawdown passes a fixed multiple of its backtest maximum drawdown, such as 1.5× for live capital and 3.0× for paper books. We test those two drawdown multiples head to head against two probabilistic Sharpe ratio (PSR) floors, Wald's sequential probability ratio test (SPRT), and a zero-reflected resetting SPRT. Our benchmark spans 249 real strategies from the project's library and 6,000 synthetic daily return paths. On a chronological 50/50 split of the 249 strategies (83 broken, 166 surviving), 1.5× drawdown flags only 32.5% of broken strategies in a median of 5.20 years. It falsely kills 21.7% of survivors (and 31.0% of strategies that retain at least half their backtest edge), and 65.1% of flagged strategies recover to a new equity high. Meanwhile, 3.0× drawdown is mathematically unreachable for 44.6% of the library whose backtest drawdown is at least 33.3%, so it catches only 12.0% of broken strategies in a median of 8.52 years. Monthly PSR floors catch up to 79.5% of breaks in 1.44 years, but repeated peeking falsely kills 22.9% of survivors and triggers early noise flags that recover 52.9% to 59.0% of the time. Wald's SPRT dominates 1.5× drawdown on every library metric: it catches 43.4% of broken strategies in 2.71 years with only 5.4% false kills on survivors, 1.0% on strong strategies, and 24.4% high-water-mark recoveries. In controlled simulations, however, cumulative SPRT suffers from banked-profit inertia when a strategy breaks after two profitable years (4.67-year median delay, 73.5% detection). A zero-reflected Reset-SPRT cuts that delay to 2.83 years (97.5% detection) while holding volatility-spike false kills to 5.8%, against 62.9% for 1.5× drawdown. Paper books should replace 3.0× drawdown with cumulative SPRT, and live books should replace 1.5× drawdown with Reset-SPRT.

**Status:** Published 2026-12-22. Changes since are in the addenda at the end.

## Introduction

Deciding when to turn a live or paper-traded strategy off is as consequential as deciding which strategy to deploy. A rule that fires too late bleeds capital after an edge disappears, whereas a rule that fires too early liquidates healthy strategies at the trough of a normal drawdown. Across real trading algorithms, backtest Sharpe ratios explain almost none of out-of-sample variance (Wiecki et al., 2016). Published equity signals lose roughly half their return or Sharpe ratio after publication, as McLean and Pontiff (2016) and Falck et al. (2022) show. Every deployed book therefore faces genuine structural decay alongside ordinary sampling noise.

Practitioners commonly rely on fixed multiples of backtest maximum drawdown to govern retirement. A widespread split sets a tighter multiple for live capital, such as an abandon review at 1.5× backtest maximum drawdown, while allowing paper books to run to 3.0× so the desk builds a longer record of how strategies fail. Yet probability theory warns that drawdown multiples ignore both sample length and volatility. For a Brownian motion with positive drift, expected maximum drawdown grows logarithmically with horizon (Magdon-Ismail & Atiya, 2004). Grossman and Zhou (1993) also prove that an unconstrained strategy breaches any fixed drawdown limit with probability one. Statistical alternatives normalize returns by realized volatility. They include the probabilistic Sharpe ratio of Bailey and López de Prado (2012) and López de Prado et al. (2026), and Wald's (1945) sequential probability ratio test. Few studies test these statistical rules directly against drawdown multiples on a large library of real strategies.

This paper extends the project's fifth research question, how long to run and when to stop a paper or live strategy ([`docs/research-questions.md`](../../docs/research-questions.md), RQ5). Our contributions are these:

- A head-to-head empirical comparison of six retirement rules (`DD-1.5x`, `DD-3.0x`, `PSR-break`, `PSR-zero`, `SPRT`, and `Reset-SPRT`) on 249 real strategies from the project's backtest library under a chronological 50/50 split and 147 strategies under their source-date out-of-sample splits.
- A drawdown-stratified analysis showing why fixed drawdown multiples fail at both ends of the library, over-killing low-drawdown strategies and becoming unreachable for high-drawdown strategies.
- A 6,000-path Monte Carlo benchmark isolating intact edges, 50% post-publication decay, immediate breaks, mid-life breaks after two profitable years, and volatility spikes with fat tails.
- A concrete two-tier retirement design that maps cumulative `SPRT` to paper books and `Reset-SPRT` to live books.

## Related work

Two strands of literature motivate our comparison: drawdown theory and sequential Sharpe-ratio inference. Grossman and Zhou (1993) show that an unconstrained risky strategy breaches any fixed drawdown floor with probability one, and that enforcing a hard drawdown cap requires continuously scaling exposure down toward zero as wealth approaches the floor. Magdon-Ismail and Atiya (2004) derive the expected maximum drawdown of a Brownian motion with drift $\mu$ and volatility $\sigma$ over horizon $T$. Expected maximum drawdown scales as $\log T$ when $\mu > 0$, as $\sqrt{T}$ when $\mu = 0$, and linearly in $T$ when $\mu < 0$. A fixed multiple of a finite backtest's maximum drawdown therefore imposes a different false-kill probability on every strategy, depending on both the backtest length and the forward horizon.

Empirical studies of strategy decay establish the baseline that a live monitor must expect. Wiecki et al. (2016) examine 888 trading algorithms and find that backtest maximum drawdown persists out of sample far more strongly ($R^2 = 0.34$) than backtest Sharpe ratio ($R^2 = 0.02$). McLean and Pontiff (2016) find that published equity return predictors earn 26% less out of sample and 58% less after publication. Falck et al. (2022) measure a median post-publication Sharpe discount ratio of 0.55 across 60 anomalies. A retirement rule that treats any drop below the raw backtest Sharpe ratio as failure will therefore flag normal post-publication decay.

On the statistical side, Lo (2002) shows that serial correlation changes the sampling variance of the Sharpe ratio. Bailey and López de Prado (2012) introduce the probabilistic Sharpe ratio (PSR) to test whether an observed Sharpe ratio exceeds a benchmark while accounting for skewness and kurtosis. López de Prado et al. (2026) extend PSR to AR(1) serial correlation and propose a lifecycle monitoring framework in which live PSR against the backtest Sharpe ratio flags a break while PSR against zero supports retirement. However, applying a fixed-sample PSR test at every monthly check introduces repeated-peeking inflation. Wald (1945) solves sequential monitoring with the sequential probability ratio test (SPRT), which stops as soon as the log-likelihood ratio crosses an upper confirmation boundary or a lower rejection boundary. Our earlier paper-trading study ([`papers/paper-trading-length/`](../paper-trading-length/README.md)) showed that plug-in SPRT keeps false confirmations near 5% while deciding in roughly half the calendar time of a fixed test. Here we test the retirement side of that problem directly against drawdown multiples and PSR floors on the project's full strategy library.

## Method

**Terms and setup.** The harness evaluates each strategy in the library net of venue spreads, commissions, financing, and UK tax. Its causal execution model observes signals at bar $t$ and fills at the close of bar $t + 1$ with no look-ahead bias. Turnover is the sum of absolute weight changes per rebalance. For a forward return series $r_1, \dots, r_T$ and risk-free Treasury bill series $f_1, \dots, f_T$, excess returns are $e_t = r_t - f_t$. The annualised Sharpe ratio over $q$ periods per year is $S = (\bar{e} / \hat\sigma_e)\sqrt{q}$, where $\bar{e}$ and $\hat\sigma_e$ are the sample mean and standard deviation of $e_t$. Maximum drawdown is the worst peak-to-trough fractional loss of compounded wealth $W_t = \prod_{s=1}^t (1 + r_s)$:

$$
D_t = 1 - \frac{W_t}{\max_{0 \le s \le t} W_s}, \qquad D_{\max} = \max_{1 \le t \le T} D_t.
$$

In-sample (backtest) denotes the historical window before the split date, and out-of-sample (forward) denotes the unseen window after the split date. A paper trade is a strategy run forward on unseen data with no live capital at risk. Because researchers chose and backtested the library's strategies on historical data, data snooping enters the backtest half and makes the forward half a realistic test bed for post-deployment decay.

**The six retirement rules.** Given a strategy's backtest Sharpe ratio $S_{\text{BT}}$ and backtest maximum drawdown $D_{\text{BT}}$, we set the planned live Sharpe ratio to $S_{\text{plan}} = \max(0.05, S_{\text{BT}} / 2)$ following the 50% expected decay evidence of McLean and Pontiff (2016) and Falck et al. (2022). We run statistical rules at monthly checks (every $\mathrm{round}(q / 12)$ bars) after a minimum observation floor of $n \ge 20$ bars, matching `open_familyoffice/sizing/sprt.py`. We run drawdown multiples on every bar.

- **Drawdown multiples (`DD-1.5x` and `DD-3.0x`).** Flag on the first forward bar $t$ where

$$
D_t \ge m \cdot D_{\text{BT}}, \qquad m \in \{1.5, 3.0\}.
$$

  If $m \cdot D_{\text{BT}} \ge 1$, an unlevered strategy cannot reach the threshold, so the rule never fires.

- **PSR floors (`PSR-break` and `PSR-zero`).** At each monthly check $n \ge 20$, compute the 2026 non-normal AR(1) probabilistic Sharpe ratio from `open_familyoffice.metrics.psr_from` (López de Prado et al., 2026):

$$
\mathrm{PSR}_n(S_0) = \Phi\!\left(\frac{(\hat{s}_n - s_0)\sqrt{n}}{\sqrt{V(s_0, \hat{\gamma}_3, \hat{\gamma}_4, \hat{\rho}_1)}}\right),
$$

  where $\hat s_n$ is the per-period Sharpe ratio, $s_0 = S_0 / \sqrt{q}$ is the per-period threshold, $\hat\gamma_3$ is skewness, $\hat\gamma_4$ is raw kurtosis, $\hat\rho_1$ is lag-1 autocorrelation, and $\Phi$ is the standard normal cumulative distribution function. `PSR-break` flags when $\mathrm{PSR}(S_{\text{plan}}) \le 0.05$, and `PSR-zero` flags when $\mathrm{PSR}(0) \le 0.05$.

- **Wald's SPRT (`SPRT`).** At each monthly check $n \ge 20$, compute the causal plug-in log-likelihood ratio of $H_1: S = S_{\text{plan}}$ against $H_0: S = 0$ from `open_familyoffice.sizing.sprt.llr_from_stats` (Wald, 1945):

$$
\Lambda_n = \delta_1 \left(\frac{\sum_{t=1}^n e_t}{\hat\sigma_n} - \frac{n \delta_1}{2}\right), \qquad \delta_1 = \frac{S_{\text{plan}}}{\sqrt{q}}.
$$

  The rule flags retirement when $\Lambda_n \le \ln(\beta / (1 - \alpha)) = -1.5581$, with one-sided error levels $\alpha = 0.05$ and $\beta = 0.20$.

- **Resetting SPRT (`Reset-SPRT`).** To eliminate banked-profit inertia after profitable early years, we reflect the sequential log-likelihood ratio at zero at each monthly check $k$:

$$
C_k = \min\!\left(0, C_{k-1} + (\Lambda_{n_k} - \Lambda_{n_{k-1}})\right), \qquad C_0 = 0,
$$

  and flag retirement when $C_k \le -1.5581$. Reflection at zero plays the same role for log-likelihood ratios that the running high-water mark plays for drawdowns, while preserving volatility normalization.

**Data and cohorts.** We read all 839 recorded strategy JSON files in `backtests/` (spanning equities, bonds, FX, commodities, futures, crypto, options, and prediction markets through December 2026). For Experiment 1, we select every strategy with at least 10 years of history, a positive backtest Sharpe ratio $S_{\text{BT}} \ge 0.30$ (matching Falck et al., 2022), and $D_{\text{BT}} > 0.5\%$ under a chronological 50/50 calendar split. This yields 249 eligible strategies (83 broken with $S_{\text{fwd}} \le 0$, 166 surviving with $S_{\text{fwd}} > 0$, and 100 strong strategies with $S_{\text{fwd}} \ge S_{\text{BT}} / 2$). For Experiment 2, we stratify those 249 strategies by backtest drawdown ($D_{\text{BT}} < 20\%$, $D_{\text{BT}} < 33.3\%$, and $D_{\text{BT}} \ge 33.3\%$). We also repeat the test on 147 strategies whose recorded source publication date gives at least 3 years before and 3 years after publication (34 broken, 113 surviving).

**Measures.** On the real library, we report four headline measures for each rule. First, we report the detection rate and median years to flag on broken strategies ($S_{\text{fwd}} \le 0$). Second, we report the false-kill rate on surviving strategies ($S_{\text{fwd}} > 0$) and on strong strategies ($S_{\text{fwd}} \ge S_{\text{BT}} / 2$). Third, we report the post-flag recovery rate, measured as the share of flagged strategies that later reach a new equity high-water mark (and the share with positive Sharpe over at least one remaining year). Fourth, we report economic impact, comparing mean forward Sharpe ratio and maximum drawdown when shifting to Treasury bills after a flag against holding to the end. Proportions carry 95% Wilson score intervals.

**Monte Carlo ground-truth benchmark (Experiment 3).** Because realized forward returns mix true decay with luck, we simulate 1,000 daily paths per scenario ($q = 252$, annual volatility $\sigma = 12\%$, seed `3046`). Each path starts with a 5-year backtest at $S_{\text{BT}} = 1.0$ to draw an empirical $D_{\text{BT}}$, followed by a 10-year forward path. We test six ground-truth regimes: intact full edge ($S_{\text{fwd}} = 1.0$), intact decayed edge ($S_{\text{fwd}} = 0.5$), immediate break to zero ($S_{\text{fwd}} = 0.0$), and immediate negative break ($S_{\text{fwd}} = -0.5$). We add a mid-life break after 2 profitable years ($S = 1.0$ for years 1–2, then $S = -0.5$ for years 3–10), and a volatility-spike regime ($1.5\times$ volatility with Student-$t_4$ fat tails while true Sharpe stays intact at $1.0$).

## How do the rules compare on the 249-strategy library?

**Question.** On real strategies split chronologically 50/50, how quickly does each rule flag strategies that truly broke, and how often does it kill strategies that survived or later recovered?

**Result.** Wald's `SPRT` dominates `DD-1.5x` on every operational metric across the 249-strategy library (Table 1 and Figure 1). Among the 83 strategies that broke ($S_{\text{fwd}} \le 0$), `SPRT` flags 43.4% in a median of 2.71 years, whereas `DD-1.5x` flags only 32.5% and takes nearly twice as long (5.20 years). At the same time, `SPRT` cuts false kills on the 166 surviving strategies by a factor of four, from 21.7% down to 5.4%, and cuts false kills on the 100 strong strategies from 31.0% to 1.0%. Only 24.4% of strategies flagged by `SPRT` ever reach a new equity high-water mark, compared with 65.1% for `DD-1.5x`.

**Figure 1.** Broken-strategy detection rate versus surviving-strategy false-kill rate across the 249-strategy library (50/50 split). Each rule appears in sequence, with its post-flag high-water-mark recovery rate in parentheses. Upper-left marks are better.

![Detection rate versus false-kill rate across six retirement rules on the 249-strategy library](media/library_tradeoff.svg)

**Table 1.** Head-to-head results on the 249-strategy library (50/50 split: 83 broken, 166 surviving, 100 strong). `Med yr` is the median years to flag on broken strategies. `Rec HWM` is the share of all flagged strategies that later made a new equity high. `Stop SR` and `Stop DD` shift to bills after a flag, against holding to the end (0.175 Sharpe, 39.1% mean drawdown).

| Rule | Detect broken | Med yr | False kill (surv) | False kill (strong) | Rec HWM | Stop SR | Stop DD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DD-1.5x | 32.5% | 5.20 | 21.7% | 31.0% | 65.1% | 0.122 | 36.1% |
| DD-3.0x | 12.0% | 8.52 | 3.6% | 5.0% | 50.0% | 0.166 | 38.3% |
| PSR-break | 79.5% | 1.44 | 22.9% | 14.0% | 52.9% | 0.066 | 33.9% |
| PSR-zero | 32.5% | 0.74 | 7.2% | 6.0% | 59.0% | 0.120 | 36.9% |
| SPRT | 43.4% | 2.71 | 5.4% | 1.0% | 24.4% | 0.150 | 38.1% |
| Reset-SPRT | 59.0% | 4.68 | 22.3% | 8.0% | 30.2% | 0.146 | 37.2% |

The other rules expose clear trade-offs. `DD-3.0x` keeps false kills low (3.6% on survivors), but it catches only 12.0% of broken strategies and waits a median of 8.52 years to do so. `PSR-break` achieves the highest raw detection rate (79.5% in 1.44 years), yet repeated monthly peeking drives its survivor false-kill rate to 22.9%. That early liquidation cuts the library's mean stopped Sharpe ratio from 0.175 down to 0.066, the worst economic outcome of all six rules. `PSR-zero` fires fastest on breaks (0.74 years), but catches only 32.5% of them while 59.0% of its flagged strategies recover to a new high. `Reset-SPRT` lifts detection over cumulative `SPRT` from 43.4% to 59.0% while holding strong-strategy false kills to 8.0% and HWM recoveries to 30.2%, with almost no drag on mean stopped Sharpe (0.146 versus 0.150 for `SPRT`).

## Why do drawdown multiples fail at both ends of the drawdown spectrum?

**Question.** Does the weak library performance of `DD-1.5x` and `DD-3.0x` come from high-drawdown strategies where the multiples exceed 100%, or do drawdown multiples also misfire on low-drawdown strategies and on post-publication splits?

**Result.** Stratifying the 249 strategies by backtest maximum drawdown shows that drawdown multiples break down at both ends of the distribution (Table 2 and Figure 2). At the high end, 111 of the 249 strategies (44.6%) have $D_{\text{BT}} \ge 33.3\%$, which makes $3.0 \times D_{\text{BT}} \ge 100\%$ mathematically unreachable without leverage. Of those, 49 strategies (19.7% of the library) have $D_{\text{BT}} \ge 66.7\%$, making even $1.5 \times D_{\text{BT}}$ unreachable. Across the 111 high-drawdown strategies, `DD-3.0x` detects 0.0% of breaks and `DD-1.5x` detects 5.4%, whereas `SPRT` detects 75.7% (2.34 years, 5.4% false kills) and `Reset-SPRT` detects 89.2% (1.89 years, 0.0% false kills on strong strategies).

**Figure 2.** Surviving-strategy false-kill rate in the low-drawdown stratum ($D_{\text{BT}} < 20\%$, $n = 103$) beside broken-strategy detection rate in the high-drawdown stratum ($D_{\text{BT}} \ge 33.3\%$, $n = 111$).

![Low-drawdown false kills versus high-drawdown detection across five retirement rules](media/drawdown_strata.svg)

**Table 2.** Stratified library results for low-drawdown ($D_{\text{BT}} < 20\%$), high-drawdown ($D_{\text{BT}} \ge 33.3\%$), and source-date out-of-sample ($n = 147$) cohorts. The reachable-3x subsample ($D_{\text{BT}} < 33.3\%$) appears in Table B1.

| Cohort | Rule | Detect broken | Med yr | False kill (surv) | False kill (strong) | Rec HWM |
| --- | --- | --- | --- | --- | --- | --- |
| DD < 20% (n=103) | DD-1.5x | 53.5% | 5.20 | 50.0% | 59.1% | 69.8% |
| DD < 20% (n=103) | DD-3.0x | 23.3% | 8.52 | 10.0% | 11.4% | 50.0% |
| DD < 20% (n=103) | PSR-break | 72.1% | 2.37 | 13.3% | 6.8% | 71.8% |
| DD < 20% (n=103) | SPRT | 16.3% | 9.01 | 5.0% | 2.3% | 50.0% |
| DD < 20% (n=103) | Reset-SPRT | 34.9% | 8.76 | 16.7% | 13.6% | 52.0% |
| DD >= 33% (n=111) | DD-1.5x | 5.4% | 3.84 | 2.7% | 2.9% | 25.0% |
| DD >= 33% (n=111) | DD-3.0x | 0.0% | -- | 0.0% | 0.0% | 0.0% |
| DD >= 33% (n=111) | PSR-break | 91.9% | 1.11 | 32.4% | 22.9% | 36.2% |
| DD >= 33% (n=111) | SPRT | 75.7% | 2.34 | 5.4% | 0.0% | 12.5% |
| DD >= 33% (n=111) | Reset-SPRT | 89.2% | 1.89 | 31.1% | 0.0% | 16.1% |
| Source OOS (n=147) | DD-1.5x | 29.4% | 4.48 | 25.7% | 26.1% | 82.0% |
| Source OOS (n=147) | DD-3.0x | 11.8% | 6.76 | 4.4% | 2.9% | 55.6% |
| Source OOS (n=147) | PSR-break | 85.3% | 0.66 | 15.0% | 7.2% | 71.7% |
| Source OOS (n=147) | SPRT | 47.1% | 3.86 | 3.5% | 1.5% | 40.0% |
| Source OOS (n=147) | Reset-SPRT | 61.8% | 4.27 | 18.6% | 10.1% | 42.9% |

At the low end ($D_{\text{BT}} < 20\%$, $n = 103$), `DD-1.5x` fails in the opposite direction. Because a small backtest drawdown sets a hair-trigger forward threshold, `DD-1.5x` falsely kills 50.0% of surviving strategies and 59.1% of strong strategies, barely better than tossing a coin against its 53.5% detection rate on broken strategies. Nearly seven in ten (69.8%) of its flags later reach a new high-water mark. Even on the 138 strategies where both multiples are reachable ($D_{\text{BT}} < 33.3\%$), `DD-3.0x` catches only 21.7% of breaks in 8.52 years (Appendix B). On the independent 147-strategy post-publication split, the ranking stays the same: `SPRT` catches 47.1% of breaks with 3.5% survivor false kills and 1.5% strong false kills, whereas `DD-1.5x` catches 29.4% with 25.7% survivor false kills and an 82.0% recovery rate.

## How do the rules behave under known edge breaks and volatility spikes?

**Question.** When we fix the true underlying edge and break date in simulation, how do the six rules separate genuine edge collapse from intact edges, mid-life breaks, and pure volatility expansions?

**Result.** The 6,000-path simulation isolates the exact mechanism behind every library result (Table 3 and Figure 3). When a strategy's true edge remains fully intact ($S_{\text{fwd}} = 1.0$), `DD-1.5x` still falsely kills 29.6% of strategies over 10 years, and 80.1% of those killed strategies go on to make a new high. Under normal 50% post-publication decay ($S_{\text{fwd}} = 0.5$), `DD-1.5x` falsely kills 57.6% of profitable strategies, compared with 11.7% for `SPRT` and 6.5% for `DD-3.0x`. Monthly `PSR-break` and `PSR-zero` also misfire on intact edges (14.5% and 8.1% false kills) with median trigger times of just 0.25 and 0.17 years (2 to 3 months). Repeated peeking catches early noise, and 98.6% to 98.8% of those early flags later reach a new equity high.

**Figure 3.** False-kill rate under a 1.5× volatility spike with fat tails ($t_4$) and intact edge ($S = 1.0$), beside detection rate after a year-2 structural break ($S = 1.0 \to -0.5$), across 1,000 synthetic 10-year paths per scenario.

![Volatility-spike false kills versus year-2 structural break detection in Monte Carlo simulation](media/sim_regimes.svg)

**Table 3.** Controlled Monte Carlo results (1,000 daily paths per scenario, 5-year backtest at $S_{\text{BT}} = 1.0$, 10-year forward horizon). `Delay` is median years after the break (or after start for intact scenarios).

| Scenario | Rule | Flag rate | 95% CI | Med delay (yr) | Rec HWM |
| --- | --- | --- | --- | --- | --- |
| Intact full (S=1.0) | DD-1.5x | 29.6% | [26.9%, 32.5%] | 4.49 | 80.1% |
| Intact full (S=1.0) | DD-3.0x | 0.6% | [0.3%, 1.3%] | 4.53 | 50.0% |
| Intact full (S=1.0) | PSR-break | 14.5% | [12.4%, 16.8%] | 0.25 | 98.6% |
| Intact full (S=1.0) | PSR-zero | 8.1% | [6.6%, 10.0%] | 0.17 | 98.8% |
| Intact full (S=1.0) | SPRT | 0.6% | [0.3%, 1.3%] | 1.92 | 66.7% |
| Intact full (S=1.0) | Reset-SPRT | 5.1% | [3.9%, 6.6%] | 6.17 | 51.0% |
| Break at yr 2 (1.0 -> -0.5) | DD-1.5x | 96.0% | [94.6%, 97.0%] | 1.89 | 9.4% |
| Break at yr 2 (1.0 -> -0.5) | DD-3.0x | 56.0% | [52.9%, 59.1%] | 4.44 | 0.5% |
| Break at yr 2 (1.0 -> -0.5) | PSR-break | 80.9% | [78.3%, 83.2%] | 4.25 | 16.2% |
| Break at yr 2 (1.0 -> -0.5) | PSR-zero | 28.4% | [25.7%, 31.3%] | 5.25 | 28.5% |
| Break at yr 2 (1.0 -> -0.5) | SPRT | 73.5% | [70.7%, 76.1%] | 4.67 | 0.5% |
| Break at yr 2 (1.0 -> -0.5) | Reset-SPRT | 97.5% | [96.3%, 98.3%] | 2.83 | 2.3% |
| Vol spike 1.5x + t4 (intact) | DD-1.5x | 62.9% | [59.9%, 65.8%] | 2.90 | 93.0% |
| Vol spike 1.5x + t4 (intact) | DD-3.0x | 7.3% | [5.9%, 9.1%] | 5.23 | 67.1% |
| Vol spike 1.5x + t4 (intact) | PSR-break | 12.3% | [10.4%, 14.5%] | 0.25 | 99.2% |
| Vol spike 1.5x + t4 (intact) | SPRT | 0.6% | [0.3%, 1.3%] | 2.17 | 83.3% |
| Vol spike 1.5x + t4 (intact) | Reset-SPRT | 5.8% | [4.5%, 7.4%] | 6.12 | 55.2% |

Two stress scenarios reveal the decisive structural contrast between cumulative rules and resetting rules. Under a 1.5× volatility spike with fat tails ($t_4$) and no loss of Sharpe ratio, `DD-1.5x` falsely kills 62.9% of intact strategies (with 93.0% later recovering), because dollar drawdown scales linearly with volatility. Because `SPRT` and `Reset-SPRT` divide by realized sample standard deviation $\hat{\sigma}_n$, their false-kill rates stay at 0.6% and 5.8%, at least an elevenfold reduction relative to `DD-1.5x`. Conversely, when a strategy earns $S = 1.0$ for two years and then breaks to $S = -0.5$, cumulative `SPRT` takes a median of 4.67 years after the break to fire (73.5% detection). `PSR-break` takes 4.25 years (80.9%) because the first two years banked a large positive cushion. `Reset-SPRT` eliminates that inertia: by reflecting the log-likelihood ratio at zero, it detects 97.5% of year-2 breaks in a median of 2.83 years, matching `DD-1.5x`'s 96.0% detection while cutting its volatility-spike false kills from 62.9% to 5.8%.

## Discussion

Together, the library evidence and the controlled simulations answer why splitting a desk into 1.5× drawdown for live books and 3.0× drawdown for paper books falls short on both sides. On paper books, the goal of letting a strategy run longer to build a clean failure record is sound, but 3.0× backtest drawdown is the wrong instrument. Nearly half the library (44.6%) has backtest drawdowns above 33.3%, where 3.0× exceeds 100% and can never trigger. Even where 3.0× is reachable, it catches only 21.7% of broken strategies over a median of 8.52 years. Cumulative `SPRT` achieves the paper-book objective far more cleanly. It holds survivor false kills to 5.4% on the library (0.6% on intact simulations) while catching 3.6× as many broken strategies as `DD-3.0x` (43.4% versus 12.0%) in less than one-third the time (2.71 versus 8.52 years).

On live books, 1.5× backtest drawdown suffers from two flaws predicted by Magdon-Ismail and Atiya (2004) and Grossman and Zhou (1993). First, because drawdown scales with both volatility and time, a strategy that enjoyed a calm backtest ($D_{\text{BT}} < 20\%$) suffers a 50.0% false-kill rate in normal forward trading. Any 1.5× volatility expansion also triggers a 62.9% false-kill rate even when the strategy's Sharpe ratio stays constant. Second, the one genuine advantage of a drawdown multiple—its automatic reset at every new equity high, which catches mid-life breaks faster than cumulative tests—can be achieved without volatility sensitivity by reflecting Wald's log-likelihood ratio at zero (`Reset-SPRT`).

Unadjusted monthly PSR floors (`PSR-break` and `PSR-zero`) also fail as standalone retirement triggers. Although López de Prado et al. (2026) rightly propose PSR for live diagnostics, checking a fixed-sample test every month causes severe early-peeking errors: in our intact-edge simulation, 98.6% to 98.8% of early PSR flags occurred within the first few months and later recovered to new highs. On the real library, `PSR-break` produced the lowest mean stopped Sharpe ratio (0.066 versus 0.175 buy-and-hold) because it liquidated healthy strategies during early drawdowns. PSR remains informative as a point-in-time diagnostic on a tearsheet, but retirement decisions require sequential error control.

A practical two-tier policy follows directly from these measurements. Paper books should use cumulative `SPRT` ($\Lambda_n \le -1.56$ at $S_{\text{plan}} = S_{\text{BT}} / 2$, checked monthly after 20 observations) so they accumulate clean failure histories with minimal false kills. Live books should use `Reset-SPRT` ($C_k \le -1.56$) as their statistical retirement trigger, optionally paired with a volatility-scaled drawdown alert solely for operational review rather than automatic liquidation.

## Limitations

- **Realized forward Sharpe is noisy.** On the 249-strategy library, labelling a strategy "broken" ($S_{\text{fwd}} \le 0$) or "surviving" ($S_{\text{fwd}} > 0$) relies on finite forward samples of 5 to 18 years rather than the unobservable true drift. Experiment 3 addresses this by testing known ground-truth regimes.
- **No leverage or stop-and-reenter.** Unlevered strategies cannot lose more than 100%, which caps drawdown multiples on high-drawdown strategies. We also evaluate permanent retirement to Treasury bills rather than temporary stops with re-entry rules.
- **Plug-in variance in SPRT.** Following `open_familyoffice/sizing/sprt.py`, `SPRT` and `Reset-SPRT` plug the running sample variance into Wald's normal-mean log-likelihood ratio, which sits outside Wald's (1945) exact known-variance guarantee. Our simulation measures the actual error rates directly.
- **Fixed planned decay.** We set $S_{\text{plan}} = S_{\text{BT}} / 2$ across all strategies. Strategies with stronger or weaker expected decay will shift the speed-versus-precision balance of `SPRT`, `Reset-SPRT`, and `PSR-break`.
- **No portfolio-level correlation.** We retire each strategy independently. Retiring correlated sleeves inside a multi-strategy portfolio may interact with portfolio diversification and risk budgeting.

## Conclusion

Fixed multiples of backtest maximum drawdown are poorly calibrated retirement rules. On 249 real strategies, 1.5× drawdown catches only 32.5% of broken strategies while falsely killing 21.7% of survivors (and 50.0% of low-drawdown survivors), with 65.1% of flagged strategies later reaching a new high. Meanwhile, 3.0× drawdown is unreachable for 44.6% of the library and misses 88.0% of breaks. Monthly PSR floors detect breaks rapidly but suffer from repeated-peeking false kills in the first few months. Wald's sequential probability ratio test dominates 1.5× drawdown on every real-library metric, and reflecting its log-likelihood ratio at zero (`Reset-SPRT`) eliminates mid-life banked-profit inertia while remaining immune to pure volatility spikes. Paper books should adopt cumulative `SPRT`, and live books should adopt `Reset-SPRT`.

## References

- Bailey, D. H., & López de Prado, M. (2012). *The Sharpe ratio efficient frontier*. Journal of Risk, 15(2), 3–44. [risk.net](https://www.risk.net/journal-risk/2223785/sharpe-ratio-efficient-frontier).
- Falck, A., Rej, A., & Thesmar, D. (2022). *When do systematic strategies decay?* Quantitative Finance, 22(11), 1955–1969. [doi.org/10.1080/14697688.2022.2098810](https://doi.org/10.1080/14697688.2022.2098810).
- Grossman, S. J., & Zhou, Z. (1993). *Optimal investment strategies for controlling drawdowns*. Mathematical Finance, 3(3), 241–276. [doi.org/10.1111/j.1467-9965.1993.tb00044.x](https://doi.org/10.1111/j.1467-9965.1993.tb00044.x).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- López de Prado, M., Lipton, A., & Zoonekynd, V. (2026). *How to use the Sharpe ratio* (ADIA Lab Research Paper Series, No. 19). [SSRN 5520741](https://ssrn.com/abstract=5520741).
- Magdon-Ismail, M., & Atiya, A. F. (2004). *Maximum drawdown*. Risk, 17(10). [SSRN 874069](https://ssrn.com/abstract=874069).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* The Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Wald, A. (1945). *Sequential tests of statistical hypotheses*. The Annals of Mathematical Statistics, 16(2), 117–186. [doi.org/10.1214/aoms/1177731118](https://doi.org/10.1214/aoms/1177731118).
- Wiecki, T., Campbell, A., Lent, J., & Stauth, J. (2016). *All that glitters is not gold: Comparing backtest and out-of-sample performance on a large cohort of trading algorithms* (Working paper). Quantopian. [SSRN 2745220](https://ssrn.com/abstract=2745220).

## Appendices

### Appendix A: Reproduce

Every number and figure in this paper reproduces deterministically (seed `3046`) from the recorded backtest files in `backtests/`:

```bash
uv run python scripts/retirement_rules_study.py
uv run python scripts/paper_figures.py
```

The first command writes `papers/strategy-retirement-rules/results.jsonl`. The second renders the three SVGs in `papers/strategy-retirement-rules/media/` through `scripts/retirement_rules_figures.py`.

The maintainer posed the research question. Antigravity (Gemini) designed the experiments, wrote the study and figure scripts, and drafted this paper. A fresh review agent verified the citations, numbers, and prose against `results.jsonl` and `docs/literature/`.

### Appendix B: Additional cohort and simulation tables

**Table B1.** Reachable-3x library subsample ($D_{\text{BT}} < 33.3\%$, $n = 138$: 46 broken, 92 surviving, 65 strong) and remaining Monte Carlo scenarios (`intact_half`, `break_t0_zero`, `break_t0_neg`).

| Cohort / Scenario | Rule | Detect / Flag | Med yr | False kill (surv) | Rec HWM |
| --- | --- | --- | --- | --- | --- |
| DD < 33.3% (n=138) | DD-1.5x | 54.4% | 5.20 | 37.0% | 67.8% |
| DD < 33.3% (n=138) | DD-3.0x | 21.7% | 8.52 | 6.5% | 50.0% |
| DD < 33.3% (n=138) | PSR-break | 69.6% | 2.37 | 15.2% | 73.9% |
| DD < 33.3% (n=138) | PSR-zero | 26.1% | 0.88 | 8.7% | 85.0% |
| DD < 33.3% (n=138) | SPRT | 17.4% | 9.01 | 5.4% | 53.8% |
| DD < 33.3% (n=138) | Reset-SPRT | 34.8% | 8.72 | 15.2% | 56.7% |
| MC `intact_half` (S=0.5) | DD-1.5x | 57.6% | 3.97 | -- | 63.2% |
| MC `intact_half` (S=0.5) | DD-3.0x | 6.5% | 5.69 | -- | 29.2% |
| MC `intact_half` (S=0.5) | PSR-break | 36.4% | 0.67 | -- | 79.4% |
| MC `intact_half` (S=0.5) | SPRT | 11.7% | 5.00 | -- | 35.9% |
| MC `intact_half` (S=0.5) | Reset-SPRT | 34.4% | 6.00 | -- | 39.5% |
| MC `break_t0_zero` (S=0.0) | DD-1.5x | 81.9% | 2.94 | -- | 31.4% |
| MC `break_t0_zero` (S=0.0) | DD-3.0x | 28.1% | 6.03 | -- | 7.1% |
| MC `break_t0_zero` (S=0.0) | PSR-break | 73.5% | 1.42 | -- | 42.4% |
| MC `break_t0_zero` (S=0.0) | SPRT | 56.3% | 5.00 | -- | 10.1% |
| MC `break_t0_zero` (S=0.0) | Reset-SPRT | 76.3% | 4.67 | -- | 14.0% |
| MC `break_t0_neg` (S=-0.5) | DD-1.5x | 97.4% | 2.24 | -- | 8.0% |
| MC `break_t0_neg` (S=-0.5) | DD-3.0x | 67.2% | 5.52 | -- | 0.6% |
| MC `break_t0_neg` (S=-0.5) | PSR-break | 97.9% | 1.17 | -- | 19.0% |
| MC `break_t0_neg` (S=-0.5) | SPRT | 95.5% | 3.58 | -- | 1.9% |
| MC `break_t0_neg` (S=-0.5) | Reset-SPRT | 98.9% | 3.25 | -- | 3.3% |

## Addenda

### 2026-12-23

**The returns are before UK tax on gains and dividends (#3964).** The Method (*Terms and setup*) says that the harness evaluates each strategy net of UK tax. The harness applies that tax only to the excess over a benchmark, as in the verdict's check. This study reads the return series of each backtest record, which is net of spreads, commissions and financing and before that tax. One tax is in the returns. Each dividend is net of the tax withheld at source, which is 15% on a US dividend for a UK holder.

No number in this paper changes. The backtest half and the forward half of each strategy have the same basis, so the comparison of the rules holds as it stands. The paper does not test whether tax would change the ranking of the rules.
