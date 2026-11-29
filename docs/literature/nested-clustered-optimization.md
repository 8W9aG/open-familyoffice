# Nested Clustered Optimization

**Citation.** Marcos López de Prado (True Positive Technologies, and Cornell University's School of Engineering). "`A Robust Estimator of the Efficient Frontier`." Working paper, "this version: October 15, 2019", 16 pages. [SSRN 3469961](https://ssrn.com/abstract=3469961), [doi.org/10.2139/ssrn.3469961](https://doi.org/10.2139/ssrn.3469961). No venue given. The method also appears in the author's book *Machine Learning for Asset Managers* (Cambridge, 2020), chapter 7, which this page does not review. The paper prints its Python code as snippets. It states: "Some of the methods and systems described in this paper are covered and protected under U.S. Patent Application No. 62/899,163."

**Status.** **Planned.** #614 builds the first three portfolios of strategies, and this is one of the 32 reviews it rests on. #600 reviews hierarchical risk parity (HRP), the author's earlier clustered method, and #487 reviews Marčenko–Pastur denoising. No code in the repo uses this paper yet, and the patent notice is a question for the maintainer (below).

**Read.** Read on 2026-11-29 from the SSRN copy, which the maintainer supplied on the issue. I read the whole text, the code snippets and Exhibits 3 and 4 with `pdftotext`. Exhibits 1 and 2 are figures, seen only through the text.

## Summary

**Claim.** An optimised portfolio is unstable for two reasons. One is noise in the covariance. The other is clusters of correlated assets, which make the covariance ill-conditioned. Nested clustered optimisation (NCO) contains the second, and Monte Carlo optimisation selection (MCOS) picks, for a given problem, whichever method has the smallest estimation error.

**Method.**

- **The problem.** Minimise ω′Vω subject to ω′a = 1. With a = 1 this gives minimum variance, and with a = μ the maximum Sharpe ratio. The solution is ω* = V⁻¹a / (a′V⁻¹a).
- **Denoising.** Fit the Marčenko–Pastur distribution to the eigenvalues of the correlation matrix, with a kernel density. Replace the eigenvalues below its edge by their average, and keep the rest.
- **NCO.** First, cluster the correlation matrix with k-means on the distance √((1 − ρ)/2). The silhouette scores choose the number of clusters (López de Prado and Lewis, 2019). Then optimise within each cluster, and collapse each cluster into one asset with those weights. Next, optimise across the collapsed clusters. Each asset's final weight is its weight within its cluster times its cluster's weight.
- **MCOS.** Treat the given {μ, V} as true. Draw T observations from it many times, re-estimate, and apply each method. A method's error is the mean over assets of one standard deviation: that of the asset's weight around its true optimal weight.
- **The example.** 50 assets in 10 blocks of 5, with a correlation of 0.5 inside each block and none between blocks. Volatilities are drawn from 5% to 20%. There are 1,000 observations and 1,000 simulations.

**Findings, as the source reports them.** These are errors in the weights, from the one simulated example.

| Setting | Method | Error |
| --- | --- | --- |
| Minimum variance, raw covariance | Markowitz (CVO), NCO | 7.27 × 10⁻³, 3.27 × 10⁻³ |
| Minimum variance, shrunk and denoised | CVO, NCO | 3.01 × 10⁻³, 2.33 × 10⁻³ |
| Maximum Sharpe ratio, raw covariance | Markowitz, NCO | 6.34 × 10⁻², 2.67 × 10⁻² |
| Maximum Sharpe ratio, shrunk and denoised | Markowitz, NCO | 2.04 × 10⁻², 1.50 × 10⁻² |

The paper summarises these as reductions in error against the raw Markowitz solution. At minimum variance they are 55.05% for NCO alone, and 68.00% for NCO with shrinkage and denoising. For the maximum Sharpe ratio they are 57.80% and 76.31%.

## Where the claims go beyond the evidence

**The test world has NCO's structure built in.** The true correlation matrix is exactly block-diagonal: ten clusters, equal inside, zero between. NCO assumes clusters. A method that assumes the truth's structure should win in that world, and the paper tests no other.

**One example, and errors in weights only.** The evidence is one simulated matrix. The paper reports how far the estimated weights fall from the true optimal weights, not the out-of-sample return, risk or Sharpe ratio of the portfolios. It says that NCO's advantage "widens for larger portfolios", but shows no test of it.

**No comparison with simple rules.** The paper motivates NCO by the finding that optimised portfolios lose to 1/N out of sample (DeMiguel et al.). It then compares NCO only with the Markowitz solution, never with 1/N, inverse volatility or the author's own HRP.

**No real data.** The paper has no test on real returns. This answers the issue's second point: within this paper, none exists.

**MCOS assumes its inputs are true.** It treats the estimated {μ, V} as the truth and simulates from it. So it measures how stable each method is around the estimate, not how far the estimate is from the truth.

**The code is a sketch.** It is Python 2 (`xrange`) and uses an old scikit-learn import. The Monte Carlo snippet returns nothing.

## Use in this repo

**Ten strategies are too few for its tools.** The pool starts with about 10 strategies (#425). Marčenko–Pastur denoising rests on many assets and a known ratio of observations to assets. With 10 assets the fit of the edge is loose. The k-means clustering searches up to N/2 = 5 clusters, so most clusters would hold one to three strategies. NCO then differs little from the plain optimiser. `independence.py` already uses both tools, the Marčenko–Pastur edge and the ONC clustering, to count trials. It records that they count common factors, not independent bets (#325).

**MCOS is the useful idea.** Simulating from the pool's own covariance and comparing each candidate's error is a cheap check before a test. #614 compares three portfolios with 1/N and inverse volatility. Running MCOS on the pool's covariance would say which methods are stable enough to be worth a trial. That reuses the ledger's discipline (#7): each method and setting stays a trial.

**HRP is the related candidate.** #600 reviews HRP, which also clusters but needs no inversion. If #614 tries a clustered method, HRP is simpler, and this paper gives no evidence that NCO beats it.

**A question for the maintainer: the patent.** The paper says its methods are covered by a US patent application, 62/899,163. Whether the project should implement NCO or MCOS, given that notice, is a decision for the maintainer. This page records the notice and makes no judgement on it.
