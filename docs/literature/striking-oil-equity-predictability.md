# Striking Oil: Another Puzzle?

**Citation.** Gerben Driesprong, Ben Jacobsen (Massey University), and Benjamin Maat (Erasmus University Rotterdam). "Striking Oil: Another Puzzle?". *Journal of Financial Economics* 89(2), August 2008, pp. 307–327. [doi.org/10.1016/j.jfineco.2007.07.008](https://doi.org/10.1016/j.jfineco.2007.07.008).

**Status.** **Used.** Motivates `pbr-wti-crude-trend`, `pbr-wti-oil-lead-lag`, and the crude-oil transmission analysis in `docs/tickers/PBR.md`.

**Read.** Read on 2026-12-23 from the published abstract, RePEc bibliographic record, and Erasmus University Rotterdam thesis summary. The publisher gates the final journal PDF, so individual country t-statistics were not inspected verbatim.

## Summary

**Claim.** Monthly changes in oil prices predict future stock market returns across developed and emerging economies because investors underreact to information in oil prices.

**Method.**

- **Sample.** Stock market indices across 18 developed countries and 30 emerging markets, matched against monthly crude oil spot and futures price changes.
- **Signals.** Lagged monthly oil price returns, tested at standard month-end alignment and with short multi-day trading lags.
- **Evaluation.** Predictive regressions of excess equity returns on lagged oil returns, with out-of-sample checks and controls for calendar anomalies such as January and Halloween effects.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| Developed and emerging equity indices | Rising oil prices predict lower future stock returns | Holds across both developed and emerging markets |
| Lag structure | Predictive strength rises with a lag of several trading days | Supports delayed investor reaction over risk premia |
| Risk-premium check | Predicts negative excess returns after oil spikes | Hard to reconcile with a positive time-varying risk premium |

## Where the claims go beyond the evidence

- **Sign reversal for oil producers:** Higher oil prices act as a cost tax on broad equity indices. They raise upstream cash flow for integrated producers like `PBR`. The direction of delayed reaction must be tested separately for producers.
- **Post-2008 shale and algorithmic markets:** Faster macro execution and U.S. shale supply elasticity since 2008 may have compressed multi-day oil-to-equity underreaction.
- **State-controlled fuel pricing:** When a national oil company caps domestic fuel prices during crude rallies, upstream gains leak into refining losses. That weakens the oil-return link.

## Use in this repo

- **Crude-to-equity transmission:** `docs/tickers/PBR.md` measures `PBR`'s daily and multi-horizon sensitivity to `DCOILWTICO` and `USO`.
- **Testable strategies:** We test crude trend alignment in `pbr-wti-crude-trend` and delayed WTI momentum pass-through in `pbr-wti-oil-lead-lag`.
