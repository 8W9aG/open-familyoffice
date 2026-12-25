# PBR conditioned on WTI crude trend

## In brief

- **Claim:** Dual trend confirmation across `PBR` and WTI crude (`DCOILWTICO`) captures upstream bull markets (Driesprong, Jacobsen, and Maat, 2008).
- **Rule:** Weekly hold `PBR` (25% vol target) when `PBR` 126d return > 0 and `DCOILWTICO` 63d return > 0; else T-bills.
- **Result:** 2001–2026 (6,503d): -0.55%/yr, Sharpe -0.059, DSR 0.382, max DD -65.9% vs. B&H +9.51%/yr, Sharpe +0.393; rejected.

## Thesis

Dual-trend confirmation across an oil producer and spot crude aims to hold `PBR` during synchronized upstream bull markets while stepping aside during crude bear markets (`docs/literature/striking-oil-equity-predictability.md`).

## Test

Each week the rule holds `PBR` at a 25% annualized volatility target whenever `PBR`'s 126-day return is positive and `DCOILWTICO`'s 63-day return is positive; otherwise it holds Treasury bills.

## Findings

Requiring both equity and crude trend confirmation whipsawed badly, losing -0.47%/yr net (Sharpe -0.054, DSR 0.392, max drawdown -65.6%) at 37.8% time in market and 24.7% mean gross exposure (`exposure null p = 0.959`). Entering after both trends already turned positive bought late into political and crude reversals.
