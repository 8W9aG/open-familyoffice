# Firm Valuation, Earnings Expectations, and the Exchange-Rate Exposure Effect

**Citation.** Eli Bartov (University of Rochester) and Gordon M. Bodnar (University of Rochester). "Firm Valuation, Earnings Expectations, and the Exchange-Rate Exposure Effect". *The Journal of Finance* 49(5), December 1994, pp. 1755–1785. [doi.org/10.1111/j.1540-6261.1994.tb04780.x](https://doi.org/10.1111/j.1540-6261.1994.tb04780.x).

**Status.** **Used.** Motivates currency-regime testing for multinational revenue exposure in `docs/tickers/KO.md` and `ko-dollar-headwind-fx-regime`.

**Read.** Read on 2026-12-24 from the Journal of Finance abstract and RePEc summary. The full journal PDF sits behind a publisher gate, so firm-level regression coefficients were not inspected verbatim.

## Summary

**Claim.** Stock prices of U.S. multinational firms do not reflect exchange-rate moves immediately. Lagged U.S. dollar changes explain abnormal stock returns and analyst forecast errors.

**Method.**

- **Sample selection.** Screens U.S. firms with sustained foreign-currency adjustments in financial statements so the sample targets genuine international exposure.
- **Contemporaneous vs lagged tests.** Regresses abnormal equity returns on both current-quarter and lagged changes in the trade-weighted U.S. dollar.
- **Earnings-surprise check.** Tests whether past dollar moves predict analyst forecast errors and abnormal returns around subsequent earnings announcements.

**Findings, as the source reports them.**

| Metric | Reported figure | Notes |
| --- | --- | --- |
| Contemporaneous FX link | Not significant | Reaffirms the classic exchange-rate exposure puzzle |
| Lagged dollar link | Statistically significant | Markets incorporate FX effects with a delay |
| Trading rule | Positive abnormal returns | Uses past dollar moves on exposed multinationals |
| Forecast errors | Correlated with past FX | Analysts under-adjust earnings estimates until release |

## Where the claims go beyond the evidence

- **Modern FX hedging:** Large multinationals now run active currency-hedging programs and issue foreign-currency debt, which dampens net earnings sensitivity.
- **Post-publication decay:** The study predates electronic FX markets and quantitative earnings-model pipelines that update currency translation estimates daily.
- **Single-index proxy:** A broad dollar index mixes developed-market currencies with emerging-market currencies where firms like `KO` earn large volume shares.

## Use in this repo

- **Dollar-regime filter:** Motivates `ko-dollar-headwind-fx-regime`, which holds `KO` when trailing 63-day `DXY` returns are negative and `KO`'s 126-day return is positive.
- **Multinational risk profile:** Grounds `KO`'s negative correlation with the broad dollar index (`DTWEXBGS`, `-0.152` over 2006–2026) in `docs/tickers/KO.md`.
