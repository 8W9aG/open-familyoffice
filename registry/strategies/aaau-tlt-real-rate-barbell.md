# AAAU and TLT real-rate barbell

## In brief

- **Claim:** Pairing `AAAU` with `TLT` balances disinflationary duration gains against inflationary bullion surges under a trend filter.
- **Rule:** Monthly, hold each of `AAAU` and `TLT` with positive 200-day return, inverse-volatility weighted to 12% volatility, else T-bills.
- **Result:** Net +3.69%/yr, Sharpe +0.24, max drawdown -26.5%; rejected.

## Thesis

Grounded in Erb and Harvey (2013) and [AAAU.md](../../docs/tickers/AAAU.md) (`data_through: 2026-12-29`). Real interest rates drive both gold (`0.295` correlation to `AGG`) and long-duration Treasuries, while inflation expectations push them apart. Testing an inverse-volatility barbell evaluates whether duration and bullion diversify each other without equities.

## Result

Over 2003-06-03 to 2026-12-29 (5,932 bars, with `AAAU` joining at listing on 2018-08-15), net return was +3.69%/yr at 9.60% volatility (Sharpe +0.241, Sortino +0.338, max drawdown -26.47%) versus +5.19%/yr (Sharpe +0.320, max drawdown -33.10%) for 1/N buy-and-hold. It failed DSR (0.879) and StepM (`rejected`), dragged down by `TLT`'s multi-year rate-hike drawdown and whipsaws around the 200-day trend.
