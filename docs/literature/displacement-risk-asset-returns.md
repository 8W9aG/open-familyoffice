# Displacement Risk and Asset Returns

**Citation.** Nicolae Gârleanu (UC Berkeley Haas and NBER), Leonid Kogan (MIT Sloan and NBER), and Stavros Panageas (University of Chicago Booth and NBER). "Displacement Risk and Asset Returns." *Journal of Financial Economics*, Vol. 105, No. 3, September 2012, pp. 491–510. DOI: `https://doi.org/10.1016/j.jfineco.2012.04.002`. Theoretical general-equilibrium model calibrated to U.S. asset returns and household cohort consumption.

**Status.** **used** — Explains why high-growth innovation equities act as a hedge against technological displacement and therefore carry lower expected returns than value incumbents. It motivates `docs/tickers/ROBT.md` and defensive/value pairing strategies with `ROBT`.

**Read.** Read on 2026-12-28 through the published journal abstract, MIT working-paper summary, and indexed calibration summaries. Calibration parameters and equity-premium shares come from indexed summaries. Formal proofs and appendix sensitivity tables were not read verbatim.

## Summary

- **Claim.** Technological innovation creates systematic displacement risk because existing investors cannot share risk with future generations of innovators. Growth firms hedge that displacement risk and earn lower expected returns, while incumbents suffer creative destruction and command a value premium.
- **Method.** The authors build a continuous-time overlapping-generations general-equilibrium model with innovation-driven creative destruction. They calibrate the model to U.S. aggregate returns and cross-cohort consumption differences to match the equity premium, risk-free rate, and value spread.
- **Findings, as the source reports them.**

| Finding | Setting | Reported result |
| --- | --- | --- |
| Aggregate equity premium | Baseline calibration, relative risk aversion `10`, no leverage | Captures roughly two-thirds of historical U.S. equity premium |
| Risk-free rate | Overlapping-generations calibration | Matches low, stable empirical risk-free rate |
| Cross-sectional returns | Growth (innovators) vs. value (incumbents) | Growth hedges displacement risk and earns lower expected returns |
| Factor comovement | Value vs. growth portfolios | Replicates empirical value-growth comovement structure |

## Where the claims go beyond the evidence

- **Pure theory and calibration.** The paper is a calibrated equilibrium model rather than an out-of-sample trading test on live thematic ETFs.
- **Who captures the innovation rents.** The model assumes public growth stocks capture displacement rents, whereas many AI breakthroughs accrue to private firms or a handful of mega-cap platforms.
- **Regime shifts.** During rapid adoption waves, growth stocks can outperform value for multi-year stretches before lower equilibrium expected returns assert themselves.

## Use in this repo

- **Sets realistic return priors for `ROBT`.** Thematic AI and robotics equities sit squarely in the innovation-growth bucket that Gârleanu et al. predict should earn lower long-run expected returns despite high volatility.
- **Motivates trend gating and barbells.** Combining `ROBT` with defensive hedges (`GLD`, `TLT`, `SHY`) or value/broad equity benchmarks (`SPY`, `QQQ`) tests whether systematic gating captures innovation waves without paying the full equilibrium drag during valuation resets.
