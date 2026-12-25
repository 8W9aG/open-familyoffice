# Strictly Proper Scoring Rules, Prediction, and Estimation

**Citation.** Tilmann Gneiting and Adrian E. Raftery (Department of Statistics, University of Washington). "Strictly Proper Scoring Rules, Prediction, and Estimation." *Journal of the American Statistical Association* 102(477), March 2007, pp. 359–378, a review article. [doi.org/10.1198/016214506000001437](https://doi.org/10.1198/016214506000001437). Received December 2005, revised September 2006. No code. The weather data come from the University of Washington's MM5 ensemble, and the paper doesn't release them. The Office of Naval Research (MURI grant N00014-01-10745) and the National Science Foundation (award 0134264) funded the work.

**Status.** **Used.** `open_familyoffice/evaluation/stats/scoring.py` (#109) implements the Brier, logarithmic, quantile and interval scores as losses, and a Diebold–Mariano comparison with a reference forecast. Its tests check Table 1's closed forms and Table 2's bilinear example. The issue tags #8, but #8's metrics are about returns. This work bears instead on #109, the soundness checklist (#70), the harness (#87) and RQ6 (#33).

**Read.** Read on 2026-11-27 from the authors' PDF on Raftery's University of Washington page ([sites.stat.washington.edu](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf)), 20 pages, which carries the journal's layout. A subagent extracted the whole text with `pdftotext`. It checked the formulas and Tables 1 to 3 on 12 page images, because the text layer drops symbols. Nobody checked the proofs or the appendix on depth functions. Six pages, with Theorems 1 and 3 and the kernel theory, were read only as text. I checked the beta-family example by hand, and simulated the bilinear-process example of Table 2.

## Summary

**Claim.** A scoring rule is proper if a forecaster gets the best expected score by quoting their true belief. It is strictly proper if that best score is unique. Propriety is "essential" in forecast evaluation. Improper scores, which look reasonable, can reward forecasts that are plainly wrong.

**Method.**

- **The convention.** Scores are positively oriented rewards. S(P, x) is the reward for the forecast P when x happens. Some scores, such as the CRPS and the interval score, are usually reported negatively, as losses.
- **The theory.** Every regular proper score comes from a convex function G (Theorem 1). For binary events, every proper score is a mixture of simple threshold scores, one for each cost–loss ratio c (Schervish, Theorem 3).
- **Scores for events.** Brier (quadratic): S(p, i) = 2pᵢ − Σⱼ pⱼ² − 1. Logarithmic: S(p, i) = log pᵢ. Spherical. All three are strictly proper. The zero–one score (the hit rate of the most likely outcome) is proper but not strictly proper.
- **Scores for distributions.** The logarithmic, quadratic and spherical scores for densities. The continuous ranked probability score (CRPS), which reduces to the absolute error for a point forecast. The energy score, a multivariate CRPS.
- **Scores for quantiles and intervals.** The quantile (pinball) score (x − r)(1{x ≤ r} − α), proper for the α-quantile. The interval score (u − l) + (2/α)(l − x)1{x < l} + (2/α)(x − u)1{x > u}, which rewards narrow intervals and penalises misses.
- **Links.** The log Bayes factor is a difference of logarithmic scores. A new "random-fold" cross-validation leaves out a random amount of data.
- **The case studies.** 16,015 forecasts of sea-level pressure 48 hours ahead over the North American Pacific Northwest, January to June 2000. Each forecast is a Normal distribution around the ensemble mean, with its spread multiplied by r. Each score picks its own best r. A simulated bilinear process compares three 95% prediction intervals over 100,000 one-step forecasts.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Weather: ensemble mean forecast | RMSE | 3.30 mb |
| The same | square root of the mean ensemble variance | 2.13 mb |
| The same | their ratio, r₀ | 1.55 |
| Weather: r that maximises each score (Table 3) | quadratic, spherical, logarithmic, CRPS | 2.18, 1.84, 2.41, 1.62 |
| The same, improper scores | linear score, probability score | .05, .02 |
| Weather: 50% and 90% intervals | r that gives nominal coverage | 1.78 and 2.11 |
| The same | r that optimises the interval score | 1.56 and 1.72 |
| Bilinear process, interval I (true conditional) | coverage, width, interval score | 95.01%, 4.00, 4.77 |
| The same, interval J (unconditional) | the same | 95.08%, 5.45, 8.04 |
| The same, interval K (minimum width) | the same | 94.98%, 3.79, 5.32 |

The two improper scores chose r = .05 and .02, "essentially deterministic forecasts". I simulated one path with my own seed. Interval I gives coverage 94.98%, width 4.00 and score 4.78. Interval J gives width 5.46 and score 7.93.

## Where the claims go beyond the evidence

**No uncertainty anywhere.** Neither case study gives a standard error, an interval or a test for any score or difference of scores. The paper names Diebold & Mariano (1995) and other formal tests only as "a promising avenue for future work".

**One data set, one forecast family.** The weather study varies one parameter of one Normal forecast. It shows that the proper scores disagree with each other (r from 1.62 to 2.41), but it doesn't say which one to use. The authors say "guidelines for the selection of scoring rules are in strong demand".

**Random-fold cross-validation is a proposal.** The paper defines it and conjectures that it extends to scores other than the logarithmic score. It gives no theorem or simulation for it.

**Errors in the text.**

- The case study covers "January–June 2000" in the text and "January–July 2000" in Table 3 and Figures 3 and 4.
- Example 5 labels its pair S(p, 1) = p − 1, S(p, 0) = p + log(1 − p) as α = 0, β = 1. From the paper's own integrals, that pair is α = 1, β = 0. I derived both by hand.
- Section 9.1 lists Table 3's first four scores in a different order from the table's rows.
- Section 2.2 writes "score convergence" where it means "score divergence".

**Credit.** The authors show the danger of improper scores with real data, not only in theory. They state that skill scores are "generally improper", and that the logarithmic score is "highly sensitive to extreme cases". They also state that scores compare only on "exactly the same set of forecast situations".

## Use in this repo

**Score the probabilities, not only the returns.** A betting or prediction-market strategy states a probability before each bet. Its returns are few and noisy, and bookmakers may limit winning accounts (#33). A proper score of its probabilities uses every forecast, including the events it didn't bet on. #109 implements the Brier and logarithmic scores for this.

**Compare with the market on the same events.** The paper warns that scores compare only on the same forecast situations. The market's implied probability, or the closing line, is the natural reference. The test is the difference of the two scores on the same events, with an error. The paper gives no such test, so #109 needs one of the Diebold–Mariano kind.

**Don't use a skill score as a rule.** A skill score, (S − S_ref)/(S_opt − S_ref), is generally improper. A strategy could gain by hedging its quoted probabilities. The harness (#87) can report one for reading, but the verdict (#12) shouldn't pass or fail on it.

**Avoid the zero–one score and the linear score.** Hit rate (the share of bets won) is the zero–one score, which is proper but not strictly proper. It can't tell a calibrated 55% forecast from a careless one. The linear score rewards overconfidence, as the weather study shows.

**The logarithmic score punishes extremes.** One confident miss can dominate it. Long-shot markets have many small probabilities. The repo should report the Brier score beside it.

**The interval score suits return forecasts.** Strategies that forecast a range, such as a volatility band or a value at risk, can be judged by the interval and quantile scores. The paper's bilinear example is a ready test for #109.

**Correct the tag on this issue.** The issue says the work bears on #8. It bears on #109, #70, #87 and #33.

**A question for the maintainer.** Take a betting or prediction-market strategy. Should the verdict (#12) require it to beat the market's own probabilities on a proper score, as well as on returns?
