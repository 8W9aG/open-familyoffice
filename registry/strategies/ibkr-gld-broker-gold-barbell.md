## In brief

- **Claim:** Pairing automated broker `IBKR` with gold `GLD` (-0.023 daily correlation) via monthly dual momentum compounds across both risk-on trading booms and crisis flights to safety (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `IBKR` or `GLD` by 126-day return when its 200-day return is positive, scaled to 15% target vol; else bills.
- **Result:** +11.63%/yr, Sharpe +0.690, DD -36.85%, DSR 0.999 over 5,340 days; candidate.

## Thesis

`IBKR` exhibits near-zero daily correlation (-0.023) to `GLD` across nearly twenty years. Monthly dual momentum tests whether rotating between a rate-and-volume-driven electronic broker and a crisis store of value beats static `1/N` on risk-adjusted return while capping volatility near 15%.

## Result

From `2005-10-04` to `2026-12-24` (5,340 trading days), `ibkr-gld-broker-gold-barbell` returned +11.63%/yr at 15.37% volatility (Sharpe +0.690, Sortino +0.990, max drawdown −36.85%, DSR 0.999), earning a `candidate` verdict and passing StepM. Across 12 trades (88.7% time in market), it beat `1/N` on full-sample Sharpe (+0.690 vs +0.675) and cut max drawdown by 6.0 percentage points (−36.85% vs −42.88%), though it trailed `1/N` post-2013 OOS (+0.773 vs +1.008).

## Caveats

- Asynchronous entry places pre-2007 exposure solely in `GLD` before `IBKR`'s May 2007 IPO.
- Fails `excess after costs and tax` and exposure null (`p = 0.071`) despite passing DSR and StepM.
