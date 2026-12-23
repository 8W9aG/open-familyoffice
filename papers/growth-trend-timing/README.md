# Does Growth-Trend Timing Survive Multiple-Testing Corrections?

Growth-Trend Timing switches between the S&P 500 exchange-traded fund `SPY` and cash by activating a 10-month moving-average trend filter only when real retail sales or industrial production contract year on year. We audit a 1995 to 2026 tearsheet of this rule across point-in-time macroeconomic vintages, Treasury-bill remuneration, multiple-testing corrections up to 10,000 trials, and crisis dependence. Using revised macroeconomic series and unremunerated cash reproduces the tearsheet's 11.5% annual return (11.6% in our replication) and −31.6% maximum drawdown. Replacing revised series with real-time ALFRED vintages flips 9 of 383 monthly positions and lifts the out-of-sample (2019 to 2026) annual return from 12.1% to 17.1% (monthly excess Sharpe ratio 0.96 versus 0.67). Despite this point-in-time lift, the strategy fails both the Deflated Sharpe Ratio (DSR) and Romano–Wolf StepM once a researcher counts hundreds or thousands of trials. Under the cross-sectional Sharpe-ratio variance of this repository's 817 recorded backtests ($V = 0.641$), GTT's DSR falls to 0.013 at 10 trials and 0.000 at 76 or more trials for both total excess returns and beta-adjusted timing alpha. Even under the narrow variance of a 72-variant macro-trend grid, GTT's alpha DSR falls below 0.95 at 76 trials (0.944) and reaches 0.705 at 10,000 trials. Studentized StepM on timing alpha rejects the null within the 72-variant grid ($p = 0.001$), but fails at 500 trials ($p = 0.156$), 1,000 trials ($p = 0.420$), and 5,000 trials ($p = 0.855$). Out of sample, StepM rejects zero of 69 active variants ($p = 0.552$). Finally, excluding the four years of 2001 to 2002 and 2008 to 2009 leaves GTT's Sharpe ratio (0.94) statistically indistinguishable from `SPY` buy-and-hold (0.91, Ledoit–Wolf $p = 0.703$). In this repository's official harness, UK capital-gains tax removes its full-sample Sharpe lead (verdict: `candidate`).

**Status:** Published 2026-12-22. Changes since are in the addenda at the end.

## Introduction

Tactical equity timing rules face a well-known tension between crisis protection and false exits. A 10-month moving-average filter avoids severe bear markets (Faber, 2007), yet an unconditioned price filter can exit during ordinary corrections inside economic expansions and pay whipsaw costs when prices recover. Growth-Trend Timing, introduced by Philosophical Economics in 2016 and restated by Allocate Smartly in 2019, addresses this whipsaw problem with a macroeconomic gate. It tracks two monthly real-activity series: Advance Real Retail and Food Services Sales (`RRSFS`) and the Industrial Production Index (`INDPRO`). When both indicators expand year on year, the rule ignores equity drawdowns and stays fully invested in `SPY`. Only when at least one indicator contracts year on year does the 10-month moving average activate and move the portfolio to cash if `SPY` closes below its average.

Practitioners who test many timing rules face a sharper statistical question than whether one backtest looks attractive in isolation. When a researcher tests hundreds or thousands of candidate rules before presenting one tearsheet, selection bias inflates the observed Sharpe ratio (Bailey & López de Prado, 2014) and distorts standard $t$-statistics (Romano & Wolf, 2005). Standard tearsheets rarely count the full search, often omit Treasury-bill remuneration on idle cash, and commonly read today's revised macroeconomic series rather than the figures actually published at each month-end. Earlier studies in this repository tested single-strategy timing controls ([Regime Timing That Random Timing Beats](../regime-gates-random/README.md)) and portfolio regime switches ([Regime Switches That Static Mixes Beat](../regime-switching-portfolios/README.md)). Neither study audited a widely replicated macro-gated equity timing rule across both real-time ALFRED vintages and large-scale multiple-testing sweeps.

The contributions of this paper are these:

- An exact replication and audit of the 1995 to 2026 Growth-Trend Timing tearsheet, separating the effects of unremunerated cash, raw versus excess-over-bills Sharpe ratios, and real-time ALFRED vintages across all 383 monthly decisions.
- A Deflated Sharpe Ratio audit of total excess returns and beta-adjusted timing alpha over `SPY`, across 2 to 10,000 trials under both a narrow 72-variant grid variance and the empirical variance of 817 recorded strategies in this repository.
- A Romano–Wolf studentized StepM, Hansen Superior Predictive Ability ($\text{SPA}_c$), and Combinatorially Symmetric Cross-Validation Probability of Backtest Overfitting (PBO) evaluation of the 72-variant family, extended to 5,000 trials and tested out of sample on 2019 to 2026.
- A regime and crisis-concentration audit combining Ledoit–Wolf paired Sharpe-difference tests, 359 circular-shift timing placebos, an out-of-crisis subsample excluding 2001 to 2002 and 2008 to 2009, and an official after-tax harness run of [`spy-growth-trend-timing`](../../registry/strategies/spy-growth-trend-timing.md).

