# Intangible Capital and the Investment-q Relation

**Citation.** Ryan H. Peters (Tulane University) and Lucian A. Taylor (University of Pennsylvania, Wharton School). "Intangible Capital and the Investment-q Relation." *Journal of Financial Economics*, 123(2), 251–272, February 2017. DOI: `10.1016/j.jfineco.2016.03.011`.

**Status.** **used** — motivates `docs/tickers/IYW.md` by explaining why intangible-heavy technology equities behave differently from physical-asset sectors across valuation and capex cycles.

**Read.** Read via journal abstract and academic summaries on 2026-12-27. We did not read the full PDF or inspect all regression tables verbatim, so this page reports only verified metadata and headline qualitative results.

## Summary

- **Claim.** Classical Tobin's $q$ theory fails empirically mainly because standard book-capital measures omit intangible assets. Defining Total $q$ over the sum of physical and intangible capital restores a strong investment-$q$ relation, especially in high-tech industries.
- **Method.** The authors study US Compustat firms from 1975 through 2011. They construct replacement-cost intangible capital by capitalizing historical R&D spending and a fraction of SG&A spending via the perpetual inventory method. They compare regressions of physical, intangible, and total investment rates on standard physical $q$ versus Total $q$, using cumulant estimators to separate measurement error.
- **Findings, as the source reports them.**

| Metric / Setting | Finding |
| :--- | :--- |
| Sample period | 1975–2011 US Compustat firms |
| Capital definition | Total capital = physical PP&E + capitalized R&D and organization capital |
| Explanatory power ($R^2$) | Total $q$ yields substantially higher $R^2$ than physical-only $q$ |
| Measurement quality ($\tau^2$) | Proxy quality improves by more than 20% under cumulant estimators |
| Sector split | Gains are largest in intangible-intensive sectors such as technology |

## Where the claims go beyond the evidence

- **Fixed capitalization fractions.** Assuming a constant share of SG&A creates organization capital across industries and decades introduces new measurement error.
- **Depreciation rates are uncertain.** R&D and software obsolescence rates vary sharply across hardware, cloud software, and AI infrastructure cycles.
- **No trading-rule test.** The paper estimates corporate investment regressions rather than equity return predictability, so translating Total $q$ into a portfolio rule requires separate testing.

## Use in this repo

- **Explains `IYW`'s structural profile.** Technology firms in `IYW` carry far more intangible capital than industrial, energy, or financial peers. Standard book-value multiples mismeasure them, while long-duration cash flows make them sensitive to discount-rate shifts.
- **Connects to existing literature.** Complements `docs/literature/rd-stock-valuation.md`, `docs/literature/rd-valuation-stock-returns.md`, and `docs/literature/implied-equity-duration.md`.
- **Motivates cross-sector rotation.** Pairing intangible-heavy `IYW` against physical-asset or income benchmarks (`XOM`, `SPYD`, `GLD`, `TLT`) tests whether capital-intensity differences diversify returns across macro regimes.
