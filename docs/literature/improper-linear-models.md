# Improper Linear Models in Decision Making

**Citation.** Robyn M. Dawes (University of Oregon). `The robust beauty of improper linear models in decision making`. *American Psychologist* 34(7), July 1979, pp. 571–582. [doi.org/10.1037/0003-066X.34.7.571](https://doi.org/10.1037/0003-066X.34.7.571). The journal details come from Crossref. A review article, with no data or code of its own. It reports studies by others and by Dawes and Corrigan (1974).

**Status.** **Planned.** #728 opens the rule this page argues for. A strategy that combines signals with fitted weights must beat the same signals at equal weights, signed in advance. No code in the repo yet combines signals.

**Read.** Read on 2026-11-29 from the PDF that the maintainer attached to the issue, 12 pages, with a text layer. I read the whole text, Table 1 in the source's own figures, and the footnotes. I didn't read the cited studies themselves.

## Summary

**Claim.** When a numerical criterion is predicted from numerical cues, a linear model beats the intuition of experts. Even an improper linear model does, one whose weights are not fitted to the criterion, such as equal weights on standardized cues. "The whole trick is to know what variables to look at and then know how to add" (Dawes & Corrigan, 1974, p. 105, as Dawes quotes it). People are good at choosing and coding cues, and poor at combining them.

**Method.** A review of studies, centred on five that Dawes and Corrigan (1974) summarised. Each compares, by their correlation with the criterion:

- the judges' own predictions.
- a model of each judge, fitted to the judge's predictions ("bootstrapping").
- random weights, with each cue's sign fixed in advance so that it relates positively to the criterion.
- equal weights on standardized cues, with the same signs.
- a regression fitted on half the sample and tested on the other half (cross-validated).
- the regression fitted on the whole sample, the in-sample optimum.

**Findings, as the source reports them.** Table 1 of the article, correlations with the criterion.

| Study | Judges | Model of the judges | Random weights | Equal weights | Cross-validated regression | Optimal, in sample |
| --- | --- | --- | --- | --- | --- | --- |
| Neurosis against psychosis, from 11 MMPI scores | .28 | .31 | .30 | .34 | .46 | .46 |
| Illinois students' predictions of GPA | .33 | .50 | .51 | .60 | .57 | .69 |
| Oregon students' predictions of GPA | .37 | .43 | .51 | .60 | .57 | .69 |
| Later faculty ratings at Oregon | .19 | .25 | .39 | .48 | .38 | .54 |
| Yntema and Torgerson's ellipses | .84 | .89 | .84 | .97 | — | .97 |

Other results it reports:

- **Libby's loan officers.** They classified 74% of firms correctly as solvent or failed within three years, and their models 72%. A cross-validated linear model reached about 78%, and the single ratio of assets to liabilities 80%.
- **Hodgkin's disease (Einhorn, 1972).** Doctors' overall severity ratings did not predict the survival of 193 patients. A model built from the doctors' own coded features did.

## Where the claims go beyond the evidence

**The weights' signs are known in advance.** The random and equal-weight models fix each cue's sign before seeing the criterion. Dawes says the method works where cues have "a conditionally monotone relationship with the criterion". When the sign must be learned from the data, the model is no longer improper, and the argument doesn't apply.

**Equal weights don't always beat regression.** In the neurosis study, equal weights reached .34 against .46 for cross-validated regression. Equal weights won in three of the four studies that report both. Dawes puts the threshold at a ratio of observations to cues "as high as 15 or 20 to 1". Only then do fitted weights do better on cross-validation, by the simulations and analysis he cites.

**Correlation, not decisions.** The criterion is a correlation with a rating or an outcome. None of the studies measures the cost of a wrong decision, or a return.

**A small, old evidence base.** Five studies, from the 1960s and 1970s, mostly of students and clinicians. The criteria, such as grade-point averages, are noisy, which is the setting where simple weights do best.

**Credit.** Dawes states the conditions under which unit weights work, and reports the study where bootstrapping failed (Libby, 1976). He also answers the objections to linear models in detail.

## Use in this repo

**A strategy of cues and unit weights (points 1 and 2).** Take a qualitative view, such as an analyst's judgement of which firms will do well. It can be written as a few cues the analyst names, each standardized, signed in advance and added with equal weights. That is a testable rule, which the harness can run like any other. It has no fitted weights, so its only trials are the choice of cues and their signs (#7's ledger). Dawes's rule of 15 to 20 observations per cue also says when fitted weights could pay. A strategy that combines five signals needs 75 to 100 independent observations before fitting their weights is worth the trials. Each cue added or removed is a trial, and so is each sign chosen after seeing the data.

**The signs must be fixed before the backtest.** `novy-marx-multiple-signals.md` shows that signing each signal by its in-sample return is itself overfitting, even with equal weights. Dawes's models fix the signs a priori, which is what makes them improper, and lets them hold up out of sample. A unit-weighted strategy here should record each cue's sign, and its reason, before its first backtest.

**Why 1/N is hard to beat (point 3).** `optimal-versus-naive-diversification.md` finds that equal portfolio weights beat most optimised portfolios out of sample. Dawes's evidence is the same pattern in another field: when the estimation error of fitted weights is large against their gain, equal weights win. The two are analogous, not the same result: Dawes's cues are predictors of one criterion, and a portfolio's assets are bets whose covariances matter.

**Formulas against judges (point 4).** `thinking-fast-and-slow.md` reviews Kahneman's account of formulas beating experts. It notes that the meta-analysis behind it found the formula clearly ahead in a third to a half of studies, not all. Dawes's Table 1 is the older evidence for the same direction. `forecasting-tournament.md` (#86) found trained forecasters who beat other forecasters. That is not a contradiction: Dawes compares judges with models built from the judges' own cues, not judges with each other.

**A benchmark for fitted combinations (#728).** The page's practical lesson for the harness is a benchmark. A strategy that fits weights to several signals should be compared with the same signals at equal weights, signed in advance. If the fitted version doesn't beat it out of sample, its fitted weights add trials without adding value.
