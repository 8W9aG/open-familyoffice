# GOVT versus VGSH and TLT duration ladder

## In brief

- **Claim:** Rotating across short (`VGSH`), core (`GOVT`), and long (`TLT`) Treasuries should harvest term premia during rallies and shelter at the front end during hikes (Adrian, Crump, and Moench, 2013).
- **Rule:** Monthly dual-momentum selecting the top ETF among `VGSH`, `GOVT`, and `TLT` by 126-day return above its 200-day trend at 6% target volatility.
- **Result:** 1.9% a year, Sharpe 0.03, max drawdown -10.7% over 2003-06-03 to 2026-12-28; rejected.

## Thesis

[Pricing the Term Structure with Linear Regressions](../../docs/literature/pricing-term-structure-linear-regressions.md) shows that duration risk premia shift across the curve. Rotating monthly across `VGSH` (1 to 3 years), `GOVT` (1 to 30 years), and `TLT` (20+ years) tests whether dynamic curve positioning beats a static Treasury mix.

## Rule

At each monthly rebalance, rank `VGSH`, `GOVT`, and `TLT` by trailing 126-day return. Hold the strongest fund scaled to 6% target volatility when its trailing 200-day return exceeds zero, else hold three-month Treasury bills.

## Results

Over 2003-06-03 to 2026-12-28, net annual return is 1.85% at 4.56% volatility (Sharpe 0.033 versus 0.100 for 1/N buy-and-hold). Maximum drawdown falls from -26.75% to -10.67% and post-2011 out-of-sample Sharpe improves to 0.439 (versus 0.129 buy-and-hold), but full-sample DSR (0.563), StepM, and pool qualification (`null_p = 0.661`) fail, so the strategy is **rejected**.

## Caveats

`VGSH` launched in 2009 and `GOVT` in 2012, so 2003 to 2009 trades `TLT` and bills only. `GOVT` and `TLT` are not HMRC reporting funds.
