# Stochastic Processes and Calculus, through Hassler's Open Work

**Citation.** Uwe Hassler. *Stochastic Processes and Calculus: An Elementary Introduction with Applications*. Springer Texts in Business and Economics, Springer, 2016. ISBN 978-3-319-23427-4 (print) and 978-3-319-23428-1 (ebook), [DOI 10.1007/978-3-319-23428-1](https://doi.org/10.1007/978-3-319-23428-1), from Crossref. **This page doesn't review the book**, which has no open copy. It reviews the one open paper by Hassler on the book's subjects, and measures two of the issue's questions by simulation:

- Uwe Hassler and Marc-Oliver Pohle (Goethe University Frankfurt). "Forecasting under Long Memory and Nonstationarity". [arXiv:1910.08202](https://arxiv.org/abs/1910.08202), version 1 of 17 October 2019, 39 pages.
- Two simulations of my own, for spurious regression and for the error of a mean-reversion half-life. They aren't from the book.

**Status.** **Not applicable.** The book is unread. The paper shows that long-memory forecasts beat short-memory ones for inflation and volatility, though by small margins with no tests. The simulations give two rules the project should follow. Never regress one price level on another, and treat a half-life estimated from a year of data as rough and biased short. The rest of the book's subjects belong to other issues: Itô's lemma and GBM to #132, and cointegration trading to #128.

**Read.** Read on 2026-11-28. I read the paper's abstract, introduction and forecasting results (Section 6, Tables 4 and 8). I read its estimators of d and of the mean in outline (Sections 3 and 4). I didn't read its proofs. The book is unread, as the maintainer decided for books with no open copy (2026-11-27). The simulations ran in Python with NumPy, with a fixed seed. Each case had 2,000 paths.

## Summary

**The paper's claim.** "Methods based on fractional integration clearly are superior to alternative methods not accounting for long memory, including autoregressions and exponential smoothing." The authors propose "choosing a fixed fractional integration parameter of d = 0.5 a priori".

**Method.** Pseudo-out-of-sample forecasts on rolling windows. The series are US CPI inflation, monthly from 1948 to 2017, with a window of 180 months. They also use the log realised volatility of the S&P 500 and the DAX, daily from 2000 to 2018, with a window of 500 days. The methods are fractional integration with d fixed at 0.5 or estimated, long autoregressions (LAR), exponential smoothing (ES), the mean and, for volatility, HAR. Each is scored by its mean squared error relative to FI(0.5).

**Findings, as the paper reports them.**

| Series, horizon | LAR | ES | HAR |
| --- | --- | --- | --- |
| CPI inflation, 1 month | 1.021 | 1.426 | not used |
| CPI inflation, 12 months | 1.078 | 1.152 | not used |
| S&P 500 volatility, 1 day | 1.017 | 1.018 | 1.004 |
| S&P 500 volatility, 20 days | 1.118 | 1.147 | 1.019 |

A ratio above 1 means a larger error than FI(0.5).

**The simulations.**

| Two independent random walks, regressed on each other | Share rejecting "no relation" at 5% |
| --- | --- |
| 250 observations, in levels | 87.1% |
| 1,000 observations, in levels | 91.4% |
| 5,000 observations, in levels | 96.5% |
| The same, in first differences | 4.5% to 5.5% |

| An AR(1) with a true half-life of 20 days, estimated by OLS | Median estimate | 5% to 95% |
| --- | --- | --- |
| 1 year of daily data | 14.5 days | 7.2 to 31.9 |
| 2 years | 16.5 days | 9.6 to 29.4 |
| 5 years | 18.7 days | 13.1 to 26.9 |
| 10 years | 19.3 days | 15.1 to 25.1 |

## Where the claims go beyond the evidence

**No tests of the forecast gains.** The paper reports ratios of mean squared errors with no Diebold–Mariano test, no confidence intervals and no model confidence set. For volatility, HAR's ratio is 1.004 to 1.055, within a few percent of FI(0.5), and the paper can't say whether that gap is real.

**d = 0.5 is chosen on the same data.** The paper proposes a fixed d = 0.5 and shows that it does best on the series it studies. A choice that is tested on the data it was proposed for has no held-out check, though the volatility series and the simulations give some.

**My simulations assume Gaussian, independent shocks.** Fat tails and clustered volatility would widen the half-life's range further. The spurious-regression rates use the ordinary OLS standard error, which is the mistake being shown.

**Credit.** The paper forecasts out of sample on rolling windows, compares many methods, and repeats the volatility test on a second index and a later period.

## Use in this repo

**Regress returns, not prices.** A regression of one price level on another finds a relation most of the time even when none exists. A signal tested that way passes the selection tests (`open_familyoffice/evaluation/stats/selection.py`, #11) for the wrong reason. Test on returns or other stationary series. Use Newey–West errors when the series are persistent (`metrics.long_run_variance`). A predictor close to a unit root, such as a valuation ratio, is a milder case that I didn't simulate. Its coefficient is biased and its tests are too lenient, so an embargo and a held-out period matter more (#10).

**A half-life from one year is a guess.** A mean-reversion strategy that sets its holding period from an estimated half-life should report the interval, not the point. From one year of daily data, a true 20 days can show as anything from 7 to 32, with a median of 14.5. The estimate is biased short, so a strategy fitted that way trades too fast. The same caution applies to an embargo set from an estimated decay of serial correlation (#31).

**Long memory widens the error of metrics.** If returns or their volatility have long memory, the effective sample is smaller than the count of observations. The errors of the Sharpe and Sortino ratios (#8) then need a long-run variance with a long bandwidth. The paper's volatility results are evidence that volatility does have long memory.

**Every method compared is a trial.** The paper compares nine forecasting methods across many horizons. A strategy that picks the best of them on its own data has run that many trials (#7).
