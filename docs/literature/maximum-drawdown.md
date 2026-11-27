# Maximum Drawdown

**Citation.** Malik Magdon-Ismail (Department of Computer Science, Rensselaer Polytechnic Institute) and Amir F. Atiya (Department of Computer Engineering, Cairo University). "Maximum Drawdown." *Risk* 17(10), October 2004. [SSRN 874069](https://ssrn.com/abstract=874069). The authors' copy is titled "An Analysis of the Maximum Drawdown Risk Measure". The derivations are in Magdon-Ismail, Atiya, Pratap & Abu-Mostafa, "On the maximum drawdown of a Brownian motion", *Journal of Applied Probability* 41(1), 2004. The authors publish a table of their Q-functions on Magdon-Ismail's site. The fund data come from the International Advisory Services Group. No funding is stated.

**Status.** **Planned.** #8 lists maximum drawdown among the metrics that each need an error. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from the authors' PDF on Magdon-Ismail's RPI page ([cs.rpi.edu](https://www.cs.rpi.edu/~magdon/ps/journal/drawdown_RISK04.pdf)), 10 pages, dated August 2004. It has no journal layout, so it may differ from the printed *Risk* article. I extracted it with `pdftotext` and read all of it. I read the formulas from the text layer, and saw Figures 1 to 3 only as axis labels. I checked Table 2's Calmar column, and simulated the expected drawdown for four of its rows and the three portfolios of Table 1.

## Summary

**Claim.** Take a Brownian motion with drift. Its expected maximum drawdown depends in a known way on the mean, the volatility and the length of the track record. That makes Calmar ratios from different lengths comparable after a normalisation.

**Method.**

- **The model.** The portfolio's value follows dx = µ dt + σ dW, with time in years. With reinvested profits, apply it to log value, with µ = µ̂ − σ̂²/2.
- **The expected maximum drawdown (MDD).** E(MDD) = (2σ²/µ) Qp(µ²T/2σ²) for µ > 0, 1.2533 σ√T for µ = 0, and −(2σ²/µ) Qn(µ²T/2σ²) for µ < 0. Qp and Qn are "universal" functions, tabulated once.
- **Three regimes.** As T grows, E(MDD) grows like log T for a profitable portfolio, √T for one that breaks even, and T for a losing one. For µ > 0 the limit is (σ²/µ)(0.63519 + 0.5 log T + log(µ/σ)).
- **The normalised Calmar ratio.** The Calmar ratio µT / MDD depends on T. The paper scales it to a reference period τ, with a factor γτ(T, Shrp), where Shrp = µ/σ. It also defines a relative strength β between two portfolios that doesn't depend on τ.
- **Portfolios.** The model's inputs are means and covariances, so mean-variance tools carry over to the Calmar ratio.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| µ = 0 | E(MDD) | 1.2533 σ√T |
| µ > 0, T → ∞ | E(MDD) | (σ²/µ)(0.63519 + 0.5 log T + log(µ/σ)) |
| Π₁: µ = 25%, σ = 10%, Calmar 5 over 1 year | expected Calmar | "roughly 3.8" |
| Π₂: µ = 30%, σ = 10%, Calmar 6 over 1.5 years | expected Calmar, normalised Calmar | 6.76, 4.41 |
| Π₃: µ = 25%, σ = 12.5%, Calmar 6 over 2 years | expected Calmar, normalised Calmar | 4.55, 3.62 |
| S&P 500, 24.25 years | observed MDD, expected MDD | 46.28%, 44.56% |
| Olsen Investment Corporation, 1.16 years | observed MDD, expected MDD | 0.42%, 2.493% |
| Tradewinds Global Fund, 4.58 years | observed MDD, expected MDD | 8.11%, 15.84% |
| Two systems, µ = σ = 20%, correlation 0.8 | best Calmar | 1.154 |
| The same, plus 10% in a losing system (µ = −10%, correlation −0.8) | Calmar | 1.308 |

My simulation agrees within a few percent. It uses daily or finer steps, which bias the drawdown down by about 1.5%. For the S&P 500, DCM, OIC and TGF rows I get expected MDDs of 44.1%, 4.59%, 2.37% and 15.6%. The paper gives 44.56%, 4.770%, 2.493% and 15.84%. For Π₂ and Π₃ I get normalising factors of 0.73 and 0.61, against 0.74 and 0.60. The asymptotic formula is less exact: for the S&P 500 it gives 42.9%. Table 2's Calmar column is µT / MDD, for example 10.04 × 24.25 / 46.28 = 5.26.

## Where the claims go beyond the evidence

**The text misreads its own table.** It says "the expected MDD is generally slightly lower than predicted". In Table 2, the observed MDD is lower than expected for six of the seven series, and higher only for the S&P 500. For two funds the gap is not slight: OIC's 0.42% against 2.49%, and TGF's 8.11% against 15.84%. Monthly sampling, the paper's explanation, can't account for a factor of six.

**Brownian motion is a strong assumption.** Fat tails, autocorrelation and changes in volatility all change the drawdown. Smoothed returns, as in illiquid funds, give observed drawdowns that are too small. That may explain the two funds above. The paper calls a deviation from the model "a non-Brownian phenomenon", but it doesn't test for one.

**No error for the MDD itself.** The paper gives the expected MDD from µ and σ, but not its variance or distribution, which the journal paper holds. A single observed MDD is one draw from a wide distribution, so a normalised Calmar from one track record has a large error.

**The portfolio examples are constructed.** The losing system that raises the Calmar ratio has a correlation of −0.8 with two profitable systems. The authors say such correlations are "difficult to attain". The example shows a property of the model, not of real systems.

**Credit.** The authors state that their model is a benchmark, and that a richer process needs more. They point to the zero-drift case already solved by Douady, Shiryaev & Yor. They publish the Q-function tables.

## Use in this repo

**Report drawdown with its length.** An MDD from 3 months and one from 10 years don't compare. #8 should report each MDD with its period, and the normalised Calmar ratio to one year, as the paper proposes.

**Compare the observed MDD with the expected one.** From a strategy's µ and σ, the formula gives the drawdown a Brownian strategy of that quality would have. A much smaller observed drawdown, as for OIC, is a warning, not a strength: it can mean smoothed or stale returns. The Lo review (`docs/literature/statistics-of-sharpe-ratios.md`) points to the same cause for inflated Sharpe ratios.

**Use the exact function, not the limit.** For the S&P 500 over 24 years, the asymptotic formula is 4% off. #8 should use the tabulated Qp, or simulate.

**Give the drawdown an error.** #8 asks for an error on every metric. For drawdown, the paper doesn't give one. A block bootstrap of the return series (`docs/literature/sharpe-ratio-difference-test.md`) or the journal paper's distribution can supply it.

**The tests are ready.** E(MDD) = 1.2533 σ√T at zero drift, and the S&P 500 row (µ = 10.04%, σ = 15.48%, T = 24.25, E(MDD) = 44.56%) are test values for #8.

**A question for the maintainer.** Should the verdict (#12) flag a strategy whose observed drawdown is much smaller than its expected drawdown, as a sign of smoothed returns?
