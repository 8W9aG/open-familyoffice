# The VaR Modeling Handbook, through Lopez (1998) on VaR Backtests

**Citation.** Greg N. Gregoriou (editor). *The VaR Modeling Handbook: Practical Applications in Alternative Investing, Banking, Insurance, and Portfolio Management*. McGraw-Hill, 2009. ISBN 978-0-07-162515-9, from Open Library's record. **This page doesn't review the handbook**, which has no open copy. It is an edited volume with chapters by many authors, so no one author's open papers stand in for it. The page reviews an open primary source on the issue's central question, and adds a computation of my own:

- Jose A. Lopez. "Methods for Evaluating Value-at-Risk Estimates". Federal Reserve Bank of New York, *Economic Policy Review* 4(3), 119–124, October 1998. [PDF](https://www.newyorkfed.org/medialibrary/media/research/epr/98v04n3/9810lope.pdf).
- The exact power of Kupiec's coverage test, which I computed from the binomial distribution. It isn't from the handbook or from Lopez.

Kupiec's own 1995 paper (Federal Reserve FEDS 95-24) is on FRASER. Its page gave no direct PDF to a plain request, so I cite it through Lopez.

**Status.** **Planned.** RQ5 asks how long a strategy must paper trade (#32). One test of a paper trade is whether its stated risk holds: whether losses beyond its VaR happen as often as the VaR says. The tests exist, and the harness could run them on a paper record. But their power is low. At the 99% level, a year of daily data rarely catches a model that breaches twice as often as stated. It does so about a quarter of the time. At the 95% level, the same test needs far fewer days.

**Read.** Read on 2026-11-28. I read Lopez (1998) in full, 6 pages, with `pdftotext`, including its simulation table. The handbook is unread. The power computation ran in plain Python with exact binomial probabilities.

## Summary

**The setting.** US bank regulators' market risk amendment, effective in January 1998, requires banks to report a 99% VaR for a 10-day holding period. Banks backtest it on one-day VaRs over "the last 250 trading days".

**The tests, as Lopez sets them out.**

- **Kupiec's coverage test (LRuc).** Count x, the days when the loss exceeded the VaR, out of n. Under a correct model, x is binomial with the stated rate α. The test is a likelihood ratio of α against x/n. Lopez notes that "the LRuc test is uniformly most powerful" for a given sample.
- **Christoffersen's conditional coverage test (LRcc).** It adds a test that the breaches are independent over time, so that they don't cluster.
- **Lopez's loss-function method.** A score for each model, compared with that of a benchmark, as a complement to the tests.

**Findings, as the source reports them.** Lopez simulates a GARCH(1,1) normal process, with 1,000 simulations and 250 days. The table gives the percentage of simulations in which a test rejects each wrong 99% VaR model, with the size set at 5%:

| Wrong model | LRuc | LRcc |
| --- | --- | --- |
| N(0, 1), constant variance | 52.3% | 56.3% |
| N(0, 1.5), constant variance | 21.4% | 25.4% |
| t with 6 degrees of freedom, constant variance | 30.5% | 38.4% |
| Two calibrated normal models with changing variance | 5.1% and 10.3% | 6.7% and 11.9% |
| GARCH(1,1) with t(6) errors | 81.7% | 91.6% |
| Historical simulation, 500 days | 23.2% | 33.1% |

Lopez concludes that "the hypothesis-testing methods can have relatively low power and thus a relatively high probability of misclassifying inaccurate VaR estimates as 'acceptably accurate'".

**The power by sample size, my computation.** Kupiec's test at the 5% level, with the asymptotic critical value of 3.84:

| VaR level | True breach rate | 250 days | 500 | 1,000 | 2,500 |
| --- | --- | --- | --- | --- | --- |
| 99% | 2.0% | 24% | 54% | 78% | 98% |
| 99% | 1.5% | 11% | 23% | 34% | 62% |
| 95% | 7.5% | 42% | 62% | 90% | 100% |
| 95% | 10.0% | 88% | 99% | 100% | 100% |

With 250 days at 99%, the test also rejects a correct model 9.5% of the time, not 5%. The count of breaches is small and discrete, so the asymptotic critical value is too lenient there.

## Where the claims go beyond the evidence

**One process, one sample size.** Lopez's table rests on one GARCH process and on 250 days, the regulators' window. The power against each wrong model depends on how far it is from the true one. So the table's range of 5% to 92% is not a general rule.

**Coverage says nothing of the size of the losses.** Both tests count breaches. A model can breach at the right rate and still understate how large the breaches are, which is what expected shortfall measures (`expected-shortfall.md`).

**My computation assumes independent days.** It uses the binomial distribution, which holds when breaches are independent. Breaches that cluster in a crisis make the count more variable, and the tests less reliable.

**Credit.** Lopez states the regulatory setting and the tests exactly. He reports the low power of the tests that regulators then used, and he offers his loss function as a complement, not a replacement.

## Use in this repo

**A paper trade's risk check needs a lower level or a longer record.** A 99% VaR check on one year of paper trading can't tell a sound risk model from one that breaches twice as often. At 95%, a year catches a model that breaches at 10% instead of 5% almost nine times in ten. So the harness should run the check at 95%, or at 99% only after about 1,000 days. It should report the test's power beside its verdict (#32).

**Report CVaR with its error, and check its breaches too.** CVaR is one of the project's metrics (#8). The breach count checks the VaR, and the mean of the breaches checks the CVaR. Both need their errors, from a block bootstrap when breaches cluster (`open_familyoffice/evaluation/stats/bootstrap.py`).

**Use exact critical values on short samples.** Lopez sets "the size of the tests ... at 5 percent using finite-sample critical values". The harness should do the same, from the binomial distribution, rather than the asymptotic 3.84.

**The handbook's other subjects are unread.** Its methods, extreme value theory, liquidity-adjusted VaR and its chapters on alternative investments need the book. If the maintainer provides a copy, they can be added chapter by chapter, as the issue asks.
