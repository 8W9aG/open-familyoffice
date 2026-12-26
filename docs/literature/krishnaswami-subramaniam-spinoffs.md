# Information Asymmetry, Valuation, and the Corporate Spin-off Decision

**Citation.** Sudha Krishnaswami (University of New Orleans) and Venkat Subramaniam (Tulane University), *"Information Asymmetry, Valuation, and the Corporate Spin-off Decision,"* *Journal of Financial Economics*, Vol. 53, No. 1 (July 1999), pp. 73–112. DOI: `10.1016/S0304-405X(99)00017-3`.

**Status.** **used**: explains the information-asymmetry and conglomerate-discount mechanism behind General Electric's separation of `GEV` in `docs/tickers/GEV.md`.

**Read.** Read on 2026-12-26 via the *Journal of Financial Economics* abstract and published summary records. Full conditional logit coefficients and robustness tables were not inspected verbatim.

## Summary

- **Claim:** Multi-divisional firms with high information asymmetry spin off divisions to improve market transparency, reduce analyst forecast errors, and eliminate conglomerate valuation discounts.
- **Method:** The authors analyze 118 voluntary US spin-offs from 1979 to 1993 with I/B/E/S coverage against size- and industry-matched control firms. They measure information asymmetry via analyst earnings forecast errors and forecast dispersion, and test valuation gains using excess-value regressions and conditional logit models.
- **Findings, as the source reports them:**

| Metric | Setting | Reported result |
| --- | --- | --- |
| Sample | Voluntary US spin-offs, 1979–1993 | 118 spin-offs with I/B/E/S coverage |
| Pre-spin information asymmetry | Spin-off parents vs matched controls | Significantly higher forecast errors and dispersion before the spin-off |
| Post-spin transparency | Parents after distribution | Information asymmetry drops significantly after completion |
| Valuation effect | Excess value change vs asymmetry change | Elimination of valuation discount correlates negatively with asymmetry reduction |
| Spin-off propensity | Conditional logit model | Higher for diversified, high-growth firms with greater asymmetry and less internal cash |

## Where the claims go beyond the evidence

- **Selection bias in I/B/E/S coverage:** Requiring analyst coverage drops smaller, less-followed spin-offs where information problems are sharpest.
- **Event-window attribution:** Separating pure transparency gains from concurrent management-incentive or capital-allocation improvements remains difficult without exogenous shocks.
- **Single-country historical period:** The 1979–1993 US sample predates modern segment-reporting rules and real-time XBRL disclosures.

## Use in this repo

- **Explains `GEV`'s post-spin rerating:** Inside General Electric, jet-engine and healthcare results hid power and wind cash flows. Standalone segment reporting for Power, Electrification, and Wind let investors value `GEV`'s gas-turbine and grid backlog directly (`docs/tickers/GEV.md`).
- **Complements `corporate-focus-spinoffs.md`:** Desai and Jain (1999) document operational focus gains. Krishnaswami and Subramaniam add the analyst-visibility channel.
- **Data gap:** Our store holds `alpha-vantage-earnings` actuals and surprises, but lacks historical I/B/E/S analyst forecast dispersion across pre-spin parents.
