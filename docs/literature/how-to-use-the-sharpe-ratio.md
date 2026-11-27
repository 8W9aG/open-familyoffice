# How to Use the Sharpe Ratio

**Citation.** Marcos López de Prado (Abu Dhabi Investment Authority, ADIA Lab, Cornell and Berkeley Lab). Alexander Lipton (ADIA and ADIA Lab). Vincent Zoonekynd (ADIA and ADIA Lab). "How to Use the Sharpe Ratio." ADIA Lab Research Paper Series, No. 19, version of 7 March 2026. Preprint: [SSRN 5520741](https://ssrn.com/abstract=5520741). A web search result for the SSRN listing gives a first posting in October 2025. It names *Journal of Portfolio Management* 52(6), 2026, as the venue. The paper itself names no venue, so both are unconfirmed. Code: [github.com/zoonek/2025-sharpe-ratio](https://github.com/zoonek/2025-sharpe-ratio), notebooks for Exhibits 1 to 7 and 11 to 13. The HFR index data aren't released. The authors work for ADIA, and state that the views are their own.

**Status.** **Planned.** #8 implements PSR, MinTRL and DSR. This paper gives the newest form of each, and it changes the formulas of the 2012 and 2014 papers. #89 estimates the effective number of trials, and Appendix 3 gives three methods for it. No code in the repo uses any of them yet.

**Read.** Read on 2026-11-27 from the PDF of the 7 March 2026 version, 51 pages, which the maintainer supplied. SSRN refused the fetch. I read the whole text, the tables and the appendices in the source's own words, as page images with their text. I saw Exhibits 2, 6 and 11 to 13 as plots only, and did not read numbers from them. I didn't run the repository's notebooks. I recomputed the running example from Eq. (3) to (33).

## Summary

**Claim.** Sharpe ratio inference usually ignores significance, non-Normal and serially correlated returns, power, the meaning of p-values, and multiple testing. The paper gives a closed-form sampling variance for non-Normal AR(1) returns. On that variance, it builds PSR, MinTRL, power, two Bayesian false discovery rates, a revised DSR and a sequential FDR (SFDR).

**Method.**

- **The variance** (Eq. 2 and 3), for returns whose deviations follow an AR(1) process with IID innovations, by GMM and the delta method:

  V[SR̂] = (1/T) · ((1 + ρ)/(1 − ρ) − (1 + ρ + ρ²)/(1 − ρ²) · γ₃ SR + (1 + ρ²)/(1 − ρ²) · (γ₄ − 1)/4 · SR²)

  Here ρ is the first-order autocorrelation, γ₃ the skewness and γ₄ the raw (Pearson) kurtosis. With ρ = 0 it reduces to the 2012 variance.
- **PSR** (Eq. 4, 5 and 9) is Z[(SR̂ − SR₀)/σ[SR₀]], with the error taken at the null value SR₀, not at the observed SR̂.
- **MinTRL** (Eq. 11) is the same variance at SR₀, times (z₁₋α / (SR̂ − SR₀))².
- **Power** (Eq. 12 to 17) needs an alternative SR₁, which the investor chooses.
- **pFDR and oFDR** (Eq. 21 and 24) apply Bayes' rule with a prior P[H₁]. pFDR conditions on rejecting the null, and oFDR on the observed SR̂.
- **The revised DSR** (Eq. 28 to 31). It sets the null to the expected maximum SR₀,K of K trials. Its error is the trials' cross-sectional deviation times the deviation of the maximum of K standard Normals (Exhibit 4). The paper says this corrects the classical extreme-value variance.
- **SFDR** (Eq. 33) solves for the threshold SR_c that holds the chance of a false approval at q. It needs P[H₁] and SR₁, not K.
- **The effective number of trials** (Appendix 3): clustering by silhouette, eigenvalues above the Marchenko–Pastur bound, and the effective rank.
- **The experiments.** Five HFR monthly indices, January 1990 to November 2025, T = 431 (Exhibit 1). Monte Carlo runs use Gaussian mixtures at four levels of non-Normality, and AR(1) with ρ from 0 to 0.5. They use T = 60 monthly or 1,300 daily, and 10,000 replications.

**Findings, as the source reports them.** The running example is a fund with 24 monthly returns: μ̂ = 0.036%, σ̂ = 0.079%, γ̂₃ = −2.448, γ̂₄ = 10.164, ρ̂ = 0.2.

| Setting | Number | Value |
| --- | --- | --- |
| Running example | SR̂, and its deviation | 0.456 and 0.379 |
| The same, assuming IID Normal | its deviation | 0.214 |
| The same | PSR at SR₀ = 0, and at 0.1 | 0.966 and 0.900 |
| The same, α = 0.05 | MinTRL at SR₀ = 0, and at 0.1 | 19.543 and 39.369 months |
| The same, SR₁ = 0.5 | β, and β assuming IID Normal | 0.411 and 0.224 |
| The same, P[H₁] = 0.1 | pFDR, and assuming IID Normal | 0.433 and 0.367 |
| The same | p-value, oFDR, and oFDR assuming IID Normal | 0.034, 0.361 and 0.165 |
| The same, K = 10, V[{SR̂ₖ}] = 0.1 | SR₀,K, σ[SR₀,K] and DSR | 0.498, 0.186 and 0.410 |
| The same, q = 0.25, P[H₁] = 0.1, SR₁ = 0.5 | SFDR threshold SR_c | 0.53 |
| Exhibit 5(a): FWER target 0.05, K = 10, T = 60 monthly | excess false-positive rate | 0.007 (Gaussian) to 0.094 (severe, ρ = 0.2) |
| Exhibit 5(b): the same, T = 1,300 daily | excess false-positive rate | 0.002 to 0.036 |
| Exhibit 7(a): SFDR target q = 0.25, T = 60 monthly | excess false discovery rate | 0.016 to 0.259 |
| Exhibit 7(b): the same, T = 1,300 daily | excess false discovery rate | 0.026 to 0.087 |
| Appendix 5, K > 7 | error of the approximate deviation of the maximum | below 5% |

I recomputed every number of the running example, and each agrees to the places given. Its deviations, PSR, MinTRL, β, pFDR, oFDR, DSR and the SFDR threshold (0.527) all match.

## Where the claims go beyond the evidence

**The controls miss their targets more than the text says.** The text says DSR and SFDR "work as designed even for small sample sizes". But in Exhibit 7(a), the false discovery rate is above its 0.25 target in every row. The worst row is 0.259 over, a real rate of about 0.51. In Exhibit 5(a), the moderate and severe rows give a FWER of 0.12 to 0.14 against 0.05. The authors concede that performance degrades under severe non-Normality, but the excess starts at "mild".

**Exhibit 3 contradicts its own summary.** The text says PSR's power "does not decrease with … serial correlation". In the table, ρ = 0.2 lowers recall in every pair: for Gaussian returns at SR₁ = 0.3, from 0.751 to 0.596.

**The daily SFDR test is easy by construction.** Exhibit 7(b) keeps the monthly values of SR₁ (0.15 to 0.6) for daily returns. At a daily frequency these are very large edges, so recall is about 1. The threshold is then 0.050 in every row, which follows from q and P[H₁] alone.

**The variance assumes linear dependence.** The proof takes AR(1) deviations with IID innovations. It doesn't cover volatility clustering, such as GARCH, though the text calls positive autocorrelation "a common driver of volatility clustering". The appendix says "stationary, ergodic and weakly dependent", but the closed form needs the AR(1) step.

**The revised DSR no longer uses the selected strategy's own moments.** σ[SR₀,K] comes only from the cross-sectional variance and K. The selected strategy's T, skew and kurtosis only enter through V[{SR̂ₖ}]. The 2014 formula, with the same inputs, gives 0.45 here, not 0.410. The paper doesn't compare the two.

**The prior is elicited from the same data.** The procedure for P[H₁] sorts the evaluated strategies and picks the subset whose mean SR is closest to SR₁. pFDR, oFDR and SFDR then use that prior on the same strategies.

**Smaller points.** The Innovations section claims to solve an open problem "for more than two decades". The paper doesn't compare against Ledoit and Wolf's HAC bootstrap, which it cites. The text says every hedge fund trait inflates the variance, but Macro in Exhibit 1 has positive skew (0.694). Exhibit 8's header reads "Share Ratio Use".

**Credit.** The authors release code, re-estimate the moments in each simulated sample, and report the cases where their controls degrade. They also advise a Monte Carlo threshold when returns are severely non-Normal.

## Use in this repo

**The formulas changed since 2012 and 2014.** #8 must choose a version, and record which one.

- PSR now takes its error at SR₀, not at SR̂, and adds the ρ terms.
- PSR now divides by T, where the 2012 and 2014 papers use T − 1.
- MinTRL drops the "1 +" of the 2012 form.
- The revised DSR changes the threshold's error, which moves the example from 0.45 to 0.410.

The running example is a ready test for each formula, and I note it on #8. The earlier pages (`sharpe-ratio-efficient-frontier.md`, `deflated-sharpe-ratio.md`) keep the older forms with their own tests.

**The lifecycle fits the repo's statuses.** Exhibit 9 maps tools to stages: discovery, deflation, validation on an embargo, allocation, live testing and deployment. The repo has `prelive`, `live` and `retired` (`open_familyoffice/units.py`), and paper trading is its live test. The paper's checks carry over. A live PSR against the backtest SR flags a break, and PSR against 0 supports retirement. #87 could report them by status.

**Effective trials have three tested methods.** Appendix 3 compares clustering, Marchenko–Pastur and effective rank on simulated data with 10 true clusters. The first two land close to 10, and effective rank overstates. This is direct evidence for #89, and I note it there.

**Sortino has no such framework yet.** The paper says that the Sortino ratio's inference "typically relies on simulation". That is the gap RQ2 (#29) aims at, and this paper's GMM route is one way in.

**Monthly samples are too short for these controls.** At T = 60 monthly, the controls miss their targets badly, and at T = 1,300 daily they come close. The hourly tick will give long series quickly, which helps, if the AR(1) model holds at that frequency.

**Questions for the maintainer.**

1. Which versions do #8 and the verdict (#12) use: the 2012 and 2014 formulas, or this paper's? The revised DSR gives a different answer on the same inputs.
2. Which multiple-testing control does the verdict apply? The paper says DSR fits deploying the single best of a search, and SFDR fits approving strategies one at a time. The harness does both.
3. SFDR and the Bayesian rates need P[H₁] and SR₁. Who sets them, and from which data?
