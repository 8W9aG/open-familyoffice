# Robots and Firms

**Citation.** Michael Koch (Aarhus University), Ilya Manuylov (Aarhus University), and Marcel Smolka (University of Flensburg). "Robots and Firms". *The Economic Journal* 131(638), 2553–2584, August 2021. [doi.org/10.1093/ej/ueab009](https://doi.org/10.1093/ej/ueab009).

**Status.** **used**. The study estimates firm-level output, productivity, and labor-cost-share changes after industrial robot adoption. Its findings frame the corporate-adopter versus robot-supplier demand channel in `docs/tickers/BOTZ.md`.

**Read.** Read on 1 January 2027 via web search of the Oxford University Press abstract, Aarhus University summary, and CESifo working-paper listing. Paywalled structural estimation tables were not read verbatim. Numbers below come only from the published abstract and verified summaries.

**Summary.**

- **Claim.** Manufacturing firms that adopt industrial robots expand output 20% to 25% within four years. They also cut labor cost share by 5 to 7 percentage points.
- **Method.** Firm-level difference-in-differences and structural total factor productivity estimation on a 27-year panel of Spanish manufacturing firms from 1990 to 2016.
- **Findings, as the source reports them.**

| Measure | Setting | Reported value |
| :--- | :--- | ---: |
| Panel span | Spanish manufacturing firms | 1990–2016 (27 years) |
| Firm output expansion | Within four years of robot adoption | +20% to +25% |
| Labor cost share change | Post-adoption manufacturing firms | -5 to -7 pp |
| Trade complementarity | Exporters vs domestic-only firms | Stronger gains for exporters |

**Where the claims go beyond the evidence.**

- **Single-country manufacturing sample.** The panel covers Spanish manufacturers rather than US technology firms or global robotics suppliers inside `BOTZ`.
- **Positive selection into automation.** The authors document that larger, more productive firms adopt robots first. That selection complicates separating automation gains from baseline firm quality.
- **Adopters versus suppliers.** Measuring output gains for robot buyers does not measure pricing power or cyclical order volatility for robot makers like Fanuc, ABB, and Keyence.
- **Full tables unread.** Exact standard errors and placebo pre-trend tests were not verified from the paywalled article.

**Use in this repo.**

- **Explains cyclical export sensitivity.** Because robot adoption complements international exporting, global trade slowdowns and US dollar surges hit industrial automation orders directly.
- **Motivates macro dollar and cross-asset filters.** Pairing `BOTZ` with gold (`GLD`), US Treasuries (`VGIT`, `GOVT`), or falling-dollar gates (`DTWEXBGS`) tests whether macro hedging tames export-cycle drawdowns.
- **No firm-level factor built.** Our registry does not carry firm-level robot-adoption surveys.
