# The Princeton Companion to Mathematics

**Citation.** Timothy Gowers (editor), with June Barrow-Green and Imre Leader (associate editors). *The Princeton Companion to Mathematics*. Princeton University Press, 2008. ISBN 978-0-691-11880-2. A reference work of 1,057 pages, with short articles by many authors. This page reviews the nine articles that bear on the project, not the whole book:

- III.3 "Bayesian Analysis" (no author printed).
- III.27 "The Fourier Transform", Terence Tao.
- III.64 "Optimization and Lagrange Multipliers", Keith Ball.
- III.71 "Probability Distributions", James Norris.
- IV.24 "Stochastic Processes", Jean-François Le Gall.
- V.6 "The Central Limit Theorem" (one paragraph, no author).
- VII.8 "Mathematics and Economic Reasoning", Partha Dasgupta.
- VII.9 "The Mathematics of Money", Mark Joshi.
- VII.10 "Mathematical Statistics", Persi Diaconis.

The book has no separate article on Black–Scholes or on Brownian motion. They are in VII.9 §2 and IV.24.

**Status.** **Not applicable.** It is a reference for the mathematics under the project's methods, not a source of findings. This page is a map from each idea to its article and to the review that uses it.

**Read.** Read on 2026-11-28 from a PDF that the maintainer supplied, with a text layer. I chose the nine articles from the contents. Three subagents read them in full from the extracted text, which mixes the two columns of each page. I checked the quotes below against the text. The figures and the other articles weren't read.

## Summary

**Claim.** Each article explains one idea of mathematics to a reader with an undergraduate background, with its main results and its links to other articles.

**Method.** Short expository articles. Parts III and V define concepts and theorems, Part IV surveys branches, and Part VII shows mathematics at work in other fields.

**Findings, as the source reports them.** The results that bear on the project, by article.

| Article | Result | Its stated conditions |
| --- | --- | --- |
| III.71, V.6 | the central limit theorem: a scaled sum of variables tends to the normal | "independent and identically distributed", "finite mean μ and nonzero finite variance σ²" |
| IV.24 | Brownian motion: continuous paths, increments Gaussian and "independent of the process up to time s" | the same independence |
| IV.24 | a random walk rescaled tends to Brownian motion | each step of "mean 0" and "finite variance" |
| VII.9 | Black–Scholes: the price is unique, and the drift doesn't enter | "no transaction costs", no price impact, and continuous trading |
| VII.9 | the limits of the model | in October 1987 "replication strategies failed badly", and options trade with a "smile" across strikes |
| VII.10 | James–Stein: the sample mean is inadmissible for three or more normal means | squared-error loss, normal errors |
| VII.10 | Efron's 18 batting averages, shrunk toward the grand mean | "a threefold improvement" in squared error |
| VII.10 | a correlation matrix from normal data | "good estimates are not known" |
| III.64 | a constrained optimum: ∇F = λ∇G, with λ a "notional price" | differentiable functions, equality constraints |
| VII.8 | market outcomes can have "multiple social equilibria, each supported by a set of self-fulfilling beliefs" | a model of beliefs and equilibrium |

## Where the claims go beyond the evidence

**Every limit theorem assumes independence.** The central limit theorem, the law of large numbers and the convergence to Brownian motion all assume independent increments of finite variance. Returns cluster in volatility and have heavy tails. None of the nine articles covers heavy tails, stable laws or the central limit theorem under dependence.

**One error of fact.** VII.9 says that "in October 1987 the stock market fell by 30% in one day". The Dow Jones fell about 23% on 19 October 1987. Chan's *Quantitative Trading* gives SPY's worst day as −20.47% (`quantitative-trading.md`).

**Inequality constraints are left out.** III.64 mentions "equations or inequalities" but treats only equalities. A long-only portfolio, or one with position caps, needs the Karush–Kuhn–Tucker conditions, which the article doesn't give.

**Only three of the nine give further reading.** The articles on Bayesian analysis, the Fourier transform, optimisation and probability distributions refer only to other articles in the book.

**Credit.** Each article states its conditions plainly, so a reader can see which ones markets break. VII.9 gives the model's failures, the 1987 crash, the smile and changing volatility, beside its successes. VII.10 states an open problem, the estimation of a correlation matrix, that bears directly on portfolios.

## Use in this repo

**A map from ideas to articles and reviews.**

| Idea | Article | Where the repo uses it |
| --- | --- | --- |
| Brownian motion, Itô's formula | IV.24 | `stochastic-processes-calculus.md`, `maximum-drawdown.md` |
| The central limit theorem | III.71, V.6 | the errors of the Sharpe ratio (`statistics-of-sharpe-ratios.md`, `metrics.sharpe`) |
| Black–Scholes and its limits | VII.9 | `thorp-man-for-all-markets.md`, the options data (`optionsdx.py`) |
| Shrinkage of estimates | VII.10 | Kelly under estimated edges (`kelly-parameter-uncertainty.md`, soundness check M8) |
| Covariance estimation | VII.10 | the optimisers (`pyportfolioopt.md`, `skfolio.md`), and 1/N (`optimal-versus-naive-diversification.md`) |
| Priors and posteriors | III.3, VII.10 | `pymc.md`, `proper-scoring-rules.md` |
| The Fourier transform | III.27 | `fft-price-prediction.md`, `fourier-stock-volatility.md` |
| Constrained optimisation | III.64 | the optimisers' constraints (`skfolio.md`) |
| VaR and tail risk | VII.9 | `expected-shortfall.md`, soundness check M10 |

**The CLT is why the repo needs other errors.** The Sharpe ratio's error √((1 + SR²/2)/T) assumes independent returns. Serial correlation and heavy tails break it. So the repo also reports the Newey–West error and the block bootstrap (`bootstrap.py`, soundness check M1), and the PSR's correction for skew and kurtosis.

**Shrink when estimating many means.** Stein's result says that estimating each strategy's mean alone is beaten, for three or more, by shrinking them together. The DSR and the trial ledger deflate the best of many strategies, which is a related idea. A shrunk estimate of each strategy's mean would be a further step.

**Self-fulfilling beliefs break stationarity.** VII.8's point, that bubbles and crashes are equilibria of self-fulfilling beliefs, is one reason a backtest's past may not hold. It agrees with the stress tests by crisis window (`stress.py`).
