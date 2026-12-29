# VGIT versus VGSH front-to-belly Treasury ladder

## In brief

- **Claim:** Switching between 3- to 10-year (`VGIT`) and 1- to 3-year (`VGSH`) Treasuries harvests term premiums during easing cycles (Fama and Bliss, 1987).
- **Rule:** Monthly dual-momentum switch holding the stronger of `VGIT` or `VGSH` by trailing 126-day return when positive, at 5% target volatility.
- **Result:** 2.1% a year, Sharpe 0.19, max drawdown -4.8% over 2010-06-02 to 2026-12-28; rejected.

## Thesis

Fama and Bliss (1987) document time-varying term premiums across 1- to 5-year Treasuries (`docs/literature/fama-bliss-forward-rates.md`). Rotating between `VGSH` (1 to 3 years) and `VGIT` (3 to 10 years) tests whether stepping down the maturity ladder during rate hikes preserves capital better than static bond holdings.

## Rule

At each monthly rebalance, rank `VGIT` and `VGSH` by trailing 126-day return. Hold the stronger ETF if its trailing 126-day return is positive, scaled by trailing 63-day volatility to a 5% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 2010-06-02 to 2026-12-28, net annual return is 2.08% at 2.88% volatility, generating a 0.195 Sharpe ratio (Sortino 0.279) versus -0.068 for 1/N buy-and-hold. Maximum drawdown falls from -11.76% to -4.83%, exposure-null p-value is 0.031, StepM passes (true), and FF5 plus momentum alpha is +1.14% +/- 0.65% ($R^2 = 10.5\%$). Deflated Sharpe reaches only 0.786, so the verdict is rejected.

## Caveats

Both ETFs launched in November 2009 and share high sensitivity to Federal Reserve policy surprises. When the entire front-to-belly curve sells off together, both assets breach the zero gate and retreat to bills.
