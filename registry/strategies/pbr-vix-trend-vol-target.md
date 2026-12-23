# PBR VIX regime and trend volatility targeting

## In brief

- **Claim:** Volatility-managed trend following gated by `VIXCLS < 30` exploits `PBR`'s volatility clustering and avoids crisis drawdowns (Moreira and Muir, 2017).
- **Rule:** Weekly hold `PBR` (25% vol target) when `PBR` 126d return > 0 and FRED `VIXCLS < 30`; else T-bills.
- **Result:** 2001–2026 (6,502d): +3.42%/yr, Sharpe +0.172, DSR 0.808, max DD -69.1% vs. B&H +9.47%/yr, Sharpe +0.392; rejected.

## Thesis

`PBR` shows strong volatility clustering (lag-1 absolute return autocorrelation 0.232) and negative mean daily returns in high-VIX macro regimes (-0.300% in Condition 3, -0.054% in Condition 4).

## Test

Each week the rule holds `PBR` scaled to 25% annualized volatility (63-day window) when `PBR`'s 126-day return is positive and FRED `VIXCLS` is below 30; otherwise it holds Treasury bills.

## Findings

The rule lowered annualized volatility from 49% to 18.96% and trimmed max drawdown to -69.1% (51.6% time in market, 34.5% mean gross exposure). Because domestic Brazilian political shocks often strike while U.S. `VIXCLS` stays calm, the rule still absorbed sharp gaps while missing dividend yield, failing DSR (0.808) and exposure-null (`p = 0.835`).
