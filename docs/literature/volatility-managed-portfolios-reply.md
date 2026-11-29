# On the Performance of Volatility-Managed Portfolios

**Citation.** Scott Cederburg (University of Arizona), Michael S. O'Doherty (University of Missouri), Feifei Wang (Miami University) and Xuemin (Sterling) Yan (Lehigh University). "On the performance of volatility-managed portfolios". *Journal of Financial Economics* 138(1), 2020, pp. 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015). Received 19 November 2018, accepted 17 March 2019. The issue's citation is correct. The data are from Kenneth French's and Andrea Frazzini's websites, Lu Zhang, CRSP, Compustat and IBES. The text has no funding or conflict statement.

**Status.** **Planned.** #605 would backtest Moreira and Muir's rule on SPY. This reply says how to build the rule in real time, and that it mostly fails then. So it sets what #605 must choose in advance. No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from the published PDF, 23 pages, which the fourth author hosts on [his Lehigh page](https://www.lehigh.edu/~xuy219/research/COWY.pdf). I extracted it with `pdftotext` in reading order and in its layout. Two subagents read the whole text, one half each, with the layout copy for the tables. I checked 11 quotes and 5 table rows against the text. The equations came through scattered, so I give the formulas in words. The figures came through as labels only, and the Internet Appendix isn't in the PDF.

## Summary

**Claim.** Moreira and Muir (2017) found that scaling a factor by the inverse of last month's variance earns a positive alpha. That alpha comes from a mix of the scaled and the unscaled factor, with weights chosen on the whole sample. Across 103 strategies, scaling alone helps about as often as it hurts. And the mix, built in real time, usually does worse than the unscaled factor.

**Method.**

- **The strategies:** Moreira and Muir's nine equity factors (MKT, SMB, HML, MOM, RMW, CMA, ROE, IA and BAB), and 94 anomaly portfolios. Each anomaly is a value-weighted top-minus-bottom decile. The samples start between 1926 and 1967, and all end in December 2016.
- **The scaled factor:** each month, the factor's return times c / σ², where σ² is the realised variance of its daily returns in the month before. "c∗ is a constant chosen such that fσ ,t and ft have the same full-sample variance." So c uses the whole sample, as in Moreira and Muir.
- **Three tests:**
  1. **Direct:** the scaled factor's Sharpe ratio against the unscaled one, with the Jobson–Korkie test.
  2. **In sample:** Moreira and Muir's spanning regressions, and the best mix of the two, with weights from the whole sample.
  3. **Out of sample:** the mix built in real time. The authors start with 120 months of training data, then estimate on an expanding window. In each month, c is the constant that equalises the two variances over the past. The mean–variance weights use a risk aversion of 5, and "a leverage constraint of |yt | ≤ 5."
- **Measures:** the Sharpe ratio, and the certainty-equivalent return (CER), the mean less 5/2 times the variance.

**Findings, as the source reports them.** Annual figures.

| Setting | Measure | Number |
| --- | --- | --- |
| Table 1, the market, unscaled / scaled | Sharpe ratio | 0.42 / 0.51 (difference p = 0.30) |
| Table 2, 103 strategies, scaled against unscaled | higher / lower Sharpe ratio | 53 (8 significant) / 50 (4) |
| Table 2, momentum strategies | higher Sharpe ratio | 9 of 9, 5 significant |
| Table 3, the market | spanning alpha, t | 4.63%, 3.08 |
| The same, the best mix with weights from the whole sample | weight on scaled / unscaled, Sharpe ratio | 72% / 28%, 0.53 |
| Table 4, 103 strategies | positive spanning alpha | 77 (23 significant) |
| Table 5, the market, out of sample | Sharpe ratio, real-time mix / unscaled | 0.42 / 0.46 (p = 0.64) |
| The same | CER, real-time mix / unscaled | 1.56% / 1.75% (p = 0.83) |
| Table 6, 103 strategies, out of sample | mix beats unscaled, Sharpe / CER | 45 / 31 of 103 |
| Table 9, spanning regressions | estimated breaks, mean | 2.37 |

