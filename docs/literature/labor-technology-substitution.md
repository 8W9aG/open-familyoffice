# Labor-Technology Substitution: Implications for Asset Pricing

**Citation.** Miao Ben Zhang (University of Southern California Marshall School of Business). "Labor-Technology Substitution: Implications for Asset Pricing." *The Journal of Finance*, Vol. 74, No. 4, August 2019, pp. 1793–1839. DOI: `https://doi.org/10.1111/jofi.12766`. The study combines Bureau of Labor Statistics Occupational Employment Statistics with CRSP and Compustat.

**Status.** **used** — Connects automation and robotics adoption to firm-level systematic risk and expected equity returns. It motivates `docs/tickers/ROBT.md` and small-cap versus automation rotation strategies (`ROBT` vs. `IWM`).

**Read.** Read on 2026-12-28 through the published journal abstract, author summary, and indexed empirical summaries. Quintile routine-labor shares and annual return spreads come from indexed summaries. Full GMM tables and structural calibration appendices were not read verbatim.

## Summary

- **Claim.** Firms with a higher share of routine-task labor hold an implicit option to replace workers with machines during economic downturns. That automation hedge lowers their systematic risk and reduces their expected stock returns.
- **Method.** Zhang maps occupation-level routine-task intensity from Bureau of Labor Statistics data to U.S. public firms to build a routine-task labor share (`RShare`). He sorts firms into within-industry quintiles and tests return spreads, downturn capital spending, and routine-labor shedding.
- **Findings, as the source reports them.**

| Finding | Setting | Reported result |
| --- | --- | --- |
| Routine-task labor share (`RShare`) | Lowest vs. highest within-industry quintile | `0.02` (2%) vs. `0.39` (39%) |
| Low-`RShare` portfolio return | Lowest routine-task labor quintile, annualized | `14.11%/yr` |
| High-`RShare` portfolio return | Highest routine-task labor quintile, annualized | `11.02%/yr` |
| High-minus-low return spread | Highest minus lowest `RShare` quintile | `-3.1%/yr` (statistically significant) |
| Downturn behavior | Recessions and negative macro shocks | High-`RShare` firms invest more in machines and shed routine labor |

## Where the claims go beyond the evidence

- **Adopters vs. vendors.** Zhang studies firms that adopt automation to replace routine labor, whereas `ROBT` holds vendors that sell AI software, sensors, and robots. Vendor revenues can be cyclical even when customers automate in downturns.
- **U.S. occupation mapping.** Industry-level BLS occupation weights approximate firm-level workforces and may miss differences between firms in the same industry.
- **Generative AI shift.** The sample predates generative AI, which automates non-routine cognitive tasks rather than only routine manual or clerical work.

## Use in this repo

- **Frames `ROBT` vs. broad small-caps.** `ROBT` blends technology (`~54%`) and industrial automation (`~23%`) vendors whose equal-weighted size profile tracks `IWM` (`0.856` daily correlation). Comparing `ROBT` against `IWM` tests whether automation vendors deliver distinct cyclical leadership from broad small-cap equities.
- **Tests macro regime filters.** If automation capex turns down when credit or rate regimes tighten, trend and volatility-managed filters on `ROBT` should cut left-tail drawdowns during macro contractions.
