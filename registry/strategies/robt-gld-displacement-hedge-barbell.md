# ROBT versus GLD displacement-hedge barbell

## In brief

- **Claim:** Pairing innovation equities (`ROBT`) with gold (`GLD`) cushions thematic valuation resets (Gârleanu et al., 2012; Antonacci, 2014).
- **Rule:** Each month hold the stronger of `ROBT` or `GLD` by 126-day return when 200-day return exceeds zero, at 12% target volatility, else T-bills.
- **Result:** +5.85%/yr net, Sharpe +0.41, max drawdown -38.6% versus 1/N Sharpe +0.48 over 2005–2026; candidate.

## Thesis

Gârleanu, Kogan, and Panageas (2012) show that innovation-heavy growth equities carry lower equilibrium returns (`docs/literature/displacement-risk-asset-returns.md`). Pairing `ROBT` with low-correlation `GLD` (`0.195`) tests whether real-asset switching dampens drawdowns.

## Result

Over `5,340` trading days (`2005-10-04` to `2026-12-24`), the barbell earned `candidate` status with `+5.85%/yr` net, `11.16%` volatility, a `+0.410` net Sharpe ratio, and a `-38.57%` maximum drawdown (versus `-45.56%` for `1/N`). It passed DSR (`0.970`) and trading speed (`7%` cost drag), and posted the highest FF5+momentum alpha in the suite (`+3.98% ± 2.31%`, $R^2 = 5.7\%$), though it missed StepM and trailed `1/N`'s `+0.478` Sharpe. Over `2018–2026`, it returned `+7.04%/yr` at `12.2%` volatility.