This paper bears on research question 1 in [`docs/research-questions.md`](../../docs/research-questions.md), on how to evaluate strategies and portfolios under realistic data, costs, tax, and multiple-testing controls.

## Related work

Multiple-testing corrections for trading strategies fall into two complementary families. Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) introduce the Deflated Sharpe Ratio (DSR), which computes the probabilistic Sharpe ratio against an analytical hurdle equal to the expected maximum Sharpe ratio of $N$ zero-skill trials with cross-sectional variance $V$. López de Prado et al. (2026, [review](../../docs/literature/how-to-use-the-sharpe-ratio.md)) refine the sampling variance of the Sharpe-ratio estimator to incorporate lag-1 return autocorrelation alongside skewness and kurtosis. In this repository, DSR combines the 2014 expected-maximum hurdle with the 2026 lag-1 autocorrelation variance for the probabilistic Sharpe ratio, rather than the 2026 revised DSR that drops the selected strategy's own moments. Bailey et al. (2017, [review](../../docs/literature/probability-of-backtest-overfitting.md)) complement analytical deflation with Combinatorially Symmetric Cross-Validation (CSCV), estimating the Probability of Backtest Overfitting (PBO) as the share of balanced time-block splits in which the in-sample winner falls below the out-of-sample median.

Resampling-based multiple-testing procedures avoid parametric normality assumptions by preserving the cross-sectional correlation structure of the strategy matrix. Hansen (2005, [review](../../docs/literature/reality-check-and-spa.md)) improves on White's Reality Check with the consistent Superior Predictive Ability ($\text{SPA}_c$) test. Whereas White's Reality Check recentres every model to zero, $\text{SPA}_c$ leaves clearly inferior models at their negative sample mean so they do not dilute statistical power. Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) extend this framework with studentized stepwise multiple testing (StepM), controlling the family-wise error rate (FWER) through a circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) with heteroskedasticity- and autocorrelation-consistent standard errors (Newey & West, 1987, [review](../../docs/literature/newey-west-hac.md)). Romano and Wolf (2005) also note that FWER control grows strict when the number of hypotheses is very large, where false discovery rate control is an alternative. For pairwise comparisons against a benchmark, Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) establish that a studentized circular-block-bootstrap test of Sharpe-ratio differences maintains nominal size under fat tails and serial dependence where parametric tests fail.

On the substantive asset-allocation side, Faber (2007) popularises the 10-month simple moving average on U.S. equities as a monthly drawdown-reduction rule. Growth-Trend Timing modifies that rule by adding a real-activity recession gate so that the moving average acts only during macroeconomic contractions. Our study tests whether that modification delivers statistically reliable timing alpha once we account for data revisions, equity beta, and large search counts.

## Method

**Terms and estimators.** The *excess return* in period $t$ is the strategy return less the three-month U.S. Treasury bill return (`DTB3`), $e_t = r_t - r_{f,t}$. The *Sharpe ratio* is the sample mean of excess returns divided by their sample standard deviation, annualised by $\sqrt{12}$ for monthly returns and $\sqrt{252}$ for daily returns. The *Sortino ratio* divides mean excess return by the root mean squared negative excess return below a target of zero. *Maximum drawdown* is the largest peak-to-trough percentage decline in compounded wealth. *Capital efficiency* is mean net profit divided by mean capital locked. *Turnover* is the sum of absolute weight changes per rebalance. *In-sample* denotes the period through 31 December 2018, ending at Allocate Smartly's restatement of the rules. *Out-of-sample* denotes 1 January 2019 through 21 December 2026 (96 months, 7.95 trading years). *Look-ahead bias* arises when a decision reads information not yet public at that timestamp, such as revised macroeconomic releases. *Data snooping* arises when a researcher searches the same historical dataset repeatedly to select a rule. *Paper trade* is the highest verdict in this repository's evaluation protocol. It requires a strategy to pass the look-ahead oracle, DSR, StepM on alpha, after-tax Sharpe excess over its benchmark, maximum drawdown, and minimum exposure checks.

**Growth-Trend Timing rule and data.** The universe consists of `SPY` (total-return adjusted close from Yahoo Finance, 29 January 1993 to 21 December 2026) and cash (`DTB3` from FRED). The two monthly macroeconomic series are Advance Real Retail and Food Services Sales (`RRSFS`) and the Industrial Production Index (`INDPRO`). ALFRED's real-time archive for `RRSFS` starts on 16 June 2001 and holds 498 vintages across 418 observation months from January 1992 to November 2026. ALFRED's archive for `INDPRO` starts on 27 January 1927. For months prior to ALFRED's earliest vintage of `RRSFS`, we apply this repository's median-release-lag estimator (`open_familyoffice.vintages.estimate`) to preserve causal publication timing. At each month-end trading day $t$ from 31 January 1995 through 30 November 2026 (383 monthly holding periods), let $g^{\mathrm{ret}}_t$ and $g^{\mathrm{ind}}_t$ denote the 12-month growth rates of `RRSFS` and `INDPRO` as visible at $t$. Let $\bar{P}_{t,10}$ denote the 10-month simple moving average of month-end `SPY` total-return closes. The recession indicator $I^{\mathrm{rec}}_t$ and target equity weight $w_t \in \{0, 1\}$ are

