# Government Spending, Political Cycles, and the Cross Section of Stock Returns

**Citation.** Frederico Belo (University of Minnesota), Vito D. Gala (London Business School), and Jun Li (University of Texas at Dallas). "Government Spending, Political Cycles, and the Cross Section of Stock Returns." *Journal of Financial Economics*, Vol. 107, No. 2, pp. 305–324, February 2013. DOI: [10.1016/j.jfineco.2012.08.016](https://doi.org/10.1016/j.jfineco.2012.08.016).

**Status.** **used** — motivates cross-sectional defense-contractor comparisons (`lmt-gd-defense-prime-duel`, `lmt-defense-stack-rotation`) and the economic driver analysis in `docs/tickers/LMT.md`.

**Read.** Read bibliographic metadata, government-exposure method, and headline empirical findings via web search summaries on 2026-12-26. We did not inspect the full PDF or tables verbatim.

## Summary

- **Claim:** Firms with high revenue exposure to U.S. federal spending earn predictable excess returns that vary across presidential political cycles.
- **Method:** The authors map each U.S. industry's direct and indirect sales to the federal government using Bureau of Economic Analysis Input-Output Benchmark Accounts. They sort stocks into portfolios by government-spending exposure and compare cash flows and returns across Democratic and Republican presidencies.
- **Findings, as the source reports them:**

| Metric | Setting | Reported value |
| --- | --- | ---: |
| Long-short political-cycle spread | High vs. low government-exposure industries | Up to +6.9%/yr |
| Democratic presidencies | High government-exposure firms | Higher cash flows and stock returns |
| Republican presidencies | High government-exposure firms | Lower cash flows and stock returns |
| Factor controls | Market, size, value, business cycles | Do not absorb the return spread |

## Where the claims go beyond the evidence

- **Small number of presidential cycles.** Post-war U.S. history holds fewer than twenty presidential terms, so political-cycle sorts face severe small-sample risk.
- **Industry-level exposure proxy.** Input-Output tables measure sector averages rather than firm-specific backlog, contract mix, or foreign military sales.
- **Post-2013 fiscal regime shifts.** Bipartisan defense supplemental bills and allied rearmament after 2022 weaken historical partisan spending patterns.
- **Unverified granular sub-period numbers.** Because we did not read the full PDF tables, we omit sub-sample t-statistics and exact portfolio breakpoints.

## Use in this repo

- **Frames Lockheed Martin's sovereign-customer concentration.** Lockheed Martin derives 72% of revenue from the U.S. government, placing `LMT` at the top of Belo, Gala, and Li's exposure scale.
- **Guides prime-contractor relative strategies.** Rather than trading a low-frequency presidential cycle with few independent observations, our `lmt-*` strategies test relative momentum across defense primes (`LMT`, `GD`, `RTX`, `BA`, `PLTR`) and macro regimes.
- **Links fiscal exposure to `docs/tickers/LMT.md`.** Section 5 of `docs/tickers/LMT.md` cites this work alongside [Measuring Economic Policy Uncertainty](measuring-economic-policy-uncertainty.md).
