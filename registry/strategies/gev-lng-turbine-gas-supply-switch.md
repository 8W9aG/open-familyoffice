## In brief

- **Claim:** Rotating monthly between gas-turbine manufacturer `GEV` and US LNG exporter `LNG` captures profit shifts along the natural-gas power value chain (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `GEV` or `LNG` by 126-day return when its 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** +10.36%/yr, Sharpe +0.503, DD -37.98%, DSR 0.998 over 8,027 days; candidate.

## Thesis

AI data-center baseload demand relies on natural-gas turbines (`GEV`) and natural-gas supply infrastructure (`LNG`). Monthly dual momentum tests whether rotating into the stronger half of the gas-power chain avoids extreme single-name crashes while retaining long-run compounding.

## Result

From `1995-02-02` to `2026-12-24` (8,027 trading days), `gev-lng-turbine-gas-supply-switch` returned +10.36%/yr at 17.32% volatility (Sharpe +0.503, Sortino +0.771, max drawdown −37.98%, DSR 0.998), earning a `candidate` verdict and passing StepM. Across 21 trades (65.1% time in market), it slashed `1/N`'s −97.84% drawdown by 59.9 percentage points while finishing close to `1/N` Sharpe (+0.503 vs +0.540; post-2013 OOS +0.680 vs +0.786).

## Caveats

- Asynchronous entry concentrates pre-2024 returns in `LNG`, whose 2008 collapse drives the benchmark's −97.84% drawdown.
- Fails `excess after costs and tax` and exposure null (`p = 0.872`) despite passing StepM and DSR.