$$
I^{\mathrm{rec}}(t) = \mathbf{1}\!\left(g^{\mathrm{ret}}(t) < 0 \text{ or } g^{\mathrm{ind}}(t) < 0\right)
$$

and

$$
w_{t} = 1 - I^{\mathrm{rec}}(t) \cdot \mathbf{1}\!\left(P_{t} \le \bar{P}_{t,10}\right).
$$

Each switch incurs a 10 basis point one-way trading cost in the standalone audit, matching the tearsheet's cost assumption. In the official harness verification of `spy-growth-trend-timing`, the rule runs under Interactive Brokers commissions, estimated bid-ask spreads, `DTB3` bill remuneration, and UK capital-gains tax.

**Multiple-testing and timing controls.** To separate equity beta from timing skill, we compute each strategy's CAPM timing-alpha series on monthly excess returns over `SPY`:

$$
\alpha(k,t) = e_{k,t} - \hat{\beta}(k) e_{\mathrm{SPY},t}, \qquad \hat{\beta}(k) = \frac{\widehat{\mathrm{Cov}}(e_k, e_{\mathrm{SPY}})}{\widehat{\mathrm{Var}}(e_{\mathrm{SPY}})}.
$$

We construct a 72-variant macro-trend family grid. It crosses four macro gates (`RRSFS` or `INDPRO`, `RRSFS` and `INDPRO`, `RRSFS` alone, `INDPRO` alone), two growth lookbacks (6 and 12 months), four moving averages (6, 8, 10, and 12 months), and two release lags (0 and 1 extra month). We add four pure price-trend rules (6 to 12 months) and four macro-only rules without a trend filter. All 72 variants use strict ALFRED point-in-time data and `DTB3` cash remuneration. For DSR (Bailey & López de Prado, 2014), we evaluate the expected maximum zero-skill Sharpe ratio

$$
\mathrm{SR}_0(N, V) = \sqrt{V}\left[(1 - \gamma)\,\Phi^{-1}\!\left(1 - \frac{1}{N}\right) + \gamma\,\Phi^{-1}\!\left(1 - \frac{1}{N e}\right)\right]
$$

where $\gamma \approx 0.5772$ is the Euler–Mascheroni constant and $\Phi^{-1}$ is the standard normal quantile function. We evaluate $\mathrm{SR}_0$ across $N \in \{2, 5, \dots, 10{,}000\}$ under two empirical variances: the narrow 72-variant grid variance ($V_{\mathrm{grid}}$) and the broad cross-sectional variance of all 817 recorded backtests in this repository ($V_{\mathrm{lib}} = 0.641$ annualised, $\mathrm{SD} = 0.801$). We then compute the probabilistic Sharpe ratio against $\mathrm{SR}_0$ using López de Prado et al.'s (2026) lag-1 autocorrelation variance. For StepM (Romano & Wolf, 2005), we run a circular block bootstrap (block length 5 months, Newey–West Bartlett lags 5, 2,000 replicates, seed 42). We scale the trial pool from $N = 76$ to $N = 5{,}000$ by adding demeaned circular-block-bootstrapped zero-alpha draws from the grid. For CSCV PBO (Bailey et al., 2017), we partition the 383 months into $S = 16$ contiguous blocks (12,870 splits). Finally, we test timing against all 359 non-trivial circular shifts of GTT's exact monthly weight path (excluding shifts within 12 months of zero).

**Animated figure.** Figure 1 reveals the four DSR curves sequentially so that the reader sees how broad-library variance collapses DSR before comparing it against the narrow-grid alpha and beta-contaminated excess curves.

## Does point-in-time data change the Growth-Trend Timing tearsheet?

Our replication on revised macroeconomic series with unremunerated cash closely matches the submitted tearsheet, showing that our implementation reproduces the author's rule. Over 1995 to 2026, `gtt_revised_zero_cash` earns an annualised return of 11.62% with 15.23% daily volatility, a −31.6% maximum drawdown, and 87.6% time in market, against the tearsheet's 11.51% return, 15.22% volatility, −31.60% drawdown, and 87% exposure (Table 1). In the 2019 to 2026 out-of-sample window, revised GTT with zero cash earns 11.89% a year with a −24.8% maximum drawdown and 91.8% exposure, matching the tearsheet's −24.8% drawdown and 92% exposure.

**Table 1.** Replication, point-in-time ALFRED audit, and baseline comparison (1995–2026 full sample, 1995–2018 in-sample, 2019–2026 out-of-sample, 10 bps cost). Daily compounded wealth yields CAGR, daily volatility, and maximum drawdown. Monthly excess returns over `DTB3` yield annualised Excess SR and CAPM alpha with Newey–West $t$-statistics (5 lags).

