# A Comprehensive Look at the Empirical Performance of Equity Premium Prediction

**Citation.** Ivo Welch (Yale School of Management and NBER) and Amit Goyal (Goizueta Business School, Emory University). "A Comprehensive Look at the Empirical Performance of Equity Premium Prediction". *Review of Financial Studies* 21(4), 1455–1508, July 2008, online 17 March 2007. DOI [10.1093/rfs/hhm014](https://doi.org/10.1093/rfs/hhm014). Earlier as [NBER Working Paper 10483](https://www.nber.org/papers/w10483), May 2004, with the authors in the order Goyal and Welch. Goyal keeps the predictors, updated to 2025, on [his site](https://sites.google.com/view/agoyal145). **A mismatch:** the working-paper PDF spells Goyal "Goval" on its title page.

**Status.** **Planned.** The prevailing historical mean is the forecast that any market-timing strategy here must beat out of sample. #551 adds the out-of-sample R² and a test for nested forecasts to the harness. No code uses the paper yet.

**Read.** Read on 2026-11-28 from the NBER working paper of May 2004, 53 pages, in full: the text, all six tables and the notes. Its figures came through only as their captions. OUP refuses the fetcher, so I didn't read the 2008 journal version. Its sample runs to 2005, and its numbers differ from those below. For the issue's fourth point I also read Campbell and Thompson's reply, [NBER Working Paper 11468](https://www.nber.org/papers/w11468) (June 2005). I read its text in full but not its tables. I checked some numbers by computation, as described below.

## Summary

**Claim.** None of the popular predictors of the equity premium would have helped an investor beat the prevailing historical mean out of sample. "Most would have outright hurt."

**Method.**

- **Target.** The S&P 500's return less the T-bill rate, monthly from 1871 to 2003, and at quarterly, annual and 5-year horizons.
- **Predictors.** Fifteen models. Valuation ratios: d/p, d/y, e/p, d/e and b/m. Issuing: ntis and eqis. Rates: tbl, lty, ltr, tms, dfy, dfr and inflation. Lettau and Ludvigson's cay. And two combinations: a kitchen-sink regression and model selection.
- **The test.** A regression on one lagged predictor, re-estimated each period on data up to then. Its forecast is compared with the mean of the equity premium up to then, on the same dates.
- **Metrics.** ΔRMSE and ΔMAE, the prevailing mean's error less the regression's. A Diebold–Mariano statistic with McCracken's critical values for nested models, or a bootstrap where the data overlap. A cumulative plot of the squared-error difference shows when a predictor helped.
- **Samples.** Panel A starts forecasts 20 years after each predictor's first data. Panels B and C start them in 1964, C on a common sample from 1927 (monthly) or 1948 (annual).

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Annual regressions, all panels | worse than the prevailing mean on ΔRMSE | 46 of 51 |
| Monthly, Panels A, B, C | worse than the mean, of 15 | 13, 12, 11 |
| The term spread, monthly, Panel B | ΔRMSE | 0.011% a month, about 13 bp a year |
| Kitchen sink, monthly | out-of-sample cost | about 2–3% a year worse than the mean |
| eqis, annual, Panel A | ΔRMSE, the only significant one | 0.235% a year, at 10% |
| cay with look-ahead (cayp) against without (caya), annual | in-sample R² | 26.36% against 8.22% |
| Average annual outperformance of the few winners | ΔRMSE | 12 bp |
| Campbell and Thompson, e/p with sign restrictions, monthly | out-of-sample R² | 0.25%, against a squared Sharpe ratio of 1.2% |

## Where the claims go beyond the evidence

**"Not a single one" is about linear regressions on one predictor.** The paper tests that recipe. Campbell and Thompson show that two restrictions any investor would apply change the result. They set a coefficient of the wrong sign to 0, and set a negative premium forecast to 0. Then most predictors that work in sample also beat the mean out of sample.

**RMSE is not the investor's loss.** A small R² can be worth a lot. Campbell and Thompson compare R² with the squared Sharpe ratio. An out-of-sample R² of 0.25% against S² = 1.2% raises a mean-variance investor's return by about a fifth. The paper's "12 basis points" is an error gap, not the gain of a trading rule, and the paper never simulates a trade.

**A real predictor can fail for decades.** Campbell and Thompson make this point in their abstract, and my simulation below agrees. So a negative out-of-sample result is weak evidence against a predictor.

**Inconsistent counts.** The introduction says 46 of 51 annual regressions underperform, and section 3.3 says 49 of 54. The second count includes cayp, which has no out-of-sample forecast. Section 3.3 names b/m among four annual winners, but b/m wins only on MAE. Its ΔRMSE is −0.013. On ΔRMSE the winners are eqis, e/p, d/y and dfy.

**Credit.** The paper removes the look-ahead in cay, lags inflation by its release, and reports every panel, including those that undercut the rare winners. Its cumulative-error plot is a diagnostic that any forecast here could use.

## Use in this repo

**My checks.** In Table 2 I count 46 negative ΔRMSE values of 51, which agrees with the introduction. The worked numbers agree: 12 × 0.011% is 0.13% a year, 0.25/1.2 is 21%, and a monthly Sharpe ratio of 0.108 is 0.374 a year. I also simulated a predictor that is real by construction. It is an AR(1) with ρ = 0.98 and a true monthly R² of 0.5%, forecast from 1964 to 2003 after estimation from 1927. Its out-of-sample R² was below 0 in 36% of 2,000 samples, with a median of 0.2%.

**The prevailing mean is a baseline the harness lacks.** The benchmarks are buy-and-hold and 1/N (`harness.benchmark_runs`). For a strategy that times the market from a forecast, the paper's null is the forecast from the mean premium up to each date. #551 adds it as a reported baseline, with the out-of-sample R² and the cumulative squared-error plot.

**Nested forecasts need their own test.** `scoring.compare` is a Diebold–Mariano test with normal critical values. A regression forecast against the prevailing mean is a nested comparison, and McCracken shows the statistic isn't normal there. #551 should use Clark and West's adjustment, or a bootstrap as the paper does for overlapping data.

**Which predictors are free and point-in-time.** FRED gives tbl (DTB3 or TB3MS), lty (a long Treasury yield), AAA and BAA, and CPI for inflation. So tms and dfy can be built too. The fetcher reads every vintage (#295), so inflation enters from its release, which the paper approximates with a one-month lag. The valuation ratios need S&P dividends and earnings, Shiller's or S&P's. ntis needs CRSP, eqis comes from Baker and Wurgler, and none of these is in the registry. svar could be built from the S&P 500's daily returns on Yahoo.

**Each predictor and each restriction is a trial.** Fifteen predictors, three horizons, three sample panels and Campbell and Thompson's two restrictions make a search of several hundred. The ledger (`trials.py`) should count them, and the DSR deflate the best by that count.

**A question for the maintainer.** Goyal's updated predictors (to 2025) state no terms of use. Several columns derive from CRSP, Bloomberg and Shiller. Should the registry hold them, with `publish: none` until their terms are known? Or should the project build only the FRED subset itself?
