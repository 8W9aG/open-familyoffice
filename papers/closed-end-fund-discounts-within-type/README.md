# Closed-End Fund Discounts Within Type: Stress-Driven Alpha, Selection Inflation, and Tradability Limits

A weekly long-short rule ranks 220 US closed-end funds by each fund's 252-day price-to-net-asset-value z-score inside its empirical asset-class peer group, buying the cheapest fifth and shorting the dearest fifth with balanced gross exposure. From March 1980 to December 2026 (11,789 daily bars, active from November 1999), the rule earns 4.99% a year net of spreads, commissions, square-root impact, and single-day borrow fees against 4.14% for three-month Treasury bills. It posts 1.66% volatility, a 5.40% maximum drawdown, and the repository's "paper trade" verdict. On monthly excess returns from March 2004, the Sharpe ratio is +0.87 ($t = 4.16$), rising to +1.27 ($t = 3.80$) after the 2017 source publication before softening to +0.52 ($t = 1.04$) from January 2023. Five audits temper this record. First, the harness's deflated Sharpe ratio of 1.000 counts one trial, whereas the exploratory study tested four prior closed-end fund rules and roughly 30 strategies overall. At 10 trials, the post-2004 monthly deflated Sharpe ratio falls below the 0.95 promotion gate (0.913 under family variance and 0.691 under wider variance). Second, returns concentrate in market stress: 2008, 2009, and 2022 supply 25.43 of the 42.10 summed excess points since March 2004 (60.4%). Days with at least two funds moving beyond four standard deviations (14.7% of sessions) supply 31.10 points (73.9%), whereas clean sessions (67.8% of days) earn just +2.78 points. Third, the 220-fund basket holds only survivors active in December 2026, creating survivorship bias of uncertain sign. Fourth, tradability rests on one day's Interactive Brokers borrow-fee snapshot (mean 3.63%, maximum 58.33%, five funds imputed), while volume caps cut fills in BHV (244 periods) and NMT (123 periods). All figures exclude tax because the harness's UK tax module omits short positions. Fifth, confirming a halved post-2018 live Sharpe ratio of 0.635 at 5% significance and 80% power takes 15.3 years fixed or a median of 8.1 years sequentially.

**Status:** Published 2026-12-28. Changes since are in the addenda at the end.

## Introduction

Closed-end funds issue a fixed number of shares that trade on public exchanges, so market prices can diverge persistently from the net asset value (NAV) of their underlying portfolios. Because arbitrageurs cannot create or redeem shares daily, temporary retail demand imbalances push prices far from NAV before they revert over weeks or months. Lee et al. (1991) show that individual investors hold most closed-end fund shares and that discount swings co-move across funds and small stocks. Patro et al. (2017) document large gross alphas from trading mean reversion in each fund's relative log premium. Yet turning an academic closed-end fund anomaly into a live systematic rule faces severe real-world frictions: wide spreads, steep short-borrow fees, thin daily volume, and survivorship bias in free feeds.

This paper evaluates [`closed-end-fund-discounts-within-type`](https://open-familyoffice.com/strategies/closed-end-fund-discounts-within-type.html), a registered prelive strategy whose committed backtest carries the repository's "paper trade" verdict. Under project rules, every promoted unit receives a standalone paper auditing its mechanism, sources, inference, fragility, execution constraints, and paper-trading requirements. The rule (`C5` in pull request #4487) pairs a within-peer-group discount z-score with a 50% no-trade buffer and balanced long-short sizing across 220 US closed-end funds. Six open questions govern whether its edge is real and tradable. We test whether the edge survives after 2022, how much the single-trial deflated Sharpe ratio understates selection bias, and how heavily profits depend on crisis years and flagged extreme-move days. We also examine how survivorship distorts the basket, whether real borrow fees, spreads, volume caps, and taxes erode the edge, and how long a paper trade must run before live capital enters.

This paper makes five contributions:

- **Subperiod and post-publication audit:** We decompose monthly and daily excess returns across the 1980–2026 record, the active 1999–2026 span, the March 2004–December 2026 window, the 2017 publication split, and the post-2023 slowdown, with circular block bootstrap intervals and six-factor regressions.
- **Multiple-testing deflation audit:** We recompute the deflated Sharpe ratio across trial counts from $N = 1$ to $N = 100$ under both the empirical five-rule family variance from pull request #4487 and a wider search variance.
- **Stress and flagged-day anatomy:** We separate crisis-year concentration (2008, 2009, and 2022) from data-quality warnings by partitioning all 5,743 sessions since March 2004 by the count of funds moving beyond four standard deviations.
- **Survivorship and tradability audit:** We track surviving-fund cohort growth since 1985, measure Rule 605 spreads and single-day Interactive Brokers borrow fees across all 220 funds, identify five imputed and two volume-capped tickers, and review the USD 100,000–10,000,000 capacity curve.
- **Paper-trading protocol:** We compute fixed-horizon and weekly-return Wald sequential probability ratio test decision times across five live-Sharpe scenarios and define operational refutation gates.

This paper contributes to research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks what strategies with the verdict "paper trade" show. Antigravity (Gemini) wrote the analysis script, figures, and prose under the maintainer's protocol, with every empirical number tied to the committed backtest record and registry files.

## Related work

Two closed-end fund studies anchor the economic mechanism and empirical benchmark. Lee et al. (1991) examine 20 US closed-end stock funds from July 1965 to December 1985 and show that institutions held a mean of only 6.6% of closed-end fund shares in early 1988, against 52.1% in the largest NYSE decile. They find that month-end discount levels correlate at an average of 0.530 across domestic stock funds (0.643 for diversified funds) and that monthly discount changes account for roughly 24% of typical monthly small-stock returns after controlling for market returns. Baker and Wurgler (2006, [review](../../docs/literature/baker-wurgler-investor-sentiment.md)) likewise include the value-weighted closed-end fund discount as a core component of their investor sentiment index. Together, these findings explain why retail selling waves create coordinated discount dislocations and why ranking funds within similar asset classes removes common market exposure.

Patro et al. (2017) provide the direct trading-rule precedent. Because the publisher paywalls the 2017 journal text, we read their open October 2014 CUNY working paper (*Exploiting Closed-End Fund Discounts: The Market May Be Much More Inefficient Than You Thought*). They study 377 US-traded closed-end funds from August 1984 to December 2011 using CRSP prices and Bloomberg NAVs. They estimate a bias-adjusted monthly mean-reversion speed of 8.6% (average half-life 7.7 months) and form equally weighted monthly long-short quintile portfolios out of sample from February 1998 to December 2011. Their benchmark quintile rule earns 14.9% a year (Sharpe ratio 1.519). Their augmented regression rule (`RADF`) earns 18.2% a year (Sharpe ratio 1.918, full-sample five-factor alpha 17.4%, $t = 7.20$), with subset alphas from 15.4% to 18.8% across domestic, foreign, equity, and fixed-income funds. Our test differs in four ways. We rank weekly inside empirically clustered peer groups rather than running monthly regressions, deduct real spreads, minimum commissions, impact, and borrow fees, extend the sample 15 years to December 2026, and use a survivor-only Yahoo Finance basket rather than CRSP. The strategy write-up also mentions an earlier closed-end fund study by Pontiff. Because that article sits behind a paywall without an open copy, we did not read it in full and omit it from our references.

Our econometric and execution framework draws on reviewed studies in this repository. Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) derives how serial correlation scales multi-period Sharpe ratios. Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) introduce the deflated Sharpe ratio (DSR), and López de Prado et al. (2026, [review](../../docs/literature/how-to-use-the-sharpe-ratio.md)) extend its variance formula for autocorrelated returns. Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) develop StepM for family-wise error control under dependence, while Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) and Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)) establish circular block resampling for Sharpe inference. On execution frictions, D'Avolio (2002, [review](../../docs/literature/market-for-borrowing-stock.md)) shows that low-institutional-ownership securities frequently trade "special" with steep, episodic borrow fees. Carver (2023, [review](../../docs/literature/advanced-futures-trading-strategies.md)) caps acceptable trading costs at one-third of pre-cost Sharpe ratio. Finally, McLean and Pontiff (2016, [review](../../docs/literature/post-publication-decay.md)) and Falck et al. (2022, [review](../../docs/literature/strategy-decay.md)) document roughly 50% post-publication decay in equity anomalies. That decay motivates halved live-Sharpe targets under the sequential probability ratio test of Wald (1945, [review](../../docs/literature/wald-sequential-tests.md)), as applied in [How long must a paper trade run?](../paper-trading-length/README.md).