| Strategy | Window | CAGR | Vol | Excess SR (m) | Max DD | Exposure | Alpha (ann.) | Alpha $t$ |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GTT revised, 0% cash | Full | 11.62% | 15.23% | 0.75 | −31.6% | 87.6% | +3.02% | +2.49 |
| GTT revised, T-bills | Full | 11.84% | 15.23% | 0.77 | −29.2% | 87.6% | +3.23% | +2.65 |
| GTT ALFRED PIT, T-bills | Full | 13.28% | 15.31% | 0.86 | −29.2% | 88.3% | +4.31% | +3.78 |
| Faber 10m SMA, T-bills | Full | 10.01% | 13.05% | 0.72 | −24.5% | 78.4% | +3.08% | +2.20 |
| Macro-only PIT, T-bills | Full | 10.77% | 14.18% | 0.73 | −24.6% | 71.9% | +3.03% | +2.21 |
| SPY buy-and-hold | Full | 10.90% | 18.98% | 0.61 | −55.2% | 100.0% | 0.00% | 0.00 |
| SPY 88.3% matched | Full | 10.08% | 16.75% | 0.61 | −50.1% | 88.3% | 0.00% | 0.00 |
| GTT revised, T-bills | OOS | 12.07% | 15.86% | 0.67 | −24.8% | 91.8% | −0.79% | −0.42 |
| GTT ALFRED PIT, T-bills | OOS | 17.07% | 15.96% | 0.96 | −21.3% | 92.7% | +3.09% | +2.09 |
| Faber 10m SMA, T-bills | OOS | 8.73% | 13.02% | 0.53 | −24.5% | 80.1% | −0.69% | −0.25 |
| SPY buy-and-hold | OOS | 16.11% | 19.35% | 0.83 | −33.7% | 100.0% | 0.00% | 0.00 |

The audit reveals two material discrepancies in the tearsheet. First, the tearsheet holds unremunerated 0% cash and reports raw Sharpe ratios without subtracting the risk-free rate. That convention inflates its headline full-sample Sharpe ratio (0.76 on page 1, and 0.80 in our daily replication) relative to the proper daily excess-over-bills Sharpe ratio of 0.64. Remunerating idle cash at `DTB3` lifts full-sample CAGR by 0.22 percentage points to 11.84% and reduces maximum drawdown from −31.6% to −29.2%. Second, replacing revised FRED series with real-time ALFRED vintages flips the recession flag in 35 of 383 months and flips the actual equity-versus-cash position in 9 months. Those nine flips fall in August and September 2015, January and May 2019, March 2020, May through July 2022, and October 2023 (Appendix B).

Unexpectedly, point-in-time data substantially improves GTT rather than degrading it. On revised data, subsequent benchmark revisions lifted `RRSFS` year-on-year growth in May through July 2022 slightly above zero (+0.20% to +0.61%), keeping the revised backtest invested through the 2022 bear market. In real time, ALFRED vintages reported negative growth (−0.03% to −0.53%) and moved GTT to Treasury bills. Conversely, in March 2020, real-time `INDPRO` growth was still marginally positive (+0.04%), keeping ALFRED GTT invested for the April 2020 rebound while the revised backtest exited. These nine boundary flips add 5.00 percentage points per year to out-of-sample CAGR (17.07% versus 12.07%) and flip out-of-sample CAPM alpha from −0.79% ($t = -0.42$) to +3.09% ($t = +2.09$). Rather than proving robustness, however, a 5-percentage-point annual return swing driven by single-digit flips within $\pm 0.5\%$ of a zero threshold demonstrates extreme sensitivity to macroeconomic revision noise.

## Does Growth-Trend Timing survive the Deflated Sharpe Ratio?

Because the user evaluated thousands of candidate backtests, the decisive question is whether GTT's Sharpe ratio exceeds the expected maximum of $N$ zero-skill trials. Even using the stronger ALFRED point-in-time series (monthly excess Sharpe 0.858, CAPM alpha Sharpe 0.656 over 383 months), GTT fails the 0.95 DSR threshold once we apply realistic trial counts and cross-sectional variance (Figure 1, Table 2).

![Figure 1. Deflated Sharpe ratio of Growth-Trend Timing across trial counts from 2 to 10,000.](media/dsr_decay.svg)

**Figure 1.** Deflated Sharpe ratio (Bailey & López de Prado, 2014, with the lag-1 autocorrelation variance of López de Prado et al., 2026) of ALFRED point-in-time Growth-Trend Timing across $N = 2$ to $10{,}000$ trials on a logarithmic scale (1995–2026, 383 monthly observations). Under the empirical Sharpe-ratio variance of this repository's 817 recorded backtests ($V = 0.641$), both total excess return and CAPM alpha collapse below 0.02 by $N = 10$. Under the narrow 72-variant grid variance, CAPM alpha crosses below 0.95 at $N = 76$ (0.944) and falls to 0.705 at $N = 10{,}000$. Total excess return stays near 1.000 because every grid variant shares `SPY`'s equity risk premium.

