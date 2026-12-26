# Exiting Bitcoin and Ether Only After a Year-Long Dollar Rise: The Slower Window Diluted the Signal and Trails Its Parent

Earlier work links a stronger U.S. dollar to tighter global bank leverage and weaker risk-taking. We test a quarterly rule on bitcoin and ether that holds both coins in equal shares when the Federal Reserve's broad dollar index fell over its last 63 or its last 252 daily values. It moves to three-month Treasury bills only when the dollar rose over both windows. From October 2015 to December 2026, net of trading costs, the rule grew 1 to 627, with a daily-annualised Sharpe ratio over bills of 1.24 (1.30 in the autocorrelation-adjusted record) and a maximum drawdown of 79.8%. Under protocol version 11, the repository's evaluator gives it the verdict "paper trade" because its after-tax Sharpe ratio beats the quarterly-reset benchmark's, although its own thesis failed and its mean excess return is negative. We compare the rule with an exposure-matched control that holds the same quarterly book at the rule's 59.8% mean exposure with no gate. The control grew 1 to 174, with a Sharpe ratio of 1.16 and a smaller drawdown of 67.3%. The rule's Sharpe gain over the control is 0.08, with a 95% block-bootstrap interval from −0.29 to +0.45, and 33.9% of replicates lie at or below zero. The rule also trails its 63-day parent on every measure (1.24 against 1.48 in Sharpe ratio, 627 against 1,428 in ending wealth, and 79.8% against 67.5% in maximum drawdown). Four-state decomposition explains why. The 252-day window added back only six quarters, four of them losses, averaging −10.3% against +57.9% in the parent's 21 held quarters (Welch $t = -3.22$). A slower dollar window keeps the book invested during the first quarter of a dollar reversal after a crypto peak. Every slower window from 126 to 504 daily values weakens the 63-day parent. Testing a 0.08 Sharpe gain over the control in a paper trade would require over a millennium, so a forward run can test execution but cannot test the extra window.

**Status:** Published 2026-12-15. Changes since are in the addenda at the end.

## Introduction

Leveraged, risk-tolerant investors hold a large share of bitcoin and ether. If global dollar credit conditions drive their demand for speculative assets, then moves in the U.S. dollar may separate strong quarters for crypto from weak ones. Empirical work on the dollar's risk-taking channel finds that a stronger dollar goes with slower cross-border bank lending in dollars and wider deviations from covered interest parity (Avdjiev et al., 2019). That literature studies international banks, not digital assets. Whether a dollar timing rule adds risk-adjusted value on crypto after costs, or merely reflects lower exposure and benchmark design, remains an open empirical question.

This paper examines [`crypto-dollar-rising-year`](https://open-familyoffice.com/strategies/crypto-dollar-rising-year.html), the fourth member of the repository's `crypto-dollar-falling` family. The parent, `crypto-dollar-falling`, holds bitcoin and ether in equal shares at the start of each quarter when the broad dollar index fell over its last 63 daily values, and holds Treasury bills otherwise. A second member added a 90-day coin-trend entry rule and lost ground by entering quarters just after peaks. A third member, `crypto-dollar-rising-half`, kept the 63-day dollar gate and held half size instead of bills after a rise. This fourth member returns to a binary exit in bills, but exits only when the dollar rose over both 63 daily values (one quarter) and 252 daily values (one year). Its pre-test write-up concluded that the thesis failed because mean excess return was negative and the rule entered 2018's opening crash. Under protocol version 11, however, the evaluator switched its excess test from mean return to after-tax Sharpe ratio over bills. That change moved the recorded verdict from "candidate" to "paper trade". By the project's rule, every strategy with that verdict gets a paper stating its mechanism, its statistical tests, and what paper trading must show before any capital enters.

A rule with 59.8% mean exposure can beat an always-invested benchmark on Sharpe ratio or wealth because of timing skill, quarterly rebalancing of two volatile coins, or noise across 45 quarters. Moreover, `crypto-dollar-rising-year` inherits most of its choices from the 63-day parent while failing the evaluator's own exposure-null pool test ($p = 0.087$ against a 0.05 threshold). The main questions of this paper are whether `crypto-dollar-rising-year` adds value at matched exposure and whether its 252-day dollar window improves upon the 63-day parent.

The contributions of this paper are these:

- An exact replication of the recorded backtest across all 4,090 daily periods from October 2015 to December 2026, matching stored returns within our $10^{-6}$ tolerance (at the $5 \times 10^{-8}$ rounding precision of the 7-decimal record).
- A four-state decomposition of the 63-day and 252-day dollar windows that isolates the six quarters added back by the year-long window and compares their returns with parent-held and exited quarters.
- A matched-exposure test against a flat quarterly book held at the rule's 59.8% mean exposure, beside the full-size benchmark, the 63-day parent, the half-size sibling, a 252-day-only diagnostic gate, and bitcoin buy and hold, with 30-day block-bootstrap intervals.
- A placebo test against 2,000 random gates and 44 circularly shifted gates with the same 18 bill quarters, plus a diagnostic sweep of slower windows from 63 to 504 daily values beside flat matched-exposure controls.
- An analysis of split-half stability, trading costs, drawdowns, stock-factor loadings, failure modes, and the required length and scope of a paper trade.

This paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which records what strategies with the verdict "paper trade" show.

## Related work

The mechanism of the `crypto-dollar-falling` family comes from Avdjiev et al. (2019), whose formal literature review is open in #1604. Following their July 2017 working paper, they study cross-border bank lending flows, cross-currency basis spreads, and global bank equity returns from 2002 to 2015, arguing that a stronger U.S. dollar weakens non-U.S. borrowers' balance sheets and tightens banks' risk-taking capacity. Their paper does not study cryptocurrencies, so extending that channel to a quarterly crypto gate is the strategy family's own step. Gârleanu and Pedersen (2011, [review](../../docs/literature/margin-based-asset-pricing.md)) offer a related funding-constraint channel in which binding margins raise required returns on high-margin assets during funding stress. We do not measure crypto margins or test their model here.

Using past dollar returns to time the next quarter also assumes persistence in broad currency moves over horizons of months. Moskowitz et al. (2012, [review](../../docs/literature/time-series-momentum.md)) report gross-of-cost evidence that 12-month past excess returns predict subsequent monthly returns across 58 liquid futures contracts, including currencies, with persistence lasting up to 12 months before partial reversal. Huang et al. (2020, [review](../../docs/literature/time-series-momentum-is-it-there.md)) challenge that result, showing that asset-by-asset 12-month predictability is weak and that pooled significance stems largely from cross-asset mean differences. Menkhoff et al. (2012, [review](../../docs/literature/currency-momentum.md)) find momentum across currencies, yet their result ranks currencies against each other and concentrates in minor high-cost currencies rather than testing broad dollar persistence. Pairing a 63-day window with a 252-day window tests whether requiring agreement across two horizons cuts false exits or adds turning-point lag.

Cryptocurrency returns follow their own systematic risk factors. Liu et al. (2022, [review](../../docs/literature/crypto-risk-factors.md)) find that three crypto-native factors—crypto market, size, and momentum—price the cross-section of weekly crypto returns. Because the repository's harness records Fama–French and Carhart equity regressions by default, we report those fits while noting that equity alphas on crypto mostly reflect the unspanned crypto market premium rather than timing skill.

Three earlier papers in this repository on the same two Coinbase coins guide our tests. [Half Size in Bitcoin and Ether After the Dollar Rises](../crypto-dollar-rising-half/README.md) tests `crypto-dollar-rising-half` against an exposure-matched flat quarterly control and random gates, showing that the 63-day dollar gate earned its gain. [A Trend Condition That Random Gates Match](../crypto-vol-managed-trend/README.md) finds that 36% of random gates beat a 90-day trend condition on volatility-managed crypto, and concludes that every revision must face its parent. [A Bubble Cap on Bitcoin and Ether That Closed Twice and Cost Money](../crypto-mayer-multiple/README.md) shows that a quarterly equal-weight reset between bitcoin and ether can beat daily rebalancing or single-coin buy and hold without a useful signal. We apply all three lessons here by testing the rule against an exposure-matched quarterly control, its 63-day parent, and random and shifted gates.

Benchmarking and data quality rest on three further works. DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) show that equal-weight $1/N$ portfolios often beat optimised allocations out of sample, which motivates the harness's $1/N$ benchmarks. Ammann et al. (2022, [review](../../docs/literature/crypto-survivorship-bias.md)) find that nearly a third of coins listed from 2014 to 2021 delisted, most at a total loss. Choosing bitcoin and ether in 2026 therefore introduces survivor-selection bias in the asset choice, although Coinbase records no delisting of those two coins. Cong et al. (2023, [review](../../docs/literature/crypto-wash-trading.md)) report that roughly 70% of volume on unregulated crypto exchanges in 2019 was wash trading, whereas regulated venues holding New York's BitLicense, including Coinbase, showed no such pattern.

