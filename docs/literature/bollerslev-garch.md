# Generalized Autoregressive Conditional Heteroskedasticity

**Citation.** Tim Bollerslev (University of California at San Diego, and Institute of Economics, University of Aarhus). "Generalized autoregressive conditional heteroskedasticity". *Journal of Econometrics* 31(3), 1986, pp. 307–327. [doi.org/10.1016/0304-4076(86)90063-1](https://doi.org/10.1016/0304-4076(86)90063-1). The journal received the paper in May 1985, and its final version in February 1986. The author's page has a scan of the published article: [joe_86.pdf](https://public.econ.duke.edu/~boller/Published_Papers/joe_86.pdf). Crossref gives the same journal details and lists no correction or retraction. The paper has no code or data links. Its data are the implicit GNP deflator, from the Citibank Economic Database and the *Survey of Current Business* of September 1984. The acknowledgement thanks David Hendry, Rob Engle, Sastry Pantula and two referees. It names no funding.

**Status.** **Planned.** #2999 would add a GARCH(1,1) variance forecast to the rule grammar, as an input and as the variance of a volatility target. No code in the repo fits a GARCH model yet. [`papers/strategy-families/README.md`](../../papers/strategy-families/README.md) cites the paper, and ranks GARCH forecasts third of seven families.

**Read.** Read on 2026-12-14 from the author's scan of the journal article, 21 pages. A `web-fetch` subagent could not read the PDF. I then extracted its text layer with `pdftotext -layout` and read all of it in the source's own text: Sections 1 to 7 and the appendix. The text layer breaks most displayed equations. I rebuilt each equation below from the paper's prose. I checked each one against the paper's own numbers, such as the mean and median lags of model (31). I did not see Figures 1 to 4 clearly. The scan's text layer holds only their axis labels. I did not read the reference list closely.

## Summary

**Claim.** The paper generalises Engle's (1982) ARCH model, so that past conditional variances, and not only past squared errors, enter the conditional variance. The author argues that this gives a more parsimonious model, as ARMA does for AR. On US inflation, a GARCH(1,1) fits "marginally better" than an ARCH(8) with a fixed lag structure.

**Method.**

- **The model, eqs. (1) and (2).** Let $\varepsilon_t$ be the error and $\psi_{t-1}$ the information up to $t-1$. Then $\varepsilon_t \mid \psi_{t-1} \sim N(0, h_t)$, and

  $$h_t = \alpha_0 + \sum_{i=1}^{q} \alpha_i \varepsilon_{t-i}^2 + \sum_{i=1}^{p} \beta_i h_{t-i},$$

  with $\alpha_0 > 0$, $\alpha_i \ge 0$ and $\beta_i \ge 0$. With $p = 0$ the model is ARCH($q$). Footnote 1 says that other conditional distributions "could be applied as well".
- **The ARCH(∞) form, eq. (4).** If the roots of $1 - B(z)$ lie outside the unit circle, $h_t$ is a constant plus an infinite distributed lag of past $\varepsilon_t^2$. A long enough ARCH($Q$) thus approximates any stationary GARCH.
- **Theorem 1.** The process is wide-sense stationary, with $E(\varepsilon_t) = 0$, $\operatorname{var}(\varepsilon_t) = \alpha_0 / (1 - A(1) - B(1))$ and no autocorrelation, "if and only if" $A(1) + B(1) < 1$. Here $A(1) = \sum \alpha_i$ and $B(1) = \sum \beta_i$.
- **The ARMA form, eqs. (6) and (7).** $\varepsilon_t^2$ is an ARMA process of orders $\max(p, q)$ and $p$. Its innovation $v_t = \varepsilon_t^2 - h_t$ is serially uncorrelated with mean zero.
- **GARCH(1,1), Section 3 and Theorem 2.** $h_t = \alpha_0 + \alpha_1 \varepsilon_{t-1}^2 + \beta_1 h_{t-1}$. Theorem 2 gives the condition for each even moment. The fourth moment exists if $3\alpha_1^2 + 2\alpha_1\beta_1 + \beta_1^2 < 1$. Then the excess kurtosis is $6\alpha_1^2 / (1 - \beta_1^2 - 2\alpha_1\beta_1 - 3\alpha_1^2) > 0$, so the process has heavy tails. The mean lag of the variance equation is $1/(1-\beta_1)$, and the median lag is $-\log 2 / \log \beta_1$.
- **Identification, Section 4.** The autocorrelations of $\varepsilon_t^2$ follow a Yule–Walker recursion in $\alpha_i + \beta_i$. The partial autocorrelations cut off after lag $q$ for ARCH($q$), and die out for GARCH. Their sample values, with variance $1/T$ under the null, serve to identify and check a model.
- **Estimation, Section 5.** The log likelihood is $\sum_t l_t$, with $l_t = -\tfrac{1}{2} \log h_t - \tfrac{1}{2} \varepsilon_t^2 / h_t$, conditional on pre-sample values. The derivative $\partial h_t / \partial \omega$ has a recursive part, $\sum_i \beta_i\, \partial h_{t-i} / \partial \omega$, which "$B(1) < 1$ guarantees" is stable. Footnote 5 starts the recursion at the sample mean of $\varepsilon_t^2$. The fit uses the BHHH algorithm, with a step length that maximises the likelihood along each direction. The information matrix is block diagonal between the mean and the variance parameters. If the errors are not normal but meet eq. (25), the estimate stays consistent and asymptotically normal, with the sandwich covariance $\mathcal{I}^{-1} F \mathcal{I}^{-1}$.
- **Tests, Section 6.** A Lagrange multiplier (LM) test, $T \cdot R^2$, tests added terms in the variance equation. Against white noise, a test for GARCH($p$, $q$) with $p > 0$ and $q > 0$ "is not feasible", because the information matrix is singular. For an ARCH($q$) null, the LM tests for GARCH($r$, $q$) and ARCH($q + r$) alternatives are the same.
- **Example, Section 7.** $\pi_t = 100 \ln(GD_t / GD_{t-1})$, the quarterly growth of the US implicit GNP deflator, from 1948.2 to 1983.4: 143 observations. Each model has an AR(4) mean. The author compares a constant variance (OLS), Engle and Kraft's (1983) ARCH(8) with fixed linear declining weights, and a GARCH(1,1).

**Findings, as the source reports them.** All numbers are from the source's text. Standard errors are in parentheses.

| Model | Variance equation | Setting |
| --- | --- | --- |
| (29) OLS | $h_t = 0.282$ (0.034) | OLS standard errors. Lags 1, 3, 7, 9 and 10 of the autocorrelation of $\varepsilon_t^2$ exceed two standard errors. |
| (30) ARCH(8) | $h_t = 0.058$ (0.033) $+ 0.802$ (0.265) $\sum_{i=1}^{8} \frac{9-i}{36} \varepsilon_{t-i}^2$ | Maximum likelihood, with standard errors consistent under heteroskedasticity |
| (31) GARCH(1,1) | $h_t = 0.007$ (0.006) $+ 0.135$ (0.070) $\varepsilon_{t-1}^2 + 0.829$ (0.068) $h_{t-1}$ | Maximum likelihood |

| Test or statistic | Value | Setting |
| --- | --- | --- |
| LM test of the linear weights of (30) | 8.87, the 0.74 fractile of $\chi^2$ | Against a free ARCH(8) |
| LM test of adding $h_{t-1}$ to (30) | 4.57, significant at 5% | ARCH(8) null |
| LM test of adding the ARCH(8) lag structure to (31) | 2.33, the 0.87 fractile of $\chi^2$ | GARCH(1,1) null |
| LM test of GARCH(1,2) or GARCH(2,1) | 3.80, not significant at 5% | GARCH(1,1) null |
| LM test of adding $\varepsilon_{t-2}^2, \dots, \varepsilon_{t-5}^2$ | 5.58, the 0.77 fractile of $\chi^2$ | GARCH(1,1) null |
| Fourth-moment condition of (30) | 0.989, "just met" | Milhøj's (1984) condition, Footnote 9 |
| Kurtosis of $\varepsilon_t / \sqrt{h_t}$ | 6.90 (29), 4.07 (30), 3.81 (31) | Asymptotic standard error 0.82 |
| Skewness of $\varepsilon_t / \sqrt{h_t}$ | −0.13 (29), 0.18 (30), 0.11 (31) | Asymptotic standard error 0.20 |
| Mean and median lag of the variance equation | 5.848 and 3.696 for (31), and fixed at $3\tfrac{1}{3}$ and $2\tfrac{1}{2}$ for (30) | Section 3's formulas |

The persistence of (31) is $\alpha_1 + \beta_1 = 0.964$, so its unconditional variance is $0.007 / 0.036 \approx 0.19$. The lags check: $1/(1 - 0.829) = 5.848$ and $-\log 2 / \log 0.829 = 3.696$. Figures 3 and 4 plot 95% intervals for the one-step-ahead forecast errors of (29) and (31). The author reads them as wide intervals in the volatile years to the mid-1950s, and too-wide OLS intervals in the 1960s.

## Where the claims go beyond the evidence

**One series, in sample.** The evidence for GARCH over ARCH is one quarterly series of 143 observations. The author fits and compares the models on the same data. The paper scores no forecast out of sample, and the intervals of Figures 3 and 4 come from the full-sample fit.

**"Parsimonious" against which ARCH?** GARCH(1,1) has three variance parameters. A free ARCH(8) has nine, but the restricted ARCH(8) that it beats has two. Against that model the GARCH adds a parameter, and the LM test of 4.57 is the only test that favours it at 5%.

**No likelihoods.** The paper gives no log likelihood for any model. So the reader can't compare the two non-nested models by likelihood. The comparison rests on LM tests, residual moments, and the shape of the lags.

**The model was chosen after the data.** The order (1,1) follows diagnostics on the same sample. The author tests GARCH(1,2) and a longer ARCH, and accepts neither, but no test covers the whole search.

**Weak estimates of the constant.** In (31), $\alpha_0 = 0.007$ with standard error 0.006, and $\alpha_1 = 0.135$ with 0.070. The unconditional variance, $\alpha_0 / (1 - \alpha_1 - \beta_1)$, depends on both of them, so it is imprecise.

**Normal errors.** The likelihood assumes normal errors. The author gives credit to this limit himself: Footnote 1 allows other distributions, and eq. (25) gives the sandwich covariance when normality fails.

**Credit.** The author states the test limits himself. A general test for GARCH($p$, $q$) against white noise is not feasible, and the same holds for likelihood ratio and Wald tests. He calls the gain over ARCH(8) "marginally better". He also says that the general fourth-moment conditions are unknown (Footnote 3).

## Use in this repo

**The issue's first point: the equation and the forecast one bar ahead.** At the close of bar $t$, the GARCH(1,1) forecast of the next bar's variance is $h_{t+1} = \omega + \alpha \varepsilon_t^2 + \beta h_t$. In deviations from the unconditional variance $\sigma^2 = \omega / (1 - \alpha - \beta)$, this is $h_{t+1} - \sigma^2 = \alpha(\varepsilon_t^2 - \sigma^2) + \beta(h_t - \sigma^2)$. So $\alpha$ sets how much the latest squared return moves the forecast. $\beta$ sets how long the forecast remembers. $\omega$ sets the level that the forecast returns to. Theorem 1 needs $\alpha + \beta < 1$ for that level to exist. The paper gives no forecast beyond one step. From the ARMA form (6), my own step gives $E_t h_{t+k} = \sigma^2 + (\alpha + \beta)^{k-1} (h_{t+1} - \sigma^2)$. A rule that holds for several bars would need that sum, not the one-step value.

**The repo's trailing variance is a fixed ARCH.** `volatility` in [`open_familyoffice/rules/change_moments.py`](../../open_familyoffice/rules/change_moments.py), which the sizing in [`open_familyoffice/sizing/weights.py`](../../open_familyoffice/sizing/weights.py) also reads, takes the sample standard deviation over a window of $n$ returns. Squared, that is close to an ARCH($n$) with equal weights and no constant. It differs only in that it removes the window's mean first. This is the kind of "rather arbitrary" fixed lag structure that the paper replaces (Section 1). Its mean lag is $(n+1)/2$, so a 20-bar window has a mean lag of 10.5. GARCH lets the data set the memory, through $\beta$. RiskMetrics' exponentially weighted variance is the limit $\omega = 0$ and $\alpha + \beta = 1$. That limit breaks Theorem 1, so it has no unconditional variance to return to.

**The issue's second point: the fit at each refit.** #2999 must fit three parameters, $\omega$, $\alpha$ and $\beta$, by maximum likelihood, under $\omega > 0$, $\alpha \ge 0$ and $\beta \ge 0$. It must also keep $\alpha + \beta < 1$ or record the fits that break it. Section 5 gives the parts:

- the likelihood $l_t$ above, on returns less a constant mean. The paper's AR(4) mean suits inflation, not daily returns.
- the variance recursion started at the sample mean of $\varepsilon_t^2$ (Footnote 5). Each refit must start it from the window's own returns, to stay free of look-ahead.
- an optimiser. BHHH needs only first derivatives. A general bounded optimiser on the same likelihood also works.
- the sandwich covariance of eq. (25), if the fit reports standard errors, because daily returns are not normal.

The paper gives no rule for how many returns a stable fit needs. Its one example fits 143 quarterly returns, and its constant has a standard error nearly as large as the constant. So #2999 should fix its window before any test, and record how often a refit lands on a bound or breaks $\alpha + \beta < 1$. #2999 counts the window and the step as the only new parameters. The order (1,1) and the normal likelihood are choices too. They should be fixed in advance, as the paper's own search was not.

**The issue's third point: GARCH against realised measures.** [`patton-volatility-forecast-comparison.md`](patton-volatility-forecast-comparison.md) fits no free GARCH. Its IBM test compares RiskMetrics, the restricted GARCH(1,1) above, with a 60-day rolling variance. Under QLIKE, the recursive forecast wins at 5% against all three realised-variance proxies ($t$ = 2.21 to 2.73), and at $t$ = 1.94 against squared returns. Under MSE neither forecast wins. [`corsi-har-rv.md`](corsi-har-rv.md) tests HAR with no GARCH baseline. So the repo has no measure yet of a free GARCH against the realised measures that the grammar has. The Patton result suggests that #2999 should also score its forecast by QLIKE against the trailing-window variance, on a stated proxy. This review posts that suggestion on #2999 as a comment.

**The evaluator's simulation is inside both theorems.** [`papers/evaluator-calibration/README.md`](../../papers/evaluator-calibration/README.md) simulates GARCH(1,1) returns with $\alpha = 0.08$ and $\beta = 0.90$. The persistence is 0.98, below Theorem 1's bound. The fourth-moment condition is $3(0.08)^2 + 2(0.08)(0.90) + 0.90^2 = 0.973 < 1$, so its kurtosis exists. By Section 3's formula its excess kurtosis is about 1.4. The paper's inflation model, at 0.966 on the same condition, has an excess kurtosis of about 3.2.

**No new issue.** #2999 already holds the work that the paper suggests. The fitting details above go on #2999 as a comment, with the QLIKE comparison.
