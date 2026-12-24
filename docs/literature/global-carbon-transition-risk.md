# Global Pricing of Carbon-Transition Risk

**Citation.** Patrick Bolton (Columbia University, Imperial College London, CEPR, and NBER) and Marcin Kacperczyk (Imperial College London and CEPR). "Global Pricing of Carbon-Transition Risk." *The Journal of Finance*, Vol. 78, No. 6, December 2023, pp. 3677–3754. DOI: `https://doi.org/10.1111/jofi.13272`. Earlier version: NBER Working Paper No. 28510. No public code archive appears on the journal page.

**Status.** **used** — Establishes a global carbon-transition return premium across 77 countries and explains valuation and return gaps between European and US oil majors. It motivates `docs/tickers/SHEL.md` and `shel-xom-transatlantic-rotation`.

**Read.** Read on 2026-12-24 through published journal abstract, NBER working-paper summary, and academic citation records. The sample scope, methodology, and headline conclusions come from indexed summaries. Full country-by-country regression tables and robustness appendices were not read verbatim.

## Summary

- **Claim.** Equity markets globally price carbon-transition risk through higher expected returns for higher-emitting firms. The carbon premium rose sharply after the 2015 Paris Agreement and varies across countries by climate policy stringency and institutional divestment.
- **Method.** The authors analyze a global panel of over 14,400 listed firms across 77 countries. They match Trucost Scope 1, 2, and 3 emissions to monthly stock returns. They run cross-sectional Fama-MacBeth regressions controlling for size, book-to-market, momentum, profitability, investment, volatility, and industry fixed effects.
- **Findings, as the source reports them.**

| Metric | Setting | Reported finding |
| --- | --- | --- |
| Global sample | 77 countries, >14,400 firms | Statistically significant positive carbon return premium for total emissions and emissions growth |
| Post-Paris shift | Before vs. after the 2015 Paris Agreement | Carbon-transition premium strengthened materially after 2015 |
| Policy stringency | Tighter domestic climate policy (notably Europe) | Stronger carbon-risk pricing where transition policy and divestment pressure are tighter |
| Risk factor controls | Standard size, value, momentum, and quality controls | Carbon premium persists beyond conventional asset-pricing factors |

## Where the claims go beyond the evidence

- **Realized vs. expected returns.** In-sample realized returns can mix ex-ante risk premia with unexpected energy-price windfalls or shifts in divestment flows.
- **Emissions data estimation.** Trucost estimates missing corporate emissions using industry models, which introduces measurement error across jurisdictions.
- **Single-stock concentration.** Cross-sectional global regressions average over thousands of firms, whereas an integrated oil major like `SHEL` carries idiosyncratic commodity and refining risk.

## Use in this repo

- **Explains the transatlantic oil-major gap.** In `docs/tickers/SHEL.md`, European-domiciled `SHEL` faces stricter European climate policy and institutional divestment than US peers `XOM` and `CVX`. That structural divide creates persistent valuation and momentum divergences.
- **Motivates transatlantic rotation.** `shel-xom-transatlantic-rotation` tests whether rotating between `SHEL` and `XOM` on trailing relative strength captures shifts in the transatlantic carbon-discount and energy-transition regime.
- **Complements existing oil literature.** Adds a transition-risk dimension alongside `vertical-integration-oil-valuation.md` and `striking-oil-equity-predictability.md`.
