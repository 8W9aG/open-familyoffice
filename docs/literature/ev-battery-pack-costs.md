# Rapidly falling costs of battery packs for electric vehicles

**Citation.** Björn Nykvist and Måns Nilsson (Stockholm Environment Institute and KTH Royal Institute of Technology). "Rapidly falling costs of battery packs for electric vehicles." *Nature Climate Change*, Vol. 5, No. 4 (April 2015), pp. 329–332. DOI: <https://doi.org/10.1038/nclimate2564>. The paper lists no public code link.

**Status.** **used** — informs the automotive and Megapack energy-storage cost-curve analysis in `docs/tickers/TSLA.md` and grounds cross-asset energy and industrial relative-value theses.

**Read.** Read on 2027-01-02 from bibliographic metadata and publisher summary records for *Nature Climate Change* and the Stockholm Environment Institute. The full PDF text and supplementary spreadsheets were not read verbatim. Quantitative entries below include only the headline cost and learning-rate figures confirmed in those records.

**Summary.**

- **Claim.** Lithium-ion battery pack costs for electric vehicles fell much faster between 2007 and 2014 than earlier models assumed. That drop accelerated cost parity with combustion vehicles.
- **Method.** The authors review more than 80 published battery-pack cost estimates from 2007 through 2014. They separate industry-wide estimates from leading electric vehicle makers such as Tesla and Nissan. They then fit a log-linear experience curve to estimate annual cost declines and learning rates.
- **Findings, as the source reports them.**

| Finding | Setting | Reported value |
| --- | --- | ---: |
| Industry-wide pack cost (2007) | Systematic review (>80 estimates) | Above $1,000 per kWh |
| Industry-wide pack cost (2014) | Systematic review (>80 estimates) | ~$410 per kWh |
| Industry-wide annual cost decline | 2007–2014 log-linear trend | ~14% per year |
| Market-leader pack cost (2014) | Leading BEV makers (Tesla, Nissan) | ~$300 per kWh |
| Market-leader annual cost decline | 2007–2014 trend | ~8% per year |
| Cumulative production learning rate | Cost drop per doubling of output | 6% to 9% |

**Where the claims go beyond the evidence.**

- **Secondary cost estimates.** Manufacturers rarely disclose audited pack-level production costs, so the review relies on reported estimates from analysts, agencies, and trade press that can carry reporting error.
- **Raw-material floor risk.** Experience curves project smooth log-linear declines, yet lithium, nickel, and cobalt supply shocks can temporarily reverse pack cost improvements.
- **Early-stage sample.** The 2007–2014 window captures early electric vehicle commercialization. It does not test learning rates at multi-million-unit scale or under tariff barriers.

**Use in this repo.**

- **Grounds TSLA's energy and auto unit economics.** `docs/tickers/TSLA.md` tracks Tesla's automotive gross margins (18.5% in Q3 2026) and Megapack storage deployments (36.0 GWh in the first nine months of 2026). Falling battery pack costs provide the structural tailwind behind both segments.
- **Motivates cross-asset energy and commodity hedges.** Battery-led electrification ties Tesla's long-run margin cycle to industrial metals, energy prices, and capital-cost regimes, informing orthogonal pair and barbell designs tested in `registry/strategies/tsla-*`.
- **No protocol change needed.** The paper provides fundamental industry context for `TSLA` without changing `docs/PROTOCOL.md`.
