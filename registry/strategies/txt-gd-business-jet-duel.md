# TXT versus GD business-jet and defense duel

## In brief

- **Claim:** Switching monthly between `TXT` (Cessna/Bell) and `GD` (Gulfstream/defense) by 126-day momentum captures product-cycle leadership while avoiding crashes.
- **Rule:** Monthly, hold the stronger of `TXT` or `GD` by 126-day return when its 200-day return is positive, scaled to 20% volatility, else T-bills.
- **Result:** Net +5.67%/yr, Sharpe +0.14, max drawdown -54.1%; rejected.

## Thesis

Grounded in Antonacci (2014), Gomes, Kogan, and Yogo (2009), and [TXT.md](../../docs/tickers/TXT.md) (`data_through: 2026-12-28`). Both firms combine business jets with major U.S. defense platforms yet follow distinct program cycles.

## Result

Over 1962-11-02 to 2026-12-28 (16,143 bars), net return was +5.67%/yr at 17.56% volatility (Sharpe +0.143, Sortino +0.204, max drawdown -54.13%) versus +9.85%/yr (Sharpe +0.293, max drawdown -84.82%) for 1/N buy-and-hold. Post-2013 out-of-sample Sharpe trailed 1/N (+0.377 vs. +0.673), and FF5+Mom alpha was -3.60% ± 2.05%/yr. Cutting drawdown by 31 percentage points did not compensate for forfeiting over 4% per year of compounding; it failed DSR and StepM.