Our inference rests on Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) for Sharpe ratio standard errors and autocorrelation scaling, Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) for the deflated Sharpe ratio, and López de Prado et al. (2026, [review](../../docs/literature/how-to-use-the-sharpe-ratio.md)) for the harness's non-normal AR(1) Sharpe variance. We also follow Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)) for circular-block resampling, Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) for stepwise multiple testing (StepM), Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) for Sharpe-difference tests, and Harvey and Liu (2015, [review](../../docs/literature/backtesting-haircut-sharpe.md)) for uncounted-trial haircuts. [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) supplies the forward-test horizon formula.

## Method

**Terms and estimators.** Let $r_t$ denote a strategy's daily net return on day $t$ and $r_{f,t}$ denote the daily return on three-month U.S. Treasury bills from FRED's `DTB3` series. A day's *excess return* is $e_t = r_t - r_{f,t}$. Over $T$ daily periods, the annualised *Sharpe ratio over bills* is

$$
\widehat{S} = \frac{\bar{e}}{s_e}\sqrt{365},
$$

where $\bar{e}$ and $s_e$ are the sample mean and standard deviation of $e_t$, scaled by $\sqrt{365}$ because crypto trades every calendar day. Its standard error uses Lo's (2002) independent-normal formula,

$$
\mathrm{SE}(\widehat{S}) = \sqrt{\frac{1 + \widehat{S}_{\mathrm{daily}}^2 / 2}{T}} \cdot \sqrt{365}.
$$

Lo (2002) shows that serial correlation changes multi-period scaling, so the repository's recorded backtests also report an autocorrelation-adjusted annual Sharpe ratio using Lo's factor $\eta(365)$ at the first-order autocorrelation $\hat\rho_1$. For `crypto-dollar-rising-year`, $\hat\rho_1 = -0.047$ (Ljung–Box $p = 2.0 \times 10^{-8}$), which lifts the $\sqrt{365}$ Sharpe ratio from 1.24 to 1.30 in the recorded summary table. To keep all runs comparable across subperiods and placebos, every experiment table in this paper reports $\widehat{S}$ with $\sqrt{365}$ scaling and notes the Lo-adjusted record value alongside it.

The *Sortino ratio* divides mean daily return by the sample downside deviation of returns below zero, annualised by $\sqrt{365}$. *Maximum drawdown* is the largest peak-to-trough fall in cumulative wealth. *Conditional value at risk* (CVaR) is the mean daily return in the worst 5% of days. *Turnover* is the daily mean of summed absolute weight changes. *Mean gross exposure* is the daily mean of summed absolute risky-asset weights. *Capital efficiency* is the ratio of mean excess return to mean capital locked, as recorded by the harness.

Under evaluation protocol version 11, each strategy receives one of three verdicts: *rejected*, *candidate*, or *paper trade*. A *paper trade* runs forward on unseen live data with no money at risk. Earning "paper trade" requires four passing gates. The harness must catch a planted *look-ahead bias* oracle, proving the rule reads no future data. The *deflated Sharpe ratio* (DSR) must reach at least 0.95 (Bailey & López de Prado, 2014), evaluated by the harness with the non-normal AR(1) variance of López de Prado et al. (2026). StepM must reject zero alpha against the benchmark at a 10% family-wise error rate (Romano & Wolf, 2005). Finally, the after-tax Sharpe ratio over bills must beat the benchmark's. The DSR estimates the probability that the true Sharpe ratio beats the expected maximum under the null across $N$ trials after adjusting for skewness, kurtosis, and first-order autocorrelation, correcting for *data snooping* inside the family. *In-sample* observations arrive before a rule's source or proposal date, while *out-of-sample* observations arrive afterward. *Walk-forward* and *fold* splits separate training and test periods chronologically, though this rule fits no internal parameters and runs deterministically from preset thresholds. The harness also flags *survivorship bias* and runs an exposure-null pool test comparing in-market returns against random timing at matching exposure.

**The market, data, and rule.** The rule trades `BTC-USD` and `ETH-USD` on Coinbase Exchange using daily closes, a regulated venue holding New York's BitLicense (Cong et al., 2023). The macro series comes from FRED's nominal broad U.S. dollar index, `DTWEXBGS`, published on U.S. business days. ALFRED point-in-time vintage dates keep each decision on values public by that day, within daily-date resolution. The recorded sample runs from 2 October 2015 to 12 December 2026: 4,090 daily periods covering 45 calendar quarters, with `2026Q4` in progress through 12 December. Because Coinbase `ETH-USD` closes start in May 2016, the rule holds `BTC-USD` alone in `2015Q4`, `2016Q1`, and `2016Q2`, and equal shares of both coins from `2016Q3` onward.

At the first daily bar of each calendar quarter, let $d_{63}$ and $d_{252}$ denote the simple returns of `DTWEXBGS` over its last 63 and 252 published daily values. The rule sets target risky exposure $w_q$ for quarter $q$ according to

$$
w_q = \mathbf{1}\!\left[d_{63} < 0 \lor d_{252} < 0\right].
$$

When $w_q = 1$, the rule divides capital equally across the listed coins and lets weights drift until the next quarter start. When $w_q = 0$, the book holds three-month Treasury bills (`DTB3`). The thesis set both window lengths (63 and 252 business days) before any test, with no sweep.

**The family and its four trials.** `crypto-dollar-rising-year` is the fourth trial in the `crypto-dollar-falling` family, so the DSR deflates over $N = 4$ trials. The earlier three members are `crypto-dollar-falling` (bills when $d_{63} \ge 0$), `crypto-dollar-falling-or-trend` (hold each coin when $d_{63} < 0$ or its own 90-day return is positive), and `crypto-dollar-rising-half` (full size when $d_{63} \le 0$ and half size when $d_{63} > 0$). Under protocol version 11, three of the four members hold the verdict "paper trade", while `crypto-dollar-falling-or-trend` stays "candidate".

