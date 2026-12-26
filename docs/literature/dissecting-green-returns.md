# Dissecting Green Returns

**Citation.** Ľuboš Pástor (University of Chicago), Robert F. Stambaugh (University of Pennsylvania), and Lucian A. Taylor (University of Pennsylvania), *"Dissecting Green Returns,"* *Journal of Financial Economics*, Vol. 146, No. 2 (November 2022), pp. 403–424. DOI: `10.1016/j.jfineco.2022.07.007`.

**Status.** **used**: informs the energy-transition valuation driver in `docs/tickers/GEV.md` and the `gev-*` energy-and-utilities rotation strategies.

**Read.** Read on 2026-12-26 via the *Journal of Financial Economics* abstract, NBER Working Paper 28940 summary, and published records. Full empirical tables and news-index construction appendices were not inspected verbatim.

## Summary

- **Claim:** Green assets carry lower expected returns than brown assets in equilibrium. Their high realized returns came from unexpected climate-concern surges, not higher expected premia.
- **Method:** The authors compare yields and realized returns on German sovereign green bonds against identical conventional "twin" bonds issued from 2020 onward. For US equities, they build a green-minus-brown factor. They decompose its returns into expected returns, earnings surprises, and shocks to a media climate-concern index.
- **Findings, as the source reports them:**

| Metric | Setting | Reported result |
| --- | --- | --- |
| German twin bonds | Identical cash-flow sovereign pairs | Green bonds trade at lower yields (negative greenium) yet beat twins in realized returns as the greenium widened |
| US green-minus-brown factor | US equities, 2012–2020 | High realized outperformance disappears after removing climate-concern shocks |
| Equilibrium expected return | Green vs brown stocks | Green stocks carry lower expected returns due to investor taste and climate-hedging demand |
| Value-factor link | Two-factor model with green factor | Explains much of value stocks' underperformance during the 2010–2020 decade |

## Where the claims go beyond the evidence

- **Short equity and bond sample:** The main US equity window covers less than one decade (2012–2020), and German twin bonds began trading only in 2020.
- **ESG score disagreement:** Environmental ratings vary widely across data providers, so the green-minus-brown factor depends on the chosen scoring vendor.
- **Symmetric shock assumption:** When climate-policy enthusiasm reverses or grid bottlenecks favor gas turbines, the same demand-shock channel can drive sharp losses in pure-play green assets.

## Use in this repo

- **Explains `GEV`'s hybrid business mix:** GE Vernova pairs a struggling Wind segment with booming gas-turbine Power and grid Electrification segments (`docs/tickers/GEV.md`). Pástor, Stambaugh, and Taylor warn against extrapolating narrative-driven transition rallies into permanent expected-return edges.
- **Complements `global-carbon-transition-risk.md`:** Bolton and Kacperczyk (2023) document higher expected returns for carbon-intensive firms, matching the equilibrium side of this paper.
- **Motivates relative-strength and pair tests:** Switching between `GEV` and traditional energy (`XOM`, `LNG`) or utilities (`NEE`, `DUK`) tests whether price trends capture shifts between green-demand shocks and fossil-power pricing.
