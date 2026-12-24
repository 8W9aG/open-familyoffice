# Consensus Values and Weighting Factors

**Citation.** Robert C. Paule and John Mandel (National Bureau of Standards, Washington). "Consensus Values and Weighting Factors". *Journal of Research of the National Bureau of Standards* 87(5), 377–385, September–October 1982. The text is dated 12 May 1982. [doi.org/10.6028/jres.087.022](https://doi.org/10.6028/jres.087.022), with an open copy at [PMC6768160](https://pmc.ncbi.nlm.nih.gov/articles/PMC6768160/). The paper names no funding, code or data file. Its two worked examples are small enough to print in full.

**Status.** **Used.** [`shrinkage.py`](../../open_familyoffice/filters/shrinkage.py) solves this paper's equation 5 for the spread between units. The paper [Do Causal Filters Beat Fixed Windows?](../../papers/causal-filters/README.md) uses that code.

**Read.** Read on 2026-12-24 from the PDF at NIST. A language model (Claude) read all nine pages in the source's own text, with the appendix. The scan garbles some equations. It looked at page 381 as an image, for the cadmium table, and did not look at the figures.

## Summary

**Claim.** An average over several sets of measurements should weight each set by its whole variance. That variance has a part within the set and a part between sets. The data give the part between sets through a short iteration.

**Method.** Set $i$ has an average $Y_i$ of $n_i$ measurements, and a variance $s_i^2$ within the set. The variance between sets is $s_b^2$. The weight is $w_i = 1/(s_i^2/n_i + s_b^2)$.

- **The equation.** With the right weights, the weighted sum of squares around the weighted mean should equal $m - 1$, for $m$ sets. The authors choose $s_b^2$ so that it does.
- **The solution.** Newton steps from any start. A negative value is set to 0, and the steps go on. The authors say that the steps always converge, and give no proof.
- **The standard error.** One over the square root of the sum of the weights, with the weights taken as constants.
- **Regression.** The same equation holds for a fitted line, with $m - 2$ in place of $m - 1$.

There is no baseline and no simulation. The evidence is two worked examples of an average, one of a line, and an argument.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| Two methods, artificial data | variance between sets | 112.7120 |
| The same data | weighted mean, and its standard error | 9.0402 and 7.51 |
| The same data, with one pooled variance within sets | variance between sets | 112.7085 |
| Heat of vaporisation of cadmium, five laboratories | variance between sets | 105,000 |
| The same data | weighted mean | 26,713 |
| The same data | mean of the laboratory averages | 26,598 |
| The same data | mean of all measurements | 26,655 |

The authors advise against the use of only two sets, because the variance between them is then "quite uncertain". They recommend many sets.

## Where the claims go beyond the evidence

**No test of the estimate.** The paper never compares its estimate with a known truth. It doesn't say how large the error is for a given number of sets.

**The variances within sets are treated as known.** They are estimates, and one laboratory's comes from two measurements. The paper notes that pooling them is more stable when they are alike. It gives no correction for their error.

**The standard error is too small with few sets.** It takes the final weights as constants, which the authors state. The error in $s_b^2$ is thus left out.

**A result of 0 is not discussed.** The method sets a negative value to 0. The paper doesn't say how often this happens, or that a 0 can come from noise alone.

**Credit.** The authors state that the systematic errors of all sets must have equal standing. They also state the limit on few sets, and say that their examples are artificial.

## Three questions, measured

The issue (#4080) asked three questions that the paper doesn't answer. These numbers are this page's own, from a simulation. The true values are normal around a common mean, except where stated. Each setting has 40,000 draws. The error is the mean squared error of the shrunk estimates, as `shrink` computes them. "Known spread" uses the true variance between units, which no real user has.

**With few units, the estimate is poor, and shrinkage still helps.** The true spread here is 0.5. With equal sampling variances of 1, the error with no shrinkage is 1.00.

| Units | Error, estimated spread | Error, known spread | Share of draws with a spread of 0 |
| --- | --- | --- | --- |
| 5 | 0.566 | 0.467 | 39% |
| 20 | 0.415 | 0.367 | 14% |
| 50 | 0.373 | 0.347 | 4% |

**Estimated sampling variances push the spread up.** Here, 20 units have sampling variances from 0.1 to 10, and the true spread is again 0.5. The table replaces each variance with an estimate.

| Degrees of freedom of each variance | Mean estimated spread | Error |
| --- | --- | --- |
| Variance known | 0.59 | 0.367 |
| 29 | 0.63 | 0.380 |
| 9 | 0.75 | 0.424 |
| 4 | 0.96 | 0.530 |
| 2 | 1.27 | 0.751 |

A unit whose variance is estimated too low gets too much weight, in the equation and in the shrinkage. So shrinkage does too little.

**A likelihood estimate is better with few, unequal units.** The comparison is restricted maximum likelihood (REML). With equal sampling variances, the two methods give the same answer. With variances from 0.1 to 10 and a true spread of 0.5, they differ.

| Units | Error, Paule and Mandel | Error, REML | Error, known spread |
| --- | --- | --- | --- |
| 5 | 0.648 | 0.538 | 0.414 |
| 20 | 0.367 | 0.352 | 0.330 |
| 50 | 0.325 | 0.321 | 0.313 |

**That order can reverse when a few units are extreme.** In a second run, 5% of the units held all the spread, with 20,000 draws. With 50 units and a spread of 0.5, the error was 0.295 for Paule and Mandel and 0.313 for REML. With 5 units, REML stayed ahead.

A 2015 survey of simulation studies ([Veroniki et al.](https://doi.org/10.1002/jrsm.1164)) recommends both. This page's author read only its abstract.

**A spread of 0 costs most when the units have few observations.** This setting copies the football test: 20 teams, a true spread of 0.215 and a sampling variance of 3.03 over the matches played.

| Matches played | Share with a spread of 0 | Error, all draws | Error, known spread | Error, no shrinkage |
| --- | --- | --- | --- | --- |
| 5 | 22% | 0.208 | 0.181 | 0.607 |
| 8 | 12% | 0.168 | 0.149 | 0.378 |
| 14 | 4% | 0.124 | 0.113 | 0.216 |
| 30 | 0.2% | 0.074 | 0.071 | 0.101 |

At 8 matches, the draws with a spread of 0 have an error of 0.189. The known spread gives 0.149 on the same draws, and no shrinkage gives 0.270. So a false 0 costs about 27%, and is still better than the raw estimates.

## Use in this repo

**Our solver reproduces the paper.** From the paper's rounded inputs, `shrink` gives 112.7120 and 9.0402 on the first example. On the cadmium data it gives 105,219 and 26,712, against the printed 105,000 and 26,713. The printed inputs are rounded to thousands, which can explain the last digit. [`test_filters.py`](../../tests/test_filters.py) now holds both examples.

**Bisection removes the question of convergence.** The weighted sum of squares falls as the spread rises, so `shrink` halves a bracket instead of taking Newton steps. The answer is the same.

**It explains why a fixed weight tied in football.** The causal-filters paper found that a fixed weight of 14 matches did as well as the estimated weight (2.473 against 2.479). In the simulation, estimating the spread costs 5% to 15% in the error of the ratings. A fixed weight pays nothing if it is right. That paper's spread was 0 in 5.5% of forecasts, which is in the range of the table above.

**The betas are the easy case.** They have up to 139 units, and each sampling variance comes from about 250 days. Neither few units nor poor variances is a concern there.

**`shrink` should keep its estimate.** REML wins with few, unequal units, and loses when a few of many units are extreme. Returns and bets often have such extremes. A version that never returns 0 was also simulated: REML's likelihood times the spread. In the football setting at 8 matches it scored 0.169 against 0.168, so it gains nothing overall.

**What a caller should check.** Three conditions make the estimated spread weak. They are fewer than about 10 units, sampling variances from fewer than about 10 observations, and variances that differ by 10 times or more. A caller in any of these should compare `shrink` with a weight fixed in advance. #3786 proposes shrinkage of a few signals, which can meet the first condition. A comment there gives these numbers.

**The standard error needs care.** `Pool.variances` takes the mean and the spread as given, and its docstring says so. With few units it is too small, as in the paper. A test that needs an interval should resample the units instead.