**Table 2.** Deflated Sharpe ratio (DSR) and zero-skill expected maximum hurdle $\mathrm{SR}_0$ (annualised) for ALFRED point-in-time GTT across trial counts $N$, comparing broad-library variance ($V_{\mathrm{lib}} = 0.641$, from 817 recorded backtests) against narrow 72-variant grid variance ($V_{\mathrm{grid,ex}} = 0.0059$, $V_{\mathrm{grid,\alpha}} = 0.0205$).

| $N$ trials | $\mathrm{SR}_0$ (lib) | DSR excess (lib) | DSR alpha (lib) | $\mathrm{SR}_0$ (grid $\alpha$) | DSR alpha (grid) | DSR excess (grid) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 0.416 | 0.996 | 0.893 | 0.074 | 0.998 | 1.000 |
| 10 | 1.261 | 0.013 | 0.001 | 0.225 | 0.987 | 1.000 |
| 76 | 1.948 | 0.000 | 0.000 | 0.348 | 0.944 | 1.000 |
| 100 | 2.026 | 0.000 | 0.000 | 0.362 | 0.936 | 1.000 |
| 1,000 | 2.607 | 0.000 | 0.000 | 0.466 | 0.838 | 1.000 |
| 2,000 | 2.760 | 0.000 | 0.000 | 0.493 | 0.801 | 1.000 |
| 5,000 | 2.953 | 0.000 | 0.000 | 0.528 | 0.748 | 1.000 |
| 10,000 | 3.091 | 0.000 | 0.000 | 0.552 | 0.705 | 1.000 |

Table 2 highlights a critical methodological pitfall in applying DSR to long-only equity timing rules. Inside the 72-variant macro-trend grid, all strategies remain invested in `SPY` 72% to 95% of the time, so their total excess returns correlate strongly (effective independent trials $\hat{N}_{\mathrm{interp}} = 8.63$) and their cross-sectional Sharpe-ratio variance is tiny ($V_{\mathrm{grid,ex}} = 0.0059$ annualised). Plugging that narrow variance into a zero-benchmark DSR test yields $\mathrm{DSR} = 0.9997$ even at $N = 10{,}000$, because the test merely checks whether holding U.S. equities for 31 years beats Treasury bills. Once we remove `SPY` beta, the CAPM alpha series has higher dispersion ($V_{\mathrm{grid,\alpha}} = 0.0205$, $\hat{N}_{\mathrm{interp}} = 28.74$) and a lower Sharpe ratio (0.656). Even under this narrow grid variance, GTT's alpha DSR drops below the 0.95 candidate bar at $N = 76$ (0.944) and falls to 0.838 at $N = 1{,}000$ and 0.748 at $N = 5{,}000$. Under the empirical variance of a broad multi-strategy research program ($V_{\mathrm{lib}} = 0.641$ across 817 strategies), the expected maximum Sharpe ratio of 1,000 zero-skill trials reaches 2.607. That hurdle reduces GTT's DSR to 0.000 for both total excess return and timing alpha.

## Does Growth-Trend Timing survive StepM, SPA, and PBO?

Because DSR relies on an analytical extreme-value approximation that ignores the empirical correlation structure of the tested strategies, we next evaluate GTT with Romano and Wolf's (2005) studentized StepM, Hansen's (2005) $\text{SPA}_c$, and Bailey et al.'s (2017) CSCV PBO. Within the 72-variant macro-trend grid over the full 1995 to 2026 sample (383 months), GTT ranks 3rd of 72 on both excess Sharpe ratio (0.858 versus 0.881 for the best variant, `or_lb12_sma12_lag1`) and CAPM alpha Sharpe ratio (0.656 versus 0.697). On total excess returns over bills, all 72 variants pass StepM at 5% FWER ($p_{\mathrm{adj}} = 0.0005$, Hansen $\text{SPA}_c$ $p = 0.000$), again reflecting the shared equity risk premium. On beta-adjusted timing alpha over `SPY`, GTT achieves a Newey–West $t$-statistic of 3.78 and survives StepM within the 72-variant family ($p_{\mathrm{adj}} = 0.001$, Hansen $\text{SPA}_c$ $p = 0.0035$), with 18 of 72 variants rejected at 5% FWER and 27 at 10% FWER.

![Figure 2. Romano-Wolf StepM adjusted p-value for GTT CAPM alpha as the trial pool grows from 76 to 5,000.](media/stepm_scaling.svg)

**Figure 2.** Romano–Wolf studentized StepM adjusted one-sided $p$-values for ALFRED point-in-time GTT CAPM alpha over `SPY` ($t = 3.78$, 1995–2026, circular block bootstrap with block length 5 months and 5 Newey–West lags, seed 42). Zero-alpha bootstrap trials expand the pool from $N = 76$ to $N = 5{,}000$. The separate point at $M = 69$ shows the 2019–2026 out-of-sample window ($p_{\mathrm{adj}} = 0.552$).

**Table 3.** StepM adjusted one-sided $p$-values and family-wise error decisions for GTT CAPM alpha over `SPY` across expanding trial pools (1995–2026 full sample) and in the 2019–2026 out-of-sample window.