## Method

**Terms and notation.** Let $r_{s,t}$ and $r_{f,t}$ denote the net return of the strategy and three-month US Treasury bills (FRED `DTB3`) on period $t$, and define excess return as $e_t = r_{s,t} - r_{f,t}$. The naive annualised *Sharpe ratio* over $q$ periods a year ($q = 12$ monthly or $q = 252$ daily) is $\hat{S}_{\text{naive}} = (\bar{e} / s_e)\sqrt{q}$, where $\bar{e}$ and $s_e$ are the sample mean and standard deviation of $e_t$. Under Lo (2002), the harness adjusts daily Sharpe ratios for lag-1 autocorrelation $\hat{\rho}_1$:

$$
\hat{S}_{\text{Lo}} = \frac{\bar{e}}{s}\,\eta(252, \hat{\rho})
$$

where the autocorrelation factor is

$$
\eta(q, \rho) = \frac{q}{\sqrt{q\left(1 + 2\sum_{k=1}^{q-1}\left(1 - \frac{k}{q}\right)\rho^{k}\right)}}.
$$

The *Sortino ratio* replaces total standard deviation with downside root-mean-square deviation below zero. *Maximum drawdown* is the largest peak-to-trough percentage drop in cumulative wealth. *Capital efficiency* is mean excess return per unit of mean locked capital. *Turnover* is the daily mean of absolute weight changes across the book. *In-sample* refers to data available before a source's publication date (2017-12-31) or during rule design, whereas *out-of-sample* refers to later data. *Look-ahead bias* is the use of data not yet public at decision time. *Survivorship bias* is the distortion from excluding funds that closed, merged, or liquidated before sample end. *Data snooping* is selecting a rule after testing multiple candidates on the same history, audited via the *deflated Sharpe ratio* (Bailey & López de Prado, 2014) and *StepM* (Romano & Wolf, 2005). A *paper trade* runs the live rule forward on real market prices with zero capital at risk.

**Market, data, and trading rule.** The strategy trades the 220 US-listed closed-end funds in `closed-end-funds` on regulated US exchanges (primarily NYSE), using daily Yahoo Finance prices and NAVs from 18 March 1980 to 24 December 2026 (11,789 daily bars, 562 months). Idle cash earns `DTB3`. Nine funds underwent reverse share consolidations that Yahoo Finance only partially back-adjusted. Before recording the final backtest, PR #4715 appended adjusted price series for `DHY` and `IGR` and adjusted NAV series for all nine funds.

For each fund $i$ on day $t$, the rule computes the log price-to-NAV gap $g_{i,t} = \ln(P_{i,t} / \mathrm{NAV}_{i,t})$ and standardises it over a trailing 252-day window:

$$
z_{i,t} = \frac{g - \bar{g}}{s},
$$

At the first week-end of each month, the rule assigns each fund to one of eight liquid ETF peer groups (`SPY`, `MUB`, `HYG`, `LQD`, `EEM`, `XLE`, `VNQ`, `PFF`). It picks the ETF whose 5-day return correlates most strongly with the fund's NAV over the prior 50 weekly samples (requiring at least 40 valid observations). Only peer groups with at least eight eligible funds trade. Each week, inside each qualifying group, the rule buys the lowest fifth of $z_{i,t}$ and shorts the highest fifth. It holds each position until its score crosses the group median (capped at 104 weeks). Long and short legs each target half of gross exposure (`side: balanced`), and an open position trades only when its weight drifts more than 50% from target (`buffer: 0.5`). No positions open before 23 November 1999, leaving 6,813 active trading days.

**Cost model, tax regime, and trial count.** The harness starts with USD 100,000 and charges each fund's measured SEC Rule 605 effective half-spread plus Interactive Brokers commissions (USD 0.005 a share, minimum USD 1 an order, capped at 1% of order value). It also applies square-root price impact scaled by 20-day volume and per-bar volume caps. It also charges each fund's annualised short-borrow fee from Interactive Brokers' `usa.txt` file read on 27 December 2026, imputing the 215-fund mean of 3.63% for five absent funds. Because the repository's UK tax module excludes short-sale gains, rebates, and dividend-in-lieu payments, the backtest is strictly before tax. The harness counts `N = 1` trial for DSR because `registry/strategies/` holds only `C5`. Pull request #4487 actually evaluated four earlier closed-end fund variants (`C1`–`C4`) and roughly 30 candidate rules overall on overlapping post-2003 and post-2004 histories.