In their words, the gains that Moreira and Muir report "are earned by combinations of two strategies rather than by the volatility-managed portfolios themselves." Their conclusion: "neither of these methods suggests a pervasive link between volatility management and improved performance for real-time investors." They trace the failure to unstable spanning regressions. For the market, "the strong in-sample performance for volatility-scaled MKT is concentrated in the period surrounding the Great Depression, which occurs early in the sample." Momentum, ROE and BAB are the factors that still gain out of sample.

## Where the claims go beyond the evidence

**No costs, in either paper.** The scaled factor's leverage reaches more than 400% at its 99th percentile, and the real-time mix trades each month. The reply charges no costs, so its failures would only grow after costs. The few that survive, such as momentum, would need costs to be judged.

**The explanation rests on the Internet Appendix.** The market's break tests, and the detail behind the Great Depression claim, are in an appendix that isn't in the PDF.

**Some robustness rows repeat the base case.** In Table 7, risk aversion 10 and no leverage cap give exactly the base case's counts. The paper doesn't explain why.

**A count of wins, with plain per-test significance.** Across 103 strategies at 5%, about five would be significant by chance. The authors test the counts with binomial and bootstrap tests, which is to their credit. But the individual "significant" cases aren't corrected for the number tested.

**One real-time design.** The expanding window, the 120-month start and the leverage cap of 5 are one choice. The authors admit that "Rolling-window estimation could also be preferable to expanding-window estimation" if breaks are large. In their own test, the rolling window gave fewer gains in CER.

## Use in this repo

**The real-time version (point 1).** The reply builds it in two steps, each from past data only:

- **The scale c:** at each month, the constant that gives the scaled and unscaled factor the same variance over the past months. No future month enters.
- **The mix:** mean–variance weights on the scaled factor, the unscaled factor and cash. They come from an expanding window of at least 120 months, with risk aversion 5 and a leverage cap of 5.

What survives out of sample: momentum, ROE and BAB gain significantly. The market, size, value and investment don't. Across all 103 strategies, the real-time mix beats the unscaled factor in Sharpe ratio 45 times, and in CER 31 times.

**The market factor alone (point 2).** It is the case #605 can trade, through SPY.

- **Scaled alone:** a Sharpe ratio of 0.51 against 0.42, not significant (p = 0.30), with c set on the whole sample.
- **In real time:** 0.42 against 0.46 for the plain market, and a CER of 1.56% against 1.75%. That is worse, though not significantly.
- **Why:** the gain is in the years around the Great Depression. SPY's history from Yahoo starts in 1993, so a backtest here can't see those years at all.

So the honest prior for #605 is no gain, before costs. The paper's evidence says the same as `volatility-managed-portfolios.md`'s warnings: the full-sample scale and the spanning regressions overstate a real-time investor's result.

**What #605 must choose in advance (point 3).** #605's draft already asks for a scale set without look-ahead. This paper says how, and adds the rest:

- **The scale c:** from past months only, as the reply sets it, or as a target volatility set before the run.
- **The variance:** the previous calendar month's daily returns, not demeaned, scaled to 22 trading days.
- **The leverage cap:** set before the run. The reply's tests use 1, 1.5, 5 and none. Each is a trial (#7).
- **The comparison:** buy-and-hold of SPY (#261), and the real-time mix, not the spanning alpha. The reply shows that "spanning tests are unsuitable for identifying whether the original or volatility-managed version of a given strategy is superior."
- **The window for the mix,** if #605 tests one: expanding, with at least 120 months. SPY's history gives about 33 years, so the mix has about 23 years out of sample.

**Momentum is the case worth a test.** The repo may test volatility scaling beyond SPY. Then momentum is where this reply finds the gain to hold out of sample. `quantitative-momentum.md` and `value-momentum-everywhere.md` give the repo's momentum rules, and the trials would count in the same ledger.
