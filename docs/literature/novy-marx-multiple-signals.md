# Backtesting Strategies Based on Multiple Signals

**Citation.** Robert Novy-Marx (Simon Graduate School of Business, University of Rochester, and NBER). "Backtesting Strategies Based on Multiple Signals." NBER Working Paper 21329, July 2015, JEL C58 and G11 ([nber.org/papers/w21329](https://www.nber.org/papers/w21329)). A working paper, not peer reviewed, and I didn't look for a later journal version. No code or data. The returns come from CRSP and Compustat, which need a licence. The paper states no funding.

**Status.** **Planned.** #7's trial ledger must count each candidate signal and each choice of sign and weight, and #11 can use the paper's best k-of-n critical values. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-27 from the NBER PDF, 43 pages, extracted with `pdftotext`. I read all of it in the author's own words: Sections 1 to 5, Tables 1 and 2, and Appendices A to D. Some formulas came through garbled, and I read them from their structure. I saw the figures only as captions and axes, and read no numbers from their curves. I recomputed the model's critical values, five cells of Table 1, the k ≈ n/2 rule and the 1.27√k figure.

## Summary

**Claim.** A strategy that combines several signals has a biased backtest, even when the researcher uses every signal tried. The bias comes from signing each signal so that it predicts positive returns in sample. With selection added, the best k of n signals carry almost the bias of the single best of n^k signals.

**Method.**

- **Two biases.** Selection bias comes from using the best k of n candidates. Overfitting bias comes from signing each signal by its in-sample return, even with k = n.
- **The empirical test.** 10,000 sets of n random signals, each a standard normal z-score drawn per stock each June. Long/short strategies hold stocks in proportion to the demeaned signal times market equity, on CRSP returns from July 1993 to December 2014.
- **Two ways to combine.** Equal weights on the k signals, or weights in proportion to each signal's in-sample t-statistic ("signal-weighted").
- **The model.** The n strategies' t-statistics are independent standard normals. The equal-weighted composite then has t = (sum of the top k |t|) / √k, and the signal-weighted composite has t = √(sum of their squares). For k = n, the signal-weighted t follows a chi distribution with n degrees of freedom.
- **The metric.** The t-statistic of the strategy's mean excess return, and its 5% critical value under the null that no signal predicts returns.
- **Appendix A.** Rank-weighted, z-score-weighted and tercile-sorted strategies on book-to-market, July 1963 to December 2014.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Section 2.2: k signals that each backtest at t ≈ 1 or 1.5 | composite t | almost t × √k |
| Section 2.3.2: empirical, best 1-of-1 | 5% critical t | 2.1 |
| Section 2.3.2: empirical, best 3 of 10 | 5% critical t | almost 4 |
| The same, best 3 of 20 | 5% critical t | almost 5 |
| The same, best 7 of 100 | 5% critical t | almost 7 |
| Section 3.2.2: model against empirical critical values | gap | model about 7% lower |
| Section 3.3.1: equal-weighted signals | number of signals that maximises the backtest t | about n/2, from (k + 1)/(n + 1) ≈ 0.541 |
| The same, best n/2 of n | expected t | 1.27 √k, against 0.8 √k with no selection |
| Table 1, equal-weighted: best 3 of 20 | single-signal candidates with the same critical value | 1,250 |
| The same, best 5 of 50 | the same | 900,000 |
| Table 1, signal-weighted: best 3 of 20 | the same | 1,810 |
| Section 4 | growth of that number | roughly n^k |
| Appendix A: rank-weighted on equal-weighted tercile book-to-market | adjusted R² | 99.4% |

I recomputed the model by simulation, with 400,000 draws of n independent standard normals for each cell:

| Best k of n | 5% critical t, equal-weighted | Single-signal equivalent, mine and Table 1's | 5% critical t, signal-weighted | Single-signal equivalent, mine and Table 1's |
| --- | --- | --- | --- | --- |
| 2 of 10 | 3.33 | 59 and 57 | 3.40 | 75 and 73 |
| 3 of 10 | 3.61 | 169 and 164 | 3.73 | 266 and 260 |
| 3 of 20 | 4.11 | 1,280 and 1,250 | 4.19 | 1,842 and 1,810 |
| 5 of 50 | 5.43 | 915,711 and 900,000 | 5.53 | 1,580,496 and 1,550,000 |
| 2 of 100 | 4.42 | 5,261 and 5,220 | 4.45 | 6,056 and 6,020 |

Each pair agrees to within about 3%, which is the size of my simulation error so far out in the tail. The best 1 of 10 gives 2.80, and the signal-weighted 10 of 10 gives √χ²₁₀(0.95) = 4.28. The k ≈ n/2 rule checks: x* = 0.612 solves 2x = φ(x)/Φ(−x), and 2Φ(−x*) = 0.541. The 1.27 is 4φ(Φ⁻¹(0.75)) = 1.271, and the 0.8 is √(2/π) = 0.798.

## Where the claims go beyond the evidence

**The null assumes independent signals.** Real candidate signals, such as several measures of value or quality, move together. Correlation lowers the effective number of candidates, so the paper's critical values are too strict for them. The paper never treats this case.

**The paper tests no real composite.** The introduction names the F-score, the governance index and the quality score as examples. The paper doesn't re-evaluate any of them against its critical values. So it shows how large the bias can be, not that any published strategy is false.

**No test supports the remedy.** The conclusion advises testing each signal's marginal power separately. The paper gives no test for that, and no evidence that it removes the bias.

**One setting.** The empirical part uses US equities, long/short, rebalanced each June, from 1993 to 2014. Nothing covers time-series strategies, other markets or other horizons.

**No simulation error.** The critical values come from 10,000 sets each, with no standard errors. The tail quantiles that drive Table 1 are the least precise numbers.

**An error in the text.** Section 4 says Panel A of Table 1 "shows the case when multiple signals are signal-weighted". Table 1's own labels make Panel A equal-weighted, and my simulation agrees with the labels. "Basic tenants" in Section 1 should read "basic tenets".

**The empirical critical values come from figures.** "Almost five" for the best 3 of 20 comes from Figure 4. The model gives 4.11, and 7% above that is 4.4, so the text's "almost five" is loose.

**Credit.** The paper states that combining signals does work when the signals are real, and that the problem is believing a combination because it backtests well. Its model reproduces the empirical results closely, so the critical values can be computed without the data.

## Use in this repo

**The ledger must count candidates, not only runs.** In this paper the bias needs no extra backtest. Signing a signal, dropping a weak one and weighting by in-sample t are each a choice made on the data. #7 should record each candidate signal that a composite strategy considered, the sign rule and the weight rule. I note this on #7.

**DSR's trial count is not n for a composite.** A composite of the best 3 of 20 signals has the critical value of the best of about 1,250 single signals. If #7 gives DSR N = 20, it understates the search by a factor of 60. #11 can compute the k-of-n critical value, or the equivalent N, from the model. That takes a few lines of simulation, as in my check above.

**Equal weights, fixed in advance, are the cheaper choice.** Weighting signals by their in-sample t raises every critical value in the table. A strategy that combines signals should fix its weights before the backtest, and the ledger should record that it did.

**The bias isn't only cross-sectional.** Any strategy that combines indicators faces the same arithmetic, for example a trend rule with a volatility filter. Gençay's agent combines "signal terms" in the same way (`llm-strategy-honest-evaluation.md`). The paper's numbers hold only for independent signals, so correlated indicators need their own simulation.

**Metrics and their error.** The paper uses only the t-statistic of the mean excess return. For a fixed sample length that is the Sharpe ratio times √T, so the repo's Sharpe inference (#8) covers it. Its null distribution is standard normal only for one signal tested once.

**Overfitting signals.** The paper names one warning sign: a composite that uses no weak signal suggests that the researcher dropped weak candidates. The ledger can show this directly, by listing the candidates that a strategy didn't use.

**Nothing on paper trading.** The paper has no out-of-sample or live test, and gives no advice on how long to paper trade. MinTRL (#8) and RQ5 (#32) remain the sources for that.

**A question for the maintainer.** Should the verdict (#12) require each signal's own t-statistic for a composite strategy, as the paper advises? Or is the k-of-n critical value enough?
