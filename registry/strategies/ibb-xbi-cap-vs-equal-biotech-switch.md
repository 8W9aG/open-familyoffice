## In brief

- **Claim:** Monthly momentum switching between `IBB` and `XBI` separates commercial large-cap biotech from equal-weighted clinical-stage exposure (Thakor et al., 2017).
- **Rule:** Monthly, hold the stronger of `IBB` or `XBI` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +5.98%/yr, Sharpe +0.364, DD −34.55%, DSR 0.965 over 6,285 days; candidate.

## Thesis

`IBB` tilts toward profitable commercial leaders (`AMGN`, `GILD`, `REGN`), whereas `XBI` equal-weights smaller clinical-stage firms sensitive to capital-supply cycles. Switching monthly under a 200-day trend gate tests whether relative momentum rotates into `XBI` during easing waves and retreats into `IBB` or bills during funding squeezes.

## Result

From `2002-01-03` to `2026-12-24` (6,285 trading days), `ibb-xbi-cap-vs-equal-biotech-switch` returned +5.98%/yr at 13.78% volatility (Sharpe +0.364, Sortino +0.514, max drawdown −34.55%, DSR 0.965), earning a `candidate` verdict. It failed StepM on alpha against zero. Across 20 trades (72.4% time in market), it cut maximum drawdown by 20.1 percentage points versus equal-weight `{IBB, XBI}` (−34.55% vs. −54.63%) at similar Sharpe (+0.364 vs. +0.385). Post-2015 out-of-sample Sharpe was +0.322 vs. +0.418 for equal weight.

## Caveats

- Before `XBI` listed in February 2006, the rule held `IBB` or Treasury bills alone.
- Neither `IBB` nor `XBI` has UK HMRC reporting-fund status, so realised gains on either leg face UK offshore income tax.
