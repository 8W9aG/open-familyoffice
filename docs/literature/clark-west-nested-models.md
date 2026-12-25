# Approximately Normal Tests for Equal Predictive Accuracy in Nested Models

**Citation.** Todd E. Clark (Economic Research Department, Federal Reserve Bank of Kansas City) and Kenneth D. West (Department of Economics, University of Wisconsin, and NBER). "Approximately normal tests for equal predictive accuracy in nested models." *Journal of Econometrics* 138(1), 291–311, May 2007 (available online 18 July 2006). [doi.org/10.1016/j.jeconom.2006.05.023](https://doi.org/10.1016/j.jeconom.2006.05.023). The authors post the published PDF and a 7-page On-line Appendix (March 2006) on [West's webpage](https://www.ssc.wisc.edu/~kwest/publications/publications.htm). The post-acceptance manuscript also circulates as [NBER Technical Working Paper 326](https://www.nber.org/papers/t0326) (August 2006, [doi.org/10.3386/t0326](https://doi.org/10.3386/t0326), 41 pages). An earlier draft circulated as Federal Reserve Bank of Kansas City Research Working Paper 05-05 (2005). The National Science Foundation funded West's work. The paper and West's webpage provide no replication code and no data files.

**Mismatches.** Crossref omits author affiliations and lists a creation date of 19 July 2006 against the PDF's online date of 18 July 2006. NBER TWP 326 uses singular "Test" on its cover page, and the NBER webpage reverses the author order to West and Clark. In Table 4 Panel B(2), NBER TWP 326 reports `2.07**` and omits `CCS`, whereas the published article prints `2.10**` and `4.84`. Inside the published article, Table 2 Note 2 mislabels column blocks as Panel A and Panel B. Page 305 prints `MPSE-adjusted`, and page 309 cites `Table 7` for `Table 4`. In the March 2006 appendix, Appendix Table 6 leaves Panel A2 bootstrap rows blank, while NBER TWP 326 fills them. Both versions duplicate Panel B1 bootstrap rows into Panel B2.

**Status.** **Used.** [`open_familyoffice/evaluation/stats/premium_forecasts.py`](../../open_familyoffice/evaluation/stats/premium_forecasts.py) (`clark_west`, #551) implements the adjusted MSPE test for return forecasts that nest the prevailing mean, and #1310 wires it into forecast reporting. [`papers/news-count-volatility/README.md`](../../papers/news-count-volatility/README.md) (#1987, follow-up #2076) cites the paper for the conservatism of unadjusted Diebold–Mariano tests on nested models.

**Read.** Read on 2026-12-05 through a `web-fetch` subagent from the published 21-page *Journal of Econometrics* PDF hosted on West's webpage. The subagent also read the 7-page March 2006 On-line Appendix and the 41-page NBER TWP 326 PDF. It extracted every page verbatim and inspected rendered page images for equations, tables, and Figure 1. It read the abstract, Sections 1 to 8, Footnotes 1 to 10, and Tables 1 to 4 verbatim. It also read Appendix Tables 1 to 6 and all 38 references verbatim. It checked bibliographic metadata through Crossref. I checked the extracted verbatim text of Sections 1 to 8, Tables 1 to 4, and Appendix Tables 1 to 6 directly. We did not read the 2005 FRB Kansas City RWP 05-05 draft or Clark and McCracken's (2001) unpublished web appendix.

## Summary

**Claim.** When a larger forecast model nests a parsimonious null model, estimating extra zero parameters inflates the larger model's finite-sample mean squared prediction error (MSPE). Subtracting the mean squared difference between the two models' forecasts removes that upward bias. Testing the adjusted difference with standard normal critical values gives an approximately sized one-sided test with much higher power than the unadjusted MSPE test.

**Method.**

- **Nested linear setup.** Model 1 (parsimonious null) predicts $y_t$ from $X_{1t}$ via $y_t = X_{1t}'\beta_1^* + e_{1t}$ with $E[e_{1t}X_{1t}] = 0$ (Eq. 3.1). Model 2 (larger alternative) adds $Z_t$ via $y_t = X_{1t}'\delta^* + Z_t'\gamma^* + e_{2t}$ with $E[e_{2t}X_{2t}] = 0$ (Eq. 3.2). Under the null, $\gamma^* = 0$ and $E[e_{1t}^2] - E[e_{2t}^2] = 0$ (Eqs. 3.3–3.4). Under the one-sided alternative, $\gamma^* \neq 0$ and $E[e_{1t}^2] - E[e_{2t}^2] > 0$ (Eq. 3.5). Errors may show serial correlation (such as $MA(\tau - 1)$ overlap) and conditional heteroskedasticity.
- **Estimation schemes.** The sample splits into an initial estimation window of size $R$ and $P$ out-of-sample evaluation periods ($R + P = T + 1$ for $\tau = 1$). The paper studies rolling (fixed window of $R$ observations) and recursive (expanding window from $1$ to $t$) least-squares estimation. It does not study the fixed estimation scheme. Multistep asymptotic references require direct rather than iterated forecasts.
- **Adjusted MSPE statistic.** For $\tau$-step-ahead forecasts $\hat{y}_{1t,t+\tau}$ and $\hat{y}_{2t,t+\tau}$, define $\hat{\sigma}_i^2 = P^{-1}\sum (y_{t+\tau} - \hat{y}_{it,t+\tau})^2$ and $\text{adj.} = P^{-1}\sum (\hat{y}_{1t,t+\tau} - \hat{y}_{2t,t+\tau})^2$. The raw difference decomposes as $\hat{\sigma}_1^2 - \hat{\sigma}_2^2 = -2P^{-1}\sum \hat{e}_{1t+1}(\hat{y}_{1t+1} - \hat{y}_{2t+1}) - \text{adj.}$ (Eq. 3.8). The paper defines the period-by-period adjusted series (Eq. 2.1):

  $$\hat{f}_{t+\tau} = (y_{t+\tau} - \hat{y}_{1t,t+\tau})^2 - \left[(y_{t+\tau} - \hat{y}_{2t,t+\tau})^2 - (\hat{y}_{1t,t+\tau} - \hat{y}_{2t,t+\tau})^2\right].$$

  Its mean equals $\hat{\sigma}_1^2 - (\hat{\sigma}_2^2 - \text{adj.}) = 2P^{-1}\sum \hat{e}_{1t+1}(\hat{e}_{1t+1} - \hat{e}_{2t+1})$ (Eqs. 3.9, 4.1), matching the Harvey, Leybourne, and Newbold (1998) and Clark and McCracken (2001) `Enc-t` encompassing numerator.
- **Variance estimator and critical values.** The test statistic is $\sqrt{P}\,\bar{f} / [\text{sample variance of } \hat{f}_{t+1} - \bar{f}]^{1/2}$ (Eq. 5.1), equivalent to the $t$-statistic from regressing $\hat{f}_{t+\tau}$ on a constant. Section 2 states that 1-step forecasts can use the ordinary least-squares standard error, while autocorrelated forecast errors require an autocorrelation-consistent standard error. The paper names no specific HAC kernel or lag truncation rule. Tests are strictly one-sided right-tail tests rejecting above $+1.282$ (nominal 10%) or $+1.645$ (nominal 5%). The paper does not simulate a 1% level.
- **Asymptotic justification.** In Clark and West (2006), the null model is a zero-parameter random walk and the adjusted test is asymptotically normal. Estimating $\beta_1^*$ changes that limit. Under $R, P \to \infty$ with $P/R \to \pi \in (0, \infty)$, `MSPE-adjusted` (`Enc-t`) follows a non-standard Brownian-motion limit (Clark and McCracken, 2001, 2005a). Inspecting 400 tabulated quantile sets ($1 \le \dim Z_t \le 20$, $0.1 \le P/R \le 20.0$) checks Eq. (4.2), $0.90\text{ quantile} \le 1.282 \le 0.95\text{ quantile}$. It holds in 400 of 400 recursive cases and 396 of 400 rolling cases. Similarly, $0.95\text{ quantile} \le 1.645 \le 0.99\text{ quantile}$ holds apart from 1 recursive and 14 rolling entries at 1.65 or 1.66 (Eq. 4.3). Those bounds extend to heteroskedastic and multistep forecasts when $\dim Z_t = 1$. For rolling windows with $R$ fixed and $P \to \infty$, Giacomini and White (2004) give a normal confidence-interval view (Eq. 4.4). In that view, long-run variance enters even at $\tau = 1$.
- **Loss function scope.** The entire paper analyzes squared error (MSPE) only. Footnote 2 (p. 293) notes that a referee raised other loss functions, including economic losses, and defers them to future research.
- **Monte Carlo design.** Section 6 runs 5,000 replications across two linear DGPs. DGP 1 models monthly S&P 500 excess returns against a constant plus one persistent predictor ($k_2 = 1$, AR(1) parameter 0.95, $\text{corr}(e_{1t}, v_t) = -0.75$). Power uses $\gamma^* = 0.35$ ($R^2 \approx 0.05$). Sample sizes are $R \in \{120, 240\}$ and $P \in \{120, 240, 360, 720\}$, with GARCH(1,1) and multiplicative heteroskedasticity variants at $R = 120$. DGP 2 models quarterly US GDP growth (AR(1) null) plus four lags of the Chicago Fed National Activity Index ($k_2 = 4$). Its samples are $R \in \{80, 120\}$ and $P \in \{40, 80, 120, 160\}$. Horizons are $\tau = 1$ (Tables 1–3, Appendix Tables 1–4 and 6). Year-ahead horizons are $\tau = 12$ for DGP 1 and $\tau = 4$ for DGP 2 (Appendix Table 5). Competitors are `MSPE-normal` (unadjusted DM/West), `CCS` (Chao, Corradi, and Swanson, 2001 $\chi^2$ test), and `MSPE-adj.: simul. cvs` (Clark and McCracken, 2005a simulated CVs). They also test `MSPE-adj.: bootstrap`, using 999 wild percentile-$t$ bootstrap draws under exact DGP specification.
- **Empirical applications.** Section 7 evaluates 1-step forecasts of monthly S&P 500 excess returns with the dividend-price ratio ($R = 120$, Jan. 1954–Dec. 1963, $P = 492$, Jan. 1964–Dec. 2004). It also tests quarterly US GDP growth with four lags of CFNAI ($R = 67$, 1968:Q2–1984:Q4, $P = 80$, 1985:Q1–2004:Q4).

**Findings, as the source reports them.**

Summary of empirical size across all 48 1-step-ahead simulations (5,000 replications, Tables 1 and 2, Appendix Tables 3 and 4, pp. 303–306):

| Test statistic | Median size (10% CV = 1.282) | Range across 48 cells (10%) | Median size (5% CV = 1.645) |
| --- | ---: | --- | ---: |
| `MSPE-adjusted` | 0.080 | 0.054–0.111 (46/48 in 0.054–0.094) | 0.041 (exact 0.0405) |
| `MSPE-normal` (unadjusted) | 0.008 | 0.000–0.037 | 0.003 |
| `CCS` | 0.107 | 0.085–0.149 | 0.055 |
| `MSPE-adj.: simul. cvs` | 0.115 | 0.098–0.174 | 0.061 |
| `MSPE-adj.: bootstrap` | 0.096 | 0.087–0.115 | 0.048 |

Selected 1-step empirical size cells at nominal 10% (Tables 1 and 2, pp. 303–304) and year-ahead multistep size at nominal 10% (Appendix Table 5):

| Setting | Scheme | $P$ | `MSPE-adjusted` | `MSPE-normal` | `CCS` | `simul. cvs` | `bootstrap` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| DGP 1, $\tau=1$, $R=120$ | Rolling | 120 / 720 | 0.085 / 0.091 | 0.018 / 0.000 | 0.106 / 0.132 | 0.137 / 0.125 | 0.102 / 0.106 |
| DGP 1, $\tau=1$, $R=120$ | Recursive | 120 / 720 | 0.085 / 0.054 | 0.028 / 0.003 | 0.107 / 0.101 | 0.134 / 0.106 | 0.104 / 0.097 |
| DGP 1 GARCH, $\tau=1$, $R=120$ | Recursive | 120 / 720 | 0.076 / 0.057 | 0.028 / 0.004 | 0.107 / 0.094 | 0.129 / 0.105 | 0.096 / 0.093 |
| DGP 1 Mult. het., $\tau=1$, $R=120$ | Rolling / Rec. | 120 | 0.111 / 0.107 | 0.015 / 0.030 | 0.085 / 0.088 | 0.174 / 0.167 | 0.109 / 0.115 |
| DGP 2, $\tau=1$, $R=80$ | Rolling | 40 / 160 | 0.094 / 0.084 | 0.018 / 0.000 | 0.146 / 0.111 | 0.119 / 0.111 | 0.094 / 0.096 |
| DGP 1, $\tau=12$, $R=120$ | Rolling | 120 / 720 | 0.188 / 0.118 | 0.065 / 0.000 | 0.207 / 0.178 | 0.247 / 0.158 | 0.112 / 0.106 |
| DGP 1, $\tau=12$, $R=120$ | Recursive | 120 / 720 | 0.183 / 0.088 | 0.083 / 0.007 | 0.199 / 0.150 | 0.238 / 0.142 | 0.114 / 0.099 |
| DGP 2, $\tau=4$, $R=80$ | Recursive | 40 / 160 | 0.156 / 0.093 | 0.059 / 0.010 | 0.283 / 0.111 | 0.189 / 0.130 | 0.105 / 0.097 |

Power at nominal 10% for 1-step forecasts (size-adjusted from Table 3 p. 306, unadjusted from Eq. 6.5 p. 307 and Appendix Table 6):

| Setting | Power type | `MSPE-adjusted` | `MSPE-normal` | `CCS` | `simul. cvs` | `bootstrap` |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| DGP 1, Rolling, $R=120, P=360$ | Size-adjusted | 0.218 | 0.193 | 0.087 | 0.218 | 0.218 |
| DGP 1, Recursive, $R=240, P=720$ | Size-adjusted | 0.381 | 0.336 | 0.056 | 0.381 | 0.381 |
| DGP 2, Rolling, $R=80, P=40$ | Size-adjusted | 0.964 | 0.845 | 0.608 | 0.964 | 0.964 |
| DGP 1, Recursive, $R=120, P=360$ | Unadjusted (Eq. 6.5) | 0.190 | 0.031 | 0.061 | 0.280 | 0.270 |
| DGP 1, Rolling, $R=120, P=720$ | Unadjusted | 0.241 | 0.001 | 0.206 | 0.305 | 0.270 |
| DGP 2, Recursive, $R=80, P=40$ | Unadjusted | 0.968 | 0.584 | 0.680 | 0.979 | 0.967 |

Empirical applications (Table 4, p. 308). Here `**` marks 5% significance under normal and Clark–McCracken CVs, and `*` marks 10% under Clark–McCracken CVs only:

| Scheme and predictand | $\hat{\sigma}_1^2$ | $\hat{\sigma}_2^2$ | $\text{adj.}$ | $\hat{\sigma}_2^2 - \text{adj.}$ | `MSPE-normal` $t$ | `MSPE-adj.` $t$ | `CCS` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Rolling, S&P 500 excess return ($P=492$) | 18.92 | 19.57 | 0.67 | 18.90 | −2.00 | 0.04 | 1.28 |
| Rolling, US GDP growth ($P=80$) | 3.89 | 3.93 | 1.09 | 2.84 | −0.09* | 2.07** | 4.72 |
| Recursive, S&P 500 excess return ($P=492$) | 18.91 | 19.14 | 0.68 | 18.46 | −0.63 | 1.17* | 0.14 |
| Recursive, US GDP growth ($P=80$) | 3.80 | 3.67 | 1.01 | 2.66 | 0.25* | 2.10** | 4.84 |

- **Finite-sample bias magnitude (p. 302).** In DGP 1 Rolling ($R=120, P=720$, population MSPE = 18.0), both the mean and median of $\hat{\sigma}_1^2 - \hat{\sigma}_2^2$ equal $-0.24$. The mean and median of `MSPE-adjusted` equal $0.01$ and $0.02$, giving an implied mean adjustment of $0.25$.

## Where the claims go beyond the evidence

**No formal proof of the normal quantile bounds.** Under the authors' preferred $R, P \to \infty$ asymptotics, `MSPE-adjusted` is non-normal. Eqs. (4.2) and (4.3) rest on inspecting 400 numerically simulated quantile tables in Clark and McCracken (2001), not on a theorem. Inside those tables, 4 rolling entries exceed 1.282 at the 0.90 quantile (reaching 1.29). At the 0.95 quantile, 1 recursive and 14 rolling entries exceed 1.645 (reaching 1.66).

**In-text size bounds contradict Table 2 and Appendix Table 4.** Sections 1 (p. 293) and 6.2 (p. 302) claim that all 48 1-step simulations at nominal 10% yield actual sizes between 0.05 and 0.10. Table 2 (p. 304) directly contradicts that statement: multiplicative heteroskedasticity at $R = 120, P = 120$ gives 0.111 (rolling) and 0.107 (recursive). Similarly, page 305 reports a 5% minimum size of 0.027, whereas Appendix Table 4 (Recursive GARCH, $P = 720$) reaches 0.026.

**Multistep forecasts oversize badly in small evaluation samples.** For year-ahead overlapping forecasts (Appendix Table 5), `MSPE-adjusted` rejects 18.8% of the time at nominal 10% for DGP 1 ($\tau = 12, R = 120, P = 120$, rolling). For DGP 2 ($\tau = 4, R = 80, P = 40$), it reaches 15.8%. That sits far above the paper's headline `[0.05, 0.10]` claim, yet those numbers appear only in the unpublished appendix.

**Narrow simulation scope and missing competitors.** The simulations test only two linear Gaussian DGPs plus two variance variants of DGP 1. They omit the fixed estimation scheme and never simulate a 1% significance level. They do not compare `MSPE-adjusted` against McCracken's `MSE-F` or Clark and McCracken's `ENC-NEW`. They also never specify which HAC kernel or lag truncation rule produced the multistep standard errors.

**Squared error only and population-versus-realized accuracy.** The paper derives the adjustment only for squared error (MSPE) and defers all other losses to future work (Footnote 2). Moreover, a significant `MSPE-adjusted` statistic tests whether $\gamma^* \neq 0$ in population, not whether Model 2 achieved lower realized out-of-sample MSPE. In Table 4 Panel A(2) (Rolling GDP growth), Model 2 has worse raw MSPE than AR(1) (3.93 versus 3.89). Even so, `MSPE-adjusted` rejects at 5% ($t = 2.07$).

**Optimistic bootstrap and production errors without code.** The model-based wild bootstrap assumes exact knowledge of both DGP equations, which flatters its empirical size. The authors release no replication code or data. Published errors include Table 2 Note 2's panel/block swap, the `Table 7` reference on page 309, and duplicated bootstrap rows in Appendix Table 6 Panel B2.

**Credit.** The authors state candidly on page 298 that they have no formal proof and list the exact Clark and McCracken exceptions. They report that multistep small-$P$ tests favor the bootstrap, and they warn that their bootstrap assumes exact specification. They also caution against conventional standard errors on nonnested encompassing tests (Footnote 5) and note low power in equity-premium prediction.

## Use in this repo

**`open_familyoffice/evaluation/stats/premium_forecasts.py` matches the 1-step formula, with two caveats (#551, #1310).** [`open_familyoffice/evaluation/stats/premium_forecasts.py`](../../open_familyoffice/evaluation/stats/premium_forecasts.py) (`clark_west`, lines 151–183) computes `f = (r - b)**2 - ((r - h)**2 - (b - h)**2)` and scales by `long_run_variance(f, lags)` with default `lags = 0`. It returns the one-sided normal $p$-value `1 - Z.cdf(statistic)`, matching Eqs. (2.1) and (5.1) for 1-step forecasts. [`tests/test_premium_forecasts.py`](../../tests/test_premium_forecasts.py) reproduces Clark and West's conservative recursive size (3 rejections in 200 null draws at 5%) and power gain (44 rejections versus 14). Two details from the paper bear on #1310 and the module docstring:

- **Approximate, not exact, normality and multistep oversizing.** Line 14 of `premium_forecasts.py` says Clark and West adjust the loss difference so that normal critical values hold. For an estimated prevailing mean ($X_{1t} = 1$), the limit remains non-normal. Normal critical values are an approximation. They are modestly conservative at $\tau = 1$ (median 0.041 at 5%) and oversized at small $P$ when $\tau > 1$ (Appendix Table 5). `clark_west` accepts any $n \ge 2$ and positive `lags` without warning about small-$P$ multistep oversizing.
- **Population predictability versus realized MSPE.** When #1310 reports `oos_r2` beside `clark_west`, a forecast can show `oos_r2 < 0` alongside $p < 0.05$, as Rolling GDP growth does in Table 4. That result indicates nonzero population predictive content whose estimation noise still hurt realized out-of-sample MSPE, not a realized loss reduction.

**Direct validation and refinements for `papers/news-count-volatility/` (#1987, #2076).** [`papers/news-count-volatility/README.md`](../../papers/news-count-volatility/README.md) (lines 28, 142, and 154) runs `scoring.compare` on nested HAR models across $T = 722$ forward days and $T = 700$ reverse days with Newey–West lag 6. It cites Clark and West (2007) for conservatism. This review checks and sharpens three points for #2076:

- **Squared error does not cover QLIKE.** Footnote 2 states that Clark and West (2007) analyze MSPE only and defer other losses. Line 142 of the paper states that limit accurately.
- **How conservative unadjusted DM is on the MSE trials.** For recursive 1-step MSE comparisons at comparable evaluation-to-initial ratios, Table 1 and Appendix Table 3 put `MSPE-normal` size at 0.003–0.009 (10%) and 0.001–0.004 (5%). That quantifies why the paper's unadjusted forward MSE $p$-values (0.020 for volatility MSE, 0.037 for volume MSE) are conservative under the null.
- **Structural differences in `scripts/gdelt_volume_study.py`.** Clark and West run single-series step-by-step regressions. In contrast, [`scripts/gdelt_volume_study.py`](../../scripts/gdelt_volume_study.py) pools 119 stocks into daily cross-sectional mean losses, refits every 21 trading days, and maps log variance through $\exp(\hat{y} + s^2/2)$ in `volatility_mse`. Even so, the squared forecast difference $(\hat{y}_1 - \hat{y}_2)^2 \ge 0$ enters every company-day's MSE difference negatively, keeping the downward bias direction intact. When #2076 revises the paper, it can link this review on line 28. It can also report `MSPE-adjusted` beside unadjusted DM for the MSE trials (`volume-mse`, `volatility-mse`, `reverse-mse`), while keeping unadjusted DM for QLIKE.

**Nonnested comparisons stay on `scoring.compare` (#2074, #2086).** Footnote 5 (citing West, 2001) warns that applying the encompassing statistic with conventional standard errors to nonnested models can mislead badly. [`open_familyoffice/betting/betting_checks.py`](../../open_familyoffice/betting/betting_checks.py) compares nonnested model and market probabilities under Brier and log scores, so it rightly uses [`scoring.compare`](../../open_familyoffice/evaluation/stats/scoring.py) ([Diebold and Mariano review](diebold-mariano-predictive-accuracy.md)) rather than `clark_west`.

**No protocol or strategy change.** Clark and West (2007) supplies an evaluation test for nested MSE forecasts and changes no decision rule in [`open_familyoffice/evaluation/verdict.py`](../../open_familyoffice/evaluation/verdict.py). Cross-reference notes go on #2076 and #1310.
