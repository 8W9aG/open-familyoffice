# Nonparametric Estimation of Expected Shortfall

**Citation.** Song Xi Chen (Department of Statistics, Iowa State University). "Nonparametric Estimation of Expected Shortfall". *Journal of Financial Econometrics* 6(1), 2008, pp. 87–107. [doi.org/10.1093/jjfinec/nbm019](https://doi.org/10.1093/jjfinec/nbm019). The journal version is closed. Two open author versions exist. One is a preprint of April 2004 in [Iowa State's repository](https://dr.lib.iastate.edu/entities/publication/6f96d900-8280-4318-a941-d7a12bffc397). The other is a revision of 2007 from the author's homepage, read through the [Wayback Machine](http://web.archive.org/web/20070418163200/http://www.public.iastate.edu/~songchen/shortfall.pdf). The 2004 version thanks a National University of Singapore research grant. No code or data are shared. **A mismatch:** the 2004 version's headline is the opposite of the published one.

**Status.** **Used.** `metrics.cvar` computes the sample estimator that this paper recommends. `metrics.cvar_estimate` adds the paper's standard error for dependent returns (#321).

**Read.** Read on 2026-11-28 through a subagent, which read both open versions in full from their extracted text, with the appendix proofs and tables. The 2007 version's abstract matches the published abstract word for word, so it stands in for the paper. The typeset journal version was not read. The figures were read only through their titles and axis labels. PDF extraction mangles subscripts, so the formulas below are as reconstructed. I checked the quotes against the text.

## Summary

**Claim.** The expected shortfall (ES) is best estimated by the plain average of the losses beyond the sample VaR. Kernel smoothing "does not produce more accurate estimation of the shortfall", because ES is "effectively a mean parameter". So "the simpler ES estimator based on the sample average of excessive losses is attractive".

**Method.**

- **The definitions.** $Y_t$ is a loss (the negative log return), $\nu_p$ its VaR at level $p$, and the ES is $\mu_p = E(Y_t \mid Y_t > \nu_p)$.
- **The sample ES.** The average of the losses at or above the sample VaR, the order statistic $Y_{([n(1-p)]+1)}$, over about $np$ exceedances.
- **The kernel ES.** Scaillet's (2004) smoothed version, with a kernel-smoothed VaR.
- **The theory.** The returns are α-mixing at a geometric rate, with a little more than two finite moments. The author writes that this "is satisfied by … ARMA, ARCH, the stochastic volatility and diffusion models".
- **The result.** A Bahadur expansion writes the sample ES as the true ES plus $p^{-1}$ times the centred mean of $Z_t = (Y_t - \nu_p)\,1(Y_t \ge \nu_p)$. So the estimator is asymptotically normal. Its variance is set by the long-run variance of $Z_t$, which includes $Z_t$'s autocovariances. The paper estimates it from the spectral density at zero.
- **The evidence.** Simulations of AR(1) and ARCH(1) losses with normal shocks, n = 250 and 500, p = 1%, 1,000 replications each. Then CAC 40 and Dow Jones returns, October 2001 to September 2003.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| The kernel ES against the sample ES (theory) | variance reduction at second order | none |
| The same | bias | added, order $h^2$ |
| Simulations, AR(1) and ARCH(1), p = 1%, n = 250 | which has the larger variance | the kernel ES, "and, to a large extent, a larger MSE" |
| CAC 40, 2002–03, p = 1% (Table 1) | ES and its standard error | 0.0510 and 0.0207 |
| Dow Jones, 2002–03, p = 1% | the same | 0.0316 and 0.0231 |
| The same, 2001–03 | the same | 0.0394 and 0.0065 |

The author writes that "the effective sample size for the ES estimation is only np", so that "the ES estimator is subject to high volatility".

## Where the claims go beyond the evidence

**No check that the intervals cover.** The paper gives a standard error and draws intervals of ±1.96 errors, but no simulation measures how often they contain the true ES. With 2.5 exceedances at n = 250 and p = 1%, a normal interval may cover badly.

**Normal shocks only, and one level.** The simulations use AR(1) and ARCH(1) with normal innovations, at p = 1% only. The paper's case for the sample ES rests on asymptotic theory, which says little about heavy tails at small n. Returns with a tail index near 3 have barely more than the two moments the theory needs.

**The errors are large and change between versions.** With about 250 days at 1%, the standard error is 40% to 73% of the estimate itself. The 2004 version reports much smaller errors for the same data, for example 0.0065 against 0.0207 for the CAC 40 in 2002–03. Neither version says how the spectral density's bandwidth was chosen.

**Inconsistencies.** The two versions reach opposite conclusions on smoothing, and the sign of the kernel bias differs between them. As extracted, the variance's printed scaling, $\sigma_0^2/(np)$, agrees with the expansion only if $\sigma_0^2$ carries a factor $p^{-1}$ that the extraction lost. I couldn't check the typeset version.

**Credit.** The author retracts the earlier paper's claim of a variance reduction, on the published version's analysis. The author states the effective sample size plainly, and tests the dependence in the real data before using the dependent-data error.

## Use in this repo

**`metrics.cvar` is the estimator this paper recommends.** It takes the mean of the worst ⌈αn⌉ returns, with losses negative. That is the sample ES up to the handling of the boundary order statistic and the sign. No kernel smoothing is needed, and the paper argues against it.

**The error can come from the expansion, not only the bootstrap (#321).** Today the error comes from the circular block bootstrap (`metrics.bootstrapped`). The expansion gives it directly. With the sample VaR in place of $\nu_p$, the variance is about $\mathrm{LRV}(Z)/(np^2)$, where `metrics.long_run_variance` computes the long-run variance with Newey–West weights. `metrics.cvar_estimate` computes it (#321). Its tests check it against the block bootstrap, and check that its interval covers near 95% on heavy-tailed returns, which the paper never measured.

**Report the effective sample size.** An ES at α = 5% over one year of daily returns rests on about 12 days, and at 1% on about 3. The harness should report $n\alpha$ beside CVaR. It should flag a CVaR resting on fewer than, say, 20 exceedances, rather than give it an error that looks precise. The threshold is a choice for the maintainer.

**M10 gets a rule.** `docs/soundness.md` M10 lists CVaR among the metrics that no review covers. It can now state the estimator, the error and the effective sample size. The tails of strategies that sell options or carry (`carry.md`) are where CVaR matters most, and also where heavy tails make the paper's two-moment condition thin.
