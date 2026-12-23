# PBR conditioned on CFTC WTI crude speculator positioning

## In brief

- **Claim:** CFTC crude speculator positioning does not predict excess returns, testing Gorton, Hayashi, and Rouwenhorst (2013).
- **Rule:** Weekly hold `PBR` (25% vol target) when CFTC `noncomm_net` beats its 26-week mean and `PBR` 63d return > 0; else T-bills.
- **Result:** 2000–2026 (6,563d): +1.27%/yr, Sharpe +0.030, DSR 0.560, max DD -62.9% vs. B&H +9.51%/yr, Sharpe +0.392; rejected.

## Thesis

Gorton, Hayashi, and Rouwenhorst (2013) (`docs/literature/commodity-futures-fundamentals.md`) find that futures trader positioning correlates with past returns but fails to predict future commodity risk premia.

## Test

Each week the rule holds `PBR` scaled to 25% volatility when point-in-time CFTC `noncomm_net` exceeds its trailing 26-week mean and `PBR`'s 63-day return is positive; otherwise it holds Treasury bills.

## Findings

Consistent with Gorton, Hayashi, and Rouwenhorst (2013), CFTC speculator positioning produced virtually zero excess return (+1.27%/yr, Sharpe +0.030, DSR 0.560, 30.1% time in market) and trailed physical EIA inventory gating (`pbr-eia-inventory-tightness`, Sharpe +0.151). The rule failed DSR, StepM, and exposure-null (`p = 0.880`).