**Costs, tax, and benchmark.** Each fill pays the repository's Coinbase Advanced fee schedule plus half of a monthly proportional spread estimated with the close–high–low (CHL) estimator of Abdi and Ranaldo (2017, [review](../../docs/literature/abdi-ranaldo-chl-spread.md)). The simulator caps fills at a share of bar volume and carries any remainder to the next bar. Our study tables report returns net of trading costs and before tax. In its excess-Sharpe gate, the harness applies the United Kingdom individual tax regime with open positions unsold at the end. Since revision #1422, the default benchmark buys each coin at its listing and resets listed coins to equal weights each quarter. Because `ETH-USD` lists mid-quarter in May 2016, the recorded benchmark differs slightly in `2016Q2` from a quarterly book that adds ether at the `2016Q3` rebalance.

**In-sample status and split.** No external paper tests a two-window dollar gate on crypto, so the spec names no source and the harness makes no out-of-sample split. All 45 quarters are therefore in-sample for the family, whose authors wrote the thesis in December 2026 knowing the 2018 and 2022 bear markets. To inspect stability over time, we split the sample descriptively at 1 January 2020 into 17 quarters (`2015–2019`, 1,552 days) and 28 quarters (`2020–2026`, 2,538 days).

**Replication and comparison runs.** The script `scripts/dollar_rising_year_study.py` builds the harness's market from the shared local cache at the recorded timestamp (`2026-12-13T14:02:45Z`) and runs the simulator. Its daily net returns match `backtests/crypto-dollar-rising-year.json` across all 4,090 days within our $10^{-6}$ tolerance (to the 7-decimal rounding precision of the stored series). Using the same quarterly-reset full-size book (`BTC-USD` alone through `2016Q2`, 50/50 `BTC-USD`/`ETH-USD` from `2016Q3`) and the same costs, we run eight comparisons without recording a backtest or adding a trial:

- *The control*: constant 59.8% initial weight each quarter (the rule's mean gross exposure) with no gate. Positive drift between resets yields a realised mean exposure of 61.9%.
- *Full size*: 100% weight in the same quarterly book each quarter (realised exposure 99.9%).
- *The 63-day parent*: `crypto-dollar-falling` ($w_q = 1$ if $d_{63} < 0$, else 0).
- *The half-size sibling*: `crypto-dollar-rising-half` ($w_q = 1$ if $d_{63} \le 0$, else 0.5, noting no quarter has $d_{63} = 0$).
- *Year-only gate*: a diagnostic holding coins only when $d_{252} < 0$.
- *Inverted gate*: a diagnostic holding coins only when both windows rose ($d_{63} \ge 0$ and $d_{252} \ge 0$).
- *Daily $1/N$*: the harness's daily equal-weight rebalance across listed coins.
- *Bitcoin buy and hold*: `BTC-USD` held passively at 100%.

**Statistical tests and figures.** Pairwise Sharpe ratio differences use the paired circular-block bootstrap of Politis and Romano (1992) with 30-day blocks, 5,000 replicates, and seed 0. Those percentile intervals are not studentized as Ledoit and Wolf (2008) advise and may be narrow. Quarterly state gaps use Welch's $t$-statistic, a 2,000-draw permutation test (seed 0), all 44 circular time shifts (keeping regime runs intact), and a leave-one-quarter-out jackknife. The placebo simulates 2,000 random 18-exit gates (seed 1) and all 44 shifted gates on the full-size book. A diagnostic sweep varies the slower window $W \in \{63, 126, 189, 252, 378, 504\}$ daily values paired with $d_{63} < 0$, each beside a flat book at that run's own mean exposure. Figure 1 animates across calendar years before adding group means so readers see how each state accumulated over time. The remaining figures are static.

## What did the six quarters added back by the year window earn?

The 252-day dollar window changed the 63-day parent's action in only six of 45 quarters, and four of those six quarters lost money. Partitioning the 45 quarters by the signs of $(d_{63}, d_{252})$ isolates the slower window's exact effect (Table 1 and Figure 1). In the 21 quarters where the 63-day dollar fell—the parent's held quarters—the full-size book averaged +57.9%. That total combines +47.6% across 10 quarters where both windows fell and +67.2% across 11 quarters where the 63-day dollar fell while the 252-day dollar stayed positive (10 of those 11 were positive). In the six quarters where the 63-day dollar rose while the 252-day dollar stayed negative—the quarters added back by `crypto-dollar-rising-year`—the full-size book averaged −10.3%, with a median of −18.3% and only two positive quarters.

![Figure 1. The six quarters added back by the year window averaged −10%, while the parent's 21 averaged +58% and the 18 exited quarters +12%.](media/quarters.svg)

**Figure 1.** Full-size quarterly return of the rule's BTC and ETH book, net of costs, on a log scale of growth from `2015Q4` to `2026Q4`. Filled circles mark the 21 quarters held by the 63-day parent ($d_{63} < 0$). Diamonds mark the six quarters added back by the 252-day window ($d_{63} \ge 0$ and $d_{252} < 0$). Hollow rings mark the 18 quarters exited to bills ($d_{63} \ge 0$ and $d_{252} \ge 0$). Horizontal lines show each group's mean. The animation adds quarters year by year before revealing the three means.

**Table 1.** Four-state decomposition of full-size quarterly returns across the 63-day and 252-day broad dollar index windows (`2015Q4`–`2026Q4`, 45 quarters).

| Dollar state | Rule action | Parent action | Quarters | Mean return | Median return | Positive quarters |
| --- | --- | --- | --- | --- | --- | --- |
| Both fell ($d_{63} < 0, d_{252} < 0$) | Held | Held | 10 | +47.6% | +46.2% | 7 of 10 |
| 63d fell, 252d rose ($d_{63} < 0, d_{252} \ge 0$) | Held | Held | 11 | +67.2% | +46.5% | 10 of 11 |
| 63d rose, 252d fell ($d_{63} \ge 0, d_{252} < 0$) | Held (added back) | Bills | 6 | −10.3% | −18.3% | 2 of 6 |
| Both rose ($d_{63} \ge 0, d_{252} \ge 0$) | Bills | Bills | 18 | +12.3% | −5.8% | 7 of 18 |

The economic cause of this reversal is turning-point lag. After a multi-quarter crypto bull market during a weak dollar, the first quarter in which the dollar turns up has $d_{63} \ge 0$ while $d_{252}$ stays negative. Waiting for both windows to rise forces the rule to stay fully invested through opening crashes right after major peaks. The six added-back quarters show that pattern clearly: `2018Q1` (−49.9%, after the late-2017 peak), `2021Q2` (−18.1%, after the `2021Q1` peak), `2021Q4` (+6.3%), `2023Q4` (+46.8%, the single strong win), `2025Q4` (−28.3%), and `2026Q2` (−18.5%). Those six quarters earned 68.2 percentage points less per quarter than the parent's 21 held quarters (Welch $t = -3.22$). They even earned 22.6 percentage points less than the 18 quarters exited to bills (Welch $t = -1.04$).

Conversely, the 11 quarters where the 63-day dollar turned down while the 252-day dollar remained positive captured early crypto recoveries after dollar peaks (`2017Q2` +264.8%, `2019Q2` +131.9%, `2020Q4` +141.4%, and `2023Q1` +61.5%). That asymmetry explains why a standalone 252-day gate (`year-only`) fares so poorly. It misses the early recoveries while absorbing the post-peak reversals.

Pooling the six weak added-back quarters with the 21 strong parent quarters weakens the rule's two-state separation (Table 2). Across all 45 quarters, the rule's 27 held quarters averaged +42.7% (median +33.6%) against +12.3% (median −5.8%) in its 18 bill quarters. That 30.5-point gap sits far below the 51.2-point gap of the 63-day parent on these same 45 quarters (+57.9% over 21 held quarters against +6.6% over 24 bill quarters). It also trails the 44.7-point gap reported in [the paper on `crypto-dollar-rising-half`](../crypto-dollar-rising-half/README.md) from the 8 December 2026 snapshot, before `2018Q4` shifted states in the 13 December data. Neither standard test clears 5%: Welch $t = 1.39$, the 2,000-draw permutation $p$-value is 0.092, and the 44-shift $p$-value is 0.133. Leaving out any one quarter keeps the gap between 21.9 points (without `2017Q2`) and 45.1 points (without `2017Q1`, a +261.3% quarter that the gate missed). The gap stays positive in both halves of the record, yet neither half reaches a permutation $p$-value below 0.05.

**Table 2.** Two-state split of full-size quarterly returns between held quarters ($w_q = 1$) and bill quarters ($w_q = 0$, both windows rose), over the full record and each half.

| Span | Quarters (held and bills) | Mean held | Mean bills | Gap | Welch $t$ | Permutation $p$ |
| --- | --- | --- | --- | --- | --- | --- |
| 2015–2019 | 8 and 9 | +81.3% | +25.6% | +55.7 points | 1.15 | 0.139 |
| 2020–2026 | 19 and 9 | +26.5% | −1.0% | +27.5 points | 1.61 | 0.064 |
| All | 27 and 18 | +42.7% | +12.3% | +30.5 points | 1.39 | 0.092 |

## Does the gate add value at the same exposure?

At matched mean exposure, `crypto-dollar-rising-year` shows no clear risk-adjusted gain over a flat book, and it trails both its 63-day parent and its half-size sibling. Table 3 sets the rule beside the exposure-matched control, the full-size quarterly book, the family peers, the diagnostics, and the passive benchmarks across all 4,090 days.

**Table 3.** Full-sample performance, net of costs and before tax (2 October 2015 to 12 December 2026, 4,090 days). Annual Sharpe ratios use $\sqrt{365}$ scaling over `DTB3` bills. Each run's independent-normal standard error is 0.30.

| Run | Growth of 1 | A year | Volatility | Sharpe ratio | Sortino ratio | Max drawdown | Mean exposure |
| --- | --- | --- | --- | --- | --- | --- | --- |
| The rule (`crypto-dollar-rising-year`) | 627 | 77.7% | 58.7% | 1.24 | 1.93 | 79.8% | 59.8% |
| Exposure-matched control (59.8% flat) | 174 | 58.4% | 47.3% | 1.16 | 1.82 | 67.3% | 61.9% |
| Full size each quarter (100%) | 561 | 75.9% | 74.1% | 1.11 | 1.69 | 88.0% | 99.9% |
| 63-day parent (`crypto-dollar-falling`) | 1,428 | 91.2% | 51.1% | 1.48 | 2.40 | 67.5% | 46.4% |
| Half-size sibling (`crypto-dollar-rising-half`) | 1,659 | 93.8% | 58.1% | 1.39 | 2.21 | 66.6% | 73.1% |
| 252-day-only gate (diagnostic) | 8.1 | 20.5% | 47.0% | 0.59 | 0.91 | 71.8% | 35.7% |
| Inverted gate (bills unless both rose) | 0.69 | −3.3% | 45.4% | 0.10 | 0.22 | 94.2% | 40.2% |
| Daily $1/N$ | 186 | 59.4% | 72.9% | 0.98 | 1.48 | 88.7% | 99.9% |
| Bitcoin bought and held | 197 | 60.3% | 66.9% | 1.01 | 1.55 | 83.8% | 100.0% |

The comparison with the control is revealing. Although the rule grew to 3.61 times the control's ending wealth (627 against 174), it took much higher volatility (58.7% against 47.3%) and a deeper drawdown (79.8% against 67.3%). On a risk-adjusted basis, its Sharpe ratio over bills is 1.24 against 1.16 for the flat control, a small gain of 0.08. As Figure 2 shows, the rule pulls ahead of the control during 2022 when both dollar windows rose, yet loses ground against its 63-day parent in `2018Q1` and across `2025Q4` and `2026Q2`.

![Figure 2. The rule ends at 627 against 174 for the control, while the 63-day parent ends at 1,428 and full size at 561.](media/growth.svg)

**Figure 2.** Weekly cumulative growth of 1, net of costs and before tax, on a log scale from October 2015 to December 2026. The exposure-matched control holds the same quarterly-reset BTC and ETH book at 59.8% each quarter with no gate.

Paired block-bootstrap tests show how wide the uncertainty around the control gap is and how clearly the rule trails its parent (Table 4). Against the exposure-matched control, the Sharpe difference of +0.08 has a 95% interval from −0.29 to +0.45, with 33.9% of replicates at or below zero. Against the full-size quarterly book, the difference of +0.13 spans −0.26 to +0.54 (25.5% at or below zero). Against the 63-day parent, `crypto-dollar-rising-year` loses 0.25 in Sharpe ratio (95% interval −0.59 to +0.05), with 93.6% of replicates at or below zero and an ending wealth ratio of 0.44. Against `crypto-dollar-rising-half`, it loses 0.16 in Sharpe ratio (85.0% at or below zero) and ends with 38% of the sibling's wealth. The rule clearly beats only the weak 252-day-only gate (+0.65, 0.2% $\le 0$) and the inverted gate (+1.13, 0.6% $\le 0$). The useful signal comes from the inherited 63-day filter, not from the added 252-day filter.

**Table 4.** Paired Sharpe ratio differences (`rule` minus comparison run) from a 30-day circular-block bootstrap (5,000 replicates, seed 0), beside the ratio of ending wealth (`rule` over comparison).

| Against | Sharpe difference | 2.5% | 97.5% | Replicates $\le 0$ | Ending wealth ratio |
| --- | --- | --- | --- | --- | --- |
| Exposure-matched control | +0.08 | −0.29 | +0.45 | 33.9% | 3.61 |
| Full size (100% quarterly) | +0.13 | −0.26 | +0.54 | 25.5% | 1.12 |
| 63-day parent (`crypto-dollar-falling`) | −0.25 | −0.59 | +0.05 | 93.6% | 0.44 |
| Half-size sibling (`crypto-dollar-rising-half`) | −0.16 | −0.45 | +0.14 | 85.0% | 0.38 |
| 252-day-only gate | +0.65 | +0.19 | +1.14 | 0.2% | 77.70 |
| Inverted gate | +1.13 | +0.24 | +2.07 | 0.6% | 908.01 |
| Daily $1/N$ | +0.26 | −0.12 | +0.67 | 8.7% | 3.37 |
| Bitcoin bought and held | +0.23 | −0.19 | +0.68 | 14.4% | 3.17 |

## Could a random gate do as well?

The rule sits on the edge of random-gate significance, well behind its 63-day peers and in line with the harness's failed pool test. Figure 3 shows the Sharpe ratios of 2,000 random binary gates that hold bills in 18 of the 45 quarters, beside all 44 circular shifts of the rule's own exit sequence. The random gates have a median Sharpe ratio of 0.82 and a 95th percentile of 1.23. Their median sits well below the flat control's 1.16 because random binary switching between 0% and 100% adds variance compared with holding a steady 60% share. Of the 2,000 random gates, 4.8% (96 draws) reach the rule's 1.24 Sharpe ratio, and 4.1% reach its 3.61 ending-wealth ratio over the control. Among the 44 shifted gates, one shift exceeds the rule with a Sharpe ratio of 1.30 (2.3%).

![Figure 3. Of 2,000 random gates with 18 bill quarters, 4.8% reach the rule's Sharpe ratio of 1.24. One of 44 shifted gates exceeds it.](media/placebo.svg)

**Figure 3.** Bars show the distribution of Sharpe ratios over bills for 2,000 random binary gates with 18 bill quarters on the rule's quarterly BTC and ETH book (seed 1). Ticks below the axis mark the 44 circular shifts of the rule's own exit sequence. The solid line marks the rule (1.24), and the dashed line marks the constant 59.8% control (1.16).

This borderline placebo result agrees with two other findings in the repository. First, in the recorded backtest, the evaluator's own exposure-null pool test gives $p = 0.087$ (91.4th percentile), so `crypto-dollar-rising-year` fails to enter the shared portfolio pool. Both `crypto-dollar-falling` ($p = 0.006$) and `crypto-dollar-rising-half` ($p = 0.011$) pass that test. Second, in [the paper on `crypto-dollar-rising-half`](../crypto-dollar-rising-half/README.md), only 1.1% of random gates and zero of 44 shifted gates reached the 63-day half-size rule. Diluting the 63-day gate with the 252-day override quadrupled the random-gate match rate. The placebo also keeps binary 0/100% switching unchanged. Against a smoother constant 60% control (1.16), the rule's gain falls to 0.08 because steady fractional sizing avoids binary timing variance.

## Where did the ending wealth come from, and how does the window length matter?

Splitting the rule's ending wealth over bitcoin separates the dollar gate from exposure scaling and the two-coin book (Table 5). The rule ends at 3.17 times bitcoin's wealth (627 against 197). Three multiplicative steps explain that ratio. The gate over the exposure-matched control multiplies wealth by 3.61 ($\Delta \ln W = +1.28$). Cutting exposure from 100% to 59.8% multiplies wealth by 0.31 ($\Delta \ln W = -1.17$) because crypto's mean return far exceeds bills. Holding the quarterly-reset two-coin book instead of bitcoin alone multiplies wealth by 2.84 ($\Delta \ln W = +1.04$). The gate's wealth gain over the flat control reflects avoiding 2022 and parts of 2018–2019, yet it barely offsets the exposure drag against the full-size quarterly benchmark (wealth ratio 1.12).

**Table 5.** Multiplicative attribution of the rule's ending wealth over bitcoin buy and hold, net of costs and before tax.

| Step | First run | Second run | Log wealth gap | Ending wealth ratio |
| --- | --- | --- | --- | --- |
| The gate | The rule | Exposure-matched control | +1.28 | 3.61 |
| The size | Exposure-matched control | Full size (100% quarterly) | −1.17 | 0.31 |
| The book | Full size (100% quarterly) | Bitcoin bought and held | +1.04 | 2.84 |
| The whole | The rule | Bitcoin bought and held | +1.16 | 3.17 |

A diagnostic sweep of the slower dollar window $W$ paired with the 63-day gate shows that the drop at $W = 252$ is systematic rather than accidental (Figure 4). At $W = 63$ (the parent alone, holding 21 quarters), the gated Sharpe ratio is 1.48 against 1.17 for its matched-exposure flat control, a gap of +0.31. Raising $W$ to 126, 189, or 252 daily values adds four to six quarters and cuts the Sharpe ratio to 1.21, 1.27, and 1.24. That shrinks the spread over matched flat exposure to +0.04, +0.10, and +0.08 while lifting maximum drawdowns from 67.5% to 75.6%–79.8%. Extending $W$ to 378 or 504 daily values pulls the gated Sharpe ratio down to 1.07 and 1.10, below the flat matched-exposure controls (1.15 and 1.16), with an 88.0% drawdown at 378 days. Every slower window weakens the 63-day gate. These six diagnostic runs are not registered trials and informed no parameter choice.

![Figure 4. Every slower window lowers the Sharpe ratio below the 63-day parent's 1.48, from 1.24 at 252 days down to 1.07 at 378 days.](media/windows.svg)

**Figure 4.** Diagnostic sensitivity of the two-window gate ($d_{63} < 0$ or $d_W < 0$) across slower windows $W \in \{63, 126, 189, 252, 378, 504\}$ daily values, beside a flat quarterly book at each run's mean exposure (rings). $W = 63$ is the parent `crypto-dollar-falling`, and the large dot at $W = 252$ is the registered rule `crypto-dollar-rising-year`.

Split-half results expose another weakness (Table 6). In the first half (`2015–2019`), `crypto-dollar-rising-year` trailed the exposure-matched control on Sharpe ratio (1.59 against 1.60), whereas the 63-day parent reached 1.99 and `crypto-dollar-rising-half` reached 1.91. Holding `2018Q1` (−49.9%) erased the gate's early edge. In the second half (`2020–2026`), the rule beat the control on Sharpe ratio (1.01 against 0.83) by holding bills through all of 2022. Even there, it trailed both the 63-day parent (1.14) and the half-size sibling (1.02), and took a 79.8% maximum drawdown—worse than the control's 52.4%, the parent's 67.5%, the sibling's 66.6%, and the 100% book's 76.5%.

**Table 6.** Yearly return, Sharpe ratio over bills, and maximum drawdown in each half of the record, net of costs and before tax.

| Span | Run | A year | Sharpe ratio | Max drawdown |
| --- | --- | --- | --- | --- |
| 2015–2019 | The rule | 123.6% | 1.59 | 66.0% |
| 2015–2019 | Exposure-matched control | 109.1% | 1.60 | 67.3% |
| 2015–2019 | Full size (100%) | 157.3% | 1.54 | 88.0% |
| 2015–2019 | 63-day parent | 160.0% | 1.99 | 50.8% |
| 2015–2019 | Half-size sibling | 181.8% | 1.91 | 62.5% |
| 2015–2019 | Bitcoin | 122.0% | 1.41 | 83.8% |
| 2020–2026 | The rule | 54.4% | 1.01 | 79.8% |
| 2020–2026 | Exposure-matched control | 33.7% | 0.83 | 52.4% |
| 2020–2026 | Full size (100%) | 39.4% | 0.79 | 76.5% |
| 2020–2026 | 63-day parent | 58.5% | 1.14 | 67.5% |
| 2020–2026 | Half-size sibling | 54.1% | 1.02 | 66.6% |
| 2020–2026 | Bitcoin | 31.3% | 0.71 | 76.7% |

## What do costs, drawdowns, factors, and the family show?

Trading costs do not explain why the rule trails its parent. Because `crypto-dollar-rising-year` exits less often, its daily turnover is 0.51% of the book, against 0.69% for the parent and 0.16% for the control. Fees and CHL-estimated spreads cost 3.3% of capital a year, taking 4.1% of pre-cost Sharpe ratio, well inside the one-third trading-speed limit (Carver, 2023, [review](../../docs/literature/advanced-futures-trading-strategies.md)). The parent pays 4.4% a year (5.4% of Sharpe), and the control pays 1.0% a year (1.8% of Sharpe). Because Abdi and Ranaldo (2017) test CHL only on U.S. equities and the estimator can overstate small spreads under high volatility, the strategy spec still lists historical quoted Coinbase spreads as wanted data.

Drawdowns show the real cost of the year-long filter. The rule's 79.8% maximum drawdown occurred between August 2025 and December 2026, not in 2018 (where it fell 66.0%). Across those five quarters, the 252-day window kept the book invested in `2025Q4` (−28.3%) and `2026Q2` (−18.5%), two quarters where the 63-day parent held bills. The rule then missed the `2026Q3` rally (+54.7%) and re-entered `2026Q4` (−45.5%). In addition, the harness warns that the rule's lower tail exponent is $2.19 \pm 0.15$, more than two standard errors below 4. Under such heavy downside tails, kurtosis-based Sharpe standard errors and DSR values can understate risk.

Equity factors explain under 5% of daily variance across the 2,786 overlapping trading days in the record. On the Fama–French five-factor model plus momentum ($R^2 = 4.8\%$), the rule loads positively on the stock market ($0.59 \pm 0.18$) and momentum ($0.17 \pm 0.06$), and negatively on profitability ($-0.40 \pm 0.15$). Loadings on size ($0.21 \pm 0.13$), value ($0.09 \pm 0.12$), and investment ($0.02 \pm 0.19$) are near zero, leaving an annualised alpha of $70.0\% \pm 18.4\%$. Carhart's four factors ($R^2 = 4.5\%$) give a market loading of $0.62 \pm 0.18$, size $0.34 \pm 0.14$, momentum $0.20 \pm 0.06$, and alpha $69.3\% \pm 18.4\%$. The rule's stock-market beta is 0.65 on down days against 0.54 on up days, showing downside co-movement with equities. As Liu et al. (2022) imply, that large equity alpha mostly captures the unspanned crypto premium rather than dollar timing. A flat exposure-matched book earns a similar equity alpha.

Setting all four family members side by side under protocol version 11 shows that two peers dominate `crypto-dollar-rising-year` (Table 7). All three promoted members pass DSR (over four trials), StepM, and the protocol 11 after-tax Sharpe gate. Yet `crypto-dollar-rising-year` posts the lowest recorded Sharpe ratio (1.30 against 1.54 and 1.45), the deepest drawdown (79.8% against 67.5% and 66.6%), and the thinnest after-tax Sharpe margin over the benchmark (+0.0029 a day against +0.0128 and +0.0122). It is also the only promoted member that fails the evaluator's pool-candidate exposure-null test ($p = 0.087$).

**Table 7.** The four members of the `crypto-dollar-falling` family from their recorded backtests of 13 December 2026 under protocol version 11. Recorded Sharpe ratios use the harness's Lo-adjusted annualisation.

| Strategy | Verdict | A year | Recorded Sharpe | Max drawdown | Mean exposure | DSR (4 trials) | Pool null $p$ | Pool check |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `crypto-dollar-falling` (parent) | paper trade | 91.3% | 1.54 | 67.5% | 46.4% | 1.000 | 0.006 | Pass |
| `crypto-dollar-falling-or-trend` | candidate | 58.6% | 1.04 | 85.2% | 79.4% | 0.996 | 0.491 | Fail |
| `crypto-dollar-rising-half` | paper trade | 93.9% | 1.45 | 66.6% | 73.1% | 1.000 | 0.011 | Pass |
| `crypto-dollar-rising-year` | paper trade | 77.8% | 1.30 | 79.8% | 59.8% | 1.000 | 0.087 | Fail |

## What could make it fail?

Five risks threaten `crypto-dollar-rising-year` out of sample. First, *turning-point lag* follows directly from the rule's design. As Table 1 shows, waiting for a full year of dollar strength keeps the book 100% invested in the first quarter of a post-peak dollar reversal, which already cost −49.9% in `2018Q1`, −18.1% in `2021Q2`, and −28.3% in `2025Q4`. Second, *macro regime coincidence* may account for the remaining lead over bills, because the rule's best relative years (2018–2019 and 2022) coincided with Federal Reserve rate hikes and dollar rallies. During a crypto-specific crash with a falling dollar, the rule stays fully invested. Third, *market-structure shifts*—including spot bitcoin and ether exchange-traded funds, institutional custody, and evolving stablecoin liquidity—may change the marginal buyer and weaken any tie to cross-border bank dollar funding. Fourth, *crowding* could erode a simple public quarterly rule if large investors trade around quarter-end dollar moves. *Capacity* itself is unlikely to bind a private book trading at most four times a year in `BTC-USD` and `ETH-USD`. Fifth, *tail and correlation risk* remain acute, with an 80% drawdown, a lower tail exponent of 2.19, and higher downside equity beta.

Two live outcomes would refute the rule's timing claim after December 2026. The first is a zero or negative return gap between held quarters and exited quarters on the full-size book. The second occurs when the `63d rose, 252d fell` state posts negative excess returns relative to bills. Because the thesis sought to improve on `crypto-dollar-falling`, continued underperformance against the 63-day parent in live quarters would also show that the 252-day override adds noise rather than signal.

## What must a paper trade show?

From [How Long Must a Paper Trade Run?](../paper-trading-length/README.md), a one-sided 5% test with 80% power on independent returns requires approximately

$$
T = \frac{(z_{0.95} + z_{0.80})^2}{S^2} \approx \frac{6.18}{S^2}
$$

years of calendar time, regardless of sampling frequency, where $S$ is the true live annual Sharpe ratio. Testing whether `crypto-dollar-rising-year` beats Treasury bills at its $\sqrt{365}$ backtest Sharpe ratio of 1.24 requires 4.0 years (and 16.1 years if live Sharpe decays by half). Yet beating bills tests only the positive risk premium of bitcoin and ether. It does not test whether the two-window dollar gate adds value.

Testing the gate requires powering for the incremental Sharpe ratio over the exposure-matched control (+0.076) or over the full-size quarterly benchmark (+0.133). At +0.076, the set-length formula gives 1,069 years. At +0.133, it gives 350 years. Even without decay, no practical paper trade can establish that `crypto-dollar-rising-year` beats a steady 60% allocation to the same two coins. Nor can a few years test the four-state split. At the historical pace of six `63d rose, 252d fell` quarters in 11.2 years—roughly one every two years—a one-year paper trade often sees zero quarters where the 252-day window differs from the 63-day parent.

A paper trade of `crypto-dollar-rising-year` therefore serves only narrow operational checks and does not justify live capital on its own:

- Check each quarter that live orders match the backtest's exact ALFRED point-in-time `DTWEXBGS` readings and target sizes, and compare realised spreads with the range-based cost model.
- Report the exposure-matched 59.8% control and the 63-day parent beside the rule each quarter so every new observation updates Tables 1 and 3.
- Withhold live capital while both `crypto-dollar-falling` and `crypto-dollar-rising-half` beat `crypto-dollar-rising-year` on Sharpe ratio, drawdown, and pool eligibility.

## Discussion

`crypto-dollar-rising-year` highlights an instructive edge case in protocol version 11. Switching the excess gate from arithmetic mean return to after-tax Sharpe ratio over bills corrected a genuine bias: a lower-exposure timing rule should not fail solely because holding bills lowers arithmetic mean return. That update rightly restored `crypto-dollar-falling` and `crypto-dollar-rising-half` to "paper trade". Yet the same gate also promoted `crypto-dollar-rising-year`, although its own pre-test write-up rejected the thesis, its matched-exposure Sharpe gain is only +0.08 (33.9% bootstrap replicates $\le 0$), and it fails the pool-candidate exposure-null test ($p = 0.087$).

The core lesson echoes [A Trend Condition That Random Gates Match](../crypto-vol-managed-trend/README.md): a revision can inherit enough of its parent's edge to clear standalone hurdles while making the parent worse. Because `crypto-dollar-rising-year` agrees with `crypto-dollar-falling` in 39 of 45 quarters, it rides the parent's 63-day signal past DSR, StepM, and the benchmark-Sharpe gate. Isolating the six quarters where the two rules differ reveals the damage: the 252-day override averaged −10.3% and deepened maximum drawdown by 12.3 percentage points.

Other macro explanations also fit the signal inherited from the 63-day gate. Dollar rallies in 2018 and 2022 coincided with Federal Reserve rate increases and broad risk-off episodes, not solely the bank-leverage channel proposed by Avdjiev et al. (2019). The rule's higher downside equity beta (0.65 against 0.54 on up days) aligns with a common global risk-appetite factor. Finally, while DSR deflates over four recorded trials in `crypto-dollar-falling`, it ignores other macro indicators that researchers could test on crypto. Harvey and Liu (2015) show that uncounted trials require steeper Sharpe haircuts whose true size remains unknown here.

## Limitations

- **Entirely in-sample record.** No published source dates this rule on crypto. The authors designed the family in December 2026 knowing 2018 and 2022, so the 2020 split is descriptive rather than out of sample.
- **Tiny disagreement sample.** Only 45 quarters exist, and the 252-day window disagrees with the 63-day parent in just six quarters, leaving low power on the added window.
- **Uncounted macro trials.** The DSR adjusts for four family trials, not for other macro filters or lookbacks that researchers might try on bitcoin and ether.
- **Survivor selection.** Picking `BTC-USD` and `ETH-USD` in 2026 selects the two largest surviving coins from a market with heavy delisting attrition (Ammann et al., 2022).
- **Estimated spreads and current fee schedule.** Costs use today's Coinbase Advanced schedule and the CHL estimator of Abdi and Ranaldo (2017), tested on U.S. stocks rather than crypto, instead of historical quoted order-book spreads.
- **Fat tails and serial correlation.** Daily autocorrelation ($\hat\rho_1 = -0.047$) affects annualisation (Lo, 2002). With a lower tail exponent of $2.19 \pm 0.15$, normal-theory Sharpe errors and non-studentized bootstrap intervals may understate uncertainty (Bailey & López de Prado, 2014). Ledoit and Wolf (2008) advise studentized resampling for Sharpe differences.
- **No direct test of the credit channel.** We measure neither bank leverage nor covered interest parity deviations nor crypto margin rates, so this study cannot separate the Avdjiev et al. (2019) channel from U.S. rate cycles.

## Conclusion

Although protocol version 11 gives `crypto-dollar-rising-year` the verdict "paper trade", the strategy does not earn that status from its own added rule. Against an exposure-matched flat quarterly book held at 59.8% with no gate, its Sharpe ratio gain is 0.08 (1.24 against 1.16, 95% interval −0.29 to +0.45), with a deeper drawdown (79.8% against 67.3%). Every useful part of its record comes from the 63-day gate inherited from `crypto-dollar-falling`. The six quarters added back by the 252-day window averaged −10.3% and cost 0.25 in Sharpe ratio, more than half of ending wealth, and 12.3 percentage points of extra drawdown relative to its parent. Testing a 0.08 Sharpe lift in paper trading requires over a thousand years, and both `crypto-dollar-falling` and `crypto-dollar-rising-half` dominate this rule within its own family.

## References

- Abdi, F., & Ranaldo, A. (2017). *A simple estimation of bid-ask spreads from daily close, high, and low prices*. The Review of Financial Studies, 30(12), 4437–4480. [doi.org/10.1093/rfs/hhx084](https://doi.org/10.1093/rfs/hhx084).
- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. Working paper, University of St. Gallen. [alexandria.unisg.ch](https://www.alexandria.unisg.ch/handle/20.500.14171/108037).
- Avdjiev, S., Du, W., Koch, C., & Shin, H. S. (2019). *The dollar, bank leverage, and deviations from covered interest parity*. American Economic Review: Insights, 1(2), 193–208. [doi.org/10.1257/aeri.20180322](https://doi.org/10.1257/aeri.20180322).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Carver, R. (2023). *Advanced futures trading strategies: 30 fully tested strategies for multiple trading styles and time frames*. Harriman House. [harriman-house.com](https://harriman-house.com/advancedfuturestradingstrategies).
- Cong, L. W., Li, X., Tang, K., & Yang, Y. (2023). *Crypto wash trading*. Management Science, 69(11), 6427–6454. [doi.org/10.1287/mnsc.2021.02709](https://doi.org/10.1287/mnsc.2021.02709).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Gârleanu, N., & Pedersen, L. H. (2011). *Margin-based asset pricing and deviations from the law of one price*. Review of Financial Studies, 24(6), 1980–2022. [doi.org/10.1093/rfs/hhr027](https://doi.org/10.1093/rfs/hhr027).
- Harvey, C. R., & Liu, Y. (2015). *Backtesting*. Journal of Portfolio Management, 42(1), 13–28. [doi.org/10.3905/jpm.2015.42.1.013](https://doi.org/10.3905/jpm.2015.42.1.013).
- Huang, D., Li, J., Wang, L., & Zhou, G. (2020). *Time series momentum: Is it there?* Journal of Financial Economics, 135(3), 774–794. [doi.org/10.1016/j.jfineco.2019.08.004](https://doi.org/10.1016/j.jfineco.2019.08.004).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Liu, Y., Tsyvinski, A., & Wu, X. (2022). *Common risk factors in cryptocurrency*. Journal of Finance, 77(2), 1133–1177. [doi.org/10.1111/jofi.13119](https://doi.org/10.1111/jofi.13119).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- López de Prado, M., Lipton, A., & Zoonekynd, V. (2026). *How to use the Sharpe ratio* (ADIA Lab Research Paper Series, No. 19). [SSRN 5520741](https://ssrn.com/abstract=5520741).
- Menkhoff, L., Sarno, L., Schmeling, M., & Schrimpf, A. (2012). *Currency momentum strategies*. Journal of Financial Economics, 106(3), 660–684. [doi.org/10.1016/j.jfineco.2012.06.009](https://doi.org/10.1016/j.jfineco.2012.06.009).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Reproduce

The daily Coinbase closes for `BTC-USD` and `ETH-USD`, FRED's `DTWEXBGS` vintages, and `DTB3` bill rates sit on the project's Modal Volume. `scripts/backtest.py` caches them locally under `~/.cache/open-familyoffice/backtests/shared`.

```bash
uv run python scripts/backtest.py crypto-dollar-rising-year   # recorded backtest
uv run python scripts/dollar_rising_year_study.py             # papers/crypto-dollar-rising-year/results.jsonl
uv run python scripts/paper_figures.py                        # SVG figures
```

`scripts/dollar_rising_year_study.py` aborts if its replicated daily net returns differ from `backtests/crypto-dollar-rising-year.json` by more than $10^{-6}$ on any day, if the resized quarterly book disagrees with the rule, or if any comparison run spans different timestamps. The circular-block bootstrap uses 5,000 replicates with 30-day blocks and seed 0. The permutation test uses 2,000 draws with seed 0, and the placebo uses 2,000 random 18-exit gates with seed 1. The script records no backtest, so it adds no trial to the family.

### Each quarter

**Table A1.** Each quarter's two-window dollar state, rule exposure size, and compounded net return for the full-size quarterly book, the rule, the 63-day parent (`crypto-dollar-falling`), and the exposure-matched control (59.8% each quarter). The final quarter ends on 12 December 2026. The book holds `BTC-USD` alone through `2016Q2` and equal shares of `BTC-USD` and `ETH-USD` from `2016Q3`.

| Quarter | Dollar state (63d, 252d) | Size | Full-size book | Rule | Parent | Control |
| --- | --- | --- | --- | --- | --- | --- |
| 2015Q4 | both rose | 0.00 | +80.6% | +0.0% | +0.0% | +48.5% |
| 2016Q1 | both rose | 0.00 | −4.1% | +0.1% | +0.1% | −2.6% |
| 2016Q2 | 63d fell, 252d rose | 1.00 | +62.4% | +60.5% | +60.5% | +37.3% |
| 2016Q3 | both rose | 0.00 | +2.6% | −1.5% | −1.5% | −0.7% |
| 2016Q4 | 63d fell, 252d rose | 1.00 | +11.4% | +10.3% | +10.3% | +6.8% |
| 2017Q1 | both rose | 0.00 | +261.3% | −1.2% | −1.2% | +157.4% |
| 2017Q2 | 63d fell, 252d rose | 1.00 | +264.8% | +262.4% | +262.4% | +158.3% |
| 2017Q3 | 63d fell, 252d rose | 1.00 | +46.5% | +46.5% | +46.5% | +27.3% |
| 2017Q4 | both fell | 1.00 | +177.2% | +177.2% | +177.2% | +106.2% |
| 2018Q1 | 63d rose, 252d fell | 1.00 | −49.9% | −49.9% | −1.7% | −29.9% |
| 2018Q2 | both fell | 1.00 | +6.2% | +6.2% | +4.5% | +3.6% |
| 2018Q3 | both rose | 0.00 | −22.9% | −1.3% | −1.3% | −13.5% |
| 2018Q4 | both rose | 0.00 | −40.9% | +0.6% | +0.6% | −24.3% |
| 2019Q1 | both rose | 0.00 | +4.5% | +0.6% | +0.6% | +2.7% |
| 2019Q2 | 63d fell, 252d rose | 1.00 | +131.9% | +129.0% | +125.3% | +79.1% |
| 2019Q3 | both rose | 0.00 | −30.8% | −1.3% | −1.4% | −18.4% |
| 2019Q4 | both rose | 0.00 | −20.1% | +0.4% | +0.4% | −11.9% |
| 2020Q1 | both fell | 1.00 | −1.4% | −2.3% | −3.0% | −0.7% |
| 2020Q2 | both rose | 0.00 | +53.9% | −2.3% | −1.6% | +32.3% |
| 2020Q3 | 63d fell, 252d rose | 1.00 | +33.6% | +31.7% | +32.0% | +20.0% |
| 2020Q4 | 63d fell, 252d rose | 1.00 | +141.4% | +141.4% | +141.4% | +84.5% |
| 2021Q1 | both fell | 1.00 | +133.9% | +133.9% | +133.9% | +79.9% |
| 2021Q2 | 63d rose, 252d fell | 1.00 | −18.1% | −18.1% | −1.7% | −11.0% |
| 2021Q3 | both fell | 1.00 | +49.6% | +49.6% | +47.9% | +29.8% |
| 2021Q4 | 63d rose, 252d fell | 1.00 | +6.3% | +6.3% | −1.8% | +3.7% |
| 2022Q1 | both rose | 0.00 | −5.7% | −1.5% | +0.1% | −3.4% |
| 2022Q2 | both rose | 0.00 | −63.9% | +0.3% | +0.3% | −38.1% |
| 2022Q3 | both rose | 0.00 | +11.9% | +0.7% | +0.7% | +7.0% |
| 2022Q4 | both rose | 0.00 | −11.4% | +1.0% | +1.0% | −6.4% |
| 2023Q1 | 63d fell, 252d rose | 1.00 | +61.5% | +59.3% | +58.9% | +37.2% |
| 2023Q2 | 63d fell, 252d rose | 1.00 | +6.4% | +6.4% | +6.4% | +4.3% |
| 2023Q3 | both fell | 1.00 | −9.2% | −9.2% | −9.2% | −5.0% |
| 2023Q4 | 63d rose, 252d fell | 1.00 | +46.8% | +46.8% | −1.7% | +28.5% |
| 2024Q1 | both fell | 1.00 | +53.1% | +53.1% | +50.8% | +32.2% |
| 2024Q2 | both rose | 0.00 | −5.9% | −1.5% | −2.1% | −3.1% |
| 2024Q3 | both rose | 0.00 | −16.1% | +1.3% | +1.3% | −9.1% |
| 2024Q4 | both fell | 1.00 | +45.8% | +44.8% | +45.4% | +27.9% |
| 2025Q1 | both rose | 0.00 | −26.5% | +0.4% | +1.6% | −15.5% |
| 2025Q2 | 63d fell, 252d rose | 1.00 | +24.7% | +25.4% | +26.1% | +15.3% |
| 2025Q3 | both fell | 1.00 | +46.5% | +46.5% | +46.5% | +28.2% |
| 2025Q4 | 63d rose, 252d fell | 1.00 | −28.3% | −28.3% | +1.2% | −16.6% |
| 2026Q1 | both fell | 1.00 | −26.0% | −26.0% | −29.6% | −15.3% |
| 2026Q2 | 63d rose, 252d fell | 1.00 | −18.5% | −18.5% | −2.0% | −10.7% |
| 2026Q3 | both rose | 0.00 | +54.7% | +1.3% | +1.0% | +33.1% |
| 2026Q4 | 63d fell, 252d rose | 1.00 | −45.1% | −45.5% | −45.6% | −26.7% |

### The models used

Claude Opus 5.5 proposed and backtested `crypto-dollar-rising-year` in draw `draw-1210141235` (#2561). Gemini 4 Neon designed and ran the study in this paper, drew its figures, and wrote the manuscript. A separate fresh agent session performed the independent coverage and citation review.
