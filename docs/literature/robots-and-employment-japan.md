# Robots and Employment: Evidence from Japan, 1978–2017

**Citation.** Daisuke Adachi (Aarhus University), Daiji Kawaguchi (University of Tokyo), and Yukiko U. Saito (Waseda University). "Robots and Employment: Evidence from Japan, 1978–2017". *Journal of Labor Economics* 42(2), 591–634, April 2024. [doi.org/10.1086/723205](https://doi.org/10.1086/723205).

**Status.** **used**. The study examines forty years of Japanese industrial robot shipments, prices, and manufacturing scale effects. Because Japanese companies make up roughly one-third of `BOTZ`, its evidence anchors our geographic and currency analysis in `docs/tickers/BOTZ.md`.

**Read.** Read on 1 January 2027 via web search of RIETI, University of Tokyo, RePEc, and *Journal of Labor Economics* summaries. Paywalled estimation tables were not read verbatim. Numbers below come only from verified abstracts and summaries.

**Summary.**

- **Claim.** Falling industrial robot prices in Japan (1978–2017) expanded manufacturing scale. One additional robot per 1,000 workers raised employment by roughly 2.2%.
- **Method.** Industry-level and commuting-zone regressions combining Japanese robot shipment volumes and unit prices by application task (1978–2017). The authors instrument adoption using heterogeneous task-specific price declines across industries.
- **Findings, as the source reports them.**

| Measure | Setting | Reported value |
| :--- | :--- | ---: |
| Sample span | Japanese robot shipments by task | 1978–2017 (40 years) |
| Employment response | +1 robot per 1,000 workers | +2.2% employment |
| Dominant economic channel | Export manufacturing scale expansion | Scale exceeds displacement |
| Geographic scope | Industry and commuting-zone panels | Positive in both settings |

**Where the claims go beyond the evidence.**

- **Japan-specific demographic and export regime.** Japan's shrinking workforce and export-heavy auto and electronics industries amplified scale gains relative to US domestic manufacturing studies.
- **Pre-2018 historical window.** The dataset ends in 2017, before the post-2022 yen depreciation cycle, US-China export controls, and AI-chip capital surges reshaped `BOTZ`.
- **Unhedged yen risk omitted.** Analyzing Japanese unit prices and local employment does not measure USD-denominated equity volatility for US investors holding unhedged Japanese stocks inside `BOTZ`.
- **Full tables unread.** Exact task-level price elasticities and regional robustness specifications were not verified from the paywalled journal PDF.

**Use in this repo.**

- **Explains `BOTZ`'s heavy Japan tilt.** Roughly 32% of `BOTZ` sits in Japanese industrial automation leaders (Fanuc, Keyence, SMC, Daifuku), linking `BOTZ` to Japanese equity (`EWJ`) and US dollar cycles (`DTWEXBGS`).
- **Motivates relative-value pairs against `ROBT` and `EWJ`.** Pairing `BOTZ` against broader US-heavy robotics (`ROBT`) or broad Japanese equities (`EWJ`) isolates concentrated AI/robotics exposure from regional equity beta.
- **No direct macro factor imported.** Japanese robot shipment statistics are not registered as a time series in our store.
