# The Nonparanormal: Semiparametric Estimation of High Dimensional Undirected Graphs

**Citation.** Han Liu, John Lafferty and Larry Wasserman (School of Computer Science, Carnegie Mellon University). "The Nonparanormal: Semiparametric Estimation of High Dimensional Undirected Graphs". *Journal of Machine Learning Research* 10, 2009, pp. 2295–2328. [jmlr.org/papers/v10/liu09a.html](https://jmlr.org/papers/v10/liu09a.html). Submitted 3/09, revised 5/09, published 10/09. Editor: Martin J. Wainwright. The issue's citation is correct. The paper links no code and no data. The data of its real example come from Wille et al. (2004). The work had support from NSF grant CCF-0625879 and from Google.

**Status.** **Planned.** #2990 would run the graph's PCMCI on normal scores, the transform of this paper's Section 4. It would test whether those links hold better after the build. The study script `scripts/graph_pcmci_counts.py` already uses the transform, but no package code does. The graph's PCMCI (`open_familyoffice/pcmci_parallel.py`) uses analytic `ParCorr` on the raw changes.

**Read.** Read on 2026-12-13 from the JMLR PDF, 34 pages. A web-fetch subagent got the abstract page, but it could not extract the PDF's text. I extracted the text with `pdftotext -layout` and read it myself. I read Sections 1 to 6 and 8, the statements of Section 7's lemmas, and Tables 1 to 3 in the source's own text. I saw Figures 2 to 13 only as their captions and axis labels, so I give no number from a figure. I read the proofs only to find which inequalities they use. The PDF isn't in the repo.

## Summary

**Claim.** A Gaussian graphical model needs normal data. The paper replaces it with a Gaussian copula with nonparametric marginals, the "nonparanormal". The method maps each variable to normal scores, and then runs the graphical lasso on the transformed data. The method keeps the graph's meaning, and it has consistency results when the dimension grows with the sample.

**Method.**

- **The model (Section 3).** "We say that a random vector $X = (X_1, \ldots, X_p)^T$ has a nonparanormal distribution if there exist functions $\{f_j\}_{j=1}^p$ such that $Z \equiv f(X) \sim N(\mu, \Sigma)$". With monotone, differentiable $f_j$, it is a Gaussian copula (Lemma 1). For identifiability, each $f_j$ keeps the mean and the variance of $X_j$ (equation 3). Then $f_j(x) = \mu_j + \sigma_j \Phi^{-1}(F_j(x))$ (equation 4). Here $F_j$ is the marginal distribution function of $X_j$, and $\Phi$ is the standard normal one.
- **The graph.** Lemma 2: "$X_i \perp\!\!\!\perp X_j \mid X_{\setminus\{i,j\}}$ if and only if $\Omega_{ij} = 0$, where $\Omega = \Sigma^{-1}$." Lemma 3 shows the same for the covariance of $h(X)$, where $h_j(x) = \Phi^{-1}(F_j(x))$ (equation 5). So "it is not necessary to estimate $\mu$ or $\sigma$ to estimate the graph."
- **The rank estimator (Section 4).** The empirical distribution function is $\hat F_j(t) = \frac{1}{n} \sum_{i} 1\{X_j^{(i)} \le t\}$. The paper cites Tsukahara (2005), who uses $\tilde F_j(t) = n \hat F_j(t) / (n + 1)$ in a "rank approximate Z-estimator". The authors write that this estimator "has excellent theoretical properties".
- **The Winsorized estimator (equation 6).** When $p$ grows with $n$, "the variance of $\hat F_j(t)$ is too large". So the paper truncates $\hat F_j$ at $\delta_n$ and $1 - \delta_n$. It uses $\delta_n \equiv 1 / (4 n^{1/4} \sqrt{\pi \log n})$. Then $\tilde f_j(x) \equiv \hat\mu_j + \hat\sigma_j \Phi^{-1}(\tilde F_j(x))$ (equation 7), with the sample mean and standard deviation of $X_j$. The authors say "there is a bias-variance tradeoff in choosing $\delta_n$". They also say that Klaassen and Wellner (1997) studied "essentially the same estimator with $\delta_n = 1/n$" for a bivariate Gaussian copula.
- **The two steps.** "Replace the observations, for each variable, by their respective normal scores, subject to a Winsorized truncation." Then "Apply the graphical lasso to the transformed data to estimate the undirected graph." The first step has "no tuning parameters".
- **The theory (Section 5).** Theorem 4 bounds $\max_{j,k} |S_n(\tilde f)_{jk} - S_n(f)_{jk}|$, the largest error of the sample covariance of the estimated scores against that of the true scores. The bound is $O_P(\sqrt{\log p \log^2 n / n^{1/2}})$ when $p = n^\xi$ (Corollary 5). Corollaries 6 and 7 give the rate in the Frobenius norm and the sign consistency of the graph, under the assumptions of Ravikumar et al. (2009b). Theorem 8 gives persistency, consistency in risk, without the assumption that the true model is nonparanormal.
- **The simulations (Section 6.1).** Graphs with $p = 40$ and a maximum degree of 4, with $\Omega_0(i,j) = 0.245$ on each edge. Data from a nonparanormal with a "cdf" transform (skewed), a "power" transform with $\alpha = 3$ (bimodal), or none. Sample sizes from 200 to 1,000. The baseline is the graphical lasso on the raw data. The measures are the false positives (FPE) and false negatives (FNE) over 100 repetitions. The tables give both at the oracle level $\lambda^*$, the $\lambda$ that minimises $FP(\lambda) + FN(\lambda)$. Further runs take $n = 200$ with $p = 500$. Gaussian runs take $n$ of 30 or 50, with $p$ of 40 or 100.
- **The real example (Section 6.2).** Microarray data for 40 genes of the isoprenoid pathway of *Arabidopsis thaliana*, with $n = 118$ (Wille et al., 2004).

**Findings, as the source reports them.** Each value is a mean over 100 repetitions, with the standard deviation after it, at the oracle level of $\lambda$.

| Setting | Measure | Nonparanormal | Graphical lasso |
| --- | --- | --- | --- |
| Table 1, cdf transform, $n = 1000$ | FPE / FNE | 0.10 (0.33) / 0.05 (0.22) | 3.73 (2.39) / 7.24 (3.29) |
| Table 1, cdf transform, $n = 500$ | FPE / FNE | 0.58 (0.97) / 1.10 (1.04) | 3.18 (2.92) / 17.54 (4.44) |
| Table 1, cdf transform, $n = 200$ | FPE / FNE | 2.03 (1.94) / 7.13 (3.45) | 0.01 (0.10) / 24.03 (4.98) |
| Table 2, power transform, $n = 1000$ | FPE / FNE | 0.27 (0.71) / 0.35 (0.66) | 2.89 (1.95) / 4.97 (2.92) |
| Table 2, power transform, $n = 200$ | FPE / FNE | 2.82 (2.62) / 14.53 (4.34) | 0.37 (0.99) / 24.01 (5.09) |
| Table 3, no transform, $n = 1000$ | FPE / FNE | 0.10 (0.33) / 0.05 (0.22) | 0.09 (0.32) / 0.06 (0.24) |
| Table 3, no transform, $n = 200$ | FPE / FNE | 1.62 (1.72) / 5.89 (2.74) | 1.55 (1.68) / 5.62 (2.66) |

For Gaussian data, the authors report that the nonparanormal "does indeed behave worse than the glasso, suggesting some efficiency loss". They add that "the efficiency reduction is relatively insignificant". For the microarray data, the two graphs are "very different" over "a wide range of regularization parameters". Figure 5's caption says that "Winsorization plays a significant role for the power transformation due to its high skewness."

## Where the claims go beyond the evidence

**The theory assumes independent samples.** Section 2 starts from "a random sample from $P$". The proofs use Hoeffding's inequality and the Dvoretzky–Kiefer–Wolfowitz inequality for the empirical distribution function, and both need independent draws. Only the maximal inequality of Lemma 13 says that its variables "do not have to be independent". The paper never discusses dependent data or time series.

**The simulations score at an oracle level.** The tables give FPE and FNE at the $\lambda$ that minimises the errors against the true graph. No one knows that $\lambda$ in practice. The ROC curves cover the whole path, but the tables, the only numbers in the text, show the best case for each method.

**The data are nonparanormal by construction.** Each simulation draws from the model that the method assumes, with one transform for every variable. The paper doesn't test data that are not a Gaussian copula, such as data with tail dependence. Theorem 8 covers that case only in risk, not for the graph.

**The real example has no truth to score against.** On the microarray data, the paper shows that the two graphs differ. It doesn't show which graph is closer to the pathway. The authors say only that the nonparanormal "could support different scientific conclusions".

**The Winsorized estimator and the rank estimator are never compared.** The experiments run the Winsorized form only. Figure 5 says that the truncation matters for the power transform, but no table separates its effect from the effect of the ranks.

**One row repeats exactly.** At $n = 1000$, the nonparanormal's row in Table 3 (no transform) is identical to its row in Table 1 (cdf transform), to four decimals. The estimator depends only on the ranks, and a monotone transform keeps the ranks. So the same draws give the same result. But the rows at the other sample sizes differ between the two tables. So the two tables used the same draws at $n = 1000$ only, and the paper doesn't say so.

The authors state their own limits in part. They say that a parametric method "is expected to be more efficient" for Gaussian data, and they test that case at small $n$. They also say that the plain rank estimator is not enough when $p$ grows with $n$.

## Use in this repo

**What a partial correlation on normal scores estimates (point 1).** Take data that are nonparanormal. By Lemmas 2 and 3, a zero in the inverse covariance of the scores $h(X)$ is then a conditional independence of the raw variables. So a partial correlation on normal scores estimates that of the latent Gaussian $Z$, not that of the raw changes. For a link test, its zero means conditional independence under the copula model. The repo's daily changes are not that model. They have volatility that changes over time, and their large moves come together in a crisis. A Gaussian copula has no tail dependence, so it can't hold those joint crashes. The scores still keep the ranks of the joint moves, and so the timing of the large changes.

**The repo's transform is the rank estimator, without Winsorizing (point 2).** `normal_scores` in `scripts/graph_pcmci_counts.py` computes $\Phi^{-1}(r/(n+1))$ for each column, where $r$ is the rank and $n$ the number of values. That is Tsukahara's $\tilde F_j = n \hat F_j / (n + 1)$, which `papers/graph-pcmci-discovery-counts/` already states. Tigramite 5.2.10.1's `RobustParCorr` differs in two ways. It maps the values to $r/n$ by linear interpolation. It also sets only the value at 1 to $1 - 10^{-5}$. So its largest score is $\Phi^{-1}(1 - 10^{-5}) \approx 4.26$, while its smallest is $\Phi^{-1}(1/n)$. Neither code applies the paper's Winsorizing.

**When the Winsorizing matters.** The graph's daily fits have 2,117 to 2,320 dates (`papers/graph-pcmci-discovery-counts/`, Table 2). At these sizes, $\delta_n$ is about 0.0073 to 0.0075. So the Winsorized estimator gives the 16 or 17 lowest values of each column one score, about −2.43. It does the same at the top. The rank estimator spreads those values from about −3.31 to −2.43. For the crisis of 2008, the difference is direct. The largest moves of the crisis are the most extreme ranks, and Winsorizing would cap them further. That paper found a median variance factor $\kappa$ of 1.15 to 1.35 on normal scores. On the raw changes it was 1.32 to 2.32. The Winsorized form might bring $\kappa$ closer to 1, but no one measured it. The paper's theory sets $\delta_n$ for $p$ that grows with $n$. The graph's run has 134 to 225 members against about 2,200 dates, so it is in that setting.

**The independence assumption does not hold for daily changes (point 3).** The paper's consistency results rest on independent samples. Daily changes are serially dependent through their volatility. The transform corrects the shape of each marginal distribution. It doesn't correct a variance that moves with time, so the test's $1/n$ variance still fails on scores. This agrees with `papers/graph-pcmci-discovery-counts/`, where $\kappa$ on normal scores stays above 1 at every date. A remedy for dependence needs a different tool. One is the HAC standard errors of the graph's Granger test (`newey-west-hac.md`). Another is changes scaled by their volatility, which gave the lowest counts in that paper.

**What would change.** #2990 holds the test of whether links on normal scores hold better after the build. That test should also run the Winsorized form with the paper's $\delta_n$ as a second variant, because only the tails differ. I posted that on #2990, and I did not open a new issue. The choice of the graph's test is not a decision rule in `docs/PROTOCOL.md`, so it needs no `PROTOCOL_VERSION` bump.

**Where it doesn't apply.** The graphical lasso, the paper's second step, estimates an undirected graph of same-time dependence. The graph's PCMCI tests lagged, directed links with conditional tests. Only the first step, the transform, carries over. The rates of Section 5 are for the graphical lasso's estimate, so they don't hold for PCMCI's tests.