**Statistical tests and paper-trading horizons.** We compute 95% intervals on subperiod monthly Sharpe ratios via circular block bootstrap (Politis & Romano, 1992) with 6-month blocks and 5,000 draws (seed 0). For non-overlapping subperiod Sharpe differences, we report asymptotic independent-sample $z$-tests and 5,000-draw 6-month circular block bootstrap $p$-values (seed 1). We recompute DSR via `metrics.dsr` following Bailey and López de Prado (2014) and López de Prado et al. (2026) across $N \in \{1, 5, 10, 30, 50, 100\}$. We use two cross-trial variance assumptions: the empirical variance of the five `C1`–`C5` annualised Sharpe ratios (1.03, 0.77, 0.47, 1.31, 1.47) and a wider search variance (annual Sharpe standard deviation 0.50). Following [How long must a paper trade run?](../paper-trading-length/README.md), a fixed-horizon one-sided 5% test with 80% power for a planned live annual Sharpe ratio $S$ requires

$$
T = \frac{(z_{0.05} + z_{0.20})^2}{S^2} \approx \frac{6.18}{S^2}\text{ years.}
$$

We pair this formula with 5,000-replicate Monte Carlo simulations of the plug-in Wald (1945) sequential probability ratio test (SPRT) on weekly returns ($q = 52$) with monthly looks (every 4 weeks, 20-week floor, 30-year cap, seeds 42–44).

**Figures.** Figure 1 animates on a 10-second CSS loop across three eras (2000–2007, 2008–2017, and 2018–2026) so the reader can track how cumulative excess wealth surges in 2008–2009 and 2022 while the rolling 36-month Sharpe ratio later fades. Figures 2 and 3 are static.

## Does the edge still exist across subperiods and after publication?

The strategy delivers strong risk-adjusted excess returns over the full 22.8-year study span, strengthens immediately after the 2017 publication split, and then loses statistical significance after 2022. Over the entire committed record from March 1980 to December 2026 (11,789 days, 562 months), the rule compounds net returns at 4.99% a year against 4.14% for Treasury bills. It posts 1.66% annualised volatility, a Lo-adjusted daily excess Sharpe ratio of +0.493, a Sortino ratio of 0.741, and a −5.40% maximum drawdown. Because the basket holds zero positions for the first 19.7 years until 23 November 1999, those idle bill years dilute full-record Sharpe and mean gross exposure (56.46%, against 97.7% once active).

![Animated cumulative excess wealth over bills and rolling 36-month excess Sharpe ratio from 2000 to 2026](media/wealth.svg)

**Figure 1.** (Animated.) Monthly net excess wealth over three-month Treasury bills (top, January 2000 = 1.00x) and rolling 36-month annualised excess Sharpe ratio (bottom) from 2000 to 2026. Curves reveal across three eras (2000–2007, 2008–2017, and 2018–2026). Shaded bands mark 2008–2009 and 2022. Vertical lines mark the March 2004 study start, the 2018 post-publication split, and January 2023.

