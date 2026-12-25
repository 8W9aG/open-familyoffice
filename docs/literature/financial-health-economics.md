# Financial Health Economics

**Citation.** Ralph S. J. Koijen (London Business School and University of Chicago), Tomas J. Philipson (University of Chicago) and Harald Uhlig (University of Chicago), *"Financial Health Economics,"* *Econometrica*, Vol. 84, No. 1 (January 2016), pp. 195–242. DOI: `10.3982/ECTA11182`.

**Status.** **used**: motivates the healthcare policy-risk premium analysis in `docs/tickers/JNJ.md` and the pharma-rotation strategies `jnj-pharma-peer-rotation` and `jnj-biotech-dispersion-regime`.

**Read.** Read on 2026-12-24 via the published abstract, NBER working-paper summaries and Federal Reserve Bank of Minneapolis summaries. Full *Econometrica* proofs and calibration tables were not inspected verbatim.

## Summary

- **Claim:** Medical and healthcare equities earn a 4% to 6% annual risk-adjusted return premium that compensates investors for government-induced profit risk.
- **Method:** Empirical asset pricing of US healthcare portfolios paired with text analysis of corporate filings. Event studies measure stock drops around political threats of healthcare price intervention. The authors then calibrate an equilibrium macro-finance model linking cost of capital to medical R&D and healthcare's share of GDP.
- **Findings, as the source reports them:**

| Metric | Setting | Reported result |
| --- | --- | --- |
| Medical innovation premium | US healthcare equities, risk-adjusted | 4% to 6% per year |
| Primary driver | Political and regulatory filings | Government-induced profit risk (price controls, FDA risk) |
| Counterfactual R&D | Removing government profit risk | Medical R&D more than doubles |
| Counterfactual health share | Equilibrium macro calibration | Healthcare rises by 3% to 4% of GDP |

## Where the claims go beyond the evidence

- **Model-dependent counterfactuals:** The doubling of R&D and 3% to 4% GDP expansion come from a structural equilibrium calibration rather than a direct natural experiment.
- **Sector-level aggregation:** The 4% to 6% premium averages across large pharma, biotech, medtech and payers. Individual names like `JNJ` carry very different patent, litigation and pricing exposures.
- **Pre-IRA sample:** The empirical window predates the US Inflation Reduction Act Medicare drug-price negotiations and GLP-1 revenue concentration.

## Use in this repo

- **Explains long-run compounding:** `JNJ` delivered `13.75%` annual return and a `0.48` Sharpe ratio over 1962–2026 with a `0.53` SPY beta (`scripts/ticker_profile.py`). Government pricing risk is a plausible economic source for part of that low-beta premium.
- **Testable implication:** Healthcare shares a common policy-risk factor. Cross-sectional rotation (`jnj-pharma-peer-rotation`) and biotech gating (`jnj-biotech-dispersion-regime`) test whether timing that premium beats holding `JNJ`.
- **Data gap:** Our store does not track CMS Medicare negotiation lists or congressional healthcare-bill probabilities.
