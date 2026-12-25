# Comparing Predictive Accuracy

**Citation.** Francis X. Diebold (Department of Economics, University of Pennsylvania, and NBER) and Roberto S. Mariano (Department of Economics, University of Pennsylvania). "Comparing Predictive Accuracy." *Journal of Business & Economic Statistics* 13(3), 253–263, July 1995. [doi.org/10.1080/07350015.1995.10524599](https://doi.org/10.1080/07350015.1995.10524599). Reprinted in *Journal of Business & Economic Statistics* 20(1), 134–144, January 2002 ([doi.org/10.1198/073500102753410444](https://doi.org/10.1198/073500102753410444)). The open manuscript is [NBER Technical Working Paper 169](https://www.nber.org/papers/t0169) (November 1994, [doi.org/10.3386/t0169](https://doi.org/10.3386/t0169), 35 pages). An earlier draft circulated as Federal Reserve Bank of Minneapolis Discussion Paper 52 (September 1991). The National Science Foundation, the Sloan Foundation, and the University of Pennsylvania Research Foundation funded the work. The paper provides no code archive and no data file.

**Mismatches.** Crossref omits author affiliations in both the 1995 and 2002 records, and the 2002 record misspells Roberto S. Mariano as "Robert S Mariano". NBER TWP 169 lists 42 references, whereas Crossref lists 43 for the 1995 journal article. The single added entry is Clements and Hendry (1993). Two "forthcoming" 1994 papers in NBER TWP 169 (Campbell and Ghysels, and Mark) update to 1995 journal issues in JBES. NBER TWP 169 also contains minor internal typos: `Cumby and Modest (1991)` in text versus `1987` in references, `Priestley (1980)` versus `1981`, and `subsection 3c` for subsections `3.2–3.3`.

**Status.** **Used.** [`open_familyoffice/evaluation/stats/scoring.py`](../../open_familyoffice/evaluation/stats/scoring.py) (`compare`) runs a Diebold–Mariano test with Newey–West long-run variance. [`scripts/gdelt_volume_study.py`](../../scripts/gdelt_volume_study.py) and [`papers/news-count-volatility/README.md`](../../papers/news-count-volatility/README.md) call it to test four volatility, volume, and news-count forecast trials. [`open_familyoffice/betting/betting_checks.py`](../../open_familyoffice/betting/betting_checks.py) also calls it on Brier and log scores against closing odds.

**Read.** Read on 2026-12-05 through a `web-fetch` subagent from the 35-page scanned PDF of NBER Technical Working Paper 169. The subagent ran OCR across all 35 pages and inspected rendered page images visually to check every equation, table, and figure. It read the title page, abstract, Sections 1 to 6, Tables 1 to 6, Figures 1 to 4, and all 42 references verbatim. NBER TWP 169 contains no footnotes and no appendices. The subagent checked bibliographic metadata and the 43-item reference list for the 1995 JBES article and 2002 reprint through Crossref and IDEAS/RePEc. I checked the extracted OCR text of Sections 1, 2, 4, 5, and 6 directly. I did not read the paywalled 1995 JBES typeset PDF or the 2002 reprint PDF directly.

## Summary

**Claim.** Equal expected accuracy of two competing forecasts can be tested directly on the mean of their loss-differential series. The framework handles non-quadratic, asymmetric, and discontinuous loss functions, and allows non-Gaussian, biased, serially correlated, and contemporaneously correlated forecast errors.

**Method.**

- **Loss differential and null.** For two forecasts $\{\hat{y}_{it}\}$ and $\{\hat{y}_{jt}\}$ of $\{y_t\}$ with errors $e_{it}, e_{jt}$, time-$t$ loss is an arbitrary function $g(y_t, \hat{y}_{it})$. When loss depends only on the error, it writes as $g(e_{it})$. The loss differential is $d_t = g(e_{it}) - g(e_{jt})$, and the null hypothesis is $E[d_t] = 0$. Forecasts and errors enter as primitives, without modeling parameter estimation.
- **Asymptotic test ($S_1$) and assumptions.** Assuming $\{d_t\}_{t=1}^T$ is covariance stationary and short memory, standard central limit results yield $\sqrt{T}(\bar{d} - \mu) \overset{d}{\to} N(0, 2\pi f_d(0))$. Here $f_d(0) = \frac{1}{2\pi}\sum_{\tau=-\infty}^{\infty}\gamma_d(\tau)$ is the spectral density at frequency zero. The statistic is:

  $$S_1 = \frac{\bar{d}}{\sqrt{2\pi\hat{f}_d(0)/T}} \overset{a}{\sim} N(0, 1).$$

- **Long-run variance estimator.** The paper estimates $2\pi f_d(0)$ as $\sum_{\tau=-(T-1)}^{T-1} l(\tau/S(T))\hat{\gamma}_d(\tau)$, with sample autocovariance $\hat{\gamma}_d(\tau) = T^{-1}\sum_{t=|\tau|+1}^T (d_t - \bar{d})(d_{t-|\tau|} - \bar{d})$. Optimal $k$-step-ahead errors are at most $(k-1)$-dependent. The authors therefore propose a uniform (rectangular) lag window ($l = 1$ for $|\tau| \le S(T)$, $0$ otherwise) with truncation lag $S(T) = k - 1$. That Dirichlet spectral kernel can produce a negative variance estimate. In that event, the authors treat $\hat{f}_d(0)$ as zero and automatically reject the null. They note the Bartlett lag window (Newey and West, 1987) and Andrews's (1991) quadratic spectral plug-in window as alternatives, without simulating either.
- **Exact finite-sample tests ($S_2$ and $S_3$).** For small samples, the paper mentions bootstrapping $S_1$ only to warn that its validity is unknown. Instead, it proposes two nonparametric tests for i.i.d. loss differentials:
  - **Sign test ($S_2$).** Tests $\operatorname{med}(d_t) = 0$ via $S_2 = \sum_{t=1}^T I_+(d_t) \sim \operatorname{Binomial}(T, 1/2)$, with asymptotic form $S_{2a} = (S_2 - 0.5T)/\sqrt{0.25T}$. This null matches $E[d_t] = 0$ only when $d_t$ is symmetric.
  - **Wilcoxon signed-rank test ($S_3$).** Assumes i.i.d. and symmetric $d_t$, using $S_3 = \sum_{t=1}^T I_+(d_t)\operatorname{Rank}(|d_t|)$, with asymptotic form $S_{3a} = (S_3 - T(T+1)/4)/\sqrt{T(T+1)(2T+1)/24}$.
  - **Multi-step dependence.** Under $(k-1)$-dependence, the paper splits $\{d_t\}$ into $k$ non-overlapping subsamples, tests each at level $\alpha/k$, and rejects if any subsample rejects (Bonferroni bound).
- **Extant tests compared.** Section 3 reviews the simple $F$ test, the Morgan–Granger–Newbold ($MGN$) test, and the Meese–Rogoff ($MR$) test. All three assume quadratic loss, zero-mean errors, and Gaussianity. $F$ also requires no contemporaneous or serial correlation, while $MGN$ requires no serial correlation.
- **Monte Carlo design.** Section 4 simulates empirical size under the null with quadratic loss and $k = 2$. Errors follow an MA(1) process with $\theta \in \{0.0, 0.5, 0.9\}$ and contemporaneous correlation $\rho \in \{0.0, 0.5, 0.9\}$. Innovations are standard normal or standardized Student-$t(6)$. Sample sizes run from $T = 8$ to $T = 512$ ($T = 8$ to $128$ for $S_2$ and $S_3$). Nominal size is 10%, and truncation lag is $S(T) = 1$. Replications are 10,000 for $F$ and $MGN$ and at least 5,000 for $MR$, $S_1$, $S_2$, and $S_3$.
- **Empirical example.** Section 5 compares 3-month-ahead ($k = 3$) Dollar/Dutch Guilder exchange-rate forecasts from 1977.01 to 1991.12 under absolute error loss (MAE). It tests the random-walk zero-change forecast against the 3-month forward rate using $S_1$ with $S(T) = 2$.
- **Nested models and estimated parameters.** Section 6(3) defers parameter estimation uncertainty to future work, citing West (1994). Section 6(2) suggests applying $S_1$ directly to nested hypotheses, including restricted versus unrestricted regressions and Markov-switching state counts.

**Findings, as the source reports them.**

Empirical size (%) of the asymptotic test $S_1$ under quadratic loss, 10% nominal size, $S(T) = 1$, and $\ge 5{,}000$ replications (Table 4, NBER TWP 169 p. 27):

| $T$ | $\rho$ | Gauss $\theta=0.0$ | Gauss $\theta=0.5$ | Gauss $\theta=0.9$ | $t(6)$ $\theta=0.0$ | $t(6)$ $\theta=0.5$ | $t(6)$ $\theta=0.9$ |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 0.0 | 31.39 | 31.10 | 31.03 | 31.62 | 29.51 | 29.07 |
| 8 | 0.9 | 31.08 | 30.19 | 30.18 | 31.18 | 30.12 | 29.75 |
| 16 | 0.0 | 20.39 | 19.11 | 18.94 | 19.26 | 18.50 | 18.32 |
| 16 | 0.9 | 20.90 | 19.55 | 19.59 | 20.15 | 18.38 | 18.16 |
| 32 | 0.0 | 12.42 | 12.28 | 12.18 | 11.30 | 11.64 | 11.56 |
| 32 | 0.9 | 12.60 | 13.38 | 13.22 | 11.16 | 11.22 | 11.50 |
| 64 | 0.0 | 12.47 | 12.11 | 11.94 | 12.44 | 11.62 | 11.36 |
| 64 | 0.9 | 12.21 | 12.23 | 12.03 | 13.00 | 12.36 | 12.16 |
| 128 | 0.0 | 11.72 | 11.94 | 12.04 | 11.48 | 10.72 | 10.28 |
| 256 | 0.0 | 11.11 | 10.65 | 10.66 | 12.06 | 11.67 | 11.79 |
| 512 | 0.0 | 11.15 | 10.67 | 10.63 | 10.06 | 9.46 | 9.62 |

Comparison of empirical sizes (%) across tests at 10% nominal level unless noted (Tables 1 to 6, NBER TWP 169 pp. 24–29):

| Test | Gaussian, $\theta = 0.0, \rho = 0.0$ | Gaussian, $\theta = 0.9$ | Fat-tailed $t(6)$, $T = 512$ | Small-sample behavior ($T = 8, 16$) |
| --- | --- | --- | --- | --- |
| $F$ | 9.71–10.30 | 14.10–15.25 ($\rho=0$), 0.16–0.58 ($\rho=0.9, \theta=0$) | 31.45 ($\rho=0,\theta=0$), 32.60 ($\rho=0,\theta=0.9$) | Breaks under $\rho \neq 0$, $\theta \neq 0$, or fat tails |
| $MGN$ | 9.56–10.60 (all $\rho$) | 17.5–18.7 (all $T$) | 27.64–32.14 ($\rho=0$), 14.78–21.49 ($\rho=0.9$) | Breaks under serial correlation or fat tails |
| $MR$ | 9.50–10.76 (all $\rho$) | 22.07–22.85 ($T=8$), 9.58–11.38 ($T \ge 128$) | 21.78–26.92 ($\rho=0$), 12.74–13.96 ($\rho=0.9$) | Oversized under MA(1), breaks under fat tails |
| $S_1$ | 31.39 ($T=8$) to 11.15 ($T=512$) | 30.18–31.03 ($T=8$), 10.05–10.63 ($T=512$) | 9.46–10.12 (all $\rho, \theta$) | Severely oversized at $T = 8, 16$ (~29–32%, ~18–21%) |
| $S_2 / S_{2a}$ | Exact 25% ($T=8$): 22.14–23.46 | Exact 14.08% ($T=16$): 12.92–14.22 | $T=128$ ($S_{2a}$): 10.76–12.22 | Matches exact Bonferroni nominal size closely |
| $S_3 / S_{3a}$ | Exact 25% ($T=8$): 22.26–24.24 | Exact 10.92% ($T=16$): 9.62–10.92 | $T=128$ ($S_{3a}$): 8.46–10.08 | Matches exact Bonferroni nominal size closely |

- **Empirical exchange-rate test (Section 5, pp. 17–18).** Random-walk MAE is 1.42 versus 1.53 for the 3-month forward rate. Box–Pierce $\chi^2$ across lags 1–15 is 51.12 (significant against $\chi^2_{15}$), while lags 3–15 give 12.79 (insignificant against $\chi^2_{13}$), matching 2-dependence. With $S(T) = 2$, the test gives $S_1 = -1.3$ (two-sided $p = 0.19$), failing to reject equal expected absolute error.

## Where the claims go beyond the evidence

**No Monte Carlo power study or non-quadratic simulation.** Section 4 simulates empirical size only, under quadratic loss, at a single horizon ($k = 2$) and one nominal level ($\alpha = 0.10$). The paper reports no finite-sample power comparison among $S_1$, $S_2$, $S_3$, and the Bonferroni subsampling scheme. It also never simulates the asymmetric or non-quadratic losses highlighted in Sections 1 and 2.

**Severe small-sample oversizing with no adjustment to $S_1$.** At $T = 8$ and $T = 16$, $S_1$ rejects roughly three times and two times as often as its 10% nominal level. Even at $T = 32$ and $T = 64$, empirical size stays near 11% to 13%. The paper offers no finite-sample variance scaling or Student-$t$ critical values for $S_1$ (Harvey, Leybourne, and Newbold, 1997 added that correction later). Its exact substitutes ($S_2$ and $S_3$) require i.i.d. or $(k-1)$-dependent series. Without randomization, they cannot hit 10% at small $T$ (25% at $T = 8, k = 2$). They also test a zero median rather than zero mean under skewed $d_t$.

**Negative variance estimates and unsimulated kernels.** The recommended rectangular lag window does not guarantee $\hat{f}_d(0) \ge 0$. Treating a negative variance estimate as zero and automatically rejecting the null is ad hoc and inflates Type-I error. Although the authors mention Newey–West Bartlett weights and Andrews's quadratic spectral estimator, they never simulate either kernel.

**Nested models and omitted parameter estimation error.** Section 2 treats forecasts as fixed primitives without estimation noise. Section 6(2) then proposes applying $S_1$ to nested regressions and Markov-switching state counts. Under the null for nested estimated models, the population loss differential is identically zero. Thus $2\pi f_d(0) = 0$, and the asymptotic normal distribution of $S_1$ fails. The paper does not detect that degeneracy, and it defers parameter uncertainty to West (1994).

**No formal theorem for $S_1$ and no bootstrap proof.** Section 2.1 invokes standard central limit results under "covariance stationary and short memory" without stating explicit mixing or moment conditions. Section 2.2 also mentions bootstrapping $S_1$ while admitting that neither first-order validity nor finite-sample behavior holds known proofs.

**Internal table typos and no code or data.** In Table 1 ($T = 512, \rho = 0.5$, fat-tailed $\theta = 0.9$), the printed `16.95` breaks the neighboring `26.35` and `26.92` series. Figure 1 also plots `F` near 14%–16% for $T = 32$ to $512$ instead of Table 1's 21%–27%. In Table 2 ($T = 16, \rho = 0.5$, fat-tailed), `37.15` and `36.18` contradict Figure 1's ~22.6%. In Section 5, Figure 3 plots `Forward - Random Walk` (positive mean $+0.11$), while $S_1 = -1.3$ flips the sign to `Random Walk - Forward`. The authors release no replication code or dataset.

**Credit.** The authors document $S_1$'s small-sample oversizing clearly in Table 4 and warn that $(k-1)$-dependence often fails in practice. They note the non-PSD risk of the rectangular kernel, the median-versus-mean gap in $S_2$, and the symmetry requirement of $S_3$. They also caution in Section 6 that forecast accuracy is only one diagnostic alongside forecast combination and encompassing. They flag parameter uncertainty as open work.

## Use in this repo

**Long-run variance in `scoring.compare` improves on the rectangular window.** [`open_familyoffice/evaluation/stats/scoring.py`](../../open_familyoffice/evaluation/stats/scoring.py) (`compare`) does not use Diebold and Mariano's rectangular kernel or $S(T) = k - 1$ rule. Instead, it calls [`open_familyoffice/evaluation/stats/metrics.py`](../../open_familyoffice/evaluation/stats/metrics.py) (`long_run_variance`), which applies Newey–West Bartlett weights $1 - k/(L+1)$ with `default_lags(n) = floor(4 * (n / 100)**(2/9))`. That choice guarantees a non-negative variance estimate, avoiding the paper's ad hoc negative-variance rejection rule. For 1-step-ahead forecasts ($k = 1$), Diebold and Mariano's benchmark uses 0 lags. In contrast, `scoring.compare` uses positive lags (6 lags at $n = 722$ in [`papers/news-count-volatility/README.md`](../../papers/news-count-volatility/README.md)). Positive lags protect against violations of $(k-1)$-dependence, at the cost of slight downward variance bias in small samples (`newey-west-hac.md`, `papers/capital-efficiency/`).

**Small-sample oversizing affects `scoring.compare` (#2086).** `scoring.compare` accepts any $n \ge 2$ and always computes asymptotic $N(0, 1)$ $p$-values via `math.erfc`. [`open_familyoffice/betting/betting_checks.py`](../../open_familyoffice/betting/betting_checks.py) (`_compare_pair`) calls `scoring.compare` whenever a replay has at least two events with non-constant loss differences. Table 4 shows that normal $p$-values reject two to three times too often at $T = 8$ and $T = 16$. Bartlett shrinkage can worsen that small-sample under-coverage. Issue #2086 tracks small-sample protection in `scoring.compare` via an exact sign test ($S_2$), Harvey–Leybourne–Newbold Student-$t$ adjustment, or a minimum-$n$ guard.

**Nested models and `papers/news-count-volatility/` (#2075, #2076).** Diebold and Mariano (1995) treats forecasts as primitives and misstates nested-model applicability in Section 6(2). Two parts of this repo already separate that case:

- [`open_familyoffice/evaluation/stats/premium_forecasts.py`](../../open_familyoffice/evaluation/stats/premium_forecasts.py) (`clark_west`, #551) implements Clark and West's (2007) adjusted test for return forecasts that nest the prevailing mean, rather than calling `scoring.compare`.
- [`papers/news-count-volatility/README.md`](../../papers/news-count-volatility/README.md) runs `scoring.compare` on 722 forward trading days and 700 reverse days, well past the $T \le 32$ oversizing zone. It attributes its nested-model conservatism caveat to Clark and West (2007) rather than Diebold and Mariano (1995). It also notes that Clark and West's proof covers squared error rather than QLIKE. Issue #2075 reviews Clark and West (2007), and #2076 revises that paper.

**General losses and random-walk nulls match repo practice.** The paper's main contribution is testing arbitrary loss differentials under fat tails and serial or contemporaneous correlation. That directly supports `scoring.compare` on Brier and log loss (`scoring.py`, `betting_checks.py`) and on QLIKE and MSE (`scripts/gdelt_volume_study.py`, [`patton-volatility-forecast-comparison.md`](patton-volatility-forecast-comparison.md)). It also backs random-walk baselines across `docs/literature/`.

**No protocol or strategy change.** Diebold and Mariano (1995) supplies an evaluation test, not a trading strategy, and changes no decision rule in [`open_familyoffice/evaluation/verdict.py`](../../open_familyoffice/evaluation/verdict.py). Follow-up work on small-sample size in `scoring.compare` is in #2086, with notes added to #2075 and #2076.
