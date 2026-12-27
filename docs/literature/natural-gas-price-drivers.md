# What Drives Natural Gas Prices?

**Citation.** Stephen P. A. Brown (Federal Reserve Bank of Dallas) and Mine K. Yücel (Federal Reserve Bank of Dallas). "What Drives Natural Gas Prices?". *The Energy Journal* 29(2), April 2008, pp. 45–60. DOI: [10.5547/ISSN0195-6574-EJ-Vol29-No2-3](https://doi.org/10.5547/ISSN0195-6574-EJ-Vol29-No2-3).

**Status.** **used** — supports the crude-versus-gas linkage analysis in `docs/tickers/KMI.md` and motivates commodity-spread and energy-peer strategies on `KMI`.

**Read.** Read on 2026-12-27 from the published abstract, RePEc entry, and academic summaries. The publisher gates the full journal PDF, so exact error-correction coefficients and lag tables remain unread. Every result below comes from the published abstract and secondary summaries and carries that caveat.

## Summary

- **Claim.** Crude oil prices anchor U.S. natural gas prices in the long run through fuel-switching parity, while weather, seasonality, storage, and supply disruptions govern short-run deviations.
- **Method.** The authors estimate an error-correction model linking weekly WTI crude oil and Henry Hub natural gas prices. The model controls for heating and cooling degree days, seasonality, storage differentials, and Gulf Coast shut-ins.
- **Findings, as the source reports them.**

| Finding | Setting | Reported Result | Source status |
| --- | --- | --- | --- |
| Long-run cointegration | Weekly WTI and Henry Hub series | Crude oil and natural gas share a statistically significant long-run equilibrium | Published abstract |
| Causal direction | Error-correction adjustment terms | Crude oil prices lead natural gas prices, and gas adjusts toward oil parity | Secondary summary |
| Short-run drivers | Exogenous demand and supply controls | Weather, seasonality, storage, and production shut-ins drive short-run gas moves | Published abstract |
| Conditioning effect | Adding weather and storage variables | Controlling for short-run shocks sharpens the estimated oil-to-gas relationship | Secondary summary |

## Where the claims go beyond the evidence

- **Pre-shale structural break.** The sample ends before hydraulic fracturing flooded U.S. domestic gas basins. Subsequent studies (including `docs/literature/oil-natural-gas-weak-tie.md`) show that North American shale supply broke the historical oil-parity ratio.
- **Fuel-switching obsolescence.** Modern U.S. power grids rarely switch directly between residual fuel oil and natural gas. Power-sector coal-to-gas switching, LNG export capacity, and data-center electricity load now dominate marginal demand.
- **No equity or midstream test.** The paper models spot commodity prices rather than pipeline toll-road cash flows or midstream equity returns.

## Use in this repo

- **Frames `KMI`'s dual energy exposure.** `KMI` moves roughly 40% of U.S. natural gas under mostly take-or-pay contracts. Yet its stock still drops during crude crashes (2015–2016 and 2020) because crude drives energy credit spreads and shipper solvency.
- **Motivates energy-value-chain comparisons.** Testing `KMI` against integrated oil majors (`XOM`, `CVX`), natural gas peers (`WMB`, `LNG`), and crude/gas futures (`CL`, `NG`) measures whether fee-based pipelines diversify commodity risk or merely lag crude cycles.
