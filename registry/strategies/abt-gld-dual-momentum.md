# ABT and GLD dual-momentum rotation

## In brief

- **Claim:** Rotating between `ABT` and `GLD` by 126-day momentum under a 200-day trend filter captures healthcare expansions and gold rallies.
- **Rule:** Monthly, hold the top 1 of `ABT` or `GLD` by 126-day return when 200-day return is positive, at 15% volatility.
- **Result:** 10.84% a year, 14.35% volatility, Sharpe 0.52, Sortino 0.73, max drawdown -26.73%; candidate.

## Thesis

Because `ABT` and `GLD` have 0.012 daily correlation (`docs/tickers/ABT.md`), their performance leadership alternates across disinflationary growth expansions and inflationary macro shocks ([medical-device-regulation-innovation.md](../../docs/literature/medical-device-regulation-innovation.md)). Concentrating in the 126-day leader tests whether winner-take-all dual momentum improves on simultaneous inverse-volatility allocation.

## Result

From `1981-01-05` to `2026-12-30` (`11,591` sessions), dual-momentum rotation returned 10.84% net per year with 14.35% volatility, a 0.52 Sharpe ratio, and a -26.73% maximum drawdown, edging ahead of buy-and-hold's 0.50 Sharpe while cutting drawdown from -45.73%. Market beta averaged 0.26, FF5+Mom alpha was +3.63% per year (SE 1.88%, R² 0.141), and post-2013 out-of-sample Sharpe was +0.58 versus +0.77. It passed DSR (1.000) and StepM (`candidate`), but trailed `abt-gld-defensive-barbell` (Sharpe 0.55), showing that holding both sleeves beats winner-take-all switching.