| Test scope | Pool size $N$ | NW $t$-stat | Unadjusted $p$ | StepM $p_{\mathrm{adj}}$ | Reject at 10% | Reject at 5% |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| Full sample (grid) | 72 | +3.78 | 0.0005 | 0.0010 | Yes | Yes |
| Full sample (scaled) | 76 | +3.78 | 0.0010 | 0.0040 | Yes | Yes |
| Full sample (scaled) | 250 | +3.78 | 0.0010 | 0.0519 | Yes | No |
| Full sample (scaled) | 500 | +3.78 | 0.0010 | 0.1558 | No | No |
| Full sample (scaled) | 1,000 | +3.78 | 0.0010 | 0.4196 | No | No |
| Full sample (scaled) | 2,000 | +3.78 | 0.0010 | 0.6573 | No | No |
| Full sample (scaled) | 5,000 | +3.78 | 0.0010 | 0.8551 | No | No |
| Out-of-sample 2019–2026 | 69 | +2.09 | 0.0095 | 0.5522 | No | No |

Scaling the search pool to match a researcher who ran hundreds or thousands of backtests reverses the full-sample StepM verdict (Figure 2, Table 3). At $N = 250$ trials, GTT's adjusted $p$-value rises to 0.052, failing the 5% FWER threshold. At $N = 500$ trials, $p_{\mathrm{adj}}$ reaches 0.156, failing both 5% and 10% FWER. At $N = 1{,}000$, $2{,}000$, and $5{,}000$ trials, the adjusted $p$-values climb to 0.420, 0.657, and 0.855. Two additional checks reinforce this fragility. First, in the 2019 to 2026 out-of-sample window (96 months), zero of the 69 active grid variants survive StepM on CAPM alpha (GTT $t = 2.09$, unadjusted $p = 0.0095$, StepM $p_{\mathrm{adj}} = 0.552$). Second, CSCV across 16 blocks (12,870 splits) yields a Probability of Backtest Overfitting of 41.2% on excess returns (median logit 0.30) and 37.1% on CAPM alpha (median logit 0.42). Even inside the 72-variant macro-trend family, the in-sample winner falls below the out-of-sample median in roughly two-fifths of balanced splits.

## Is the timing advantage broad, or concentrated in two crises?

To understand why GTT achieves a strong full-sample $t$-statistic ($3.78$) yet fails large-pool StepM, out-of-sample StepM, and pairwise Sharpe tests, we decompose its performance across market episodes, Ledoit–Wolf Sharpe-difference tests, and circular-shift timing placebos (Figure 3, Table 4).

![Figure 3. Regime Sharpe comparison (including Ex-2001-02 and 2008-09) and 359 circular-shift timing placebos.](media/regimes_and_shifts.svg)

**Figure 3.** Annualised monthly excess Sharpe ratio over three-month Treasury bills (`DTB3`, 1995–2026) for ALFRED point-in-time GTT, revised GTT, and `SPY` buy-and-hold across subsamples. The bottom row compares ALFRED GTT (0.86) against the 5th to 95th percentile (0.46 to 0.67, median 0.54) of all 359 non-trivial circular shifts of GTT's own monthly cash spells.

**Table 4.** Episode decomposition (annualised return and maximum drawdown) and Ledoit and Wolf (2008) paired Sharpe-difference tests (monthly excess returns, 2,000 circular-block-bootstrap replicates, block length 5, seed 42).

| Regime or test | GTT (PIT) | SPY | Faber 10m SMA | Gap ($\Delta\mathrm{SR}$) | Two-sided $p$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2000–2002 dot-com bust | −3.7% (−29.2%) | −14.6% (−47.5%) | −0.5% (−11.4%) | — | — |
| 2008–2009 financial crisis | +7.8% (−10.6%) | −10.6% (−52.3%) | +11.3% (−5.7%) | — | — |
| 2015–2018 industrial slowdown | +5.4% (−19.3%) | +7.1% (−19.3%) | +3.4% (−20.8%) | — | — |
| 2020 pandemic crash | +28.5% (−16.5%) | +18.3% (−33.7%) | +14.3% (−13.6%) | — | — |
| 2022–2023 inflation bear market | +0.7% (−21.3%) | +1.6% (−24.5%) | −6.6% (−24.5%) | — | — |
| 2024–2026 expansion | +16.9% (−18.8%) | +16.9% (−18.8%) | +11.3% (−11.9%) | — | — |
| Ledoit–Wolf vs. SPY (Full, 383 mo) | 0.86 | 0.61 | — | +0.253 ($\pm 0.122$) | 0.1069 |
| Ledoit–Wolf vs. SPY (OOS, 96 mo) | 0.96 | 0.83 | — | +0.132 ($\pm 0.153$) | 0.4543 |
| Ledoit–Wolf vs. Faber 10m (Full) | 0.86 | — | 0.72 | +0.141 ($\pm 0.094$) | 0.1389 |
| Ledoit–Wolf vs. Faber 10m (OOS) | 0.96 | — | 0.53 | +0.435 ($\pm 0.204$) | 0.0400 |
| Ex-2001–02 & 2008–09 (335 mo) | 0.94 | 0.91 | — | +0.024 | 0.7031 |

