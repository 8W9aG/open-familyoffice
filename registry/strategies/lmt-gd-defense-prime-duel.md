## In brief

- **Claim:** Rotating monthly between defense primes `LMT` and `GD` captures contract-cycle divergence between fighter/missile programs and naval/land systems (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `LMT` or `GD` by 126-day return when its 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** Sharpe +0.20 against +0.36 for 1/N from 1962 to 2026, with a drawdown of 73% against 90%; rejected.

## Thesis

`LMT` and `GD` are the two purest U.S. defense primes and correlate at 0.66 daily since 2010. Monthly dual momentum tests whether 126-day relative strength captures multi-quarter program leadership or merely whipsaws on shared Department of Defense budget cycles.

## Result

From `1962-11-02` to `2026-12-24` (16,142 trading days), `lmt-gd-defense-prime-duel` returned +6.70%/yr at 17.78% volatility (Sharpe +0.198, max drawdown −73.46%, DSR 0.944), resulting in a `rejected` verdict. Static `1/N` `LMT`/`GD` beat it decisively on annual return (+11.96% vs +6.70%), full-sample Sharpe (+0.357 vs +0.198), and post-2013 OOS Sharpe (+0.756 vs +0.620; exposure null `p = 0.982`). High within-sector correlation turns relative momentum into costly whipsaw.

## Caveats

- Fails DSR (0.944 < 0.95), StepM, `after the source`, and `excess after costs and tax`.
- Demonstrates that closely correlated defense primes (`0.66`) reward static equal-weight diversification over relative-momentum switching.