Table 1 breaks down monthly and daily performance across eight subperiods. Starting in March 2004 (274 months, matching the benchmark span in PR #4487), the rule earns +1.85% a year in simple excess over bills (+51.82% compounded) at 2.13% annualised volatility of monthly excess returns. That gives a monthly Sharpe ratio of +0.871 ($t = 4.16$, 95% block-bootstrap interval [+0.441, +1.273]) and a naive daily Sharpe ratio of +1.008 (Lo-adjusted +0.941, reflecting slight positive daily autocorrelation $\hat{\rho}_1 = +0.0269$, Ljung–Box $p = 5.4 \times 10^{-14}$). Splitting at the 2017 publication of Patro et al. (2017) shows no immediate decay: the monthly Sharpe ratio rises from +0.658 ($t = 2.45$) in 2004–2017 to +1.265 ($t = 3.80$, interval [+0.465, +2.064]) in 2018–2026. That +0.607 rise is not statistically distinct from zero (asymptotic $z = +1.39$, $p = 0.166$, bootstrap $p = 0.206$, interval [−0.308, +1.595]).

**Table 1.** Subperiod performance net of costs before tax, from `backtests/closed-end-fund-discounts-within-type.json`. Monthly Sharpe ratios include 95% circular block bootstrap intervals (6-month blocks, 5,000 draws, seed 0).

| Window | Months | Monthly SR | 95% CI | Monthly $t$ | Daily SR (Lo) | Ann. excess | Max DD | Positive months |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1980-03 to 2026-12 (full record) | 562 | +0.486 | [+0.144, +0.806] | +3.32 | +0.493 | +0.83% | −5.40% | 181 / 562 |
| 1999-12 to 2026-12 (active span) | 325 | +0.646 | [+0.213, +1.091] | +3.36 | +0.653 | +1.45% | −5.32% | 180 / 325 |
| 2004-03 to 2026-12 (study span) | 274 | +0.871 | [+0.441, +1.273] | +4.16 | +0.941 | +1.85% | −3.71% | 156 / 274 |
| 2004-03 to 2017-12 (pre-publication) | 166 | +0.658 | [+0.112, +1.116] | +2.45 | +0.669 | +1.48% | −3.71% | 94 / 166 |
| 2018-01 to 2026-12 (post-publication) | 108 | +1.265 | [+0.465, +2.064] | +3.80 | +1.567 | +2.42% | −2.09% | 62 / 108 |
| 2021-07 to 2026-12 (recent 5.5 yr) | 66 | +1.362 | [+0.385, +2.296] | +3.19 | +1.759 | +2.72% | −0.65% | 36 / 66 |
| 2023-01 to 2026-12 (recent 4 yr) | 48 | +0.520 | [−0.481, +1.331] | +1.04 | +0.665 | +0.87% | −0.65% | 20 / 48 |
| 2004-03 to 2022-12 (before 2023) | 226 | +0.933 | [+0.440, +1.399] | +4.05 | +0.990 | +2.06% | −3.71% | 136 / 226 |

The recent four-year window from January 2023 to December 2026 tells a more cautious story. Over those 48 months, annualised excess return slows to +0.87% (+3.49% compounded), positive months fall below half (20 of 48), and the monthly Sharpe ratio drops to +0.520 ($t = 1.04$, 95% interval [−0.481, +1.331]). As Figure 1 shows, the rolling 36-month Sharpe ratio peaked above +3.0 right after 2022 and decayed steadily to +0.27 by December 2026. Comparing 2023–2026 against 2004–2022 (+0.933) yields a −0.413 drop that cannot yet reject stability ($z = -0.74$, $p = 0.457$, bootstrap $p = 0.418$, interval [−1.520, +0.554]). Four quiet years cannot prove that the edge died, because sampling error on 48 months is wide, yet they leave post-2022 returns indistinguishable from zero.

Factor regressions confirm that the strategy is nearly market-neutral rather than a disguised equity or credit beta bet. Over the 11,751-day factor-matched sample, the Fama–French five-factor plus momentum regression explains only $R^2 = 0.0241$ of variance, leaving an annualised alpha of +0.71% (standard error 0.25%). Loadings on the market (+0.0106), value (+0.0144), and momentum (−0.0050) are tiny, and market beta stays near zero in both down markets (+0.0067) and up markets (+0.0133).

## How kind is the deflated Sharpe ratio under the true trial count?

The harness's reported deflated Sharpe ratio of 0.9996 (shown as 1.000) is materially optimistic because it evaluates `N = 1` trial. In pull request #4487, `closed-end-fund-discounts-within-type` (`C5`) was the fifth closed-end fund rule tested on overlapping histories. Earlier variants included a cross-market weekly baseline (`C1`, from October 2003, monthly Sharpe +1.03), an ETF-hedged long-only rule (`C2`, from October 2008, +0.77), a monthly rebalance (`C3`, from October 2003, +0.47), and an unbuffered within-type rule (`C4`, from March 2004, +1.31). Those five rules sit inside a broader screen that tested roughly 30 candidate strategies and 16 portfolios on largely overlapping post-2004 and post-2018 years.

Table 2 and Figure 2 (right panel) report the autocorrelation-adjusted DSR as $N$ grows from 1 to 100 under two cross-sectional variance assumptions. The first uses the empirical variance of the five `C1`–`C5` annualised Sharpe ratios (standard deviation 0.404), and the second uses a wider search variance (standard deviation 0.500). On the 274 monthly returns since March 2004, moving from $N = 1$ to the actual five-rule family ($N = 5$) lifts the expected maximum null Sharpe ratio $\mathrm{SR}_0$ from 0.000 to 0.481 under family variance (keeping DSR at 0.985). Under wider variance, $\mathrm{SR}_0$ rises to 0.596 and pushes DSR to 0.942, already below the harness's 0.95 promotion gate.

**Table 2.** Deflated Sharpe ratio sensitivity across trial counts $N$, computed via `open_familyoffice.evaluation.stats.metrics.dsr` under the empirical `C1`–`C5` family variance (annual SD 0.404) and a wider search variance (annual SD 0.500). Values below the 0.95 promotion gate appear in bold.

| Trials ($N$) | $\mathrm{SR}_0$ (family) | $\mathrm{SR}_0$ (wider) | 2004–2026 monthly DSR (family) | 2004–2026 monthly DSR (wider) | 2018–2026 monthly DSR (family) | 2018–2026 monthly DSR (wider) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| 5 | 0.481 | 0.596 | 0.985 | **0.942** | 0.988 | 0.975 |
| 10 | 0.635 | 0.787 | **0.913** | **0.691** | 0.968 | **0.924** |
| 30 | 0.837 | 1.037 | **0.583** | **0.156** | **0.902** | **0.759** |
| 50 | 0.918 | 1.138 | **0.388** | **0.050** | **0.854** | **0.654** |
| 100 | 1.021 | 1.265 | **0.180** | **0.008** | **0.773** | **0.500** |

Once the trial count reflects a modest 10-rule search, the post-2004 monthly DSR fails the 0.95 gate under both variances (0.913 and 0.691). At $N = 30$, matching the approximate scale of the broader `#4487` screen, $\mathrm{SR}_0$ reaches 0.837 to 1.037—matching or exceeding the observed +0.871—and DSR falls to 0.583 (family) and 0.156 (wider). Even the stronger 2018–2026 post-publication monthly record (+1.265) falls below 0.95 by $N = 30$ under both variances (0.902 and 0.759). On daily excess returns since March 2004 (5,743 days, naive Sharpe +1.008), DSR stays above 0.95 at $N = 5$ (0.991 family, 0.969 wider) and at $N = 10$ under family variance (0.954). Under wider variance it drops to 0.842 at $N = 10$, and at $N = 30$ it fails under both (0.782 family, 0.448 wider). Thus, the harness's 1.000 DSR certifies arithmetic on one registered rule rather than immunity to selection bias.

## How much of the return depends on market stress and flagged days?

The strategy behaves like a liquidity-provision trade that earns most of its cumulative profit during episodic retail panic and rate shocks, while treading water in calm markets. Across the 23 calendar years from March 2004 to December 2026, three stress years—2008 (+9.87 summed excess points), 2009 (+5.95 points), and 2022 (+9.61 points)—generate 25.43 of the 42.10 summed excess points, or 60.4% of the 22.8-year gain. Appendix B lists every year since 2000. The strategy lost money over bills in six years since 2004 by summed excess points: 2005 (−1.27), 2006 (−1.97), 2007 (−0.20), 2011 (−1.93), 2017 (−1.89), and 2025 (−1.71), plus a −0.01% compounded excess dip in 2015.

![Flagged-day return concentration by breadth and monthly DSR sensitivity across trial counts](media/stress_and_dsr.svg)

**Figure 2.** Left: share of trading days (green) versus share of summed daily excess return (blue) from March 2004 to December 2026 (5,743 days), grouped by how many of the 220 funds triggered a $>4\sigma$ move warning on that day. Right: monthly deflated Sharpe ratio as trial count $N$ increases from 1 to 100 on a log scale, for 2004–2026 (blue) and 2018–2026 (orange), under `C1`–`C5` family variance (upper curves) and wider search variance (lower curves).

Table 3 quantifies how sensitive the strategy is to crisis years, extreme days, and data-quality warnings. Dropping any single stress year reduces summed excess return by 14% to 23% while keeping the monthly Sharpe ratio between +0.724 and +0.848 ($t \ge 3.38$). Dropping all three stress years (2008, 2009, and 2022, or 13.2% of days) removes 60.4% of summed excess return (leaving +16.67 points) and lowers the monthly Sharpe ratio from +0.871 to +0.525 ($t = 2.34$). The remaining edge stays positive above two standard errors, but its magnitude falls nearly in half. Trimming both the 20 best and 20 worst daily excess returns keeps 90.8% of summed excess (+38.23 points) and raises the daily Sharpe ratio from +1.008 to +1.074. Removing only the 10 best days lowers summed excess to +32.36 points (daily Sharpe +0.832).

**Table 3.** Stress-year, tail-trim, and bad-tick breadth ablations on daily excess returns from March 2004 to December 2026 (5,743 days).

| Subset or ablation | Days | Share of days | Summed excess (pts) | Share of excess | Mean (bp/day) | Daily SR | Monthly SR ($t$) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All days from March 2004 | 5,743 | 100.0% | +42.10 | 100.0% | +0.73 | +1.008 | +0.871 (+4.16) |
| Excluding 2008 | 5,490 | 95.6% | +32.24 | 76.6% | +0.59 | +0.903 | +0.848 (+3.96) |
| Excluding 2009 | 5,491 | 95.6% | +36.16 | 85.9% | +0.66 | +0.939 | +0.781 (+3.65) |
| Excluding 2022 | 5,492 | 95.6% | +32.49 | 77.2% | +0.59 | +0.815 | +0.724 (+3.38) |
| Excluding 2008, 2009, and 2022 | 4,987 | 86.8% | +16.67 | 39.6% | +0.33 | +0.551 | +0.525 (+2.34) |
| Excluding 20 best and 20 worst days | 5,703 | 99.3% | +38.23 | 90.8% | +0.67 | +1.074 | — |
| Excluding 10 best days only | 5,733 | 99.8% | +32.36 | 76.8% | +0.56 | +0.832 | — |
| Clean days (0 funds $>4\sigma$) | 3,891 | 67.8% | +2.78 | 6.6% | +0.07 | +0.108 | — |
| All flagged days ($\ge 1$ fund $>4\sigma$) | 1,852 | 32.2% | +39.32 | 93.4% | +2.12 | +2.520 | — |
| Flagged: 1 fund $>4\sigma$ | 1,009 | 17.6% | +8.22 | 19.5% | +0.81 | +1.195 | — |
| Flagged: 2 to 4 funds $>4\sigma$ | 577 | 10.0% | +14.43 | 34.3% | +2.50 | +3.291 | — |
| Flagged: 5+ funds $>4\sigma$ (broad stress) | 266 | 4.6% | +16.67 | 39.6% | +6.27 | +4.620 | — |

The bad-tick breadth decomposition resolves a central puzzle noted in issue #4713. Across the full record, the harness logs 9,621 `bad tick` warnings (individual daily moves exceeding $4\sigma$) across 2,558 unique dates, and only 3 of the 220 funds (`BBN`, `BUI`, `GLQ`) pass data-quality rules cleanly. Since March 2004, days with at least one flagged fund (1,852 days, 32.2% of sessions) supply +39.32 of the +42.10 excess points (93.4%). By contrast, the 3,891 clean days (67.8% of sessions) earn only +2.78 points (+0.07 bp a day, daily Sharpe +0.108). Partitioning flagged days by breadth shows that economic stress, not isolated Yahoo data errors, drives most of this gap. Single-fund flagged days (1,009 days, 17.6%) add +8.22 points (+0.81 bp a day). Multi-fund stress days with 2 to 4 flagged funds (577 days, 10.0%) add +14.43 points (+2.50 bp a day). Broad-stress days with 5 or more flagged funds (266 days, 4.6%) add +16.67 points (+6.27 bp a day, daily Sharpe +4.620). Together, those 843 multi-fund stress days (14.7% of sessions) supply 73.9% of all excess return. This heavy-tailed payoff profile also explains the harness's tail-exponent warning: the lower tail exponent is $2.07 \pm 0.09$, well below 4, so kurtosis-based Sharpe error formulas may understate tail risk.

## How much does survivorship bias add to the surviving basket?

The 220-fund basket suffers from structural survivorship bias because it includes only US closed-end funds that still traded in December 2026 and carried daily NAV series on Yahoo Finance. The harness's automated survivorship gate prints `passed: true (not applicable)` solely because the strategy declares a fixed ticker list (`basket: closed-end-funds`) rather than querying a dynamic delisting-filtered universe. That automated pass therefore does not confirm that the basket is survivorship-free.

Bar counts from the committed record's data-quality diagnostics show how the surviving cohort expands over time. Only 8 of the 220 funds have histories reaching back to 1985, 36 to 1990, 75 to 1995, and 89 to 1999 when trading starts. The surviving count grows to 159 by 2004, 188 by 2008, 209 by 2012, and all 220 by 2016. Every fund that liquidated, merged, open-ended, or delisted before December 2026 disappears from the sample. By comparison, Patro et al. (2017) intersected CRSP's 693-fund universe with Bloomberg NAVs to obtain 377 funds through 2011, roughly 70% larger than our 2026 survivor list.

Crucially, survivorship bias in a long-short closed-end fund discount strategy has an ambiguous sign, unlike long-only equity backtests. When an activist forces a deeply discounted fund to liquidate, tender shares, or convert to an open-end ETF, its market price jumps to NAV, delivering a windfall to the long leg that a survivor-only basket misses. Conversely, leveraged bond or energy funds that suffered severe NAV destruction in 2008 or 2020 and later merged or liquidated traded at wide discounts on the way down, potentially hurting the long leg if discounts widened before exit. Without CRSP delisted closed-end fund prices and historical NAVs (tracked as `wanted: delisted-closed-end-funds`), both the size and sign of survivorship bias remain unknown.

## Can the strategy be traded after borrow fees, spreads, volume caps, and tax?

Tradability is the tightest operational constraint on `closed-end-fund-discounts-within-type`. The harness models spreads, commissions, square-root impact, volume caps, and borrow fees, bringing total cost drag to 30% of pre-cost Sharpe ratio—just inside Carver's (2023) one-third ceiling. Even so, five concrete execution gaps separate the backtest from live trading.

**Borrow fees and short availability.** Across all 220 ticker files read from Interactive Brokers' `usa.txt` list on 27 December 2026, annualised borrow fees span 0.25% to 58.33%. They have a median of 1.36%, an interquartile range of 0.79% to 3.80%, a 90th percentile of 7.33%, and a mean of 3.63% (Table 4). Forty-two funds cost 5% or more to borrow, 15 cost 10% or more, and 6 exceed 20%, led by `MHF` (58.33%), `BHV` (54.50%), `NMI` (35.00%), `AFB` (25.72%), and `BSL` (25.03%). Consistent with D'Avolio (2002), retail-held funds frequently turn "special" when short demand spikes. Applying one calm day's borrow schedule backward across 27 years therefore understates shorting costs during the 2008, 2009, and 2022 crises that supply 60.4% of profits. Moreover, Interactive Brokers' 27 December 2026 list omitted five funds (`EIM`, `NIM`, `NUW`, `PMO`, `VBF`), so the registry imputed the 3.63% cross-sectional mean rather than blocking shorts. In pull request #4487's measured-spread sensitivity test (excluding minimum commission and impact), doubling borrow fees cut `C5`'s post-2004 monthly Sharpe ratio from +1.47 to +0.66.

**Table 4.** Cross-sectional distribution of SEC Rule 605 half-spreads and Interactive Brokers borrow fees across all 220 registered closed-end funds, plus execution warnings in the committed record.

| Metric | Min | 25th pct | Median | Mean | 75th pct | 90th pct | Max | Notable tickers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Rule 605 half-spread (bp) | 4.5 | 14.2 | 19.9 | 24.2 | 30.8 | 40.8 | 113.3 | `BHV` (113.3), `GLU` (79.2), `SOR` (66.9), `FMY` (63.0), `GCV` (58.2) |
| IBKR borrow fee (%/yr) | 0.25 | 0.79 | 1.36 | 3.63 | 3.80 | 7.33 | 58.33 | `MHF` (58.33), `BHV` (54.50), `NMI` (35.00), `AFB` (25.72), `BSL` (25.03) |
| Missing from borrow list | — | — | — | 3.63% imputed | — | — | — | `EIM`, `NIM`, `NUW`, `PMO`, `VBF` (5 funds) |
| Volume-cap cut fills | — | — | — | — | — | — | — | `BHV` (244 periods), `NMT` (123 periods) |

**Spreads, volume caps, and capital capacity.** Across all 220 ticker files, unweighted Rule 605 effective half-spreads average 24.2 bp (median 19.9 bp, range 4.5 bp to 113.3 bp). Thin trading caused the harness's volume cap to clip fills in `BHV` (244 periods) and `NMT` (123 periods), forcing the book away from target weights. Capacity also faces both a floor and a ceiling. Figure 3 (left panel) plots the measured-cost capital curve from PR #4487 (where trade-weighted, time-interpolated Rule 605 spreads average 11.3 bp because the rule trades more liquid funds more often). At USD 100,000, the book holds many small positions, so Interactive Brokers' USD 1 minimum commission averages 13.9 bp a trade and depresses post-2004 monthly Sharpe to +1.02 (+0.06 from 2023). Scaling the book to USD 300,000–1,000,000 dilutes the minimum fee to 5.9–4.7 bp and lifts post-2004 Sharpe to +1.32 and +1.29 (+0.50 and +0.46 from 2023). Above USD 3,000,000, square-root impact climbs from 10.6 bp to 19.3 bp at USD 10,000,000, pulling post-2004 Sharpe down to +0.80 and turning post-2023 returns negative (−0.09). Dedicated capital therefore has a narrow sweet spot near USD 300,000 to USD 1,000,000.

![Capital-size Sharpe profile from PR #4487 and paper-trading confirmation horizons](media/costs_and_horizon.svg)

**Figure 3.** Left: monthly excess Sharpe ratio across fund-book capital sizes from USD 100,000 to USD 10,000,000 under PR #4487's measured-cost model (from 2004, from 2018, and from 2023). Right: years needed to confirm a live edge in paper trading at 5% one-sided significance and 80% power, comparing fixed-horizon length (orange dot) with weekly-return Wald SPRT median and 90th-percentile range (blue dot and bar).

**Tax drag.** All reported figures are strictly before tax because the harness's UK tax module does not cover short positions. HMRC manual IFM12244 classifies standard US closed-end fund shares as company shares rather than offshore funds, yet several funds in the basket carry fixed termination dates that could trigger offshore-fund income-tax rules. Active weekly rebalancing (2.78% daily turnover) also realises short-term gains continuously, while short positions incur dividend-in-lieu payments and asymmetric financing tax treatment. After-tax net returns will therefore sit below the pre-tax +1.85% annual excess reported here.

## What must paper trading show, and for how long, before going live?

PR #4487 chose `C5` after four earlier closed-end fund trials on overlapping years, lacks historical borrow-fee and delisted-fund records, and slowed to +0.52 Sharpe from 2023. Paper trading must therefore confirm both statistical edge and live execution fidelity before live capital enters. Table 5 and Figure 3 (right panel) apply [How long must a paper trade run?](../paper-trading-length/README.md) to `closed-end-fund-discounts-within-type`.

**Table 5.** Calendar years needed to confirm a live edge in paper trading at 5% one-sided significance and 80% power (fixed horizon $T = 6.18 / S^2$ and 5,000-replicate weekly-return Wald SPRT with monthly looks, 20-week floor, and 30-year cap).

| Live Sharpe scenario | Planned $S$ | Fixed years (80% power) | SPRT median (edge) | SPRT p90 (edge) | SPRT power | SPRT median (null) | SPRT power at $S/2$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Post-2018 headline | 1.27 | 3.83 | 2.08 yr | 5.08 yr | 81.8% | 1.38 yr | 38.0% |
| Post-2004 headline | 0.87 | 8.17 | 4.38 yr | 10.54 yr | 81.1% | 2.77 yr | 36.3% |
| Post-2018 halved (decay) | 0.635 | 15.33 | 8.08 yr | 19.38 yr | 79.5% | 5.08 yr | 33.5% |
| Post-2023 realised | 0.52 | 22.86 | 11.92 yr | 28.47 yr | 73.3% | 7.62 yr | 29.1% |
| Post-2004 halved (decay) | 0.435 | 32.67 | 17.08 yr | 30.00 yr | 62.2% | 10.85 yr | 22.6% |

The calendar lengths are sobering. Even if the strategy holds its full post-2004 Sharpe ratio of +0.87 with zero decay, a fixed test needs 8.17 years for 80% power. Wald's SPRT needs a median of 4.38 years (10.54 years at the 90th percentile) to confirm that edge, or 2.77 years to reject a null edge. If post-selection and post-publication decay halves the post-2018 Sharpe ratio to $S = 0.635$—matching McLean and Pontiff (2016) and Falck et al. (2022)—confirmation takes 15.33 years fixed or a median of 8.08 years sequentially. At the 2023–2026 pace of +0.52, fixed confirmation needs 22.86 years (SPRT median 11.92 years). Because a strategy earning 60% of its profits in rare stress episodes can pass three or four calm years without seeing its main regime, a short 6- or 12-month paper trade carries almost no statistical power on returns.

Paper trading can, however, test the strategy's **execution assumptions** within 6 to 12 months, well before statistical return confirmation finishes. Before any capital moves live, the paper-trading log must pass five concrete gates:

- **Borrow availability and fee fidelity:** Log daily Interactive Brokers borrow rates and locate availability for every short signal. Refute or redesign the short leg if unavailable shares exceed 10% of target short weight, if realised weighted borrow fees exceed 5.5% annualised (1.5 times the 2026-12-27 mean), or if forced buy-ins hit active shorts.
- **Implementation shortfall:** Compare realised fill prices against Friday-close NAV and Monday-close execution. Refute if realised effective half-spreads plus commissions exceed 40 bp a trade at target book capital.
- **Volume and illiquidity caps:** Exclude or cap ultra-thin tickers (`BHV`, `NMT`, and funds with Rule 605 spreads above 60 bp) and confirm that 95% of weekly orders fill within 5% of daily volume.
- **Tax-adjusted return audit:** Implement UK short-position tax accounting and audit each fund's HMRC offshore-fund status before live deployment.
- **Sequential return gate:** Track the weekly excess log-likelihood ratio $\Lambda_n$ against a conservative planned Sharpe ratio of $S = 0.635$ (post-2018 halved). Promote on standalone return evidence only if $\Lambda_n \ge 2.77$, and reject immediately if $\Lambda_n \le -1.56$ (median 5.08 years under the null) or if net drawdown breaches −8.1% (1.5 times the historical −5.40% drawdown).

## Discussion

Taken together, the six audits show that `closed-end-fund-discounts-within-type` captures a genuine, economically coherent mean-reversion effect—yet one far narrower, noisier, and harder to trade than its headline "paper trade" verdict implies. The mechanism aligns cleanly with Lee et al. (1991) and Patro et al. (2017): retail-dominated closed-end funds overshoot their NAVs during stress episodes, and ranking inside empirical peer groups removes almost all equity and bond market beta ($R^2 = 0.024$). Unlike pure data-mined artifacts, the strategy strengthened after 2017 and kept a positive Sharpe ratio (+0.525, $t = 2.34$) even after dropping its three largest crisis years (2008, 2009, and 2022).

At the same time, this evidence explains why pull request #4487's headline portfolio `P18` stayed below its 2.0 Sharpe goal once measured costs entered the harness (falling from +1.82 in the study model to +1.76 with the harness record). Nearly three-quarters of cumulative excess profit falls on the 14.7% of sessions when two or more closed-end funds suffer $>4\sigma$ shocks—precisely when live bid-ask spreads widen, short locates tighten, and borrow rates jump above a calm-day snapshot. Meanwhile, the calm 2023–2026 stretch (+0.52 Sharpe, $t = 1.04$) shows how long a liquidity-provision strategy can earn near-zero excess while waiting for the next retail dislocation. Under realistic trial counts ($N = 10$ to $30$), monthly DSR fails the 0.95 bar, confirming that backtest statistics alone cannot justify live deployment without operational verification.

## Limitations

- **Single-day borrow fees:** All 27 years of shorting costs rely on one Interactive Brokers snapshot from 27 December 2026, with five unlisted funds imputed at the 3.63% mean. The record omits historical borrow spikes during 2008, 2020, and 2022 (`wanted: closed-end-fund-borrow-fees`).
- **Survivor-only universe:** The 220-fund basket excludes every closed-end fund that liquidated, merged, or open-ended before December 2026 (`wanted: delisted-closed-end-funds`). The net direction of survivorship bias remains unknown.
- **No short-side tax model:** All return figures are pre-tax because the harness's UK tax rules exclude short positions, dividend-in-lieu payments, and term-fund offshore status.
- **No fresh simulation:** Every return figure in this paper comes from `backtests/closed-end-fund-discounts-within-type.json` and the PR #4487 capacity table. We did not rerun the simulator with alternate borrow-fee paths or liquidity filters.
- **Working paper for Patro et al. (2017):** Because the publisher paywalls the *Journal of Financial Research* text, our summary of Patro et al. (2017) uses their open October 2014 CUNY working paper. We omitted the paywalled Pontiff study mentioned in the strategy write-up because we could not read it in full.

## Conclusion

`closed-end-fund-discounts-within-type` earns its "paper trade" status as a nearly market-neutral liquidity-provision rule with a clear mechanism and positive post-publication returns (+1.27 monthly Sharpe since 2018), yet it is not ready for live capital. Its single-trial DSR of 1.000 fails once the true five-to-thirty-trial search history enters the denominator. Three crisis years (2008, 2009, and 2022) supply 60.4% of post-2004 excess, multi-fund stress days supply 73.9%, post-2022 returns are indistinguishable from zero (+0.52, $t = 1.04$), and live shorting costs, survivorship bias, and taxes remain unmeasured. Paper trading should proceed first as a 6-to-12-month execution audit of live borrow availability, borrow fees, and fill shortfall near a USD 300,000–1,000,000 book size, paired with a multi-year Wald sequential test that expects several years before statistical confirmation.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Baker, M., & Wurgler, J. (2006). *Investor sentiment and the cross-section of stock returns*. The Journal of Finance, 61(4), 1645–1680. [doi.org/10.1111/j.1540-6261.2006.00885.x](https://doi.org/10.1111/j.1540-6261.2006.00885.x).
- Carver, R. (2023). *Advanced futures trading strategies: 30 fully tested strategies for multiple trading styles and time frames*. Harriman House. [systematicmoney.org](https://www.systematicmoney.org/advanced-futures).
- D'Avolio, G. (2002). *The market for borrowing stock*. Journal of Financial Economics, 66(2–3), 271–306. [doi.org/10.1016/S0304-405X(02)00206-4](https://doi.org/10.1016/S0304-405X(02)00206-4).
- Falck, A., Rej, A., & Thesmar, D. (2022). *When do systematic strategies decay?* Quantitative Finance, 22(11), 1955–1969. [doi.org/10.1080/14697688.2022.2098810](https://doi.org/10.1080/14697688.2022.2098810).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lee, C. M. C., Shleifer, A., & Thaler, R. H. (1991). *Investor sentiment and the closed-end fund puzzle*. The Journal of Finance, 46(1), 75–109. [doi.org/10.1111/j.1540-6261.1991.tb03746.x](https://doi.org/10.1111/j.1540-6261.1991.tb03746.x).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- López de Prado, M., Lipton, A., & Zoonekynd, V. (2026). *How to use the Sharpe ratio*. ADIA Lab Research Paper Series, No. 19. [ssrn.com/abstract=5520741](https://ssrn.com/abstract=5520741).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* The Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Patro, D., Piccotti, L. R., & Wu, Y. (2017). *Exploiting closed-end fund discounts: A systematic examination of alphas*. Journal of Financial Research, 40(2), 223–248. [doi.org/10.1111/jfir.12122](https://doi.org/10.1111/jfir.12122).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), *Exploring the limits of bootstrap* (pp. 263–270). Wiley. [stat.purdue.edu](https://www.stat.purdue.edu/research/technical_reports/1991-tr.html).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Wald, A. (1945). *Sequential tests of statistical hypotheses*. The Annals of Mathematical Statistics, 16(2), 117–186. [doi.org/10.1214/aoms/1177731118](https://doi.org/10.1214/aoms/1177731118).

## Appendices

### Appendix A: Reproduce

Every number in this paper comes from `backtests/closed-end-fund-discounts-within-type.json`, `registry/baskets/closed-end-funds.yaml`, `registry/tickers/*.yaml`, and the capacity table on the draft PR #4487 branch (`docs/analyses/closed-end-fund-discounts.md`). Regenerate `results.jsonl` and all three figures with:

```bash
uv run python scripts/closed_end_fund_discounts_study.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_paper_figures.py tests/test_papers.py tests/test_unit_papers.py
```

`scripts/closed_end_fund_discounts_study.py` sets every random seed explicitly: `0` for circular block bootstrap Sharpe intervals (5,000 draws, 6-month blocks), `1` for subperiod Sharpe-difference bootstraps (5,000 draws), and `42`, `43`, and `44` for the 5,000-replicate weekly-return Wald SPRT simulations under the planned edge, the null, and the halved edge.

### Appendix B: Year-by-year excess returns (2000–2026)

**Table B1.** Calendar-year strategy return, three-month Treasury bill return, compounded and summed daily excess return over bills, mean gross exposure, and flagged-day excess return from 2000 to 2026.

| Year | Strategy net | Bills | Compounded excess | Summed excess (pts) | Mean gross exposure | Flagged days / total | Flagged excess (pts) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2000 | +1.98% | 6.05% | −3.83% | −3.81 | 96.6% | 56 / 252 | +1.39 |
| 2001 | +7.22% | 3.57% | +3.52% | +3.50 | 96.7% | 59 / 248 | +1.29 |
| 2002 | +2.23% | 1.64% | +0.58% | +0.63 | 95.2% | 70 / 252 | +2.01 |
| 2003 | +0.05% | 1.03% | −0.97% | −0.95 | 97.0% | 62 / 252 | +1.73 |
| 2004 | +2.17% | 1.39% | +0.77% | +0.78 | 96.4% | 66 / 252 | +1.46 |
| 2005 | +1.89% | 3.20% | −1.27% | −1.27 | 96.5% | 99 / 252 | +0.36 |
| 2006 | +2.82% | 4.87% | −1.96% | −1.97 | 98.2% | 88 / 251 | −0.33 |
| 2007 | +4.35% | 4.57% | −0.22% | −0.20 | 96.3% | 105 / 251 | +1.55 |
| 2008 | +11.88% | 1.46% | +10.27% | +9.87 | 97.3% | 67 / 253 | +5.88 |
| 2009 | +6.25% | 0.15% | +6.08% | +5.95 | 98.8% | 50 / 252 | +2.73 |
| 2010 | +2.15% | 0.14% | +2.00% | +2.00 | 97.8% | 72 / 252 | +2.23 |
| 2011 | −1.87% | 0.06% | −1.93% | −1.93 | 97.4% | 57 / 252 | +0.46 |
| 2012 | +4.97% | 0.09% | +4.88% | +4.77 | 98.5% | 78 / 250 | +2.83 |
| 2013 | +1.78% | 0.06% | +1.72% | +1.71 | 98.7% | 59 / 252 | +1.57 |
| 2014 | +0.71% | 0.03% | +0.67% | +0.68 | 99.0% | 91 / 252 | +1.67 |
| 2015 | +0.04% | 0.05% | −0.01% | +0.00 | 98.2% | 72 / 252 | +0.93 |
| 2016 | +2.71% | 0.32% | +2.38% | +2.37 | 99.0% | 75 / 252 | −0.18 |
| 2017 | −0.96% | 0.94% | −1.88% | −1.89 | 99.0% | 91 / 251 | +0.90 |
| 2018 | +2.18% | 1.98% | +0.20% | +0.21 | 98.2% | 110 / 251 | +3.02 |
| 2019 | +2.39% | 2.12% | +0.27% | +0.27 | 98.1% | 86 / 252 | +1.03 |
| 2020 | +4.87% | 0.38% | +4.47% | +4.41 | 98.2% | 87 / 253 | +0.56 |
| 2021 | +3.84% | 0.05% | +3.80% | +3.73 | 98.2% | 117 / 252 | +1.38 |
| 2022 | +12.29% | 2.02% | +10.07% | +9.61 | 97.3% | 87 / 251 | +5.78 |
| 2023 | +7.71% | 5.24% | +2.34% | +2.32 | 97.8% | 67 / 250 | +2.47 |
| 2024 | +7.08% | 5.22% | +1.77% | +1.76 | 97.8% | 76 / 252 | +0.68 |
| 2025 | +2.44% | 4.21% | −1.70% | −1.71 | 98.2% | 72 / 250 | +0.18 |
| 2026 | +4.94% | 3.82% | +1.07% | +1.08 | 97.5% | 93 / 247 | +2.51 |

## Addenda

### 2026-12-31

The harness ran the rule again, without three faults in the data (#5012). The verdict is still "paper trade", and no conclusion of this paper changes. The figures above are from the first record.

- **What was wrong:** when a fund sells rights to its holders, its price falls by the right's value. Yahoo's closes of nine funds counted that fall as a loss. The fund `SCD` also lacked two payouts, and had two false net asset values.
- **What changed:** the daily Sharpe ratio of the whole record went from +0.493 to +0.492. The monthly ratio went from +0.871 to +0.870 from March 2004, from +1.265 to +1.264 from 2018, and from +0.520 to +0.516 from 2023.

### 2026-12-31 (second rerun)

The harness ran the rule again after fixing missing payouts for `RCS` and `PCM`, two false net asset values on 2026-12-07, and the persistent-premium filter in `fund_reads.matched` (#5105). The verdict is still "paper trade", and no conclusion of this paper changes. The figures above are from the first record.

- **What was wrong:** Yahoo lacked ten 1994–1995 payouts for `RCS` and the 2022-12-09 payout for `RCS` and `PCM`. `XRCSX` and `XPCMX` had false net asset values on 2026-12-07. `fund_reads.WIDEST` froze the net asset value during persistent premiums above 65% (such as `GUT`, `PHK`, `RCS`, and `GGT`).
- **What changed:** the daily Sharpe ratio of the whole record went from +0.49 to +0.51. The monthly ratio went from +0.870 to +0.891 from March 2004, from +1.264 to +1.255 from 2018, and from +0.516 to +0.567 from 2023.

### 2027-01-01

The harness ran the rule again after undoing Yahoo's ex-rights close divisions in `nav(gap)` for 13 funds whose net asset values Yahoo did not scale, and auditing the remaining 126 funds in `closed-end-funds` against Alpha Vantage (#5028). The verdict is still "paper trade", and no conclusion of this paper changes. The figures above are from the first record.

- **What was wrong:** for 13 funds (`ACP`, `AVK`, `BST`, `CLM`, `CRF`, `GAB`, `GGT`, `GGZ`, `GLV`, `GUT`, `JRI`, `NRO` and `UTG`), Yahoo divided closes before an ex-rights day without dividing the net asset value, creating a false discount in `nav(gap)` (up to 5.3% for `GUT`). None of the other 126 funds lacked a rights adjustment in `RIGHTS`.
- **What changed:** the daily Sharpe ratio of the whole record went from +0.511 to +0.503. The monthly ratio went from +0.891 to +0.876 from March 2004, from +1.255 to +1.198 from 2018, from +1.367 to +1.375 from July 2021, and from +0.567 to +0.589 from 2023.
