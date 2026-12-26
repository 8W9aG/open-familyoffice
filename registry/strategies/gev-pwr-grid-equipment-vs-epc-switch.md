## In brief

- **Claim:** Switching monthly between grid-equipment supplier `GEV` and grid EPC contractor `PWR` follows where US transmission-buildout margins concentrate (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `GEV` or `PWR` by 126-day return when its 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** +9.93%/yr, Sharpe +0.489, DD -54.82%, DSR 0.995 over 7,059 days; candidate.

## Thesis

Modernizing the US electrical grid requires both high-voltage hardware (`GEV`) and specialized field installation (`PWR`). Monthly dual momentum tests whether switching between OEM and contractor leadership protects capital during cyclical infrastructure busts.

## Result

From `1998-12-02` to `2026-12-24` (7,059 trading days), `gev-pwr-grid-equipment-vs-epc-switch` returned +9.93%/yr at 18.42% volatility (Sharpe +0.489, Sortino +0.714, max drawdown −54.82%, DSR 0.995), earning a `candidate` verdict. Across 19 trades (70.6% time in market), it cut `1/N`'s −97.07% drawdown by 42.3 percentage points while trailing `1/N` Sharpe (+0.489 vs +0.527; post-2013 OOS +0.595 vs +0.976).

## Caveats

- Breaches the 50% maximum-drawdown check (−54.82%) and fails StepM and exposure null (`p = 0.764`).
- Pre-2024 history is entirely `PWR`, whose 2001–2002 collapse drives the benchmark's −97.07% loss.