Three findings emerge from Table 4 and Figure 3. First, over the full 31-year sample, GTT's +0.253 monthly excess Sharpe advantage over `SPY` (and over 88.3%-exposure-matched `SPY`) does not reject equality at the 10% two-sided level under the Ledoit–Wolf studentized bootstrap ($p = 0.1069$). Its +0.141 full-sample Sharpe advantage over Faber's (2007) unconditioned 10-month moving average likewise fails to reach 10% significance ($p = 0.1389$), although GTT does outperform Faber out of sample (+0.435, $p = 0.040$) by avoiding whipsaw exits in 2020 to 2025.

Second, GTT beats all 359 circular shifts of its own cash spells on both Sharpe ratio (0.858 versus shift median 0.543 and 95th percentile 0.666, $p = 0.0028$) and monthly maximum drawdown (−25.4% versus shift median −50.8%, $p = 0.0028$). That placebo result shows that GTT's cash spells fell during genuine equity crashes rather than at random.

Third, however, almost the entire timing gain comes from just two historical episodes: the 2000 to 2002 dot-com bust (GTT −3.7%/yr versus `SPY` −14.6%/yr) and the 2008 to 2009 financial crisis (+7.8%/yr versus −10.6%/yr). Excluding the 48 recession months of 2001 to 2002 and 2008 to 2009 removes only 12.5% of the sample and leaves 335 months (27.9 years). Those 335 months cover the late-1990s bull market, the 2015–2016 slowdown, late 2018, the 2020 crash, 2022–2023 inflation, and 2024–2026. Across those 335 months, GTT's annualised excess Sharpe ratio is 0.938 against 0.914 for `SPY` ($\Delta\mathrm{SR} = +0.024$, Ledoit–Wolf $p = 0.703$). In statistical terms, GTT's macro-trend edge rests on an effective sample size of two prolonged recessionary bear markets.

Finally, running the exact ALFRED point-in-time rule through this repository's official `PROTOCOL_VERSION = 13` harness (`strategies/spy-growth-trend-timing.html`, 2 December 1993 to 21 December 2026, 8,319 trading days, IBKR commissions and spreads, UK capital-gains tax) produces the verdict `candidate`, not `paper trade`. Pre-tax net of IBKR costs, the harness records +12.8% a year (Sharpe +0.74, maximum drawdown −28.0%) against +10.3% (+0.53, −55.4%) for `SPY`. Yet realizing capital gains on each recession exit under UK tax hurts performance. It leaves GTT's monthly after-tax excess Sharpe ratio 0.0074 *below* buy-and-hold `SPY` (gap −0.0074, one-sided $p = 0.5532$), causing it to fail the `excess after costs and tax` gate.

## Discussion

Taken together, the four experiments give a clear and nuanced answer to the user's question. Growth-Trend Timing is not a purely spurious backtest in the narrow sense. Its economic logic—restricting trend-following exits to macroeconomic contractions—beat all 359 shifted versions of its own cash path ($p = 0.0028$), ranked 3rd in a 72-variant family, and survived StepM inside that narrow family over 1995 to 2026. Unlike many technical rules that collapse under point-in-time data, ALFRED vintages actually improved GTT's out-of-sample return by 5.0 percentage points a year.

Nevertheless, GTT does **not** survive multiple-testing deflation once a researcher's true search count reaches hundreds or thousands of trials. Both DSR (under broad-library variance or narrow-grid alpha variance) and studentized StepM (at $N \ge 500$) fail to reject the null hypothesis of luck. Three structural reasons explain this failure:

- **Small effective event count.** A monthly recession gate acts only during major contractions. Over 31 years, the United States experienced two protracted recessionary bear markets (2001–2002 and 2008–2009) and one short exogenous shock (2020). Two successful crisis exits cannot generate enough independent statistical information to clear a 1,000-trial or 5,000-trial multiple-testing bar.
- **Boundary fragility to macro revisions.** Nine monthly position flips within $\pm 0.5\%$ of zero year-on-year growth shifted out-of-sample CAGR by 5 percentage points. In 2020 and 2022, revision noise broke in GTT's favour. In a future cycle, an equally small preliminary data revision can flip the sign in the opposite direction.
- **Tax drag on infrequent full-portfolio exits.** Because GTT holds `SPY` 88% of the time and compounds large unrealized gains during expansions, switching 100% to cash in a taxable account crystallizes capital-gains tax that offsets the pre-tax Sharpe gain.

For practical allocation, these findings imply that Growth-Trend Timing should not serve as a standalone alpha claim justified by a backtest search. If an investor deploys it at all, it belongs only in a tax-advantaged account as an explicitly risk-managed drawdown overlay. In that role, the investor accepts slightly lower upside in exchange for cutting 50% recessionary drawdowns, resting the decision on prior economic theory rather than on backtest selection.

## Limitations

