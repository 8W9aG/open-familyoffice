# The Code of Hedge Funds — How a Quantitative Fund Works, Models, Methods and Systems

## Citation

Mamoune Khadira, independent quantitative research. April 2026 book edition. The front matter identifies earlier research under a different SSRN number, 6635378. [SSRN preprint](https://doi.org/10.2139/ssrn.7779101). [The Code of Hedge Funds — How a Quantitative Fund Works, Models, Methods and Systems](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7779101).

## Status

**planned**. #767 will measure portfolio diversification. The book provides an equal-correlation comparison.

## Read

On 2026-12-31, AI read the supplied PDF’s front matter, research and portfolio chapters, drawdown calculations and Appendix D. It did not independently reproduce every simulation or historical episode.

## Summary

Khadira connects strategy selection, implementation and risk limits using worked examples. Trial selection changes the Sharpe hurdle. Bayesian shrinkage combines an observed estimate and a prior by precision. A collection of equal-risk strategies can retain substantial shared risk even when the number of strategies grows.

| Setting | Finding |
| --- | --- |
| Example 19.4, 1,000 trials and five years | Sharpe of 1.5 against 1.45 gives deflated probability 0.54. At 2.5 it becomes 0.99 |
| Example 19.6, three years | Prior mean 0.3 and standard deviation 0.5 shrink 1.5 to 0.81 |
| Proposition 18.1 | Approximate fitted Sharpe equals the square root of true Sharpe squared plus k/T for few fitted parameters |
| Proposition 22.3 | Fraction of Kelly equals t² divided by one plus t² under mean uncertainty |
| Proposition 23.4 | Mean current drawdown σ/(2 SR) and expected recovery time x/μ for positive drift |

## Where the claims go beyond the evidence

**These are model calculations.** A random-time drawdown differs from the worst drawdown in a sample. The ceiling S/√ρ assumes common Sharpe and constant positive pairwise correlation. Regime shifts can invalidate both. The book supplies no executable code or new net trading record.

## Use in this repo

**Separate the questions.** `docs/soundness.md` covers staking uncertainty and the deflated Sharpe ratio. `open_familyoffice/evaluation/verdict.py` uses the latter for selection. The posterior mean in equation 19.8 forecasts performance under a chosen prior. The parameter approximation cannot replace trial counts.

**Check concentration.** Compare #767 with the ceiling and `docs/literature/deflated-sharpe-ratio.md`. Report the marginal benefit of another member as correlation changes.

**Stress the implementation.** Run one-period and two-period delays and double costs alongside the original results. Appendix D adds 28 questions including independent authority to reduce risk. These diagnostics go beyond execution timing checks. Any new mandatory verdict threshold requires a maintainer decision.
