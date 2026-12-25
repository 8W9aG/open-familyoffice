# The Network Origins of Aggregate Fluctuations

**Citation.** Daron Acemoglu (MIT), Vasco M. Carvalho (CREI and Universitat Pompeu Fabra), Asuman Ozdaglar (MIT), and Alireza Tahbaz-Salehi (Columbia Business School). *The Network Origins of Aggregate Fluctuations.* *Econometrica*, 80(5): 1977–2016, September 2012. DOI: [10.3982/ecta9623](https://doi.org/10.3982/ecta9623).

**Status.** **used** — provides the production-network framework in `docs/tickers/TSM.md` for how a single foundry chokepoint drives systemic tech risk.

**Read.** Checked bibliographic metadata via the Crossref API on 2026-12-25. *Econometrica* sits behind a publisher paywall, so this review relies on published academic summaries. No unverified calibration numbers appear below.

**Summary.**

- **Claim:** In asymmetric input-output networks, idiosyncratic shocks to central hub suppliers do not average out. Instead, they generate aggregate macroeconomic fluctuations.
- **Method:** The authors build a multi-sector general equilibrium production-network model and derive how aggregate output volatility decays with the number of sectors. They characterize the decay rate using first-order and second-order degree distributions of the US input-output network.
- **Findings, as the source reports them:**

| Result | Setting | Reported finding |
| --- | --- | --- |
| Hub-supplier asymmetry | Heavy-tailed out-degree distribution in US input-output tables | Aggregate volatility decays much slower than square-root-of-n |
| Cascade mechanism | Shocks to general-purpose upstream suppliers | Propagate downstream through direct and indirect supply links |
| Empirical US network structure | BEA input-output tables | A small set of hub sectors supplies inputs broadly across the economy |

**Where the claims go beyond the evidence.**

- **Static Cobb-Douglas technology:** The baseline model assumes fixed unit elasticities of substitution, abstracting from inventories, buffer capacity, and long-run reshoring.
- **Sector-level aggregation:** Input-output tables group diverse firms into broad industries, whereas real bottlenecks often sit inside a single firm or facility.
- **Paywalled primary text:** This review did not read the full *Econometrica* PDF verbatim and omits exact power-law exponents from the BEA tables.

**Use in this repo.**

- **Frames `TSM` systemic risk:** TSMC is the canonical firm-level hub in global electronics, supplying leading-edge wafers to AI, mobile, and networking leaders (`docs/tickers/TSM.md`). Diversification across fabless customers (`NVDA`, `AMD`, `AAPL`, `AVGO`) cannot diversify away a TSMC hub shock.
- **Supports macro-hedge pairings:** Motivates testing `TSM` against orthogonal non-silicon hedges (`GLD`, `TLT`, `SPY`) alongside intra-semiconductor switches (`ASML`, `SMH`).