- **Pre-2001 `RRSFS` vintages rely on lag estimation.** ALFRED's real-time archive for `RRSFS` starts on 16 June 2001. Months from January 1995 through May 2001 therefore use this repository's median-release-lag estimator (`vintages.estimate`) on the first recorded vintage rather than original press releases. All nine observed position flips occur from 2015 onward, well inside ALFRED's exact real-time archive.
- **Scaled StepM uses a simulated null pool.** While the 72-variant macro-trend grid and the 817-strategy repository Sharpe variance are empirical, extending the StepM matrix from 76 to 5,000 trials appends demeaned circular-block-bootstrapped zero-alpha draws from the grid. A real 5,000-trial search with stronger cross-strategy correlation would yield slightly lower adjusted $p$-values, whereas a broader multi-asset search with lower correlation would yield even higher adjusted $p$-values.
- **Single-country equity sample.** All tests cover U.S. large-cap equities (`SPY`) from 1995 to 2026. Evaluating the same macro-gated trend logic across international equity markets and pre-1995 U.S. business cycles remains open for future work.

## Conclusion

Growth-Trend Timing does not survive either the Deflated Sharpe Ratio or Romano–Wolf StepM once a researcher counts hundreds or thousands of backtest trials. Although real-time ALFRED vintages lift its out-of-sample return over the revised tearsheet and its cash spells beat 359 random shifts, its Sharpe advantage over `SPY` rests on two recessionary bear markets (2001–2002 and 2008–2009). Across the remaining 335 months, that advantage vanishes ($p = 0.703$). The rule also fails StepM at $N \ge 500$ trials ($p \ge 0.156$) and out of sample ($p = 0.552$), and turns negative after UK capital-gains tax in this repository's official harness.

## References

- Bailey, D. H., Borwein, J. M., López de Prado, M., & Zhu, Q. J. (2017). *The probability of backtest overfitting*. Journal of Computational Finance, 20(4), 39–69. [https://doi.org/10.21314/JCF.2016.322](https://doi.org/10.21314/JCF.2016.322).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [https://doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Faber, M. T. (2007). *A quantitative approach to tactical asset allocation*. Journal of Wealth Management, 9(4), 69–79. [https://doi.org/10.3905/jwm.2007.674809](https://doi.org/10.3905/jwm.2007.674809).
- Hansen, P. R. (2005). *A test for superior predictive ability*. Journal of Business & Economic Statistics, 23(4), 365–380. [https://doi.org/10.1198/073500105000000063](https://doi.org/10.1198/073500105000000063).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [https://doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- López de Prado, M., Lipton, A., & Zoonekynd, V. (2026). *How to use the Sharpe ratio*. ADIA Lab Research Paper Series, No. 19. [SSRN 5520741](https://ssrn.com/abstract=5520741).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [https://doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the Limits of Bootstrap (pp. 263–270). Wiley. [Purdue Statistics 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [https://doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### A. Reproduction

All results in `papers/growth-trend-timing/results.jsonl` and all three figures in `papers/growth-trend-timing/media/` reproduce deterministically with seed 42 from the staged ALFRED/FRED (`RRSFS`, `INDPRO`, `DTB3`) and Yahoo Finance (`SPY`) stores:

```bash
uv run python scripts/gtt_study.py
uv run python scripts/backtest.py spy-growth-trend-timing --verbose
uv run python scripts/paper_figures.py
```

### B. Real-time ALFRED position flips

Across 383 monthly rebalance decisions (1995–2026), replacing revised FRED data with real-time ALFRED vintages flipped the recession indicator in 35 months and flipped the actual portfolio position in 9 months.

| Month-end | Revised weight | ALFRED PIT weight | Revised `RRSFS` YoY | PIT `RRSFS` YoY | Revised `INDPRO` YoY | PIT `INDPRO` YoY |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-08 | 0 | 1 | +3.02% | +2.21% | −1.68% | +1.32% |
| 2015-09 | 0 | 1 | +2.19% | +1.94% | −1.68% | +0.91% |
| 2019-01 | 0 | 1 | −0.69% | +1.96% | +2.62% | +3.95% |
| 2019-05 | 0 | 1 | +1.15% | +1.10% | −1.01% | +0.89% |
| 2020-03 | 0 | 1 | +2.37% | +1.98% | −1.40% | +0.04% |
| 2022-05 | 1 | 0 | +0.32% | −0.03% | +3.09% | +6.40% |
| 2022-06 | 1 | 0 | +0.61% | −0.39% | +2.10% | +5.43% |
| 2022-07 | 1 | 0 | +0.20% | −0.53% | +1.38% | +4.16% |
| 2023-10 | 0 | 1 | −2.09% | +0.06% | +0.06% | +0.08% |

### C. Official harness record

The registered strategy [`spy-growth-trend-timing`](../../registry/strategies/spy-growth-trend-timing.yaml) ran through `PROTOCOL_VERSION = 13` (`backtests/spy-growth-trend-timing.json`, 1993-12-02 to 2026-12-21, 8,319 periods, IBKR costs, UK tax): verdict `candidate`, pre-tax net CAGR +12.8% (Sharpe +0.74, max drawdown −28.0%) versus +10.3% (+0.53, −55.4%) for `SPY`, failing `excess after costs and tax` with a monthly after-tax Sharpe gap of −0.0074 ($p = 0.5532$).
