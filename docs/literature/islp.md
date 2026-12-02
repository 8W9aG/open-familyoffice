# An Introduction to Statistical Learning, with Applications in Python

**Citation.** Gareth James, Daniela Witten, Trevor Hastie, Robert Tibshirani and Jonathan Taylor. *An Introduction to Statistical Learning, with Applications in Python* (ISLP). Springer Texts in Statistics, Springer Nature Switzerland, 2023. First printing July 5, 2023. Each chapter's footer gives a DOI of the form [10.1007/978-3-031-38747-0_1](https://doi.org/10.1007/978-3-031-38747-0_1), so the book's DOI is 10.1007/978-3-031-38747-0. The text gives no ISBN and no affiliations. The authors give the PDF away free at [statlearning.com](https://www.statlearning.com), with the `ISLP` Python package for its labs (`pip install ISLP`). It is the Python form of ISLR, the R book first published in 2013, with a second edition in 2021. The issue's citation was right on the authors, the year and the site. The book gives no funding or tool disclosure.

**Status.** **Used.** The `choose-next-experiment` skill sends an author of a fitted rule to Chapters 5 and 6. It makes two changes for returns: purged folds, and a trial for each λ tried. The tools the book teaches are already built here for dependent data: purged splitters, block bootstraps, StepM, Holm and Benjamini–Hochberg.

**Read.** Read on 2026-12-02 from the authors' PDF of the first printing, 613 pages, which the maintainer supplied. I extracted the text with `pdftotext -layout`. A subagent read Chapters 1, 3.3.3, 4's lab, 5, 6, 10.5 with its lab, and 13. It also searched the whole text for independence and time series. I checked its key quotes against the text. Prose, tables and lab code came through clean. The title page, the display formulas and the figures did not. So the formulas below come from the text's own words. I did not read Chapters 7–9, 11 and 12 closely. The PDF is not in the repo.

## Summary

**Claim.** Statistical learning is a toolkit for prediction and inference that a reader can apply without heavy mathematics. Each method has a lab in Python.

**Method.** A textbook in 13 chapters. It starts with linear regression, classification, resampling (Chapter 5), and subset selection and regularisation (6). It goes on to non-linear models, trees, support vector machines, deep learning (10), survival analysis, unsupervised learning and multiple testing (13). Its examples use real data sets, among them daily S&P 500 returns (`Smarket`, 2001–2005), weekly returns (`Weekly`, 1990–2010), NYSE volume (1962–1986) and simulated fund returns (`Fund`).

**Findings, as the source reports them.**

| Topic | The book's statement | Page |
| --- | --- | --- |
| k-fold cross-validation | k = 5 or 10, values "shown empirically" to balance bias and variance | 209 |
| Validation errors | Five fold errors "are not independent", so their standard error is "crude" | 271 |
| Selection inside CV | Variable selection must use only the training folds, or the CV error is not an estimate of the test error | 271 |
| Choosing λ | The λ with the smallest CV error, then a refit on all the data. The one-standard-error rule picks the smallest model within one SE of the minimum | 240, 252 |
| Many predictors | "one should never use … R2 … on the training data as evidence of a good model fit in the high-dimensional setting" | 267 |
| Correlated errors | Correlated errors make standard errors too small, and give "an unwarranted sense of confidence" | 101 |
| Holm | Makes no independence assumption, is uniformly more powerful than Bonferroni, and "should always be preferred" | 568–569 |
| Benjamini–Hochberg | Controls the FDR when p-values are "independent or only mildly dependent" | 575 |
| Data snooping | Testing the best of five managers after looking amounts to 10 tests | 570 |
| Smarket, logistic regression | Trained before 2005 and tested on 2005: 52% wrong, "worse than random guessing" | 177 |
| Smarket, QDA | Almost 60% right in 2005, with a warning to test on a larger set "before betting" | 182 |
| NYSE volume | An RNN reached a test R² of 0.42, against 0.18 for yesterday's value. An AR(5) reached 0.41 | 423–424 |

## Where the claims go beyond the evidence

**Its resampling assumes independent observations, and it says so only in passing.** Cross-validation aims at performance "on independent data" (p.208). The bootstrap stands in for drawing new independent data sets (p.213). The book names no blocked split and no block bootstrap. It says that time series differ from its other data sets, "in which observations can be assumed to be independent" (pp.421–422). Yet Exercise 5.7 asks for leave-one-out CV on weekly stock returns, with no caveat.

**Its time-series lab scales on the whole series.** The NYSE lab fits `StandardScaler` to all 6,051 days, test years included, before the split by date (p.460). The look-ahead is small for a scaler, but it is the error that the book warns against elsewhere.

**One stock-market result is chosen after seeing the test year.** The Lag1 and Lag2 model keeps the predictors with the smallest p-values in a fit on all 1,250 days, 2005 included. It then reports 56% right in 2005, the same as always predicting up (p.178). The book does say that the gain may be chance. (That the choice used 2005 is my reading.)

**Its multiple-testing data are simulated.** The `Fund` returns and the 279 managers "beating the market" at an FDR of 0.3 are an illustration, not evidence about real funds.

The authors state most limits themselves: the 60% QDA result needs a larger test set, and the fold errors are not independent.

## Use in this repo

**The splitters already fix the book's cross-validation for returns.** The book's k-fold assigns observations at random. `splits.py` gives purged and embargoed k-fold, walk-forward and CPCV (#10). The purge-embargo paper measured what random folds cost here ([paper](../../papers/purge-embargo/README.md)). Shuffled five-fold overstated the score by up to 0.80 when labels overlapped. Contiguous folds removed nearly all of it. So a strategy author should take the book's k-fold logic and use `splits.py` in place of its random folds.

**Its bootstrap draws single periods, and the repo draws blocks.** `bootstrap.stationary` and `bootstrap.circular` resample blocks of periods, and StepM uses them (`circular-block-bootstrap.md`). The book's i.i.d. bootstrap would make a strategy's errors too small, for the reason it gives in §3.3.3.

**Its Chapter 13 matches what the verdict and the ledger do.** Every run is a trial in the ledger (#7). The deflated Sharpe ratio and StepM at a 10% family-wise error (`verdict.py`) are the dependent-data forms of its FWER chapter. `haircut.py` has Holm's step-down and Benjamini–Hochberg–Yekutieli, and the dependency graph uses Benjamini–Hochberg q-values at an FDR of 0.10 (`graph.py`). The stockbroker example (pp.563–564) is the clearest short case for why the ledger counts every run.

**Its regularisation chapter is background for #493 and #421, not a method to add.** Ridge and the lasso, with λ chosen by CV, are what Kelly, Malamud and Zhou's ridge rests on. The review of that paper already sets the repo's view: do not build it (`virtue-of-complexity.md`). The book's high-dimensional warnings (pp.262–267) support the few-parameter rules that #421 argues for. Any λ chosen by CV is one more trial for the ledger.

**What a strategy author here should read.** Chapter 2.2 for the bias–variance trade-off. Chapter 3.3.3 for correlated errors. Chapter 5.1 for cross-validation, then `splits.py` for its dependent form. Chapter 6.1–6.2 for subset selection, ridge and the lasso. Chapter 10.5.2 for a forecast split by date. Chapter 13 for multiple testing, then `verdict.py`. The rest is optional for the work here. For the finance-specific forms, `advances-in-financial-ml.md` is the reference.

**As the project's reference for basic ML.** It is free, current and in Python, so it suits a newcomer better than *The Elements of Statistical Learning*. But it must be read with this page's warnings: wherever it resamples or splits at random, the repo's tools replace it. The `choose-next-experiment` skill now says so for a fitted rule. No code here resamples returns as if periods were independent, so no follow-up issue is needed.
