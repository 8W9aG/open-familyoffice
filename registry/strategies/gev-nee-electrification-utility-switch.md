## In brief

- **Claim:** Switching monthly between power-equipment OEM `GEV` and regulated/renewable utility `NEE` adapts as demand shocks shift between equipment capex and utility yields (Pástor, Stambaugh and Taylor, 2022).
- **Rule:** Monthly, hold the stronger of `GEV` or `NEE` by 126-day return when its 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** +8.37%/yr, Sharpe +0.317, DD -43.17%, DSR 0.989 over 13,357 days; candidate.

## Thesis

Pástor, Stambaugh and Taylor (2022) show that green-asset realized returns swing sharply with unexpected climate-demand shocks rather than steady expected premia. Rotating between high-beta turbine/grid manufacturer `GEV` and regulated renewable generator `NEE` tests whether momentum switching captures power-cycle rotations after costs and taxes.

## Result

From `1974-01-03` to `2026-12-24` (13,357 trading days), `gev-nee-electrification-utility-switch` returned +8.37%/yr at 14.77% volatility (Sharpe +0.317, Sortino +0.452, max drawdown −43.17%, DSR 0.989), earning a `candidate` verdict. Across 42 trades (71.7% time in market), it trimmed `1/N`'s −51.30% drawdown by 8.1 percentage points while trailing `1/N` Sharpe (+0.317 vs +0.460) and post-2020 OOS Sharpe (+0.490 vs +0.779).

## Caveats

- `GEV` joins in 2024, leaving five prior decades driven solely by `NEE` trend-following.
- Exposure null (`p = 0.975`) confirms full-sample gains come from equity beta rather than tactical timing.
