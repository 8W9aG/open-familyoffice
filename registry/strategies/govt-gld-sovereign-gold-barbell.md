# GOVT versus GLD sovereign-gold barbell

## In brief

- **Claim:** Rotating between nominal Treasuries (`GOVT`) and gold (`GLD`) should hedge both deflationary panics and inflationary rate shocks with near-zero equity beta (Baele et al., 2020; Ludvigson and Ng, 2009).
- **Rule:** Monthly dual-momentum holding the stronger of `GOVT` or `GLD` by 126-day return when its 200-day return exceeds zero, at 10% target volatility.
- **Result:** 7.3% a year, Sharpe 0.63, max drawdown -20.6% over 2005-10-04 to 2026-12-28; candidate.

## Thesis

Nominal Treasuries rally in deflationary flights to safety ([Flights to Safety](../../docs/literature/flights-to-safety.md)) but lose money during inflation shocks like 2022, when gold holds value. Rotating between `GOVT` and `GLD` under a 200-day trend gate tests an all-weather sovereign-versus-bullion defensive barbell.

## Rule

At each monthly rebalance, rank `GOVT` and `GLD` by trailing 126-day return. Hold the stronger fund scaled to 10% target volatility when its trailing 200-day return exceeds zero, else hold three-month Treasury bills.

## Results

Over 2005-10-04 to 2026-12-28, net annual return is 7.30% at 9.16% volatility, beating 1/N buy-and-hold on Sharpe (0.634 versus 0.524) and maximum drawdown (-20.59% versus -29.41%). This is the strongest strategy in the `GOVT` suite: it clears DSR (0.998), **passes Romano-Wolf StepM**, and **qualifies for the shared pool** (`null_p = 0.034`, in-market PSR 0.998). FF5 plus momentum alpha reaches +5.49% +/- 1.94% (`R^2 = 2.4%`, market beta 0.013), and post-2015 out-of-sample Sharpe rises to 0.886 versus 0.689 for 1/N.

## Caveats

`GOVT` enters in 2012, so 2005 to 2012 trades `GLD` and bills only. `GLD` is an HMRC reporting fund, whereas `GOVT` is not.
