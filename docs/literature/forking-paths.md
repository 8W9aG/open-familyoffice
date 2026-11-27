# Forking Paths in Financial Economics

**Citation.** Guillaume Coqueret (EMLYON Business School). "Forking paths in financial economics." Preprint, [arXiv:2401.08606](https://arxiv.org/abs/2401.08606), v1, submitted 25 November 2023, dated 18 January 2024 on its title page, q-fin.GN and stat.ME, CC BY 4.0. No venue given. The code is on the author's site ([equity premium](https://www.gcoqueret.com/files/misc/forking_paths.html), [anomalies](https://www.gcoqueret.com/files/misc/forking_paths2.html), [Fama–MacBeth](https://www.gcoqueret.com/files/misc/forking_paths3.html)). The cascad service certified the first version of the code. Andrew Y. Chen supplied the data on published anomalies. The paper states no funding.

**Status.** **Planned.** #11's parameter-sensitivity report can report the paper's "hacking interval": the range of a metric over every combination of design choices. #7 counts each design choice tried as a trial. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-27. A `web-fetch` subagent read the arXiv HTML in four chunks, but it could return only paraphrase and short quotes. So I downloaded the v1 PDF, 62 pages, and extracted it with `pdftotext`. I read Sections 1, 2.5, 2.6, 3.6, 4 and 6 in the author's own words, and the rest of the body through the subagent's report. I skimmed Appendix A and didn't read Appendices B to D. Some pages came through garbled, and I saw the figures only as captions. I recomputed Table 2's growth rates, the EtC example and the anomaly study's path count.

## Summary

**Claim.** An empirical result depends on many design choices. Reporting the outcome of every combination of them, the "forking paths", shows whether a result holds across them or is a favourable outlier. Paths also give a stricter test for many anomalies than the bootstrap does.

**Method.**

- **Paths.** A study is a chain of J steps, and step j has r_j options. A path is one choice at every step, and all paths are equally likely. The spread of outcomes over the paths is the "hacking interval", after Coker et al. (2021).
- **Equity premium.** The Welch–Goyal predictors, updated to December 2021, with ten steps. The steps include frequency, missing data, winsorisation, levels or differences, and the predictor. They also include the horizon, start and end dates, and the estimator. 27,648 paths in total. The outcome is the predictor's t-statistic.
- **Anomalies.** The 82 non-binary characteristics of Gu et al. (2020), January 1983 to December 2021. The steps are cleaning, holding period (1 to 3 months), start and end date, and the long/short quantile. The last is the weighting: EW, IVW, VW or by characteristic. 576 paths per characteristic. The outcome is the t-statistic of the long/short mean return.
- **Exhaustive multiple testing.** White's bootstrap Reality Check takes the 95% quantile of the bootstrap maximum of √T (μ*ₙ − μₙ)/σ*ₙ. The paper replaces bootstrap samples with paths, each with its own sample length Tₚ. μₙ is the default path's mean or the mean over all paths. The bootstrap uses blocks of 12 months and 576 samples, to match the path count.
- **The EtC indicator.** The paper calls it "ease to corroborate". Fit a Gaussian to the path outcomes, and find the level Φ̂(b*) of a published value b*. Then EtC = 1 − (Φ̂(b*) − q)/(1 − q), with q = 0.9. A value near zero marks a published result that the paths rarely reach.
- **Fama–MacBeth.** The five Fama–French factors' premia over 486 paths per factor, with base assets, frequency, winsorisation and rolling windows as the steps.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Equity premium, each extra free step | growth of the average t-statistic range | 42% (fitted), "at least 30%" (abstract) |
| The same, Table 2: one to nine free steps | average range of the t-statistic | 0.779 to 15.745 |
| The same, nine free steps | widest interval | about −9 to +11 |
| Book-to-market, 1,152 paths, Goyal et al. (2023) coefficient 0.29 | EtC at q = 0.9 and 0.95 | 0.02 and 0.04 |
| Anomalies: the 14 one-at-a-time robustness checks | average range of the t-statistic | 4.1 |
| The same, all 576 paths | average range of the t-statistic | 9.1 |
| Anomalies, default path: best characteristic (cfp_ia) | t-statistic | 6.74 |
| Bootstrap Reality Check, 576 or 5,760 samples | 95% threshold of the maximum t | 4.5 |
| Paths, by the choice of μₙ | 95% threshold of the maximum t | 8.2 or 12.7 |
| 25 anomalies compared with Chen and Zimmermann (2022a) | EtC above 50% | 10 of 25 |
| Average anomaly returns, by period | correlation, 1983–1996 with 1996–2008, and 1996–2008 with 2008–2021 | 83% and 58% |

I recomputed Table 2's growth rates from its ranges: 1.126, 0.607, 0.445, 0.372, 0.335, 0.317, 0.308 and 0.296. They match the table to the third decimal, except 1.124 against my 1.126. The worked EtC gives 0.02 at q = 0.9 and 0.04 at q = 0.95 only with Φ̂(b*) = 0.998.

## Where the claims go beyond the evidence

**The path threshold has no null.** The bootstrap centres each sample on the data, so its maximum is a null distribution. The path statistic √Tₚ (μₙ⁽ᵖ⁾ − μₙ)/σₙ⁽ᵖ⁾ measures how much an anomaly's real mean changes across periods and weights. That is heterogeneity, not sampling error. So the 8.2 has no known size or power, and the paper runs no simulation with a known truth. The author states that the approach "is not well suited for purely inferential purposes".

**The threshold depends on a free choice.** The threshold is 8.2 or 12.7, depending on the choice of μₙ. The abstract and conclusion report only 8.2.

**Paths aren't independent, and aren't equally plausible.** Every path counts equally, so a three-month holding period weighs as much as a one-month one. The author admits that the paths share data and can't count as separate environments. Their correlation can't be estimated, so the variance of the path averages assumes perfect correlation.

**The range grows with the grid by construction.** More free steps give a wider range, because the range is a maximum minus a minimum. The 30% to 42% growth describes this grid of choices, not a property of the data.

**Inconsistencies in the text.**

- Section 2.6 writes Φ̂(b*) = 0.98, but its formula uses 0.998. With 0.98 the EtC is 0.2, not 0.02.
- Section 4.1 says the shortest sub-sample is one third of the total sample, "∼39 years". The whole sample, 1983 to 2021, is 39 years, so one third is about 13.
- The anomaly steps don't give 576. Six valid start and end pairs, 2 cleaning choices and 3 holding periods give 36. With 4 weights and Figure 12's 5 quantiles, that is 720. Only 4 quantiles give 576.
- The quantile step says "long the upper 1 − q stocks and short the lower q stocks". Read literally, q = 0.2 is long 80% of stocks, not a quintile sort.
- The best anomaly is "cpf_ia" in Section 4.2 and "cfp_ia" in Figure 14.

**Credit.** The author states the cost in false negatives, the risk of reporting only favourable paths, and the computing cost. He also releases code that an outside service certified.

## Use in this repo

**#11's sensitivity report should span the whole grid.** One-at-a-time checks gave an average t range of 4.1, and the full grid gave 9.1. #11 should report the metric over every combination of a strategy's parameters, not only each parameter moved alone. Pardo's profile statistics (`pardo-evaluation-optimization.md`) then describe that distribution.

**Design choices are trials.** The start date, the end date, the cleaning rule and the weighting are choices, as much as a lookback length. #7's ledger should record each one tried, as Novy-Marx's signal choices (`novy-marx-multiple-signals.md`).

**Don't use the path threshold as a test.** The 8.2 has no null, so the verdict (#12) shouldn't use it. SPA (`reality-check-and-spa.md`) and DSR give a stated error. The path range can still show where a result is fragile.

**Sub-period stability is a cheap check.** Split the backtest into three equal periods and compare a metric across them. The paper's 83% and 58% correlations show how much anomaly returns move between 13-year periods. The harness (#87) could report each third's Sharpe ratio, with its interval from #8.

**The path average is a steadier estimate than the best path.** The paper averages the outcome over all paths before it compares periods. A strategy whose verdict rests on its average over the grid is harder to overfit than one that rests on its best set.

**Nothing on metrics' error or paper trading.** The paper uses only t-statistics and mean returns, and has no out-of-sample or live test. MinTRL (#8) and RQ5 (#32) remain the sources for how long to paper trade.

**A question for the maintainer.** Should the verdict (#12) judge a strategy by its metric averaged over the whole parameter grid? Or by its chosen parameter set, with DSR to deflate the choice?
