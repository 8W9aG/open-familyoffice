# Interval Estimation for the Sortino Ratio and the Omega Ratio

**Citation.** Lucio De Capitani (Department of Quantitative Methods for Business and Economic Sciences, University of Milano-Bicocca). "Interval Estimation for the Sortino Ratio and the Omega Ratio." Working paper, Rapporto n. 222, December 2011, 25 pages ([BOA repository](https://boa.unimib.it/retrieve/e39773b1-82d2-35a3-e053-3a05fe0aac26/Interval_Estimation_for_the_Sortino_Ratio_and_the_Omega_Ratio.pdf)). The issue gives the journal version as *Communications in Statistics – Simulation and Computation* 43(6), 2014. I didn't read that version and don't know how it differs. No code or data. No funding statement.

**Status.** **Used.** `open_familyoffice/evaluation/stats/metrics.py` (#8) computes the Sortino ratio at a stated target, with divisor n and this paper's delta-method error, tested against its value (V = 4.680). RQ2 (#29) asks for better Sortino inference. The Omega interval isn't in the code yet.

**Read.** Read on 2026-11-27 from the December 2011 working paper, extracted with `pdftotext`. I read all of it in the source's own words, with Tables 1 to 6. Some formulas came through garbled, and I read them from their structure: the variances in Corollaries 2 and 4 and Propositions 3 and 4. I derived a test value for the i.i.d. Sortino variance, and checked it by simulation.

## Summary

**Claim.** The Sortino and Omega ratio estimators are asymptotically Normal, with closed-form variances, for i.i.d. returns and for stationary α-mixing returns. In simulation, the intervals need very large samples, especially for dependent returns.

**Method.**

- **Definitions.** For a known target k and excess returns Y = X − k, the Sortino ratio is υ = μ / σ⁻. Here σ⁻ = (E[Y² 1{Y ≤ 0}])^½ is the downside deviation. The Omega ratio is ω = Ω − 1 = μ / δ⁻, with δ⁻ = E[−Y 1{Y ≤ 0}].
- **The estimators.** Υ̂ = Ȳ / σ̂⁻ with σ̂⁻ = ((1/n) Σ Yᵢ² 1{Yᵢ ≤ 0})^½. The sum runs over all n returns, and the ones above the target contribute zero. The divisor is n, not the number of returns below the target.
- **The i.i.d. variance** (Corollary 2), with μ₂⁻, μ₃⁻ and μ₄⁻ the lower partial moments of Y about 0:

  V_υ = σ²/μ₂⁻ − (μ₃⁻ − μ μ₂⁻)/(μ₂⁻)^{3/2} · υ + (μ₄⁻ − (μ₂⁻)²)/(4 (μ₂⁻)²) · υ²

  This needs four finite moments. The Omega variance (Corollary 4) needs only two.
- **The dependent case** (Propositions 3 and 4). Each variance adds sums of autocovariances. The paper estimates them with Newey–West, with three bandwidth rules: a naive 5 n^¼, Newey–West (1994), and Andrews–Monahan pre-whitening.
- **The simulations.** In the i.i.d. case, 12 distributions, n from 50 to 800 and 50,000 replications. The daily Sharpe ratio is 0.05, 0.25 or 0.5, and σ is 0.01, 0.05 or 0.1. In the dependent case, a GARCH(1,1) σₜ² = 0.001 + 0.1 (Xₜ₋₁ − μ)² + 0.8 σₜ₋₁², with Normal, Laplace or t₅ innovations, and n from 50 to 3,200. The target k is 0.000068 a day, about 2.5% a year. An interval's coverage counts as good when it is as close to nominal as the Normal-mean interval at n = 30 (Table 2).

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| i.i.d., all distributions except t₃ | n enough for Sharpe and Sortino intervals | 800 |
| i.i.d., all distributions, t₃ included | n enough for the Omega interval | 400 |
| i.i.d., Sortino, Student's t₅, high ratio, 90% to 99% | n needed (Table 3) | 800 |
| GARCH, Sortino, Gaussian innovations, high ratio, PR-bw, n = 3,200 | coverage of a 95% interval (Table 5) | 92.73% |
| GARCH, Sortino, t innovations, high ratio, PR-bw, n = 3,200 | coverage of a 95% interval (Table 5) | 89.09% |
| GARCH, Sortino, t innovations, small ratio, PR-bw, n = 400 | coverage of a 95% interval (Table 5) | 94.45% |
| GARCH, any ratio, small value, PR-bw | n enough for all three ratios | 400 to 800 |
| GARCH, high value | n enough | none up to 3,200 |

## Where the claims go beyond the evidence

**The "high" and "medium" ratios are unrealistic.** The daily Sharpe ratios 0.25 and 0.5 are about 4.0 and 7.9 a year. The paper says they come from S&P 100 stocks in 2005–2007, but shows no data. The bad coverage that drives the conclusion is in these columns. At the small ratio, 0.05 a day or about 0.8 a year, 400 to 800 days suffice.

**"About 15 years" overstates the sample.** 3,200 daily returns are about 12.7 years of trading days.

**One dependence model.** All the dependent-case evidence is one GARCH(1,1) with fixed parameters. The GARCH returns are serially uncorrelated, so the tests never see return autocorrelation, as from smoothed prices.

**No bootstrap and no tests.** The paper compares asymptotic intervals only. It doesn't compare them with a bootstrap, and it gives no test for a difference between two Sortino ratios, or for many trials.

**Errors in the working paper.** The GARCH section lists the Sharpe ratios as "0.05, 0.025 and 0.5", where the middle one must be 0.25. Corollary 2 cites "Theorem 1" for the assumptions of Theorem 2. Section 5.2 has an unfinished reference, "Section...". Table 1 calls γ₂ "Pearson's kurtosis" but defines it as excess kurtosis.

**Credit.** The author states the negative result plainly, and advises caution with these ratios for investment choices. He also notes that the Omega interval needs fewer moments, and that the t₃ intervals for Sharpe and Sortino are invalid.

## Use in this repo

**It fixes the Sortino definition for #8.** The target k is a fixed constant, stated with the metric. The downside deviation divides by all n returns, and the returns above the target count as zero. #8 must use this divisor, and say so in the docstring.

**A ready test for the variance.** For Y ~ N(0.025, 0.1²), Corollary 2 gives υ = 0.4354 and V_υ = 4.680. Over 20,000 simulated samples of 2,000 returns, n · Var(Υ̂) was 4.749, within sampling error. #8 can test its formula against these numbers. I note this on #8.

**It is the start of RQ2 (#29).** The paper gives the variance of a single Sortino ratio. RQ2 needs more: coverage at realistic ratios, autocorrelated returns, a test for a difference, and a deflated Sortino for many trials. The 2026 Sharpe paper (`how-to-use-the-sharpe-ratio.md`) gives a route for the last of these.

**Realistic strategies sit in the "small" column.** A strategy with an annual Sharpe of 0.5 to 2 has a daily ratio of 0.03 to 0.13. There the paper's intervals cover well after 400 to 800 days. Hourly data gives that many returns in weeks, if the hourly returns are close to stationary.

**The Omega ratio is a steadier companion.** Its interval needs only two moments, and its coverage depended least on tails and skew in the author's tests. The harness (#87) could report Omega beside Sortino. That is a choice for #8, not a change to the decision rule.
