# GOVT versus SMH semiconductor-Treasury barbell

## In brief

- **Claim:** Pairing high-beta semiconductor equities (`SMH`) with core Treasuries (`GOVT`) should capture chip booms while cutting crash drawdowns sharply (Antonacci, 2014).
- **Rule:** Monthly dual-momentum holding the stronger of `SMH` or `GOVT` by 126-day return when its 200-day return exceeds zero, at 12% target volatility.
- **Result:** 6.7% a year, Sharpe 0.52, max drawdown -23.4% over 2001-04-03 to 2026-12-28; candidate.

## Thesis

Semiconductors (`SMH`) carry extreme cyclical volatility (31.3% annualized) and deep drawdowns (-73.0%), making them a demanding stress test for `GOVT` as a defensive partner. A monthly dual-momentum switch tests whether `GOVT` plus a bill fallback preserves semiconductor upside with bounded tail risk.

## Rule

At each monthly rebalance, rank `SMH` and `GOVT` by trailing 126-day return. Hold the stronger fund scaled to 12% target volatility when its trailing 200-day return exceeds zero, else hold three-month Treasury bills.

## Results

Over 2001-04-03 to 2026-12-28, net annual return is 6.68% at 10.79% volatility, lifting Sharpe from 0.446 (1/N buy-and-hold) to 0.521 while cutting maximum drawdown more than two-thirds from -72.98% to -23.36%. The strategy clears DSR (0.996) and **passes Romano-Wolf StepM**, earning **candidate** status, though it misses the shared pool (`null_p = 0.561`). Post-2013 out-of-sample Sharpe reaches 1.009 versus 0.972 for 1/N, with FF5 plus momentum alpha of +2.37% +/- 1.65% (0.27 market beta).

## Caveats

`GOVT` launched in 2012, so 2001 to 2012 trades `SMH` and bills only. `SMH` is an HMRC reporting fund, whereas `GOVT` is not.
